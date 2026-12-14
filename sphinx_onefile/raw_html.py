"""Make images and videos in raw HTML (<img> / <video> written directly in Markdown / reST) embeddable.

Sphinx passes raw HTML through: it neither copies the files nor rewrites the paths,
so a path relative to the document would be broken in the single file. Here the files are
registered as images of the build, and the paths are changed to "_images/...", which is
the form that Sphinx writes for the image directive. bundle.py then embeds them.
"""

from __future__ import annotations

import html as _html
import mimetypes
import re
from pathlib import Path
from posixpath import dirname
from urllib.parse import quote, unquote, urlsplit

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.builders import Builder
from sphinx.util.matching import Matcher

from .remote_images import RemoteImageDownloader

# Comments are matched first so that tags inside them are left alone
_TAG = re.compile(r"<!--.*?-->|<(img|a|video|source)\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*>", re.I | re.S)
_URL_ATTRS = [
    (tag, attr, re.compile(r"(?<![\w-])(%s\s*=\s*)(?:\"([^\"]*)\"|'([^']*)'|([^\s>\"']+))" % attr, re.I))
    for tag, attr in (
        ("img", "src"),
        ("a", "href"),
        ("video", "src"),
        ("video", "poster"),
        ("source", "src"),
    )
]
_IMAGE_EXT = re.compile(r"\.(?:png|svg|jpe?g|gif|webp|avif|bmp|ico)$", re.I)


class RawHtmlImages(RemoteImageDownloader):
    builder: Builder  # set by register()

    def apply(self, **kwargs: object) -> None:
        self._fetched: dict[str, str | None] = {}
        self._walk(self.document, self.config.root_doc)

    def _walk(self, node: nodes.Element, doc: str) -> None:
        if isinstance(node, addnodes.start_of_file):
            doc = node["docname"]
        for child in list(node.children):
            if isinstance(child, nodes.raw):
                if "html" in child.get("format", "").split():
                    self._rewrite(child, doc)
            elif isinstance(child, nodes.Element):
                self._walk(child, doc)

    def _rewrite(self, node: nodes.raw, doc: str) -> None:
        def repl_tag(m: re.Match[str]) -> str:
            if not m.group(1):
                return m.group(0)
            tag = m.group(1).lower()

            def repl_url(a: re.Match[str]) -> str:
                url = _html.unescape(next(g for g in a.groups()[1:] if g is not None)).strip()
                if tag in ("video", "source") and attr == "src":
                    static = self._static(url, doc)
                    if static:
                        return '%s"%s"' % (a.group(1), _html.escape(quote(static)))
                key = self._local(url, doc, tag, attr)
                if key is None and tag == "img":
                    key = self._remote(url)
                if key is None:
                    return a.group(0)
                name = self.env.images[key][1]
                self.builder.images[key] = name
                return '%s"%s/%s"' % (a.group(1), self.builder.imagedir, _html.escape(quote(name)))

            text = m.group(0)
            for name, attr, pattern in _URL_ATTRS:
                if name == tag:
                    text = pattern.sub(repl_url, text, count=1)
            return text

        source = node.astext()
        text = _TAG.sub(repl_tag, source)
        if text != source:
            node.children = []
            node += nodes.Text(text)
            node.rawsource = text

    def _local(self, url: str, doc: str, tag: str, attr: str) -> str | None:
        """Register a file in the source directory. The path is relative to the document."""
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("/"):
            return None
        if tag == "a" and not _IMAGE_EXT.search(parts.path):
            return None
        if tag in ("video", "source") and attr == "src":
            # <source> is also used in <audio>, which is not supported
            if tag == "source" and not (mimetypes.guess_type(parts.path)[0] or "").startswith("video/"):
                return None
        path = self._source_file(parts.path, doc)
        if path is None:
            return None  # bundle.py warns if it is not in the output directory either
        srcdir = Path(self.env.srcdir).resolve()
        key = path.relative_to(srcdir).as_posix()
        self.env.images.add_file(doc, key)
        return key

    def _source_file(self, url_path: str, doc: str) -> Path | None:
        srcdir = Path(self.env.srcdir).resolve()
        path = (srcdir / dirname(doc) / unquote(url_path)).resolve()
        return path if path.is_relative_to(srcdir) and path.is_file() else None

    def _static(self, url: str, doc: str) -> str | None:
        """"_static/..." for a file that html_static_path copies to the output directory.

        Used for videos: a large one is not copied twice, and one that is not embedded keeps
        a familiar path, which is right for the single HTML wherever the document was.
        """
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("/"):
            return None
        path = self._source_file(parts.path, doc)
        if path is None:
            return None
        srcdir = Path(self.env.srcdir).resolve()
        if Matcher([*self.config.exclude_patterns, "**/.*"])(path.relative_to(srcdir).as_posix()):
            return None  # Sphinx does not copy it
        for entry in self.config.html_static_path:
            static = (Path(self.builder.confdir) / entry).resolve()
            if static.is_dir() and path.is_relative_to(static):
                return "_static/" + path.relative_to(static).as_posix()
        return None

    def _remote(self, url: str) -> str | None:
        if not self.config.onefile_embed_remote_images:
            return None
        node = nodes.image(uri=url, candidates={"?": url})
        if not self.match(node):
            return None
        if url not in self._fetched:
            self.handle(node)
            self._fetched[url] = node["uri"] if node["uri"] != url else None
        return self._fetched[url]


def register(app: Sphinx) -> None:
    """builder-inited handler."""
    if app.builder.name == "onefile":
        app.add_post_transform(type("RawHtmlImages", (RawHtmlImages,), {"builder": app.builder}))
