"""埋め込まれずに残った参照の検出と通知。"""

import pytest

from sphinx_onefile.leftovers import find


@pytest.mark.parametrize(
    ("html", "url"),
    [
        ('<img src="f/a.png">', "f/a.png"),
        ('<img src="data:image/png;base64,AA==" srcset="f/a.png 1x, f/b.png 2x">', "f/b.png"),
        ('<audio src="f/a.mp3"></audio>', "f/a.mp3"),
        ("<audio><source src='f/a.mp3'></audio>", "f/a.mp3"),
        ('<video src="data:video/mp4;base64,AA=="><track src="f/c.vtt"></video>', "f/c.vtt"),
        ('<iframe src="f/i.html"></iframe>', "f/i.html"),
        ('<a href="f/d.pdf">x</a>', "f/d.pdf"),
        ("<a href=f/d.pdf>x</a>", "f/d.pdf"),
        ('<a href="guide/page.html#x">x</a>', "guide/page.html#x"),
        ('<img src="C:\\images\\a.png">', "C:\\images\\a.png"),
        ("<style>p{background:url(a.png)}</style>", "a.png"),
        ('<p style="background:url(\'a.png\')">x</p>', "a.png"),
        ('<a href="a.pdf?x=1&amp;y=2">x</a>', "a.pdf?x=1&y=2"),
    ],
)
def test_local_reference(html, url):
    assert url in find(html).local


@pytest.mark.parametrize(
    "html",
    [
        '<a href="#id1">x</a><a href="">x</a><a href="mailto:a@example.invalid">x</a>',
        '<a href="https://example.invalid/d.pdf">x</a>',
        '<a href="index.html">x</a><a href="genindex.html">x</a><a href="py-modindex.html#a">x</a>',
        '<img src="data:image/png;base64,AA==">',
        '<!-- <img src="f/a.png"> --><script>var s = "<img src=\'f/a.png\'>";</script>',
        '<pre>&lt;img src="f/a.png"&gt;</pre>',
        '<a data-src="f/a.png" href="#">x</a>',
        '<link rel="canonical" href="https://example.invalid/">',
        "<style>/* url(a.png) */ @namespace url(http://www.w3.org/1999/xhtml); p{fill:url(#a)}</style>",
        '<style>@font-face{src:url("data:font/woff2;base64,AA==")}</style>',
    ],
)
def test_nothing_to_report(html):
    left = find(html)

    assert not left.local and not left.external and not left.external_images


def test_external_references():
    left = find(
        '<img src="//example.invalid/a.png"><video src="https://example.invalid/a.mp4"></video>'
        '<link rel="stylesheet" href="https://example.invalid/a.css">'
    )

    assert left.external_images == ["//example.invalid/a.png"]
    assert left.external == ["https://example.invalid/a.mp4", "https://example.invalid/a.css"]
    assert not left.local


@pytest.mark.sphinx("onefile", testroot="video")
def test_build_reports(app, status, warning):
    app.build()

    assert "external files are not embedded: https://example.invalid/demo.mp4" in status.getvalue()
    assert "could not embed local reference: sound.mp3" in warning.getvalue()


@pytest.mark.sphinx(
    "onefile", testroot="basic", confoverrides={"html_js_files": ["https://example.invalid/x.js"]}
)
def test_scripts_are_reported(app, status, warning):
    app.build()

    assert "JavaScript files are not included: https://example.invalid/x.js" in status.getvalue()
    assert "WARNING" not in warning.getvalue()
