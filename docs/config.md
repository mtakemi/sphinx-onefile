# Configuration

## Configuration values

Write these in `conf.py`. All of them are optional.

| Name | Default | Description |
| --- | --- | --- |
| `onefile_filename` | `None` | Output file name. `None` means `<project>.html` |
| `onefile_theme` | `"onefile"` | Theme for the single file, set separately from `html_theme`. Others such as `"sphinx_rtd_theme"` also work ([Use the Read the Docs theme for the single file](extensions.md#use-the-read-the-docs-theme-for-the-single-file)) |
| `onefile_theme_options` | `{}` | Theme options (see below) |
| `onefile_enhance_js` | `True` | `False` includes no JS at all |
| `onefile_zoom_images` | `"diagrams"` | What click-to-zoom applies to: `"diagrams"` (PlantUML / Mermaid / Graphviz diagrams), `"all"` (every image), or `"none"` (off) |
| `onefile_embed_downloads` | `True` | Also embed attachments linked with the `{download}` role and the like |
| `onefile_max_download_bytes` | `10485760` (10 MB) | Attachments larger than this are not embedded |
| `onefile_embed_videos` | `True` | Embed local videos (`<video>`) ([Embed videos](#embed-videos)). Added in 0.3.0 |
| `onefile_max_video_bytes` | `10485760` (10 MB) | Videos larger than this are not embedded (per video). Added in 0.3.0 |
| `onefile_embed_remote_images` | `False` | `True` downloads images at external URLs during the build and embeds them ([Embed images at external URLs](#embed-images-at-external-urls)). Added in 0.2.0 |
| `onefile_fontawesome` | `True` | If Font Awesome icons are used, embed the CSS and font for only those icons |
| `onefile_text_fonts` | `False` | `True` also embeds the theme's web fonts for body text (Lato, etc.). By default the OS fonts are used, to keep the file small |

## Embed images at external URLs

By default, images referenced as `https://…` keep their URLs, so they are not shown if the recipient is offline.
With the following setting in `conf.py`, they are downloaded during the build and embedded.

```python
onefile_embed_remote_images = True
```

- The build environment must be able to reach the URLs. Images that require a login cannot be fetched
- An image that cannot be fetched keeps its URL, with a warning
- Responses that are not images (such as a login page) are not embedded, and a warning is shown
- Keep this `False` when you build documentation written by someone else: the build environment connects to whatever URLs are written there (and could even fetch images from internal servers)
- Images that change over time (such as badges) are fixed as of the build
- Images written directly with an HTML `<img>` tag are included
- Embedding images made by others means redistributing them. Check their terms of use

## Embed videos

Videos inside the source folder are embedded up to 10 MB each. Write the path relative to the document.

```html
<video src="videos/demo.mp4" controls width="640"></video>
```

- `<source>` inside `<video>` and the `poster` image are included. Subtitles (`<track>`) and `<audio>` are not
- Videos over the limit are not embedded, and a warning is shown. Change the limit with `onefile_max_video_bytes`
- An embedded video takes about 1.33 times its original size, and all of it is loaded when the HTML is opened. For long videos, put them on OneDrive or similar and link to them
- Videos at external URLs and embedded players such as YouTube are left as written
- Which formats play depends on the browser. MP4 (H.264) is a safe choice

To turn embedding off, set:

```python
onefile_embed_videos = False
```

For how to distribute videos that are not embedded, see [Share files that are not embedded](sharing.md#share-files-that-are-not-embedded).

## Theme options

Options of the `onefile` theme (`onefile_theme_options`).

| Option | Default | Description |
| --- | --- | --- |
| `toc_maxdepth` | `"3"` | Depth of headings shown in the sidebar table of contents |

## Override on the command line

Use `-D` to override a value for one build.

```powershell
sphinx-build -b onefile -D onefile_enhance_js=0 docs docs/_build/onefile
```

## What could not be embedded

References that were not embedded are reported at the end of the build.

| What is left | How it is reported |
| --- | --- |
| Videos and attachments over the size limit | Warning. They open if you share them together ([Share files that are not embedded](sharing.md#share-files-that-are-not-embedded)) |
| Videos and attachments you chose not to embed | Listed in the log. They open if you share them together |
| Other local files (images that were not found, and `<audio>` / `<iframe>` / `<a href="document.pdf">` written directly, etc.) | Warning. The recipient cannot open them |
| Images, videos, CSS, etc. at external URLs | Listed in the log. They are shown if the recipient is online |
| JavaScript that is not loaded (added by `html_js_files` or extensions) | Listed in the log |

Ordinary links to external pages are not reported.
To attach a file, use the `{download}` role instead of writing `<a>` directly, and it will be embedded.

## Suppress warnings

You can turn off the warnings of this extension by type with Sphinx's `suppress_warnings`.

| Warning type | When it appears |
| --- | --- |
| `onefile.fontawesome` | Font Awesome icons could not be embedded (sphinx_rtd_theme is not installed) |
| `onefile.config` | `onefile_zoom_images` has an invalid value |
| `onefile.remote_image` | With `onefile_embed_remote_images = True`, some images at external URLs could not be embedded |
| `onefile.download` | An attachment was not embedded because it is over the limit (`onefile_max_download_bytes`) |
| `onefile.video` | A video was not embedded because it is over the limit (`onefile_max_video_bytes`) |
| `onefile.unresolved` | A reference to a local file could not be embedded ([What could not be embedded](#what-could-not-be-embedded)) |

```python
suppress_warnings = ["onefile.fontawesome"]   # Use "onefile" to turn off all of them
```
