# 他の拡張との組み合わせ

## 対応状況

| 拡張 | 対応状況 |
| --- | --- |
| `myst_parser` | そのまま動きます |
| `sphinx.ext.autosectionlabel` | そのまま動きます。文書をまたぐ参照も 1 ファイルの中で正しく飛びます（見出しに参照用のラベルを付ける拡張で、番号は振りません） |
| toctree の `:numbered:` / `numfig` | 動きます。見出し番号、図・表・コードの番号、数式番号、`numref` が付きます |
| `sphinxcontrib.plantuml` | 動きます。`plantuml_output_format = "svg_img"` がおすすめです。`:scale:` / `:width:` を使う場合は Pillow が必要です（sphinxcontrib-plantuml の仕様） |
| `sphinx_fontawesome` | 動きます。使っているアイコンの CSS とフォント（woff2）を sphinx_rtd_theme から取り出して埋め込みます（sphinx_rtd_theme のインストールが必要） |
| `sphinx_rtd_theme` | 通常の `html` ビルドではそのまま使えます。1 ファイル化には `onefile` テーマ（既定）をおすすめします |

rst と md を混ぜて書いても、rst だけで書いても動きます。

## Font Awesome のライセンス

アイコンを使うと、出力した HTML に Font Awesome 4.7 のフォント（SIL OFL 1.1）と CSS（MIT License）が入ります。
HTML の中に出典とライセンスの表示を残しているので、消さずに配布してください。
フォントは sphinx_rtd_theme に付属のものを使い、sphinx-onefile のパッケージには含めていません。

## Read the Docs テーマのまま 1 ファイルにする

`onefile_theme = "sphinx_rtd_theme"` も使えます。JS なしでもレイアウトは崩れませんが、`onefile` テーマと比べて次の点が劣ります。

- サイドバー目次が最上位の章だけになる（rtd テーマは「今のページ」以下だけを展開する作りのため）
- スマホ用メニューの開閉が動かない（rtd テーマの JS が jQuery を前提にしているため）
