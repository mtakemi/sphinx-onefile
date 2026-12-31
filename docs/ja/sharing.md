# OneDrive / SharePoint で共有する

- 出力した 1 ファイルをアップロードするだけで、OneDrive のブラウザ上のプレビューでもそのまま表示されます。
- プレビューでは、ページ内リンクのクリックを OneDrive が横取りし、スクロールだけを行います。そのため、ハッシュ（`#…`）の変化に頼る仕組みは動きません。
  sphinx-onefile の JS なしで動く機能（目次、図のクリック拡大）は、その影響を受けない作りにしています。
- JS が動かない環境でも読めるので、メールの添付や、スクリプトを止めているビューアーでも表示が崩れません。

## 埋め込まないファイルを一緒に配る

上限より大きい動画や添付ファイルと、`onefile_embed_videos = False` / `onefile_embed_downloads = False` で埋め込まないことにしたものは、HTML の隣のファイルを参照します。
一緒に配るファイルの一覧が、ビルドの最後に表示されます。

```text
onefile: share these files together with manual.html, in the same folder structure:
  _static/demo.mp4
  _downloads/0123abcd…/data.zip
```

出力フォルダーから、HTML とこれらのファイルを同じフォルダー構成のまま取り出して、zip にします。

```text
manual.zip
├─ manual.html
├─ _static/
│  └─ demo.mp4
└─ _downloads/
   └─ 0123abcd…/
      └─ data.zip
```

- 受け取った人には、zip を展開してから HTML を開いてもらいます
- OneDrive / SharePoint のプレビューでは、隣に置いたファイルを開けないことがあります。動画やファイルを OneDrive などに置き、その共有リンクを文書に書くほうが確実です
