"""ローカルの動画の埋め込み (onefile_embed_videos / onefile_max_video_bytes)。"""

import base64
import re

import pytest

_DATA = "data:video/mp4;base64," + base64.b64encode(b"dummy video data for tests").decode()


def _build(app) -> tuple[str, dict[str, str]]:
    app.build()
    html = (app.outdir / "out.html").read_text(encoding="utf-8")
    videos = {
        m.group(1): m.group(0)
        for m in re.finditer(r'<(?:video|audio) id="([^"]+)".*?</(?:video|audio)>', html, re.S)
    }
    return html, videos


@pytest.mark.sphinx("onefile", testroot="video")
def test_embedded_by_default(app, status, warning):
    html, videos = _build(app)

    assert 'src="%s"' % _DATA in videos["direct"]
    assert 'poster="data:image/svg+xml;base64,' in videos["direct"]
    assert 'src="%s"' % _DATA in videos["sources"]  # パスは、書いた文書からの相対パス
    assert 'src="https://example.invalid/demo.mp4"' in videos["external"]
    assert 'src="demo.mp4"' in videos["comment"]
    assert "data:video/mp4;base64," in videos["static"]
    assert "share these files" not in status.getvalue()
    assert 'src="sound.mp3"' in videos["audio"]
    # image ディレクティブの動画も埋め込み、中の代替リンクで二重に埋め込まない
    assert html.count(_DATA) == 3
    text = warning.getvalue()
    assert "could not embed local reference: no-such.mp4" in text
    assert "example.invalid" not in text


@pytest.mark.sphinx("onefile", testroot="video", confoverrides={"onefile_embed_videos": False})
def test_off(app, status, warning):
    html, videos = _build(app)

    assert "data:video/" not in html
    # パスは、書いた文書の場所によらず HTML から見た位置になり、そこにファイルがある
    for id_, path in (
        ("direct", "_images/demo.mp4"),
        ("sources", "_images/demo.mp4"),
        ("static", "_static/a%20clip.mp4"),
    ):
        assert 'src="%s"' % path in videos[id_]
    assert (app.outdir / "_images" / "demo.mp4").is_file()
    assert (app.outdir / "_static" / "a clip.mp4").is_file()
    text = status.getvalue()
    assert "not embedded (onefile_embed_videos = False)" in text
    listed = text.split("share these files together with out.html", 1)[1].split("\n")[1:3]
    assert sorted(s.strip() for s in listed) == ["_images/demo.mp4", "_static/a clip.mp4"]
    assert "demo.mp4" not in warning.getvalue()
    assert "no-such.mp4" in warning.getvalue()


@pytest.mark.sphinx(
    "onefile",
    testroot="video",
    confoverrides={"onefile_max_video_bytes": 25, "show_warning_types": True},
)
def test_size_limit(app, status, warning):
    html, _ = _build(app)

    assert "share these files together with out.html" in status.getvalue()
    assert "data:video/" not in html
    assert "[onefile.video]" in warning.getvalue()


@pytest.mark.sphinx("onefile", testroot="video", confoverrides={"onefile_max_video_bytes": 26})
def test_size_limit_is_inclusive(app, warning):
    html, _ = _build(app)

    assert html.count(_DATA) == 3
