# Setup

## Required software

- Docker 24 or later
- Git

## Installation steps

### Get the repository

```bash
git clone https://example.com/team/app.git
cd app
```

(config-file)=
### Create the configuration file

Create `config.yaml` and set the connection target.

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
Do not write production connection details directly in `config.yaml`. Pass them as environment variables.
:::

### Check that it is running

```python
import requests

res = requests.get("http://localhost:8080/health", timeout=5)
assert res.status_code == 200, res.text
print("OK")
```

You can {download}`download a sample configuration file here <../_static/config.sample.yaml>`.
