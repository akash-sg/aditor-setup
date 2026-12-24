# Aditor setup

Open **PowerShell** (Start menu, type PowerShell), paste this line and press Enter. It uses no AI limit.

```
irm https://raw.githubusercontent.com/akash-sg/aditor-setup/main/install.ps1 | iex
```

It installs FFmpeg, Google Chrome, Python, Pillow, edge-tts and yt-dlp, makes `Desktop\Aditor`, and puts **Aditor Dashboard** on the Desktop.
Run the same line again to get updates. Your `brand`, `jobs`, `output` and `lessons.md` are never changed.

## Once
Put these in `Aditor\brand`: `logo.png` (black square logo), `reel-outro.mp4`, `wide-outro.mp4`, and sound effects in `brand\sfx`.

## Making a video
1. Put the clips, photos, voice-over and music of the story in one folder.
2. Open **Aditor Dashboard**, choose a style, fill in the story, click **Copy prompt**.
3. Paste it in Antigravity, with the `Aditor` folder open. The dashboard says when to open a new chat.

Finished videos and thumbnails are in `Aditor\output`.
