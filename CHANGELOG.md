# 変更履歴

このプロジェクトの主な変更点を記録します。
書式は [Keep a Changelog](https://keepachangelog.com/ja/1.1.0/) に、バージョン番号は [Semantic Versioning](https://semver.org/lang/ja/) に従います。

## [Unreleased]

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

[Unreleased]: https://github.com/mtakemi/sphinx-onefile/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/mtakemi/sphinx-onefile/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/mtakemi/sphinx-onefile/releases/tag/v0.1.0
