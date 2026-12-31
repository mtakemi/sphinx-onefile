"""Embed local references in the HTML (CSS / images / downloads / scripts) to make one file.

Regex-based processing that assumes Sphinx-generated HTML. No external dependencies.
"""

from __future__ import annotations

import base64
import html as _html
import mimetypes
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urlsplit

from . import leftovers

mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("font/woff", ".woff")
mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("video/mp4", ".m4v")
mimetypes.add_type("video/webm", ".webm")
mimetypes.add_type("video/ogg", ".ogv")

_TAG_LINK = re.compile(r"<link\b[^>]*>", re.I)
_TAG_SCRIPT_SRC = re.compile(r"<script\b[^>]*\bsrc\s*=[^>]*>\s*</script>", re.I)
_IMG_SRC = re.compile(r"(<img\b[^>]*?\bsrc\s*=\s*)([\"'])(.*?)\2", re.I | re.S)
_OBJECT_DATA = re.compile(r"(<object\b[^>]*?\bdata\s*=\s*)([\"'])(.*?)\2", re.I | re.S)
# Comments are matched first so that files in them are not embedded
_VIDEO = re.compile(r"<!--.*?-->|<video\b.*?</video\s*>", re.I | re.S)
_VIDEO_SRC = re.compile(r"(<(?:video|source)\b[^>]*?(?<![\w-])src\s*=\s*)([\"'])(.*?)\2", re.I | re.S)
_VIDEO_POSTER = re.compile(r"(<video\b[^>]*?(?<![\w-])poster\s*=\s*)([\"'])(.*?)\2", re.I | re.S)
_A_ELEMENT = re.compile(r"(<a\b[^>]*>)(.*?)</a\s*>", re.I | re.S)
_A_TAG = re.compile(r"<!--.*?-->|<a\b[^>]*>", re.I | re.S)
_CSS_IMPORT = re.compile(r"@import\s+(?:url\(\s*)?([\"'])([^\"']+)\1\s*\)?\s*([^;]*);")
_CSS_URL = re.compile(r"url\(\s*([\"']?)([^\"')]+)\1\s*\)")
_SCHEME = re.compile(r"[a-z][a-z0-9+.-]*:", re.I)
# Comments are matched first (with an empty group) so that references in them are not reported
_LEFTOVER = re.compile(
    r"<!--.*?-->|\b(?:src|href|data)\s*=\s*[\"']((?:_static|_images|_downloads|_sources)/[^\"']*)", re.I | re.S
)


def _attr(tag: str, name: str) -> str | None:
    m = re.search(r"\b%s\s*=\s*([\"'])(.*?)\1" % re.escape(name), tag, re.I | re.S)
    return m.group(2) if m else None


@dataclass
class BundleReport:
    css: int = 0
    images: int = 0
    downloads: int = 0
    videos: int = 0
    # Files left next to the HTML, as paths relative to it (turned off / over the size limit)
    skipped_videos: list[str] = field(default_factory=list)
    large_videos: list[str] = field(default_factory=list)
    skipped_downloads: list[str] = field(default_factory=list)
    large_downloads: list[str] = field(default_factory=list)
    unresolved: list[str] = field(default_factory=list)
    remote_images: list[str] = field(default_factory=list)  # external image URLs left as they are
    external: list[str] = field(default_factory=list)  # other external files (video, CSS, iframe ...)
    removed_scripts: list[str] = field(default_factory=list)


    @property
    def companions(self) -> list[str]:
        """Files that have to be shared together with the HTML."""
        groups = (self.skipped_videos, self.large_videos, self.skipped_downloads, self.large_downloads)
        return list(dict.fromkeys(path for group in groups for path in group))


class _Resolver:
    def __init__(self, outdir: Path) -> None:
        self.outdir = outdir.resolve()

    def local_path(self, url: str, base: Path) -> Path | None:
        """Resolve a relative URL to an existing file under outdir. None for external URLs, anchors, etc."""
        url = url.strip()
        if not url or url.startswith(("#", "//")):
            return None
        parts = urlsplit(url)
        if parts.scheme or parts.netloc:
            return None
        path = (base / unquote(parts.path)).resolve()
        try:
            path.relative_to(self.outdir)
        except ValueError:
            return None
        return path if path.is_file() else None

    @staticmethod
    def data_uri(path: Path) -> str:
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        return "data:%s;base64,%s" % (mime, base64.b64encode(path.read_bytes()).decode("ascii"))


