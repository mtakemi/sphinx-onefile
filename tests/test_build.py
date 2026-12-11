"""onefile ビルダーで tests/roots/test-basic をビルドし、出力を確かめる。"""

import re

import pytest

_HREF_ANCHOR = re.compile(r'href="#([^"]+)"')
_ID = re.compile(r'\bid="([^"]+)"')


def _build(app) -> str:
    app.build()
    return (app.outdir / "out.html").read_text(encoding="utf-8")


@pytest.mark.sphinx("onefile", testroot="basic")
def test_output_is_self_contained(app, warning):
    html = _build(app)

    # 外部ファイルを参照していない (CSS・画像・添付はすべて埋め込み)
    assert not re.search(r'(?:src|href|data)="(?:_static|_images|_downloads)/', html)
    assert '<link rel="stylesheet"' not in html
    assert "<style" in html
    assert 'src="data:image/svg+xml;base64,' in html
    assert 'download="attachment.txt"' in html
    assert "WARNING" not in warning.getvalue()


@pytest.mark.sphinx("onefile", testroot="basic")
def test_ids_are_unique_and_links_resolve(app):
    html = _build(app)
    ids = _ID.findall(html)

    # 文書ごとに振られた ID が 1 ページ内で衝突していない
    assert len(ids) == len(set(ids))
    # ページ内リンクの飛び先がすべて存在する ("#" だけのページ先頭リンクは除く)
    missing = {a for a in _HREF_ANCHOR.findall(html) if a not in ids}
    assert not missing
    # 同名の見出し "Overview" への文書をまたぐ参照が、別々の場所を指す
    refs = re.findall(r'href="#([^"]+)"><span class="std std-ref">Overview', html)
    assert len(refs) == 2 and refs[0] != refs[1]


@pytest.mark.sphinx("onefile", testroot="basic")
def test_section_and_figure_numbers(app):
    html = _build(app)
    headings = re.findall(r'<span class="section-number">([^<]*)</span>([^<]*)', html)

    assert ("1.1. ", "Overview") in headings
    assert ("2.1. ", "Overview") in headings  # ID を付け替えた側の見出しにも番号が付く
    assert '<span class="caption-number">Fig. 1.1 </span>' in html
    assert re.search(r'std-numref">Fig\. 1\.1<', html)


@pytest.mark.sphinx("onefile", testroot="basic")
def test_zoom_wraps_images(app):
    html = _build(app)

    assert html.count('class="of-zoom"') == 1
    assert 'class="of-zoom-toggle"' in html
    assert "<script" in html  # 既定では補助の JS を含む


@pytest.mark.sphinx("onefile", testroot="basic", confoverrides={"onefile_enhance_js": False})
def test_no_js(app):
    html = _build(app)

    assert "<script" not in html
    assert 'class="of-zoom"' in html  # 拡大は CSS だけで動く


@pytest.mark.sphinx("onefile", testroot="basic", confoverrides={"onefile_zoom_images": "bad"})
def test_invalid_config_warns(app, warning):
    html = _build(app)

    assert "[onefile.config]" in warning.getvalue()
    assert 'class="of-zoom"' not in html


@pytest.mark.sphinx(
    "onefile",
    testroot="basic",
    confoverrides={"onefile_zoom_images": "bad", "suppress_warnings": ["onefile.config"]},
)
def test_warning_can_be_suppressed(app, warning):
    _build(app)

    assert "onefile" not in warning.getvalue()


@pytest.mark.sphinx("onefile", testroot="basic")
def test_zoom_ui_text_english_by_default(app):
    html = _build(app)

    assert 'title="Click to enlarge"' in html
    assert 'aria-label="Close"' in html
    assert '"Wheel to zoom, drag to move, Esc to close"' in html


@pytest.mark.sphinx("onefile", testroot="basic", confoverrides={"language": "ja"})
def test_zoom_ui_text_follows_language(app):
    html = _build(app)

    # 翻訳は sphinx_onefile/locale/ja/LC_MESSAGES/sphinx_onefile.mo から読まれる
    assert 'title="クリックで拡大"' in html
    assert 'aria-label="閉じる"' in html
    assert '"ホイールで拡大・ドラッグで移動・Esc で閉じる"' in html
    assert "__OF_ZOOM_HINT__" not in html
