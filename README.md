# Aditor: video editing by chat

Needs Windows 10 or 11, internet and Antigravity.

## Install (once)
Open the Antigravity chat, paste this, press Enter. Click **Allow** when asked.

```
Set up video editing on this computer. After each step show "Installation NN%".
1. If FFmpeg is missing: winget install --id Gyan.FFmpeg --exact
2. If Google Chrome is missing: winget install --id Google.Chrome --exact
3. Make a folder "Aditor" on my Desktop with these folders inside: brand, jobs.
4. Download https://raw.githubusercontent.com/akash-sg/aditor-setup/main/EDITING.md into that folder, and save a second copy there named AGENTS.md.
5. Check that ffmpeg runs, then say "Installation 100%".
```

Then put your channel's logo, frame and outro in `Desktop\Aditor\brand`.

## Every video
1. Make a folder inside `Aditor\jobs` and copy the footage, voice-over and script into it.
2. Open the `Aditor` folder in Antigravity.
3. Write:

```
Read EDITING.md. Edit the files in jobs\<folder name>.
<what you want, and the news text>
```

4. Watch the result in `output`. Ask for changes in the same chat.
