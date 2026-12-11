# sphinx-onefile 自身のドキュメント。sphinx-onefile で 1 ファイルに出力し、GitHub Pages で公開する。
# ビルド: docker compose run --rm docs  →  docs/_build/onefile/sphinx-onefile.html

from sphinx_onefile import __version__

project = "sphinx-onefile"
author = "m.takemi"
copyright = "2026, m.takemi"
version = release = __version__
language = "ja"

extensions = [
    "myst_parser",
    "sphinxcontrib.plantuml",
    "sphinx_onefile",
]

source_suffix = {".md": "markdown"}
exclude_patterns = ["_build"]

myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3

plantuml = "plantuml"
plantuml_output_format = "svg_img"

html_last_updated_fmt = "%Y-%m-%d"

onefile_filename = "sphinx-onefile.html"
