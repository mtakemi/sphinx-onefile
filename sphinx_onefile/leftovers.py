"""Find references in the bundled HTML that still point outside the file.

A local reference is broken for whoever receives the file, but may look fine on the
author's machine, so it must not go unnoticed. External ones work only when online.
"""

from __future__ import annotations

import html as _html
import re
from dataclasses import dataclass, field

_HIDDEN = re.compile(r"<!--.*?-->|<script\b.*?</script\s*>", re.I | re.S)
_STYLE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.I | re.S)
_TAG = re.compile(
    r"<(img|source|video|audio|track|iframe|embed|object|image|link|a)\b"
    r"((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>",
    re.I,
)
_STYLE_ATTR = re.compile(r"<[a-z][^>]*?\sstyle\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", re.I)
_ATTR = r"(?<![\w-])%s\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>\"']+))"
_ATTRS = {
    name: re.compile(_ATTR % name, re.I)
    for name in ("src", "srcset", "poster", "data", "href", "rel")
}
_TAG_ATTRS = {
    "img": ("src", "srcset"),
    "source": ("src", "srcset"),
    "video": ("src", "poster"),
    "object": ("data",),
    "image": ("href",),  # in inline SVG
    "link": ("href",),
    "a": ("href",),
}
_CSS_IGNORED = re.compile(r"/\*.*?\*/|@namespace\b[^;]*;", re.S)
_CSS_REF = re.compile(
    r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^\"')\s]+))\s*\)|@import\s+(?:\"([^\"]*)\"|'([^']*)')", re.I
)
_EXTERNAL = re.compile(r"(?:https?:)?//", re.I)
_DRIVE = re.compile(r"[a-z]:[\\/]", re.I)
_SCHEME = re.compile(r"[a-z][a-z0-9+.-]*:", re.I)
# Pages that themes link to but that do not exist in a single file
_THEME_PAGE = re.compile(r"(?:genindex(?:-\w+)?|search|[\w-]*modindex)\.html", re.I)


@dataclass
class Leftovers:
    local: set[str] = field(default_factory=set)
    external_images: list[str] = field(default_factory=list)
    external: list[str] = field(default_factory=list)


def _value(m: re.Match[str] | None) -> str:
    return _html.unescape(next((g for g in m.groups() if g is not None), "")).strip() if m else ""


def find(html: str, root_doc: str = "index") -> Leftovers:
    result = Leftovers()
    theme_links = {root_doc + ".html", "index.html"}

    def add(url: str, kind: str) -> None:
        if _EXTERNAL.match(url):
            if kind != "link":
                found = result.external_images if kind == "image" else result.external
                if url not in found:
                    found.append(url)
        elif _DRIVE.match(url) or (url and url[0] not in "#?" and not _SCHEME.match(url)):
            path = url.split("#")[0].split("?")[0]
            if kind == "link" and (path in theme_links or _THEME_PAGE.fullmatch(path)):
                return
            result.local.add(url)

    def add_css(css: str) -> None:
        for m in _CSS_REF.finditer(_CSS_IGNORED.sub("", css)):
            add(_value(m), "other")

    html = _HIDDEN.sub("", html)
    for style in _STYLE.finditer(html):
        add_css(style.group(1))
    html = _STYLE.sub("", html)

    for m in _TAG.finditer(html):
        tag, attrs = m.group(1).lower(), m.group(2)
        if tag == "link" and not re.search(r"stylesheet|icon|preload", _value(_ATTRS["rel"].search(attrs)), re.I):
            continue
        for name in _TAG_ATTRS.get(tag, ("src",)):
            value = _value(_ATTRS[name].search(attrs))
            if name == "srcset":
                if "data:" not in value:
                    for candidate in value.split(","):
                        if candidate.strip():
                            add(candidate.split()[0], "image")
            elif value:
                kind = {"a": "link", "img": "image", "image": "image", "object": "image"}.get(tag, "other")
                add(value, "image" if name == "poster" else kind)
    for m in _STYLE_ATTR.finditer(html):
        add_css(_value(m))
    return result
