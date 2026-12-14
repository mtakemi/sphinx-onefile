"""sphinx-onefile: a builder that writes Sphinx documentation as one self-contained HTML file.

Usage (conf.py):
    extensions = ["myst_parser", "sphinx_onefile"]

Build:
    sphinx-build -b onefile <srcdir> <outdir>

Output: <outdir>/<onefile_filename>  (default: "<project>.html")
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.builders.singlehtml import SingleFileHTMLBuilder
from sphinx.util import logging

from . import fontawesome, raw_html, remote_images, zoom
from .bundle import bundle_html
from .translator import OneFileTranslator

__version__ = "0.3.0"  # The single source of the version (pyproject.toml reads it from here)

logger = logging.getLogger(__name__)
THEME_DIR = Path(__file__).parent / "theme" / "onefile"
OVERRIDES_DIR = Path(__file__).parent / "overrides"
_HREF_DOC_ANCHOR =re.compile(r'href="(#document-[^"]*)"')


class OneFileBuilder(SingleFileHTMLBuilder):
    """A builder based on singlehtml that renders with its own theme.

    Embedding (CSS / images / downloads) is done in the build-finished event.
    The theme settings of the regular html build are not affected.
    """

    name = "onefile"
    epilog = "The self-contained HTML file is in %(outdir)s."
    # Look up section/figure numbers the same way as singlehtml (see translator.py)
    default_translator_class = OneFileTranslator

    _idmap: dict[tuple[str, str], str]

    def get_theme_config(self) -> tuple[str, dict[str, Any]]:
        return self.config.onefile_theme, dict(self.config.onefile_theme_options)

    def init_templates(self) -> None:
        super().init_templates()
        # Replace parts that cannot work in one file (search box etc.) with empty templates.
        # This matters when an existing theme such as rtd is set as onefile_theme.
        from sphinx.jinja2glue import SphinxFileSystemLoader

        loaders = getattr(self.templates, "loaders", None)
        if isinstance(loaders, list):
            loaders.insert(0, SphinxFileSystemLoader(str(OVERRIDES_DIR)))

    # ------------------------------------------------------------------
    # singlehtml concatenates all documents into one page, but IDs assigned per
    # document (e.g. "id2" for non-ASCII headings) collide, and cross-document
    # references take the invalid form "#document-X#anchor". Both are fixed here.
    # ------------------------------------------------------------------
    def fix_refuris(self, tree: nodes.Node) -> None:
        # Sphinx < 8.2 calls this from assemble_doctree, _get_local_toctree and
        # get_doc_context. It rewrites "#document-X#anchor" to "<root>.html#anchor"
        # (8.1: "#anchor"), which drops the target document, so links to same-named
        # headings in different files all point at the first one ("#id1").
        # Keep the original form; _fix_uri resolves it. (8.2+ no longer calls it.)
        pass

    def assemble_doctree(self) -> nodes.document:
        tree = super().assemble_doctree()
        root = self.config.root_doc
        idmap: dict[tuple[str, str], str] = {}
        used: set[str] = set()
        # (doc, original id) pairs already placed. An id can repeat inside one document
        # (e.g. a heading in MyST's eval-rst block also gets "id1"; docutils warns
        # "Duplicate ID"). References in that document mean the first one, so a later
        # repeat is renamed to keep the page valid but does not redirect references.
        seen: set[tuple[str, str]] = set()

        def rename(node: nodes.Node, doc: str) -> None:
            if isinstance(node, addnodes.start_of_file):
                doc = node["docname"]
            if isinstance(node, nodes.Element):
                new_ids = []
                for old in node["ids"]:
                    new = old
                    if new in used:
                        base = "%s-%s" % (doc.replace("/", "-"), old)
                        new, n = base, 2
                        while new in used:
                            new, n = "%s-%d" % (base, n), n + 1
                        if (doc, old) not in seen:
                            idmap[(doc, old)] = new
                    seen.add((doc, old))
                    used.add(new)
                    new_ids.append(new)
                node["ids"] = new_ids
                for child in node.children:
                    rename(child, doc)

        def fix_refs(node: nodes.Node, doc: str) -> None:
            if isinstance(node, addnodes.start_of_file):
                doc = node["docname"]
            if isinstance(node, nodes.Element):
                if "refid" in node:
                    node["refid"] = idmap.get((doc, node["refid"]), node["refid"])
                if node.get("backrefs"):
                    node["backrefs"] = [idmap.get((doc, b), b) for b in node["backrefs"]]
                if isinstance(node, nodes.reference) and "refuri" in node:
                    node["refuri"] = self._fix_uri(node["refuri"], doc, idmap)
                for child in node.children:
                    fix_refs(child, doc)

        rename(tree, root)
        fix_refs(tree, root)
        # Links to the root document become "#document-<root>", but singlehtml gives
        # that ID only to the other documents. Put it on the root's first section.
        root_id = "document-" + root
        first = next(iter(tree.findall(nodes.section)), None)
        if first is not None and root_id not in used:
            first["ids"].append(root_id)
        self._idmap = idmap
        return tree

    # The section/figure number tables are keyed by the original IDs; remap them
    # to the renamed IDs. (Called after assemble_doctree.)
    def assemble_toc_secnumbers(self) -> dict[str, dict[str, tuple[int, ...]]]:
        idmap = getattr(self, "_idmap", {})
        result: dict[str, tuple[int, ...]] = {}
        for docname, secnums in self.env.toc_secnumbers.items():
            for anchor, secnum in secnums.items():
                if anchor.startswith("#"):
                    anchor = "#" + idmap.get((docname, anchor[1:]), anchor[1:])
                result[f"{docname}/{anchor}"] = secnum
        return {self.config.root_doc: result}

    def assemble_toc_fignumbers(self) -> dict[str, dict[str, dict[str, tuple[int, ...]]]]:
        idmap = getattr(self, "_idmap", {})
        result: dict[str, dict[str, tuple[int, ...]]] = {}
        for docname, fignumlist in self.env.toc_fignumbers.items():
            for figtype, fignums in fignumlist.items():
                table = result.setdefault(f"{docname}/{figtype}", {})
                for fid, fignum in fignums.items():
                    table[idmap.get((docname, fid), fid)] = fignum
        return {self.config.root_doc: result}

    @staticmethod
    def _fix_uri(uri: str, doc: str, idmap: dict[tuple[str, str], str]) -> str:
        if uri.startswith("#document-"):
            target, sep, anchor = uri[len("#document-"):].partition("#")
            if sep:
                return "#" + idmap.get((target, anchor), anchor)
            return uri
        if uri.startswith("#"):
            return "#" + idmap.get((doc, uri[1:]), uri[1:])
        return uri

    def _fix_toc_html(self, html: str, docname: str) -> str:
        idmap = getattr(self, "_idmap", {})
        return _HREF_DOC_ANCHOR.sub(
            lambda m: 'href="%s"' % self._fix_uri(m.group(1), docname, idmap), html
        )

    # The toctree() template function (onefile / rtd / alabaster themes)
    def _get_local_toctree(self, docname: str, collapse: bool = True, **kwargs: Any) -> str:
        return self._fix_toc_html(super()._get_local_toctree(docname, collapse, **kwargs), docname)

    # The "toc" template variable (localtoc.html of basic / classic and similar themes)
    def get_doc_context(self, docname: str, body: str, metatags: str) -> dict[str, Any]:
        ctx = super().get_doc_context(docname, body, metatags)
        if ctx.get("toc"):
            ctx["toc"] = self._fix_toc_html(ctx["toc"], docname)
        return ctx


def _output_name(app: Sphinx) -> str:
    name = app.config.onefile_filename
    if not name:
        safe = "".join(c if c not in '\\/:*?"<>|' else "_" for c in app.config.project)
        name = (safe.strip() or "document") + ".html"
    if name == app.config.root_doc + ".html":
        # Do not collide with the output of singlehtml itself
        name = "onefile-" + name
    return name


def _collect_scripts(
    app: Sphinx, pagename: str, templatename: str, context: dict[str, Any], doctree: nodes.document | None
) -> None:
    """Remember the scripts that conf.py or extensions (e.g. MathJax) wanted to load, to report them."""
    if app.builder.name != "onefile":
        return
    own = {"_static/" + (f if isinstance(f, str) else f[0]) for f in app.config.html_js_files}
    names = [str(getattr(js, "filename", None) or "") for js in context.get("script_files", [])]
    app.builder.onefile_scripts = [n for n in names if "://" in n or n in own]  # type: ignore[attr-defined]


def _on_build_finished(app: Sphinx, exception: Exception | None) -> None:
    if exception is not None or app.builder.name != "onefile":
        return
    outdir = Path(app.outdir)
    src = outdir / (app.config.root_doc + ".html")
    dest = outdir / _output_name(app)

    source = src.read_text(encoding="utf-8")
    css_parts: list[str] = []
    js_parts: list[str] = []
    if app.config.onefile_enhance_js:
        js_parts.append((THEME_DIR / "static" / "onefile.js").read_text(encoding="utf-8"))

    if app.config.onefile_fontawesome:
        fa_css, missing = fontawesome.build_css(source)
        if fa_css:
            css_parts.append(fa_css)
        if missing:
            logger.warning(
                "onefile: could not embed Font Awesome icons (sphinx_rtd_theme is required): %s",
                ", ".join(missing),
                type="onefile",
                subtype="fontawesome",
            )

    # Click-to-zoom (pick targets by file name while image src is still a relative path)
    zoom_mode = app.config.onefile_zoom_images or "none"
    if zoom_mode not in zoom.MODES:
        logger.warning(
            "onefile: onefile_zoom_images must be one of %s (got %r)",
            " / ".join(zoom.MODES),
            zoom_mode,
            type="onefile",
            subtype="config",
        )
        zoom_mode = "none"
    source, zoom_count = zoom.wrap_images(source, zoom_mode)
    if zoom_count:
        css_parts.append(zoom.css())
        if app.config.onefile_enhance_js:
            js_parts.append(zoom.js())

    html, report = bundle_html(
        source,
        outdir=outdir,
        enhance_js="\n".join(js_parts) or None,
        extra_css="\n".join(css_parts) or None,
        text_fonts=app.config.onefile_text_fonts,
        embed_downloads=app.config.onefile_embed_downloads,
        max_download_bytes=app.config.onefile_max_download_bytes,
        embed_videos=app.config.onefile_embed_videos,
        max_video_bytes=app.config.onefile_max_video_bytes,
        root_doc=app.config.root_doc,
    )
    dest.write_text(html, encoding="utf-8")

    for ref in report.unresolved:
        logger.warning(
            "onefile: could not embed local reference: %s", ref, type="onefile", subtype="unresolved"
        )
    for kind, option, paths in (
        ("video", "onefile_max_video_bytes", report.large_videos),
        ("download", "onefile_max_download_bytes", report.large_downloads),
    ):
        for path in paths:
            logger.warning(
                "onefile: %s is larger than %s (%d bytes), not embedded: %s",
                kind,
                option,
                app.config[option],
                path,
                type="onefile",
                subtype=kind,
            )
    for option, paths in (
        ("onefile_embed_videos", report.skipped_videos),
        ("onefile_embed_downloads", report.skipped_downloads),
    ):
        if paths:
            logger.info("onefile: not embedded (%s = False): %s", option, ", ".join(paths))
    if report.remote_images:
        urls = ", ".join(report.remote_images)
        if app.config.onefile_embed_remote_images:
            logger.warning(
                "onefile: could not embed external images: %s",
                urls,
                type="onefile",
                subtype="remote_image",
            )
        else:
            logger.info(
                "onefile: external images are not embedded"
                " (set onefile_embed_remote_images = True to embed them): %s",
                urls,
            )
    if report.external:
        logger.info("onefile: external files are not embedded: %s", ", ".join(report.external))
    scripts = list(dict.fromkeys([*getattr(app.builder, "onefile_scripts", []), *report.removed_scripts]))
    if scripts:
        logger.info("onefile: JavaScript files are not included: %s", ", ".join(scripts))
    size_kb = dest.stat().st_size / 1024
    logger.info(
        "onefile: wrote %s (%.0f KB; embedded %d CSS, %d images, %d videos, %d downloads; %d zoomable figures)",
        dest,
        size_kb,
        report.css,
        report.images,
        report.videos,
        report.downloads,
        zoom_count,
    )
    if report.companions:
        logger.info(
            "onefile: share these files together with %s, in the same folder structure:\n  %s",
            dest.name,
            "\n  ".join(report.companions),
        )


def setup(app: Sphinx) -> dict[str, Any]:
    app.require_sphinx("7.3")  # Minimum supported version (keep in sync with pyproject.toml)
    app.add_message_catalog(zoom.MESSAGE_CATALOG, str(zoom.LOCALE_DIR))
    app.add_html_theme("onefile", str(THEME_DIR))
    app.add_builder(OneFileBuilder)

    app.add_config_value("onefile_filename", None, "html", [str, type(None)])
    app.add_config_value("onefile_theme", "onefile", "html", [str])
    app.add_config_value("onefile_theme_options", {}, "html", [dict])
    app.add_config_value("onefile_enhance_js", True, "html", [bool])
    app.add_config_value("onefile_embed_downloads", True, "html", [bool])
    # Embed local videos (<video>) up to the size limit per file
    app.add_config_value("onefile_embed_videos", True, "html", [bool])
    app.add_config_value("onefile_max_video_bytes", 10 * 1024 * 1024, "html", [int])
    # Download images at external URLs during the build and embed them
    app.add_config_value("onefile_embed_remote_images", False, "html", [bool])
    app.add_config_value("onefile_fontawesome", True, "html", [bool])
    app.add_config_value("onefile_text_fonts", False, "html", [bool])
    # Click-to-zoom: "diagrams" (PlantUML / Mermaid / Graphviz) / "all" (every image) / "none"
    app.add_config_value("onefile_zoom_images", "diagrams", "html", [str, type(None)])
    app.add_config_value("onefile_max_download_bytes", 10 * 1024 * 1024, "html", [int])

    app.connect("builder-inited", remote_images.register)
    app.connect("builder-inited", raw_html.register)
    # After the extensions that add scripts in this event
    app.connect("html-page-context", _collect_scripts, priority=900)
    app.connect("build-finished", _on_build_finished)
    return {"version": __version__, "parallel_read_safe": True, "parallel_write_safe": True}
