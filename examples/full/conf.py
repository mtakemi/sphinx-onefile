# よく使う構成 (rtd_theme / fontawesome / myst / plantuml / autosectionlabel) の検証用
project = "RTD構成サンプル"
copyright = "2026, Example Team"
language = "ja"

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

html_theme = "sphinx_rtd_theme"   # 通常の -b html ではこちら
html_last_updated_fmt = "%Y-%m-%d"

onefile_filename = "full.html"
