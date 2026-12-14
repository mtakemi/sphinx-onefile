# インストール

## 必要なもの

- Python 3.10 以上
- Sphinx 7.3 以上

## pip でインストールする

PyPI から pip でインストールします。

```powershell
pip install sphinx-onefile
```

Markdown（MyST）で書く場合は、`myst-parser` も一緒に入れます。

```powershell
pip install "sphinx-onefile[myst]"
```

## バージョンを固定する

`==` でバージョンを指定します。`requirements.txt` にも同じ書き方で書けます。

```text
sphinx-onefile==0.1.0
```

リリース前の最新版を試す場合は、GitHub から直接インストールできます（`@` の後ろにタグやコミットも指定できます）。

```powershell
pip install "git+https://github.com/mtakemi/sphinx-onefile.git"
```

`conf.py` で、使う版の下限を Sphinx に確かめさせることもできます（Sphinx 標準の `needs_extensions`）。

```python
needs_extensions = {"sphinx_onefile": "0.1"}
```
