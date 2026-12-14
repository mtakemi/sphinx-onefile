"""HTML の <img> タグで直接書いた画像の埋め込み。"""

import re

import pytest


def _build(app) -> tuple[str, dict[str, str]]:
    app.build()
    html = (app.outdir / "out.html").read_text(encoding="utf-8")
    images = {
        re.search(r'alt="([^"]*)"', tag).group(1): tag
        for tag in re.findall(r"<img\b[^>]*>", re.sub(r"<!--.*?-->", "", html, flags=re.S))
    }
    return html, images


@pytest.mark.sphinx("onefile", testroot="rawhtml")
def test_local_images_are_embedded(app, warning):
    html, images = _build(app)

    # パスは、書いた文書からの相対パスとして扱う
    for alt in ("linked", "relative", "parent", "unquoted"):
        assert 'src="data:image/svg+xml;base64,' in images[alt], alt
    assert 'width="50%"' in images["linked"]
    assert 'href="images/one.svg"' not in html
    assert '<a href="page.html">' in html  # 画像以外へのリンクは変えない


@pytest.mark.sphinx("onefile", testroot="rawhtml")
def test_missing_images_warn(app, warning):
    _, images = _build(app)
    text = warning.getvalue()

    assert "could not embed local reference: images/no-such.svg" in text
    # ソースのフォルダーの外のファイルは埋め込まない
    assert "could not embed local reference: ../../conftest.py" in text
    assert 'src="../../conftest.py"' in images["outside"]
    assert "no-such-comment" not in text


@pytest.mark.sphinx("onefile", testroot="rawhtml", confoverrides={"onefile_zoom_images": "all"})
def test_linked_image_becomes_zoomable(app):
    html, _ = _build(app)

    # 同じ画像へのリンクは外し、クリック拡大にする
    assert re.search(r'class="of-zoom-open"[^>]*><img alt="linked"', html)
