# Installation

## Requirements

- Python 3.10 or later
- Sphinx 7.3 or later

## Install with pip

Install from PyPI with pip.

```powershell
pip install sphinx-onefile
```

To write in Markdown (MyST), install `myst-parser` as well.

```powershell
pip install "sphinx-onefile[myst]"
```

## Pin the version

Specify the version with `==`. The same form works in `requirements.txt`.

```text
sphinx-onefile==0.3.0
```

To try the latest unreleased version, you can install directly from GitHub (add `@` and a tag or commit at the end to choose one).

```powershell
pip install "git+https://github.com/mtakemi/sphinx-onefile.git"
```

You can also have Sphinx check the minimum version in `conf.py` (with Sphinx's standard `needs_extensions`).

```python
needs_extensions = {"sphinx_onefile": "0.1"}
```
