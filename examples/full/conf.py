# Checks a commonly used combination (rtd_theme / fontawesome / myst / plantuml / autosectionlabel)
project = "RTD Setup Example"
copyright = "2026, Example Team"
language = "en"

extensions = [
    "myst_parser",
    "sphinx_rtd_theme",
    "sphinx_fontawesome",
    "sphinxcontrib.plantuml",
    "sphinx.ext.autosectionlabel",
    "sphinx_onefile",
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

myst_enable_extensions = ["colon_fence", "deflist"]

autosectionlabel_prefix_document = True

plantuml = "plantuml"
plantuml_output_format = "svg_img"

html_theme = "sphinx_rtd_theme"   # Used by the regular -b html build
html_last_updated_fmt = "%Y-%m-%d"

onefile_filename = "full.html"
