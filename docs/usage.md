# Usage

## Enable the extension

Add `sphinx_onefile` to `extensions` in `conf.py`.

```python
extensions = [
    "myst_parser",      # If you use Markdown
    "sphinx_onefile",
]
```

If you write only in rst, you do not need `myst_parser`.

## Build

Build with the `onefile` builder.

```powershell
sphinx-build -b onefile docs docs/_build/onefile
```

If you have a `Makefile` / `make.bat` created by `sphinx-quickstart`, you can pass the builder name as is (`onefile`, not `singlehtml`).

```powershell
make onefile
```

## Output

This creates `docs/_build/onefile/<project>.html`. **This one file is all you need to share.**
The `index.html`, `_static/`, and `_images/` in the same folder are intermediate files, so you do not need to send them.

You can change the file name with `onefile_filename` ([Configuration](config.md)).
