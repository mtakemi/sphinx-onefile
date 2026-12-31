# Examples

These are the examples in `examples/` of the repository, output with sphinx-onefile.

| Example | Description | Output |
| --- | --- | --- |
| `examples/basic/` | Minimal setup with only myst_parser (a few pages of Markdown) | <a href="https://mtakemi.github.io/sphinx-onefile/examples/basic.html">basic.html</a> |
| `examples/full/` | Setup combining rtd_theme / fontawesome / plantuml / autosectionlabel (mixed rst and md, PlantUML diagrams, FA icons, cross-document references, section numbers) | <a href="https://mtakemi.github.io/sphinx-onefile/examples/full.html">full.html</a> |

The output links open the pages published on GitHub Pages.
The Japanese versions are in `examples/basic-ja/` and `examples/full-ja/`.

## Build them yourself

With the included `Dockerfile` and `compose.yaml`, you can build the examples without installing Python or Java on the host.

```powershell
docker compose build
```
```powershell
docker compose run --rm basic
```
```powershell
docker compose run --rm full
```

The output is `examples/basic/_build/onefile/basic.html` and `examples/full/_build/onefile/full.html`.
For the Japanese versions, use the `basic-ja` and `full-ja` services.
