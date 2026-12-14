# 設定値

## 設定値の一覧

`conf.py` に書きます。どれも省略できます。

| 設定値 | 既定値 | 説明 |
| --- | --- | --- |
| `onefile_filename` | `None` | 出力ファイル名。`None` なら `<project>.html` |
| `onefile_theme` | `"onefile"` | 1 ファイル用のテーマ。`html_theme` とは別に指定する。`"sphinx_rtd_theme"` なども指定できる（[Read the Docs テーマのまま 1 ファイルにする](extensions.md#read-the-docs-テーマのまま-1-ファイルにする)） |
| `onefile_theme_options` | `{}` | テーマのオプション（下表） |
| `onefile_enhance_js` | `True` | `False` で JS を一切含めない |
| `onefile_zoom_images` | `"diagrams"` | クリック拡大の対象。`"diagrams"`（PlantUML / Mermaid / Graphviz の図）、`"all"`（すべての画像）、`"none"`（無効） |
| `onefile_embed_downloads` | `True` | `{download}` ロールなどでリンクした添付ファイルも埋め込む |
| `onefile_max_download_bytes` | `10485760`（10 MB） | これより大きい添付ファイルは埋め込まない |
| `onefile_embed_remote_images` | `False` | `True` で外部 URL の画像をビルド時にダウンロードして埋め込む（[外部 URL の画像を埋め込む](#外部-url-の画像を埋め込む)）。0.2.0 で追加 |
| `onefile_fontawesome` | `True` | Font Awesome のアイコンを使っていれば、使っているアイコンの CSS とフォントだけを埋め込む |
| `onefile_text_fonts` | `False` | `True` でテーマの本文用 Web フォント（Lato など）も埋め込む。既定では OS のフォントを使い、サイズを抑える |

## 外部 URL の画像を埋め込む

`https://…` で参照した画像は、既定では URL のまま残ります。受け取った人がオフラインだと表示されません。
`conf.py` で次のように設定すると、ビルド時にダウンロードして埋め込みます。

```python
onefile_embed_remote_images = True
```

- ビルドする環境からその URL に接続できる必要があります。ログインが必要な画像は取得できません
- 取得できなかった画像は、警告を出して URL のまま残します
- 画像ではない応答（ログイン画面など）は埋め込まず、警告を出します
- 他人が書いたドキュメントをビルドするときは `False` のままにしてください。書かれた URL に、ビルドする環境から接続することになります（社内のサーバーの画像も取得できてしまいます）
- 内容が変わる画像（バッジなど）は、ビルドした時点のものになります
- HTML の `<img>` タグで直接書いた画像は対象外です。MyST では `myst_enable_extensions` に `"html_image"` を加えると、`<img>` も対象になります
- 他の人が作った画像を埋め込むと再配布になります。利用条件を確かめてください

## テーマのオプション

`onefile` テーマのオプション（`onefile_theme_options`）です。

| オプション | 既定値 | 説明 |
| --- | --- | --- |
| `toc_maxdepth` | `"3"` | サイドバー目次に出す見出しの深さ |

## コマンドラインで上書きする

`-D` で、一時的に上書きできます。

```powershell
sphinx-build -b onefile -D onefile_enhance_js=0 docs docs/_build/onefile
```

## 警告を止める

この拡張が出す警告は、Sphinx の `suppress_warnings` で種類ごとに止められます。

| 警告の種類 | 出る場面 |
| --- | --- |
| `onefile.fontawesome` | Font Awesome のアイコンを埋め込めなかった（sphinx_rtd_theme が入っていない） |
| `onefile.config` | `onefile_zoom_images` に使えない値を指定した |
| `onefile.remote_image` | `onefile_embed_remote_images = True` で、埋め込めなかった外部 URL の画像がある |
| `onefile.unresolved` | 埋め込めなかったローカルのファイル参照がある |

```python
suppress_warnings = ["onefile.fontawesome"]   # すべて止める場合は "onefile"
```
