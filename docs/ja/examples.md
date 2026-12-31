# サンプル

リポジトリの `examples/` にあるサンプルを、sphinx-onefile で出力したものです。

| サンプル | 内容 | 出力 |
| --- | --- | --- |
| `examples/basic-ja/` | myst_parser だけの最小構成（Markdown の文書が数ページ） | <a href="https://mtakemi.github.io/sphinx-onefile/ja/examples/basic.html">basic.html</a> |
| `examples/full-ja/` | rtd_theme / fontawesome / plantuml / autosectionlabel を組み合わせた構成（rst と md の混在、PlantUML の図、FA アイコン、文書をまたぐ参照、見出し番号） | <a href="https://mtakemi.github.io/sphinx-onefile/ja/examples/full.html">full.html</a> |

出力のリンクは、GitHub Pages で公開しているページから開いたときに使えます。

## 手元でビルドする

付属の `Dockerfile` と `compose.yaml` で、ホストに Python や Java を入れずにビルドできます。

```powershell
docker compose build
```
```powershell
docker compose run --rm basic-ja
```
```powershell
docker compose run --rm full-ja
```

`examples/basic-ja/_build/onefile/basic.html` と `examples/full-ja/_build/onefile/full.html` に出力します。
英語版は、`basic` と `full` のサービスでビルドします。
