# Limitations

- **Extensions that draw with JS in the browser**, such as Mermaid and MathJax, are not displayed where JS does not run.
  Configure them to output diagrams as SVG / PNG images (for example, `mermaid_output_format = "svg"` in sphinxcontrib-mermaid).
  Equations can be turned into images with `sphinx.ext.imgmath`.
- The full-text search page (`search.html`) is not created. Use the browser's find in page (Ctrl+F).
- Images at external URLs are not embedded by default. `onefile_embed_remote_images = True` embeds them ([Embed images at external URLs](config.md#embed-images-at-external-urls)).
- Images written directly with an HTML `<img>` tag are embedded if the file is inside the source folder. Write the path relative to the document. A warning is shown if the file is not found.
- Images are embedded as base64, so they take about 1.33 times their original size.
- `conf.py` is executed as Python code (this is how Sphinx works). Build documentation written by someone else in an isolated environment, such as Docker.
- For headings in Japanese, the anchors of in-page links are numbers such as `#id2` (this is how Sphinx works).
