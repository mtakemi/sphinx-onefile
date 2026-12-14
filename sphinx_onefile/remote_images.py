"""Download images at external URLs so that they can be embedded (onefile_embed_remote_images).

Sphinx has a transform that downloads remote images for builders that cannot link to
them (LaTeX, EPUB). HTML builders opt out through a class attribute, so a subclass that
ignores this attribute is registered only for onefile builds with the option enabled.
Downloaded files are cached in the doctree directory by Sphinx.
"""

from __future__ import annotations

import mimetypes
import re
import shutil
from pathlib import Path

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.transforms.post_transforms.images import ImageDownloader
from sphinx.util import logging

logger = logging.getLogger(__name__)

_REMOTE = re.compile(r"https?://", re.I)
_HTML_PAGE = re.compile(rb"<(?:!doctype\s+html|html)\b", re.I)
_SVG = re.compile(rb"<svg[\s>]", re.I)
_SIGNATURES = (
    (re.compile(rb"\x89PNG\r\n\x1a\n"), ".png"),
    (re.compile(rb"\xff\xd8\xff"), ".jpg"),
    (re.compile(rb"GIF8[79]a"), ".gif"),
    (re.compile(rb"RIFF.{4}WEBP", re.S), ".webp"),
    (re.compile(rb".{4}ftypavi[fs]", re.S), ".avif"),
    (re.compile(rb"BM.{4}\x00{4}", re.S), ".bmp"),
    (re.compile(rb"\x00\x00\x01\x00"), ".ico"),
)
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/avif", ".avif")


def _image_ext(data: bytes) -> str | None:
    """File extension for the image format of data. None if it is not an image."""
    for signature, ext in _SIGNATURES:
        if signature.match(data):
            return ext
    text = data[:65536].removeprefix(b"\xef\xbb\xbf").lstrip()
    if text.startswith(b"<") and _SVG.search(text) and not _HTML_PAGE.search(text):
        return ".svg"
    return None


class RemoteImageDownloader(ImageDownloader):
    def match(self, node: nodes.image) -> bool:
        return bool(_REMOTE.match(node["uri"]))

    def handle(self, node: nodes.image) -> None:
        url = node["uri"]
        candidates = dict(node["candidates"])
        super().handle(node)
        if node["uri"] == url:
            return  # Could not be fetched (Sphinx has already warned)

        # Embed only what really is an image. The response may be a sign-in page, or data
        # from an internal server that must not end up in a file that is shared.
        path = Path(node["uri"])
        ext = _image_ext(path.read_bytes())
        if ext is None:
            logger.warning(
                "onefile: the URL did not return an image: %s",
                url,
                type="onefile",
                subtype="remote_image",
            )
            node["uri"] = url
            node["candidates"] = candidates
            return

        # The MIME type of the data URI is decided from the file name. URLs often have no
        # usable extension (e.g. badges: ".../badge/python-3.10-blue"), so add one.
        if mimetypes.guess_type(path.name)[0] != mimetypes.guess_type("x" + ext)[0]:
            named = path.with_name(path.name + ext)
            shutil.copyfile(path, named)
            node["uri"] = str(named)
            node["candidates"] = {"*": str(named)}
            self.env.images.add_file(self.config.root_doc, str(named))


def register(app: Sphinx) -> None:
    """builder-inited handler."""
    if app.builder.name == "onefile" and app.config.onefile_embed_remote_images:
        app.add_post_transform(RemoteImageDownloader)
