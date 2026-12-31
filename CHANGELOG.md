# 変更履歴

このプロジェクトの主な変更点を記録します。
書式は [Keep a Changelog](https://keepachangelog.com/ja/1.1.0/) に、バージョン番号は [Semantic Versioning](https://semver.org/lang/ja/) に従います。

## [Unreleased]

### 変更

- ドキュメントとサンプルの英語版を追加。GitHub Pages の既定を英語版にし、日本語版は `/ja/` に移動

### 修正

- HTML コメントの中にある `_static/` などのファイルへの参照に、埋め込めなかったという警告（`onefile.unresolved`）を出さない

## [0.3.0] - 2026-12-14

### 追加

- ローカルの動画（`<video>`）を 10 MB まで埋め込む。設定値 `onefile_embed_videos`（既定は `True`）と `onefile_max_video_bytes` で変えられる
- 埋め込まない動画や添付ファイルがあるとき、HTML と一緒に配るファイルの一覧を表示

### 変更

- `onefile_embed_downloads = False` で埋め込まない添付ファイルは、警告ではなくログに表示
- 上限より大きい添付ファイルの警告の種類を、`onefile.unresolved` から `onefile.download` に変更

### 修正

- HTML の `<img>` タグで直接書いたローカルの画像が、埋め込まれず表示もされない問題を修正。画像へのリンク（`<a href>`）も直す
- `onefile_embed_remote_images = True` で、HTML の `<img>` タグで直接書いた外部 URL の画像も埋め込む
- `onefile_theme` に他のテーマを指定したとき、`html_favicon` のアイコンを埋め込む
- 埋め込めなかったローカルのファイル（画像、音声、`<iframe>`、直接書いたリンク、CSS の中の画像など）があるとき、必ず警告を出す
- 埋め込まれていない外部のファイルと、読み込まない JavaScript を、ビルド時に表示

## [0.2.0] - 2026-12-14

### 追加

- 設定値 `onefile_embed_remote_images`: 外部 URL の画像をビルド時にダウンロードして埋め込む（既定は `False`）
- 埋め込まれていない外部 URL の画像を、ビルド時に表示

### 修正

- 埋め込んだ Font Awesome に、出典とライセンスの表示を追加

## [0.1.0] - 2026-12-14

最初のリリースです。

### 追加

- `onefile` ビルダー: CSS・画像・フォント・添付ファイルを埋め込んだ 1 つの HTML ファイルを出力
- 専用テーマ `onefile`（JavaScript なしでもサイドバー目次を固定表示）
- PlantUML / Mermaid / Graphviz の図のクリック拡大（CSS のみで動作）
- 1 ページにまとめたときの文書間参照・ID の重複・見出し番号・図番号の修正
- Font Awesome 4 のアイコン（sphinx-fontawesome の `:fa:` ロールなど）のフォント埋め込み
- 日本語メッセージ（`locale/ja`）
- オプション依存 `myst`（myst-parser）、`test`（pytest）

[Unreleased]: https://github.com/mtakemi/sphinx-onefile/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/mtakemi/sphinx-onefile/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/mtakemi/sphinx-onefile/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/mtakemi/sphinx-onefile/releases/tag/v0.1.0
