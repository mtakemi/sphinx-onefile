"""Click-to-zoom for figures.

So that zooming works with CSS alone (no JS), each image is wrapped like this
(checkbox + label):

    <span class="of-zoom">
      <input type="checkbox" class="of-zoom-toggle" id="of-zoom-N">
      <label class="of-zoom-open" for="of-zoom-N"><img ...></label>
      <label class="of-zoom-close" for="of-zoom-N"></label>
    </span>

- The view is toggled with :checked. A "#anchor + :target" approach is not used
  because it breaks where in-page link clicks are intercepted and the hash never
  changes (e.g. the OneDrive preview).
- Only the appearance of the same <img> changes, so the image data is embedded once.
- All elements are inline (span / input / label) so the wrapper is valid inside <p>.
- Where JS runs, zoom.js adds Esc to close, wheel/pinch zoom and drag to pan.
"""

from __future__ import annotations

import html as _html
import json
import re
from pathlib import Path

from sphinx.locale import get_translation

ASSETS_DIR = Path(__file__).parent / "assets"

# UI strings are translated with this message catalog (locale/<lang>/LC_MESSAGES/sphinx_onefile.mo),
# registered in setup() with app.add_message_catalog(); the language follows conf.py's `language`.
MESSAGE_CATALOG = "sphinx_onefile"
LOCALE_DIR = Path(__file__).parent / "locale"
_ = get_translation(MESSAGE_CATALOG)

MODES = ("diagrams", "all", "none")

_IMG = re.compile(r"<img\b[^>]*>", re.I | re.S)
_SRC = re.compile(r"\bsrc\s*=\s*([\"'])(.*?)\1", re.I | re.S)
# File names of images produced by sphinxcontrib-plantuml / sphinxcontrib-mermaid / sphinx.ext.graphviz
_DIAGRAM_NAME = re.compile(r"(?:^|/)(?:plantuml|mermaid|graphviz)-[^/]*$", re.I)
_A_OPEN = re.compile(r"<a\b", re.I)


def _inside_link(html: str, pos: int) -> bool:
    """Whether pos is inside <a>…</a> (such images are skipped: nested links are invalid HTML)."""
    last_open = -1
    for m in _A_OPEN.finditer(html, 0, pos):
        last_open = m.start()
    if last_open < 0:
        return False
    return html.lower().rfind("</a>", 0, pos) < last_open


_IMAGE_LINK = re.compile(r"(<a\b[^>]*>)\s*(<img\b[^>]*>)\s*</a>", re.I | re.S)
_HREF = re.compile(r"\bhref\s*=\s*([\"'])(.*?)\1", re.I | re.S)
_IMAGE_EXT = re.compile(r"\.(?:png|svg|jpe?g|gif|webp|avif|bmp)$", re.I)


def _unwrap_image_links(html: str, mode: str) -> str:
    """Remove links that wrap an image with a link to that same image.

    Sphinx's image directive and sphinxcontrib-plantuml add a link to the full-size
    image when :scale: / :width: is given (<a href="_images/x.png"><img src="_images/x.png"></a>).
    A single file cannot open another file (the link would be embedded as a download),
    and the zoom view replaces it, so the link is removed and the image becomes zoomable.
    """

    def repl(m: re.Match[str]) -> str:
        href = _HREF.search(m.group(1))
        src = _SRC.search(m.group(2))
        if not href or not src:
            return m.group(0)
        h = href.group(2).split("#")[0].split("?")[0]
        s = src.group(2).split("?")[0]
        if not _IMAGE_EXT.search(h) or "://" in h or h.startswith(("data:", "//")):
            return m.group(0)
        if h.rsplit("/", 1)[-1] != s.rsplit("/", 1)[-1]:
            return m.group(0)
        if mode == "diagrams" and not _DIAGRAM_NAME.search(s):
            return m.group(0)
        return m.group(2)

    return _IMAGE_LINK.sub(repl, html)


def wrap_images(html: str, mode: str = "diagrams") -> tuple[str, int]:
    """Wrap zoomable <img> elements in the zoom markup. Returns (html, number wrapped)."""
    if mode == "none":
        return html, 0
    html = _unwrap_image_links(html, mode)
    label_toggle = _attr(_("Enlarge figure"))
    label_open = _attr(_("Click to enlarge"))
    label_close = _attr(_("Close"))

    out: list[str] = []
    last = 0
    count = 0
    for m in _IMG.finditer(html):
        tag = m.group(0)
        src = _SRC.search(tag)
        if not src or src.group(2).startswith("data:"):
            continue
        if mode == "diagrams" and not _DIAGRAM_NAME.search(src.group(2).split("?")[0]):
            continue
        if _inside_link(html, m.start()):
            continue
        count += 1
        zid = "of-zoom-%d" % count
        out.append(html[last : m.start()])
        out.append(
            '<span class="of-zoom">'
            '<input type="checkbox" class="of-zoom-toggle" id="%s" autocomplete="off" aria-label="%s">'
            '<label class="of-zoom-open" for="%s" title="%s">%s</label>'
            '<label class="of-zoom-close" for="%s" title="%s" aria-label="%s"></label>'
            "</span>" % (zid, label_toggle, zid, label_open, tag, zid, label_close, label_close)
        )
        last = m.end()
    out.append(html[last:])
    return "".join(out), count


def css() -> str:
    return (ASSETS_DIR / "zoom.css").read_text(encoding="utf-8")


def js() -> str:
    hint = json.dumps(str(_("Wheel to zoom, drag to move, Esc to close")), ensure_ascii=False)
    script = (ASSETS_DIR / "zoom.js").read_text(encoding="utf-8")
    return script.replace('"__OF_ZOOM_HINT__"', hint.replace("</", "<\\/"))


def _attr(text: object) -> str:
    return _html.escape(str(text), quote=True)
