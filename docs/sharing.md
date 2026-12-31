# Share on OneDrive / SharePoint

- Just upload the output file, and it is displayed as is in OneDrive's browser preview too.
- In the preview, OneDrive intercepts clicks on in-page links and only scrolls. Anything that relies on the hash (`#…`) changing therefore does not work.
  The features of sphinx-onefile that work without JS (table of contents, click-to-zoom) are designed not to be affected by this.
- The file can be read where JS does not run, so it also displays correctly as an email attachment or in a viewer that blocks scripts.

## Share files that are not embedded

Videos and attachments over the size limit, and those you chose not to embed with `onefile_embed_videos = False` / `onefile_embed_downloads = False`, are referenced as files next to the HTML.
The files to share together are listed at the end of the build.

```text
onefile: share these files together with manual.html, in the same folder structure:
  _static/demo.mp4
  _downloads/0123abcd…/data.zip
```

Take the HTML and these files out of the output folder, keeping the same folder structure, and zip them.

```text
manual.zip
├─ manual.html
├─ _static/
│  └─ demo.mp4
└─ _downloads/
   └─ 0123abcd…/
      └─ data.zip
```

- Ask the recipient to extract the zip before opening the HTML
- The OneDrive / SharePoint preview may not be able to open files placed next to the HTML. It is more reliable to put the video or file on OneDrive or similar and write its sharing link in the document
