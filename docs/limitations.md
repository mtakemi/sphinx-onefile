# 制約

- Mermaid や MathJax など、**ブラウザの JS で描画する拡張** は、JS が動かない環境では表示されません。
  図は SVG / PNG の画像として出力する設定にしてください（例: sphinxcontrib-mermaid の `mermaid_output_format = "svg"`）。
  数式は `sphinx.ext.imgmath` で画像にできます。
- 全文検索のページ（`search.html`）は作りません。ブラウザのページ内検索（Ctrl+F）を使ってください。
- 外部 URL の画像は、既定では埋め込みません。`onefile_embed_remote_images = True` で埋め込めます（[外部 URL の画像を埋め込む](config.md#外部-url-の画像を埋め込む)）。
- 画像は base64 で埋め込むため、ファイルサイズは元の画像の約 1.33 倍になります。
- `conf.py` は Python のコードとして実行されます（Sphinx の仕様）。他人が書いたドキュメントをビルドするときは、Docker の中など隔離した環境で行ってください。
- 見出しが日本語の場合、ページ内リンクのアンカーは `#id2` のような番号になります（Sphinx の仕様）。
