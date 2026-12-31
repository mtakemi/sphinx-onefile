# Documentation of sphinx-onefile itself (English). Built with sphinx-onefile and published on GitHub Pages.
# The Japanese version is in ja/ and has its own conf.py: keep the two in sync.
# Build: docker compose run --rm docs  ->  docs/_build/onefile/sphinx-onefile.html

from sphinx_onefile import __version__

project = "sphinx-onefile"
author = "m.takemi"
copyright = "2026, m.takemi"
version = release = __version__
language = "en"

extensions = [
    "myst_parser",
    "sphinxcontrib.plantuml",
    "sphinx_onefile",
]

source_suffix = {".md": "markdown"}
exclude_patterns = ["_build", "ja"]

myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3

plantuml = "plantuml"
plantuml_output_format = "svg_img"

html_last_updated_fmt = "%Y-%m-%d"

onefile_filename = "sphinx-onefile.html"
