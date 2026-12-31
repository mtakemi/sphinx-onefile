"""bundle_html の単体テスト (属性値のエスケープ、コメントの中の参照など)。"""

import sys

import pytest

from sphinx_onefile.bundle import bundle_html


@pytest.mark.skipif(sys.platform == "win32", reason='Windows ではファイル名に " を使えない')
def test_download_name_is_escaped(tmp_path):
    name = 'a" onmouseover="alert(1)<b>.txt'
    (tmp_path / "_downloads").mkdir()
    (tmp_path / "_downloads" / name).write_text("x")
    src = '<a href="_downloads/a%22%20onmouseover=%22alert(1)%3Cb%3E.txt">dl</a>'

    html, report = bundle_html(src, outdir=tmp_path)

    assert report.downloads == 1
    assert 'download="a&quot; onmouseover=&quot;alert(1)&lt;b&gt;.txt"' in html
    assert 'onmouseover="alert' not in html


def test_media_attribute_is_escaped(tmp_path):
    (tmp_path / "_static").mkdir()
    (tmp_path / "_static" / "x.css").write_text("p{color:red}")
    src = (
        "<link rel=\"stylesheet\" href=\"_static/x.css\" media='print\" onload=\"alert(1)'>"
        '<link rel="stylesheet" href="_static/x.css" media="screen &amp; x">'
    )

    html, report = bundle_html(src, outdir=tmp_path)

    assert report.css == 2
    assert '<style media="print&quot; onload=&quot;alert(1)">' in html
    assert '<style media="screen &amp; x">' in html  # 二重にエスケープしない


def test_favicon_is_embedded_and_preload_is_removed(tmp_path):
    (tmp_path / "_static").mkdir()
    (tmp_path / "_static" / "i.svg").write_text("<svg/>")
    (tmp_path / "_static" / "x.js").write_text("")
    src = (
        '<link rel="prefetch" href="_static/i.svg" as="image"><link rel="icon" href="_static/i.svg"><link rel="preload" as="script" href="_static/x.js?v=1">'
        '<script src="_static/x.js"></script>'
    )

    html, report = bundle_html(src, outdir=tmp_path)

    assert html == '<link rel="icon" href="data:image/svg+xml;base64,PHN2Zy8+">'
    assert not report.unresolved and not report.removed_scripts


def test_references_in_comments_are_not_reported(tmp_path):
    src = (
        '<!-- <video src="_static/hidden.mp4"></video>\n<a href="_downloads/hidden.txt">x</a> -->'
        '<video src="_static/missing.mp4"></video>'
    )

    html, report = bundle_html(src, outdir=tmp_path)

    assert html == src
    assert report.unresolved == ["_static/missing.mp4"]  # コメントの外の参照は、これまでどおり知らせる
