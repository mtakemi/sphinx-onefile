# 使い方

## 拡張を有効にする

`conf.py` の `extensions` に `sphinx_onefile` を追加します。

```python
extensions = [
    "myst_parser",      # Markdown を使う場合
    "sphinx_onefile",
]
```

rst だけで書く場合は `myst_parser` は要りません。

## ビルドする

`onefile` ビルダーでビルドします。

```powershell
sphinx-build -b onefile docs docs/_build/onefile
```

`sphinx-quickstart` で作った `Makefile` / `make.bat` がある場合は、ビルダー名をそのまま指定できます（`singlehtml` ではなく `onefile`）。

```powershell
make onefile
```

## 出力されるもの

`docs/_build/onefile/<project>.html` ができます。**共有するのはこの 1 ファイルだけです。**
同じフォルダの `index.html` や `_static/`、`_images/` は途中で作られるファイルなので、渡す必要はありません。

ファイル名は `onefile_filename` で変えられます（[設定値](config.md)）。