_FONT_FACE = re.compile(r"@font-face\s*\{[^}]*\}", re.I)
_WOFF2_SRC = re.compile(r"url\(\s*([\"']?)([^\"')]+)\1\s*\)\s*format\(\s*[\"']woff2[\"']\s*\)", re.I)
_SRC_DECL = re.compile(r"\bsrc\s*:[^;}]*;?", re.I)


_FONT_FAMILY = re.compile(r"font-family\s*:\s*([\"']?)([^;\"'}]+)\1", re.I)
_ICON_FONT = re.compile(r"awesome|icon|glyph|material symbols", re.I)


def _tidy_font_faces(css: str, text_fonts: bool) -> str:
    """Tidy up @font-face rules.

    - Keep only woff2 in src (embedding eot/ttf/svg/woff as well adds several MB)
    - Drop duplicate blocks
    - With text_fonts=False, drop body-text web fonts (Lato etc.) other than icon fonts
      and use the OS fonts instead (they add size for little benefit, e.g. in Japanese text)
    """
    seen: set[str] = set()

    def repl(m: re.Match[str]) -> str:
        block = m.group(0)
        family = _FONT_FAMILY.search(block)
        if not text_fonts and not (family and _ICON_FONT.search(family.group(2))):
            return ""
        woff2 = _WOFF2_SRC.search(block)
        if woff2:
            src = 'src:url("%s") format("woff2");' % woff2.group(2)
            block = _SRC_DECL.sub("", block).replace("{", "{" + src, 1)
        if block in seen:
            return ""
        seen.add(block)
        return block

    return _FONT_FACE.sub(repl, css)


def _inline_css(
    css: str, css_path: Path, resolver: _Resolver, seen: set[Path], text_fonts: bool = False
) -> str:
    base = css_path.parent
    css = _tidy_font_faces(css, text_fonts)

    def repl_import(m: re.Match[str]) -> str:
        target = resolver.local_path(m.group(2), base)
        if target is None or target in seen:
            return m.group(0)
        seen.add(target)
        body = _inline_css(target.read_text(encoding="utf-8"), target, resolver, seen, text_fonts)
        media = m.group(3).strip()
        return "@media %s {\n%s\n}" % (media, body) if media else body

    def repl_url(m: re.Match[str]) -> str:
        target = resolver.local_path(m.group(2), base)
        if target is None:
            return m.group(0)
        return 'url("%s")' % resolver.data_uri(target)

    css = _CSS_IMPORT.sub(repl_import, css)
    return _CSS_URL.sub(repl_url, css)


