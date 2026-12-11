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
| `onefile_fontawesome` | `True` | Font Awesome のアイコンを使っていれば、使っているアイコンの CSS とフォントだけを埋め込む |
| `onefile_text_fonts` | `False` | `True` でテーマの本文用 Web フォント（Lato など）も埋め込む。既定では OS のフォントを使い、サイズを抑える |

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
| `onefile.unresolved` | 埋め込めなかったローカルのファイル参照がある |

```python
suppress_warnings = ["onefile.fontawesome"]   # すべて止める場合は "onefile"
```
