# Use with other extensions

## Compatibility

| Extension | Status |
| --- | --- |
| `myst_parser` | Works as is |
| `sphinx.ext.autosectionlabel` | Works as is. Cross-document references also go to the right place in the single file (this extension adds labels to headings for references; it does not number them) |
| toctree `:numbered:` / `numfig` | Work. Section numbers, figure / table / code numbers, equation numbers, and `numref` are all shown |
| `sphinxcontrib.plantuml` | Works. `plantuml_output_format = "svg_img"` is recommended. `:scale:` / `:width:` require Pillow (a requirement of sphinxcontrib-plantuml) |
| `sphinx_fontawesome` | Works. The CSS and font (woff2) for the icons you use are taken from sphinx_rtd_theme and embedded (sphinx_rtd_theme must be installed) |
| `sphinx_rtd_theme` | Works as is for the regular `html` build. For the single file, the `onefile` theme (default) is recommended |

You can mix rst and md, or write only in rst.

## Font Awesome license

If you use icons, the output HTML contains the Font Awesome 4.7 font (SIL OFL 1.1) and CSS (MIT License).
The attribution and license notice are kept in the HTML, so do not remove them when you distribute it.
The font comes from sphinx_rtd_theme and is not included in the sphinx-onefile package.

## Use the Read the Docs theme for the single file

`onefile_theme = "sphinx_rtd_theme"` also works. The layout does not break without JS, but it falls short of the `onefile` theme in these ways:

- The sidebar shows only the top-level chapters (the rtd theme expands only what is under the current page)
- The menu for small screens does not open or close (the JS of the rtd theme depends on jQuery)