def bundle_html(
    html: str,
    *,
    outdir: Path,
    enhance_js: str | None = None,
    extra_css: str | None = None,
    embed_downloads: bool = True,
    max_download_bytes: int = 10 * 1024 * 1024,
    text_fonts: bool = False,
    embed_videos: bool = True,
    max_video_bytes: int = 10 * 1024 * 1024,
    root_doc: str = "index",
) -> tuple[str, BundleReport]:
    resolver = _Resolver(outdir)
    report = BundleReport()
    root = resolver.outdir
    reported: set[str] = set()  # URLs of the companion files

    def leave(paths: list[str], path: Path, url: str) -> None:
        reported.add(url)
        relative = path.relative_to(root).as_posix()
        if relative not in paths:
            paths.append(relative)

    # 1. <link rel="stylesheet"> → <style>
    #    Remove page-navigation <link rel="index|search|next|prev"> (meaningless in one file)
    def repl_link(m: re.Match[str]) -> str:
        tag = m.group(0)
        rel = (_attr(tag, "rel") or "").lower()
        href = _attr(tag, "href") or ""
        if rel in ("index", "search", "next", "prev", "top", "up", "copyright", "author"):
            parts = urlsplit(href)
            if not parts.scheme and not parts.netloc and not href.startswith("#"):
                return ""
        path = resolver.local_path(href, root)
        if ("preload" in rel or "prefetch" in rel) and path is not None:
            return ""  # Scripts are removed; fonts and images are embedded where they are used
        if "icon" in rel and path is not None:
            return tag.replace(href, resolver.data_uri(path), 1)
        if "stylesheet" not in rel:
            return tag
        if path is None:
            return tag
        report.css += 1
        css = _inline_css(path.read_text(encoding="utf-8"), path, resolver, {path}, text_fonts)
        media = _attr(tag, "media")
        # The raw attribute value may contain HTML entities: unescape it, then escape it again (quotes included)
        media_attr = ' media="%s"' % _html.escape(_html.unescape(media), quote=True) if media else ""
        return "<style%s>\n%s\n</style>" % (media_attr, css.replace("</style", "<\\/style"))

    html = _TAG_LINK.sub(repl_link, html)

    # 2. Remove <script src> that loads external files (the theme does not depend on JS)
    def remove_script(m: re.Match[str]) -> str:
        src = _html.unescape(_attr(m.group(0), "src") or "").strip()
        # Scripts in _static are mostly those of the theme, which are never needed here
        if src and not src.startswith(("_static/", "searchindex.js")) and src not in report.removed_scripts:
            report.removed_scripts.append(src)
        return ""

    html = _TAG_SCRIPT_SRC.sub(remove_script, html)

    # 3. Images / object
    def repl_src(m: re.Match[str]) -> str:
        path = resolver.local_path(m.group(3), root)
        if path is None:
            return m.group(0)
        report.images += 1
        return "%s%s%s%s" % (m.group(1), m.group(2), resolver.data_uri(path), m.group(2))

    html = _IMG_SRC.sub(repl_src, html)
    html = _OBJECT_DATA.sub(repl_src, html)

    # Videos: <video src> and <source src> in it. External URLs are left as they are
    def repl_video(m: re.Match[str]) -> str:
        block = m.group(0)
        if block.startswith("<!--"):
            return block
        local: set[str] = set()

        def repl_video_src(s: re.Match[str]) -> str:
            url = _html.unescape(s.group(3)).strip()
            if not url or url.startswith(("#", "//")) or _SCHEME.match(url):
                return s.group(0)
            local.add(url)
            path = resolver.local_path(url, root)
            if path is None:
                pass  # reported as unresolved below
            elif not embed_videos:
                leave(report.skipped_videos, path, url)
            elif path.stat().st_size > max_video_bytes:
                leave(report.large_videos, path, url)
            else:
                report.videos += 1
                return "%s%s%s%s" % (s.group(1), s.group(2), resolver.data_uri(path), s.group(2))
            return s.group(0)

        block = _VIDEO_SRC.sub(repl_video_src, block)
        block = _VIDEO_POSTER.sub(repl_src, block)
        # The fallback link that docutils writes inside <video> would embed the same file again
        return _A_ELEMENT.sub(
            lambda a: a.group(2)
            if _html.unescape(_attr(a.group(1), "href") or "").strip() in local
            else a.group(0),
            block,
        )

    html = _VIDEO.sub(repl_video, html)

    # 4. Downloads (:download: role etc.) -> data URI + download attribute
    def repl_a(m: re.Match[str]) -> str:
        tag = m.group(0)
        if tag.startswith("<!--"):
            return tag
        href = _attr(tag, "href")
        if not href:
            return tag
        path = resolver.local_path(href, root)
        if path is None or path.suffix.lower() in (".html", ".htm"):
            return tag
        url = _html.unescape(href).strip()
        if not embed_downloads:
            leave(report.skipped_downloads, path, url)
            return tag
        if path.stat().st_size > max_download_bytes:
            leave(report.large_downloads, path, url)
            return tag
        report.downloads += 1
        new = re.sub(
            r"(\bhref\s*=\s*)([\"']).*?\2",
            lambda h: '%s"%s"' % (h.group(1), resolver.data_uri(path)),
            tag,
            count=1,
            flags=re.I | re.S,
        )
        if not re.search(r"\bdownload\b\s*=\s*[\"'][^\"']+", new, re.I):
            new = re.sub(r"\s+download(\s*=\s*([\"'])\2)?", "", new, flags=re.I)
            # Escape so that a file name containing " or < cannot break the attribute
            new = new[:-1].rstrip("/ ") + ' download="%s">' % _html.escape(path.name, quote=True)
        return new

    html = _A_TAG.sub(repl_a, html)

    # References that were not embedded
    left = leftovers.find(html, root_doc)
    report.remote_images = left.external_images
    report.external = left.external

    # 5. Extra CSS (Font Awesome etc.)
    if extra_css:
        style = "<style>\n%s\n</style>\n" % extra_css
        idx = html.lower().find("</head>")
        html = html[:idx] + style + html[idx:] if idx >= 0 else style + html

    # 6. Optional JS enhancements. Without JS, the body and TOC still render with CSS alone
    if enhance_js:
        script = "<script>\n%s\n</script>\n" % enhance_js.replace("</script", "<\\/script")
        idx = html.lower().rfind("</body>")
        html = html[:idx] + script + html[idx:] if idx >= 0 else html + script

    remaining = {_html.unescape(u) for u in _LEFTOVER.findall(html) if u}
    report.unresolved = sorted((left.local | remaining) - reported)
    return html, report
