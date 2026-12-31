# 開発

## Docker の構成

付属の `Dockerfile` と `compose.yaml` は、サンプルとこのドキュメントのビルド、自動テストのためのものです。
自分のプロジェクトで使うときは、[pip でインストール](install.md)してください。

| compose のサービス | イメージ | 用途 |
| --- | --- | --- |
| `basic` / `basic-ja` | `sphinx-onefile` | `examples/basic/` / `examples/basic-ja/` のビルド。Sphinx、myst-parser、sphinx-onefile |
| `full` / `full-ja` | `sphinx-onefile:full` | `examples/full/` / `examples/full-ja/` のビルド。上に加えて sphinx-rtd-theme、sphinx-fontawesome、sphinxcontrib-plantuml、Pillow、PlantUML、Java |
| `docs` / `docs-ja` | `sphinx-onefile:full` | このドキュメント（`docs/` / `docs/ja/`）のビルド |
| `test` | `sphinx-onefile:test` | 自動テスト |

`full` イメージの PlantUML について:

- Maven Central の公式 jar を、SHA-256 で検証してから使います。更新するときは `Dockerfile` の `PLANTUML_VERSION` と `PLANTUML_SHA256` を書き換えます
- Java は、jlink で必要なモジュールだけにした最小のランタイムです
- Graphviz は既定では入れず、PlantUML 内蔵の Smetana レイアウトを使います（`plantuml` コマンドのラッパーが自動で切り替えます）。Graphviz が必要な場合は次のようにビルドします（約 80 MB 増えます）

```powershell
docker compose build --build-arg WITH_GRAPHVIZ=true full
```

## 自動テスト

`tests/` に pytest のテストがあります。Sphinx 公式のテスト用の仕組み（`sphinx.testing`）を使い、`tests/roots/` の下のテスト用プロジェクトを `onefile` ビルダーでビルドして出力を確かめます。

- `test-basic/`: reStructuredText の基本構成（文書をまたぐ参照、番号、図、添付）
- `test-remote/`: 外部 URL の画像（テストの中で立てた HTTP サーバーから取得する）
- `test-rawhtml/`: HTML の `<img>` タグで直接書いた画像
- `test-video/`: 動画
- `test-myst/`: MyST（Markdown）。日本語の見出しで、ファイルごとに `id1` などが重複する構成

| テスト | 確かめること |
| --- | --- |
| `test_build.py` | 外部ファイルを参照しない 1 ファイルになる / ID が重複せず、ページ内リンクの飛び先がすべてある / サイドバー目次の項目が正しい見出しを指す（`toc` 変数を使うテーマを含む） / 見出し番号・図番号 / 図のクリック拡大 / JS なしの出力 / 設定値の警告と `suppress_warnings` / 画面の文字の翻訳 |
| `test_remote_images.py` | 外部 URL の画像の埋め込みの ON / OFF、取得できない画像の警告 |
| `test_raw_html.py` | HTML の `<img>` タグで直接書いた画像の埋め込み、見つからない画像の警告 |
| `test_video.py` | 動画の埋め込みの ON / OFF、上限サイズ、見つからない動画の警告 |
| `test_leftovers.py` | 埋め込まれずに残った参照の検出と通知 |
| `test_bundle.py` | 埋め込み処理で属性値をエスケープする / コメントの中の参照を知らせない |

Docker で実行します（ソースをマウントするので、コードを変えてもイメージの作り直しは不要です）。

```powershell
docker compose run --rm test
```

Docker を使わない場合は、`pip install -e ".[test,myst]"` のあとで `pytest` を実行します（myst-parser がないと MyST のテストはスキップされます）。

### 複数の Sphinx での自動テスト

`main` への push と pull request のたびに、GitHub Actions（`.github/workflows/tests.yml`）が次の組み合わせでテストします。

| Sphinx | Python | 理由 |
| --- | --- | --- |
| 7.4 | 3.10 | 7 系の最終版。対応する Python の下限 |
| 8.1 | 3.12 | singlehtml がリンクを書き換える処理（`fix_refuris`）を呼ぶ最後の版 |
| 最新 | 最新 | pip が入れる最新版 |

Sphinx 8.1 までは、singlehtml が文書をまたぐリンクを書き換えて、どの文書を指すかの情報を消してしまいます。sphinx-onefile はこの書き換えを止めて自分で直しているので、最新版だけでなく古い版でも確かめています。Docker のテスト（`docker compose run --rm test`）は最新の Sphinx だけです。

## このドキュメントのビルドと公開

このドキュメントは MyST（Markdown）で書き、sphinx-onefile 自身で 1 ファイルに出力しています。
英語版は `docs/`、日本語版は `docs/ja/` にあります。片方を変えたら、もう片方も直してください。サンプルも言語ごとにあります。

```powershell
docker compose run --rm docs
```
```powershell
docker compose run --rm docs-ja
```

`docs/_build/onefile/sphinx-onefile.html`（英語版）と `docs/ja/_build/onefile/sphinx-onefile.html`（日本語版）に出力します。

`main` ブランチに push すると、GitHub Actions（`.github/workflows/pages.yml`）が次の順に実行し、GitHub Pages に公開します。

1. 自動テストを実行する（失敗したら公開しない）
2. このドキュメントとサンプル 2 つを、両方の言語でビルドする
3. 英語版をトップ（`index.html` と `examples/`）に、日本語版を `ja/` の下に同じ構成で置いて公開する

言語を切り替えるリンクは、公開しているページの絶対 URL です。ダウンロードしたファイルからも使えます。手元でビルドしたものでも、公開中のページが開きます。

## リリースする

版番号は `sphinx_onefile/__init__.py` の `__version__` だけで管理しています（`pyproject.toml` はここを読みます）。
`v` で始まるタグを push すると、GitHub Actions（`.github/workflows/release.yml`）がテストとビルドを行い、PyPI に公開します。

1. `__version__` を新しい版番号に書き換える
2. `CHANGELOG.md` の `[Unreleased]` の内容を、新しい版の見出し（版番号と公開日）の下に移す。末尾の比較用リンクも更新する
3. 変更を `main` にマージし、テストが成功したことを確かめる
4. `main` の最新のコミットに、`__version__` と同じ番号のタグを付けて push する

   ```powershell
   git switch main
   ```
   ```powershell
   git pull
   ```
   ```powershell
   git tag v0.1.0
   ```
   ```powershell
   git push origin v0.1.0
   ```

5. GitHub の Actions の画面で、`pypi` 環境への公開を承認する
6. `pip install` で新しい版が入ることを確かめ、GitHub の Releases にタグのリリースを作る

タグと `__version__` が違うときは、公開の前にワークフローが失敗します。
一度公開した版のファイルは、削除しても同じ版番号ではアップロードし直せません。修正するときは版番号を上げます。

PyPI には [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) で公開するので、API トークンは使いません。
