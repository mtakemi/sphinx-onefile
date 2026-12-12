# 開発

## Docker の構成

付属の `Dockerfile` と `compose.yaml` は、サンプルとこのドキュメントのビルド、自動テストのためのものです。
自分のプロジェクトで使うときは、[pip でインストール](install.md)してください。

| compose のサービス | イメージ | 用途 |
| --- | --- | --- |
| `basic` | `sphinx-onefile` | `examples/basic/` のビルド。Sphinx、myst-parser、sphinx-onefile |
| `full` | `sphinx-onefile:full` | `examples/full/` のビルド。上に加えて sphinx-rtd-theme、sphinx-fontawesome、sphinxcontrib-plantuml、Pillow、PlantUML、Java |
| `docs` | `sphinx-onefile:full` | このドキュメント（`docs/`）のビルド |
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
- `test-myst/`: MyST（Markdown）。日本語の見出しで、ファイルごとに `id1` などが重複する構成

| テスト | 確かめること |
| --- | --- |
| `test_build.py` | 外部ファイルを参照しない 1 ファイルになる / ID が重複せず、ページ内リンクの飛び先がすべてある / サイドバー目次の項目が正しい見出しを指す（`toc` 変数を使うテーマを含む） / 見出し番号・図番号 / 図のクリック拡大 / JS なしの出力 / 設定値の警告と `suppress_warnings` / 画面の文字の翻訳 |
| `test_bundle.py` | 埋め込み処理で属性値をエスケープする |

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

このドキュメントは `docs/` に MyST（Markdown）で書き、sphinx-onefile 自身で 1 ファイルに出力しています。

```powershell
docker compose run --rm docs
```

`docs/_build/onefile/sphinx-onefile.html` に出力します。

`main` ブランチに push すると、GitHub Actions（`.github/workflows/pages.yml`）が次の順に実行し、GitHub Pages に公開します。

1. 自動テストを実行する（失敗したら公開しない）
2. このドキュメントとサンプル 2 つをビルドする
3. このドキュメントを `index.html`、サンプルを `examples/` に置いて公開する

## 版を上げる

版番号は `sphinx_onefile/__init__.py` の `__version__` だけで管理しています（`pyproject.toml` はここを読みます）。
版を上げるときは `__version__` を書き換えて、同じ番号の git タグ（`v0.2.0` など）を付けます。
