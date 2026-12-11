# インストール

## 必要なもの

- Python 3.10 以上
- Sphinx 7.3 以上

## pip でインストールする

GitHub から pip でインストールします。

```powershell
pip install "git+https://github.com/mtakemi/sphinx-onefile.git"
```

Markdown（MyST）で書く場合は、`myst-parser` も一緒に入れます。

```powershell
pip install "sphinx-onefile[myst] @ git+https://github.com/mtakemi/sphinx-onefile.git"
```

## バージョンを固定する

タグやコミットを `@` の後ろに付けます（例: `...sphinx-onefile.git@v0.1.0`）。
`requirements.txt` にも同じ書き方で書けます。

```text
sphinx-onefile @ git+https://github.com/mtakemi/sphinx-onefile.git@v0.1.0
```

`conf.py` で、使う版の下限を Sphinx に確かめさせることもできます（Sphinx 標準の `needs_extensions`）。

```python
needs_extensions = {"sphinx_onefile": "0.1"}
```
