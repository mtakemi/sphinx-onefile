# Development

## Docker setup

The included `Dockerfile` and `compose.yaml` are for building the examples and this documentation and for running the tests.
To use sphinx-onefile in your own project, [install it with pip](install.md).

| Compose service | Image | Purpose |
| --- | --- | --- |
| `basic` / `basic-ja` | `sphinx-onefile` | Build `examples/basic/` / `examples/basic-ja/`. Contains Sphinx, myst-parser, and sphinx-onefile |
| `full` / `full-ja` | `sphinx-onefile:full` | Build `examples/full/` / `examples/full-ja/`. Adds sphinx-rtd-theme, sphinx-fontawesome, sphinxcontrib-plantuml, Pillow, PlantUML, and Java |
| `docs` / `docs-ja` | `sphinx-onefile:full` | Build this documentation (`docs/` / `docs/ja/`) |
| `test` | `sphinx-onefile:test` | Run the tests |

About PlantUML in the `full` image:

- It uses the official jar from Maven Central after verifying it with SHA-256. To update it, change `PLANTUML_VERSION` and `PLANTUML_SHA256` in the `Dockerfile`
- Java is a minimal runtime made with jlink that contains only the required modules
- Graphviz is not included by default, and PlantUML's built-in Smetana layout is used instead (the `plantuml` command wrapper switches automatically). If you need Graphviz, build as follows (this adds about 80 MB)

```powershell
docker compose build --build-arg WITH_GRAPHVIZ=true full
```

## Tests

`tests/` contains pytest tests. They use Sphinx's own test framework (`sphinx.testing`) to build the test projects under `tests/roots/` with the `onefile` builder and check the output.

- `test-basic/`: a basic reStructuredText setup (cross-document references, numbers, figures, attachments)
- `test-remote/`: images at external URLs (fetched from an HTTP server started in the test)
- `test-rawhtml/`: images written directly with an HTML `<img>` tag
- `test-video/`: videos
- `test-myst/`: MyST (Markdown), with Japanese headings so that IDs such as `id1` repeat in each file

| Test | What it checks |
| --- | --- |
| `test_build.py` | The output is one file that references no external files / IDs are unique and every in-page link has a target / the sidebar entries point to the right headings (including themes that use the `toc` variable) / section and figure numbers / click-to-zoom / output without JS / warnings for configuration values and `suppress_warnings` / translation of displayed text |
| `test_remote_images.py` | Embedding images at external URLs on and off, and warnings for images that cannot be fetched |
| `test_raw_html.py` | Embedding images written directly with an HTML `<img>` tag, and warnings for images that are not found |
| `test_video.py` | Embedding videos on and off, the size limit, and warnings for videos that are not found |
| `test_leftovers.py` | Detecting and reporting references that were not embedded |
| `test_bundle.py` | Embedding escapes attribute values, and references inside comments are not reported |

Run them with Docker (the source is mounted, so you do not need to rebuild the image after changing the code).

```powershell
docker compose run --rm test
```

Without Docker, run `pip install -e ".[test,myst]"` and then `pytest` (the MyST tests are skipped if myst-parser is not installed).

### Tests with several Sphinx versions

On every push to `main` and every pull request, GitHub Actions (`.github/workflows/tests.yml`) runs the tests with these combinations.

| Sphinx | Python | Reason |
| --- | --- | --- |
| 7.4 | 3.10 | The last 7.x version, with the minimum supported Python |
| 8.1 | 3.12 | The last version in which singlehtml calls the code that rewrites links (`fix_refuris`) |
| Latest | Latest | The latest version that pip installs |

Up to Sphinx 8.1, singlehtml rewrites cross-document links and loses the information about which document they point to. sphinx-onefile stops this rewriting and fixes the links itself, so older versions are tested as well as the latest one. The Docker tests (`docker compose run --rm test`) use only the latest Sphinx.

## Build and publish this documentation

This documentation is written in MyST (Markdown) and output as a single file with sphinx-onefile itself.
The English version is in `docs/` and the Japanese version is in `docs/ja/`. When you change one, change the other as well. The examples also have a version in each language.

```powershell
docker compose run --rm docs
```
```powershell
docker compose run --rm docs-ja
```

The output is `docs/_build/onefile/sphinx-onefile.html` (English) and `docs/ja/_build/onefile/sphinx-onefile.html` (Japanese).

When you push to the `main` branch, GitHub Actions (`.github/workflows/pages.yml`) does the following and publishes to GitHub Pages.

1. Run the tests (nothing is published if they fail)
2. Build this documentation and the two examples in both languages
3. Publish the English version at the top (`index.html` and `examples/`) and the Japanese version under `ja/` with the same structure

The links between the languages are absolute URLs of the published pages, so they also work in a downloaded file. In a local build, too, they open the published pages.

## Release

The version number is managed only in `__version__` in `sphinx_onefile/__init__.py` (`pyproject.toml` reads it from there).
When you push a tag starting with `v`, GitHub Actions (`.github/workflows/release.yml`) runs the tests, builds the package, and publishes it to PyPI.

1. Change `__version__` to the new version number
2. In `CHANGELOG.md`, move the contents of `[Unreleased]` under a heading for the new version (version number and release date). Update the comparison links at the end as well
3. Merge the changes into `main` and check that the tests have passed
4. Tag the latest commit on `main` with the same number as `__version__` and push the tag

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

5. On the GitHub Actions page, approve the deployment to the `pypi` environment
6. Check that `pip install` installs the new version, and create a release for the tag in GitHub Releases

If the tag and `__version__` differ, the workflow fails before publishing.
Files of a published version cannot be uploaded again under the same version number, even after deleting them. To fix something, raise the version number.

Publishing to PyPI uses [Trusted Publishing](https://docs.pypi.org/trusted-publishers/), so no API token is needed.
