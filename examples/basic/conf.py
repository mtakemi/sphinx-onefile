project = "Sample Operations Manual"
copyright = "2026, Example Team"
language = "en"

extensions = [
    "myst_parser",      # To write in Markdown (.md)
    "sphinx_onefile",   # sphinx-build -b onefile writes a single HTML file
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

myst_enable_extensions = ["colon_fence", "deflist", "tasklist"]
myst_heading_anchors = 3

html_last_updated_fmt = "%Y-%m-%d"

# --- sphinx-onefile ---
onefile_filename = "basic.html"
# onefile_theme_options = {"toc_maxdepth": "2"}
# onefile_enhance_js = False   # To include no JS at all
