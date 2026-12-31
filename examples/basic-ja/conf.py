project = "サンプル運用マニュアル"
copyright = "2026, Example Team"
language = "ja"

extensions = [
    "myst_parser",      # Markdown (.md) を書ける
    "sphinx_onefile",   # sphinx-build -b onefile で 1 ファイル HTML を出力
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

myst_enable_extensions = ["colon_fence", "deflist", "tasklist"]
myst_heading_anchors = 3

html_last_updated_fmt = "%Y-%m-%d"

# --- sphinx-onefile ---
onefile_filename = "basic.html"
# onefile_theme_options = {"toc_maxdepth": "2"}
# onefile_enhance_js = False   # JS を一切含めたくない場合
