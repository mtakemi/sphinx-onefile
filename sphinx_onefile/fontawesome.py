"""Embed Font Awesome 4 icons (e.g. the :fa: role of sphinx-fontawesome) in the single HTML.

sphinx-fontawesome only emits <em class="fa fa-xxx">; the CSS and font are left to
the theme (sphinx_rtd_theme). The onefile theme has neither, so the Font Awesome 4.7
font and icon definitions are taken from the installed sphinx_rtd_theme, and CSS is
generated only for the icons actually used in the document.

Font Awesome 4.7 is by Dave Gandy (font: SIL OFL 1.1, CSS: MIT License). _BASE_CSS is based
on its CSS. The notice is also written to the output, which contains the font.
"""

from __future__ import annotations

import base64
import re
from pathlib import Path

_CLASS_ATTR = re.compile(r'class\s*=\s*"([^"]*)"')
_CONTENT_RULE = re.compile(r'([^{}]+)\{content:"([^"]*)"\}')
_ICON_SELECTOR = re.compile(r"\s*\.fa-([a-z0-9-]+):before\s*")

_BASE_CSS = """\
/*! Font Awesome 4.7.0 by @davegandy - https://fontawesome.com/v4 - License - https://fontawesome.com/v4/license (Font: SIL OFL 1.1, CSS: MIT License) */
@font-face{font-family:FontAwesome;src:url("data:font/woff2;base64,%s") format("woff2");font-weight:400;font-style:normal}
.fa{display:inline-block;font:normal normal normal 14px/1 FontAwesome;font-size:inherit;font-style:normal;text-rendering:auto;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
.fa-lg{font-size:1.3333em;line-height:.75em;vertical-align:-15%%}
.fa-2x{font-size:2em}.fa-3x{font-size:3em}.fa-4x{font-size:4em}.fa-5x{font-size:5em}
.fa-fw{width:1.2857em;text-align:center}
"""


def used_icons(html: str) -> set[str]:
    icons: set[str] = set()
    for cls in _CLASS_ATTR.findall(html):
        names = cls.split()
        if "fa" in names:
            icons.update(n[3:] for n in names if n.startswith("fa-"))
    return icons


def _rtd_css_dir() -> Path | None:
    try:
        import sphinx_rtd_theme
    except ImportError:
        return None
    d = Path(sphinx_rtd_theme.__file__).parent / "static" / "css"
    return d if (d / "theme.css").is_file() else None


def build_css(html: str) -> tuple[str | None, list[str]]:
    """Return (CSS to embed, icon names without a definition). CSS is None when not needed."""
    icons = used_icons(html)
    if not icons or "font-family:FontAwesome" in html.replace(" ", ""):
        # No icons used, or the theme's CSS (rtd etc.) already embeds Font Awesome
        return None, []
    css_dir = _rtd_css_dir()
    font = css_dir / "fonts" / "fontawesome-webfont.woff2" if css_dir else None
    if css_dir is None or not font.is_file():
        return None, sorted(icons)

    content: dict[str, str] = {}
    for selectors, value in _CONTENT_RULE.findall((css_dir / "theme.css").read_text(encoding="utf-8")):
        for sel in selectors.split(","):
            m = _ICON_SELECTOR.fullmatch(sel)
            if m:
                content[m.group(1)] = value

    modifiers = {"lg", "2x", "3x", "4x", "5x", "fw"}
    rules, missing = [], []
    for name in sorted(icons - modifiers):
        if name in content:
            escaped = "".join("\\%x" % ord(c) if ord(c) > 0x7E else c for c in content[name])
            rules.append('.fa-%s:before{content:"%s"}' % (name, escaped))
        else:
            missing.append(name)
    css = _BASE_CSS % base64.b64encode(font.read_bytes()).decode("ascii") + "\n".join(rules)
    return css, missing
