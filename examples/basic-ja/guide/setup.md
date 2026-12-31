# セットアップ

## 必要なソフトウェア

- Docker 24 以降
- Git

## インストール手順

### リポジトリの取得

```bash
git clone https://example.com/team/app.git
cd app
```

(config-file)=
### 設定ファイルの作成

`config.yaml` を作成し、接続先を設定します。

```{code-block} yaml
:caption: config.yaml

database:
  host: db.internal
  port: 5432
  name: app
logging:
  level: info
```

:::{warning}
本番環境の接続情報は `config.yaml` に直接書かず、環境変数で渡してください。
:::

### 起動確認

```python
import requests

res = requests.get("http://localhost:8080/health", timeout=5)
assert res.status_code == 200, res.text
print("OK")
```

設定例のファイルは {download}`ここからダウンロード <../_static/config.sample.yaml>` できます。
