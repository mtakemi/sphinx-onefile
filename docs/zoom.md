# Click-to-zoom for diagrams

Click a diagram to enlarge it to fill the screen. Click the background or the × at the top right to close it.
You can try it with the diagram in "How it works" on the [top page](index.md).

- It works with CSS alone, without JS (using a checkbox and `<label>`)
- Where JS runs, you can also zoom with the wheel or by pinching, drag to move, double-click to switch between 1x and 2.5x, and press Esc to close
- SVG diagrams are fitted to the screen. PNG and other images are enlarged only up to their original size so that they do not blur
- The link to the full-size image that is added to images with `:scale:` or `:width:` is replaced by the zoom view (a single file cannot open another file)

## Change what it applies to

By default, only PlantUML / Mermaid / Graphviz diagrams can be enlarged. Change this with `onefile_zoom_images`.

```python
onefile_zoom_images = "all"    # Every image
onefile_zoom_images = "none"   # Off
```

## Displayed text

"Click to enlarge", "Close", and the usage hint follow `language` in `conf.py` ([Translation](i18n.md)).
