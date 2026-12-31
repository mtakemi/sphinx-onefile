# sphinx-onefile

[English](https://mtakemi.github.io/sphinx-onefile/) | 日本語

Sphinx のドキュメントを、**CSS・画像・添付ファイルをすべて埋め込んだ 1 つの HTML ファイル** に出力する Sphinx 拡張です。
`onefile` ビルダーを追加します。

メール添付や OneDrive / SharePoint / Teams で 1 ファイル渡すだけで、受け取った人はブラウザで開いて読めます。

ソースコード: [github.com/mtakemi/sphinx-onefile](https://github.com/mtakemi/sphinx-onefile)

:::{note}
このページ自体が、sphinx-onefile で出力した 1 つの HTML ファイルです。
左の目次の固定表示、見出し番号、下の図のクリック拡大は、JavaScript を切っても動きます。
:::

## 特徴

- **1 ファイルで完結**: CSS・画像・動画・フォント・`{download}` の添付ファイルを data URI で埋め込み、外部ファイルなしで表示できます（外部 URL の画像も[設定](config.md#外部-url-の画像を埋め込む)で埋め込めます）
- **JavaScript なしでも崩れない**: サイドバー目次の固定表示（CSS の `position: sticky`）も、図のクリック拡大も CSS だけで動きます
- **JS が動く環境では便利機能を追加**: 目次の絞り込み、読んでいる位置のハイライト、拡大した図のホイール拡大縮小・ドラッグ移動
- **図のクリック拡大**: PlantUML / Mermaid / Graphviz の図をクリックすると画面いっぱいに表示
- **文書をまたぐリンクと ID の重複を修正**: 1 ページにまとめても `{ref}` やページ内リンクが正しい場所に飛びます
- ダークモード（OS の設定に追従）、印刷用スタイル、スマホ表示に対応
- 普段の `html` ビルド（Furo、Read the Docs テーマなど）の設定には影響しません。`-b onefile` のときだけ専用テーマで出力します

## しくみ

```{uml}
@startuml
skinparam shadowing false
rectangle "rst / md の文書" as src
rectangle "Sphinx\n(singlehtml を土台にした onefile ビルダー)" as sphinx
rectangle "1 ページの HTML\n+ _static/ _images/ _downloads/" as tmp
rectangle "sphinx-onefile の埋め込み処理\n(ビルド完了時)" as bundle
rectangle "<project>.html\n(1 ファイル)" as out
src --> sphinx : 読み込み
sphinx --> tmp : ID の重複・文書間リンク・番号を修正して出力
tmp --> bundle
bundle --> out : CSS・画像・フォント・添付を data URI で埋め込み\n図をクリック拡大できる形に変換
@enduml
```

```{toctree}
:maxdepth: 2
:numbered:
:caption: 目次

install
usage
config
zoom
extensions
sharing
i18n
examples
limitations
development
```

```{toctree}
:hidden:
:caption: 言語

English <https://mtakemi.github.io/sphinx-onefile/>
```
