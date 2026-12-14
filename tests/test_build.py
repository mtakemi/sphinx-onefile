"""onefile ビルダーで tests/roots/ のテスト用プロジェクトをビルドし、出力を確かめる。"""

import importlib.util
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


@pytest.mark.sphinx("onefile", testroot="basic", confoverrides={"onefile_theme": "classic"})
def test_toc_variable_links_resolve(app):
    # classic テーマのサイドバー (localtoc.html) は toctree() ではなく toc 変数を使う
    html = _build(app)
    ids = set(_ID.findall(html))

    assert "#document-a#" not in html
    missing = {a for a in _HREF_ANCHOR.findall(html) if a not in ids}
    assert not missing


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


@pytest.mark.sphinx(
    "onefile",
    testroot="basic",
    # Sphinx 7 は既定で警告に [type.subtype] を付けない (8 から既定で付く)
    confoverrides={"onefile_zoom_images": "bad", "show_warning_types": True},
)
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


_needs_myst = pytest.mark.skipif(
    importlib.util.find_spec("myst_parser") is None, reason="myst-parser is not installed"
)


def _toc_targets(html: str) -> dict[str, str]:
    """サイドバー目次の「見出し文字列 → リンク先 ID」"""
    toc = html.split('class="of-toc"', 1)[1].split("</nav>", 1)[0]
    return {text: href for href, text in re.findall(r'href="#([^"]+)">([^<]+)</a>', toc)}


def _heading_of(html: str, id_: str) -> str:
    """id を持つ要素の直後にある見出しの文字列"""
    start = html.index('id="%s"' % id_)
    return re.search(r"<h\d[^>]*>([^<]+)", html[start:]).group(1)


@_needs_myst
@pytest.mark.sphinx("onefile", testroot="myst")
def test_toc_links_with_same_ids_in_other_files(app):
    html = _build(app)
    ids = _ID.findall(html)
    toc = _toc_targets(html)

    assert len(ids) == len(set(ids))
    # 日本語の見出しは文書ごとに id1, id2 ... が振られる。どの目次項目も自分の見出しを指す。
    # page1 の eval-rst 内の見出しも "id1" になる (同じ文書内の重複。docutils が警告する) が、
    # 付け替えた側に "セクション" へのリンクを奪われない
    for text in ("セクション", "基本の用法", "サブ項目１", "サブ項目２"):
        assert _heading_of(html, toc[text]) == text


@pytest.mark.sphinx("onefile", testroot="basic", confoverrides={"onefile_embed_downloads": False})
def test_downloads_off(app, status, warning):
    html = _build(app)
    path = re.search(r'href="(_downloads/[^"]+/attachment\.txt)"', html).group(1)

    assert (app.outdir / path).is_file()
    assert "not embedded (onefile_embed_downloads = False)" in status.getvalue()
    assert "in the same folder structure:\n  " + path in status.getvalue()
    assert "WARNING" not in warning.getvalue()


@pytest.mark.sphinx(
    "onefile",
    testroot="basic",
    confoverrides={"onefile_max_download_bytes": 1, "show_warning_types": True},
)
def test_large_downloads(app, status, warning):
    html = _build(app)

    assert 'href="_downloads/' in html
    assert "download is larger than onefile_max_download_bytes (1 bytes)" in warning.getvalue()
    assert "[onefile.download]" in warning.getvalue()
    assert "onefile.unresolved" not in warning.getvalue()
    assert "share these files together with out.html" in status.getvalue()
