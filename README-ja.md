# sphinx-onefile

[English](https://github.com/mtakemi/sphinx-onefile/blob/main/README.md) | 日本語

Sphinx のドキュメントを、**CSS・画像・添付ファイルをすべて埋め込んだ 1 つの HTML ファイル** に出力する Sphinx 拡張です。
`onefile` ビルダーを追加します。

メール添付や OneDrive / SharePoint / Teams で 1 ファイル渡すだけで、受け取った人はブラウザで開いて読めます。

**📖 ドキュメント: [mtakemi.github.io/sphinx-onefile/ja](https://mtakemi.github.io/sphinx-onefile/ja/)**
（このドキュメント自体が、sphinx-onefile で出力した 1 ファイルです）

## 特徴

- **1 ファイルで完結**: CSS・画像・動画・フォント・添付ファイルを埋め込み、外部ファイルなしで表示できます（外部 URL の画像も、`onefile_embed_remote_images = True` で埋め込めます）
- **JavaScript なしでも崩れない**: サイドバー目次の固定表示も、図のクリック拡大も CSS だけで動きます
- **図のクリック拡大**: PlantUML / Mermaid / Graphviz の図をクリックすると画面いっぱいに表示
- **1 ページにまとめてもリンクが壊れない**: 文書をまたぐ参照、ID の重複、見出し番号・図番号を修正します
- 普段の `html` ビルドの設定には影響しません。`-b onefile` のときだけ専用テーマで出力します

## サンプル

| サンプル | 内容 |
| --- | --- |
| [basic.html](https://mtakemi.github.io/sphinx-onefile/ja/examples/basic.html) | myst_parser だけの最小構成（[ソース](https://github.com/mtakemi/sphinx-onefile/tree/main/examples/basic-ja)） |
| [full.html](https://mtakemi.github.io/sphinx-onefile/ja/examples/full.html) | rtd_theme / fontawesome / plantuml / autosectionlabel を組み合わせた構成（[ソース](https://github.com/mtakemi/sphinx-onefile/tree/main/examples/full-ja)） |

## インストール

Python 3.10 以上、Sphinx 7.3 以上が必要です。PyPI から pip でインストールします。

```powershell
pip install sphinx-onefile
```

Markdown（MyST）で書く場合は、`myst-parser` も一緒に入れます。

```powershell
pip install "sphinx-onefile[myst]"
```

バージョンの固定方法などは、ドキュメントの「インストール」を見てください。

## 使い方

`conf.py` の `extensions` に `sphinx_onefile` を追加します。

```python
extensions = [
    "myst_parser",      # Markdown を使う場合
    "sphinx_onefile",
]
```

`onefile` ビルダーでビルドします（`Makefile` がある場合は `make onefile`）。

```powershell
sphinx-build -b onefile docs docs/_build/onefile
```

`docs/_build/onefile/<project>.html` ができます。**共有するのはこの 1 ファイルだけです。**

設定値、他の拡張との組み合わせ、OneDrive での注意点、制約などは、ドキュメントにまとめています。

## 開発

ドキュメントのソースは [`docs/ja/`](https://github.com/mtakemi/sphinx-onefile/tree/main/docs/ja)（英語版は [`docs/`](https://github.com/mtakemi/sphinx-onefile/tree/main/docs)）、サンプルは [`examples/`](https://github.com/mtakemi/sphinx-onefile/tree/main/examples)、テストは [`tests/`](https://github.com/mtakemi/sphinx-onefile/tree/main/tests) にあります。
Docker で次のように実行できます（詳しくはドキュメントの「開発」）。

```powershell
docker compose run --rm test
```
```powershell
docker compose run --rm docs-ja
```

`main` に push すると、GitHub Actions がテストを実行し、ドキュメントとサンプルを GitHub Pages に公開します。

## ライセンス

[MIT License](https://github.com/mtakemi/sphinx-onefile/blob/main/LICENSE)
