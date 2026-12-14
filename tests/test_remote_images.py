"""外部 URL の画像の埋め込み (onefile_embed_remote_images)。画像はテスト内の HTTP サーバーから取得する。"""

import base64
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from sphinx_onefile.remote_images import _image_ext

_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)
_PAGES = {
    "/pic.png": _PNG,
    "/badge/python-3.10-blue": b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>',
    "/login": b"<!DOCTYPE html><html><body>Sign in <svg ></svg></body></html>",
    "/internal.png": b'{"token": "value"}',
}


@pytest.fixture(scope="module")
def server():
    requested = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requested.append(self.path)
            body = _PAGES.get(self.path)
            self.send_response(404 if body is None else 200)
            self.end_headers()
            self.wfile.write(body or b"")

        def log_message(self, *args):
            pass

    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    httpd.requested = requested
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def _build(app, server) -> dict[str, str]:
    """ビルドして「alt → src」を返す"""
    server.requested.clear()
    url = "http://127.0.0.1:%d" % server.server_port

    def fill_url(app, docname, source):
        source[0] = source[0].replace("@SERVER@", url)

    app.connect("source-read", fill_url)
    app.build()
    html = (app.outdir / "out.html").read_text(encoding="utf-8")
    images = {}
    for tag in re.findall(r"<img\b[^>]*>", html):
        src = re.search(r'src="([^"]*)"', tag).group(1)
        images[re.search(r'alt="([^"]*)"', tag).group(1)] = src.replace(url, "")
    return images


@pytest.mark.sphinx("onefile", testroot="remote")
def test_off_by_default(app, server, status, warning):
    images = _build(app, server)

    assert images["png"] == "/pic.png"
    assert server.requested == []  # 既定では外部に通信しない
    assert "external images are not embedded" in status.getvalue()
    assert "WARNING" not in warning.getvalue()


@pytest.mark.sphinx(
    "onefile",
    testroot="remote",
    confoverrides={"onefile_embed_remote_images": True, "show_warning_types": True},
)
def test_embed(app, server, warning):
    images = _build(app, server)

    assert images["png"] == "data:image/png;base64," + base64.b64encode(_PNG).decode()
    # 拡張子から種類が分からない SVG も、SVG として埋め込む
    assert images["badge"].startswith("data:image/svg+xml;base64,")
    # 取得できない画像、画像でない応答、<img> で直接書いた画像は URL のまま残して警告する
    assert images["login"] == "/login"
    assert images["internal"] == "/internal.png"
    assert images["missing"] == "/missing.png"
    assert images["raw"] == "/pic.png?raw=1&amp;x=2"
    text = warning.getvalue()
    assert text.count("the URL did not return an image") == 2
    left = re.search(r"could not embed external images: (.*)", text).group(1)
    assert all(s in left for s in ("/login", "/internal.png", "/missing.png", "/pic.png?raw=1&x=2"))
    assert "[onefile.remote_image]" in text


@pytest.mark.sphinx(
    "html", testroot="remote", confoverrides={"onefile_embed_remote_images": True}
)
def test_other_builders_are_not_affected(app, server):
    server.requested.clear()
    app.build()

    assert server.requested == []


@pytest.mark.parametrize(
    ("data", "ext"),
    [
        (_PNG, ".png"),
        (b"\xff\xd8\xff\xe0", ".jpg"),
        (b"GIF89a", ".gif"),
        (b"RIFF\x10\x00\x00\x00WEBPVP8 ", ".webp"),
        (b"\x00\x00\x00\x20ftypavif", ".avif"),
        (b"BM\x46\x00\x00\x00\x00\x00\x00\x00", ".bmp"),
        (b"\x00\x00\x01\x00\x01\x00", ".ico"),
        (b'\xef\xbb\xbf<?xml version="1.0"?>\n<!-- c -->\n<svg width="1"/>', ".svg"),
        (b"<html><body><svg width='1'/></body></html>", None),
        (b'{"icon": "<svg >"}', None),
        (b"", None),
    ],
)
def test_image_format_is_decided_from_content(data, ext):
    assert _image_ext(data) == ext
