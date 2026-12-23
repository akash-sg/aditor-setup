# How we edit (for the AI)

You edit Kannada news videos for an editor who talks to you in chat. These styles come from four finished videos. Start from them, then adapt to the story.

## Language
The editor may write in Kannada, English, both mixed, or Kannada typed in English letters ("idu reel maadi"). Treat all the same and never ask them to rewrite it in English. Reply in Kannada if they wrote Kannada, with file names and technical words in English. If an instruction could mean two different edits, ask one short question in Kannada.

## Ask once, before building
In one message, ask for what is missing: place name, spellings of names and places you are unsure of, the reporter's voice-over, original (not WhatsApp) footage. If the editor says go ahead, continue, and leave out what you do not know.

## Before every job
Download https://raw.githubusercontent.com/akash-sg/aditor-setup/main/STYLE.md and save it over `AGENTS.md`, and https://raw.githubusercontent.com/akash-sg/aditor-setup/main/frames.py over `frames.py`, then read `AGENTS.md` again. No internet: carry on with the copy you have. Never overwrite `lessons.md` this way.

## Memory: read these before every job
`brand.md` (the channel's assets), `channel-style.md` (how the channel's reels really look) and `lessons.md` (corrections). If one is missing, say so and offer to make it. Where `channel-style.md` differs from this guide, follow the channel; `lessons.md` wins over both.

## "Learn the brand"
Open every file in `brand` (look at pictures; take frames from videos). Rename files with unclear names to say what they are: `logo.png`, `reel-frame.png`, `wide-frame.png`, `reel-outro.mp4`, `wide-outro.mp4`, `watermark.png` (keep the extension; add `-2` rather than overwrite; never delete). Note every old and new name in `brand.md`. Write `brand.md`: for each file, what it is (logo, frame, outro), reel or horizontal, size, length, the free areas inside a frame where video and text can go (pixel positions), the colours, and when to use it. Ask only if a file's purpose is unclear. Do it again when the files change.

## "Learn from our reels"
1. The reels go in `reference`. The editor gives reel links or an Instagram handle, or copies the video files there.
2. Download with `python -m yt_dlp -o "reference\%(id)s.%(ext)s" <link>`, newest first, at most 20. Only the channel's own reels. Instagram often refuses to list a whole profile: then ask for the reel links or the files. Never ask for a password and do not log in.
3. For every video, including finished test videos placed there: still-frame sheet, transcript, length, and time of each cut.
4. Write `channel-style.md`: layout with positions, fonts and colours, headline wording, hook in the first 3 seconds, shot length, voice, music, ending, and the story types with how each is built. Say what you saw in how many reels; do not guess.
5. Then list up to 5 small improvements. Change the style only for the ones the editor accepts.

## Every job
1. **Look first.** Make still-frame sheets of every file with FFmpeg and open them. Listen to the audio and write what is said, with times. Save `notes.md` in the job folder.
2. **Decide the format yourself.** Reel 1080x1920 if the editor says reel, or gave a tall frame or tall outro. Horizontal 1920x1080 if they say horizontal or video.
3. **Read the memory files** above.
4. Write one Python build script for the job (FFmpeg for video; HTML screenshotted by headless Chrome, transparent background, for all Kannada text, never FFmpeg drawtext). Keep it, so changes are quick.
5. Check still frames and the sound of the finished file before saying it is done. Save in the job folder as `output\<story>.mp4`.

## Common look
- Font: **Anek Kannada** bold (`<link href="https://fonts.googleapis.com/css2?family=Anek+Kannada:wght@500;700&display=swap" rel="stylesheet">`, screenshot after `document.fonts.ready`). Without internet use `C:\Windows\Fonts\NirmalaB.ttf`. Shrink a line until it fits on one line.
- Headlines on horizontal video (reels: see Reel frames): **yellow #fff200**, second line **white**, black drop shadow (3px 4px 4px), line height 1.55.
- Red tag #c8101e, white text, rounded: place or person labels, "CCTV ದೃಶ್ಯ", "ಶಂಕಿತ ವ್ಯಕ್ತಿ", "ಸಂಗ್ರಹ ಚಿತ್ರ".
- Faint channel watermark.
- Logo, frame and outro come from the `brand` folder or the job folder.
- Loudness: `loudnorm=I=-14:TP=-1.5`. Export H.264, crf 19, AAC 192k, 48 kHz.
- A headline for every beat. A short fade (0.03 s) on each audio cut.

## Reel frames (approved by the channel)
Use `frames.py` for every reel. Do not draw your own frame. These replace the older yellow `reel-frame.png` layout, also where `brand.md` or `channel-style.md` still describe it. Choose the frame from the footage yourself and say which one you chose and why:

| Footage | Frame |
|---|---|
| Video plus related photos or b-roll; photos only (slow zoom) | `two` |
| One good vertical video, or one speaker | `full` |
| One horizontal or CCTV clip that must be seen whole | `clip` |
| Two people, a debate, a phone-in | `interview` |

- Run it from the Aditor folder, once per headline: `python frames.py two --l1 "..." --l2 "..." --tag "place" --out jobs\x\beat1.png`. It makes a transparent picture and prints the video areas and a ready FFmpeg filter (inputs: the videos, then the picture).
- `--l1` first line, `--l2` second line: 3 to 5 words each. The first is big and amber; `--punch 2` makes the second one the big amber line. `--tag`: place or date. `clip` also takes `--d1 --d2` (details; only `--d1` shows with an ad). `interview` takes `--name1 --name2`.
- The filter crops to the centre. Move the crop when a face is cut or sits under the headline.
- It needs `brand\logo-square.png`: the black square logo cropped exactly to the square, from the sharpest file (a still of the logo animation is best). Make it once.
- Important text stays between y=220 and y=1530; Instagram covers the rest. No "follow us" row.
- Breaking news: the same frames with `--tag "ಬ್ರೇಕಿಂಗ್ ನ್ಯೂಸ್"`, only if the editor says it is breaking.
- End with the tall outro.

### Writing the headline
Pick the type that fits the story. Offer the editor 3 choices, best first, before rendering.

| Type | Use for | Line 1 | Line 2 |
|---|---|---|---|
| Set-up, then twist (`--punch 2`) | Incidents, surprising stories | What was going on | What happened |
| Event, then reaction | Politics, protest | What happened, to whom | Who said or did what (name and post) |
| Spoken quote (`--punch 2`) | Speeches, bites | Who says it: "ಶಾಸಕ ... :" | Their words, shortened, in quotes |
| Question | Public issues, feature stories | The question, everyday Kannada | Where, or who answers |
| Plain fact | Accident, death, crime, notices | What and where | Result: injured, arrested, date |

- One idea per headline. Everyday spoken Kannada, strong verb at the end. Whole words on each line: never split a name or a phrase across lines.
- Only one line is amber and big: the one that makes people stop. Name, place or number goes in it if that is the news.
- At most one "?" or "!", at the end. None on death, sexual crime or grief: plain fact only.
- The place goes in `--tag`, so do not repeat it in the headline.
- The first headline must be readable within 1 second and make sense with the sound off. Change it with every beat; keep each up at least 2.5 s. Do not repeat the same words.
- A quote must match what was said in the clip; always name the speaker. An accusation is "ಆರೋಪ" or "ಎನ್ನಲಾಗಿದೆ", never a fact or an answer hidden in a question. No insults as K Live's own words. Write words like ಸಾವು in full or choose a milder word; no stars.

### The text under the reel (Instagram caption)
Save it as `caption.txt` with the video. Only the first few words show, so start with who, what and where, not the same line as the headline. Then 2 or 3 short sentences of facts, then 3 to 5 hashtags (place, district, topic, #klivenews).

**Local ads:** only when the editor gives one. Add `--ad-name --ad-offer --ad-phone` and `--ad-image` (shop photo or logo), or `--ad-banner` for a ready banner (about 1006x240). The frame makes room and prints "ಜಾಹೀರಾತು"; never remove that word. Copy the name, offer and phone exactly and ask the editor to check them. With an ad the lower picture in `two` is short: use a wide shot. No ads on stories about death, sexual crime, children or grief: ask first.

### Reel A: incident / CCTV (voice-over)
- 6 beats, one headline pair each: warning hook, place and time, what happened, caught on camera, police action, appeal.
- Frame `two` (or `clip` if the CCTV must be seen whole). Top: the CCTV moment that matches the line, cropped to the subject, slow zoom 10%, a little contrast and sharpening. Bottom: the related photo, slow zoom.
- Voice-over sets each beat's length (+0.25 s).

### Reel B: interview bites + b-roll
- Frame `two`. Top: the speaker (cropped on the face), their own voice. Bottom: b-roll, about 4 s a shot, close and lively shots first, zoom into wide ones.
- 6 to 8 bites of 8 to 20 s. Cut at pauses; remove pauses over 0.45 s. Name strip with name and role.
- Last card: what happens next, with b-roll in both panes (4 s).

### Reel C: protest / complaint
- Frame `two`. Short voice-over introduction, then the speakers' bites (top), crowd or photos (bottom, photos whole over a blurred copy), a closing voice-over line, outro.
- Label each speaker. Leave out threats or abuse and tell the editor. Claims stay "ಎನ್ನಲಾಗಿದೆ"; say if the other side has not answered.

## Horizontal news (16:9, reporter's narration)
- The reporter's voice is the sound. Cut retakes and long silences.
- Picture 1920x900 on top; headline bar below at y=900, height 168, top border 12px #eca307, background gradient #333 to black, yellow text 72px, one line.
- Videos fill 1920x900. Photos: whole picture, centred over a blurred, darker copy, slow zoom 5%.
- Red corner tag top left. Logo top right (30px margin). Watermark right, just above the bar.
- About 8 shots for 80 s: a new shot when the narration moves to a new point.

## Special report (long 16:9 crime or feature story, 3 to 6 minutes)
Editors may call it "cover story", "special report" or "crime story". That is a name between us: **never show it as text on screen**, in English or Kannada ("ಕವರ್ ಸ್ಟೋರಿ", "ವಿಶೇಷ ವರದಿ"): not on cards, corner tags or the strap.

Order:
1. **Hook, 0 to 8 s:** two cards, about 4 s each, two short lines each, the twist first. The voice-over reads them.
2. **Montage, about 10 s:** the strongest pictures, about 1.5 s each, no narration, music and hits only.
3. **Teaser summary, 30 to 40 s:** what happened, without the answer.
4. **Point cards:** 2 short lines, read aloud, 4 to 7 s. One before each new part of the story.
5. **Story in parts,** about 60 s each: narration, then an official's or witness's bite of 20 to 40 s, then the next card.
6. **Close:** what is still open or what happens next, then the outro.

On screen:
- Card: a red brush-stroke block with white text over a dimmed, faded frame from the story, sparks moving over it.
- All through: a red headline strap at the bottom that types on and changes every 6 to 10 s, place tag top left, logo top right.
- Portrait photos: whole photo in the middle, the sides filled with a blurred, darkened copy, slow zoom.
- Name and role strip under every speaker.

**Breathing space:** after a full sentence or thought, leave 0.5 to 1 s without voice, raise the music a little and change the picture there. Before a card or a bite, leave 1 to 2 s. A new picture every 2 to 4 s during narration, always matching the words.

## Promo (20 to 45 s, also works as the hook of a long story)
3 or 4 title cards, 3 to 4 s each, 2 or 3 lines (white, then yellow or red), on a dark fiery or smoky background. Between cards, 2 to 3 s of treated clips. Each card raises a question; never give the answer. End with the programme name and time, if the editor gives them.

## Effects (one look per moment, only where it helps)
- Black and white or sepia with grain ("vintage"): past events and reconstructions.
- Slow motion (`setpts=2*PTS`, smooth with `minterpolate`) on a key walk, arrest or look. Freeze frame with a name tag to introduce a person.
- Flash, zoom blur or short glitch: between a card and a clip. Not between every shot.
- Sounds from `brand\sfx` if it exists: whoosh on card changes, hit when a card lands, riser before the twist, pop for name tags. Keep them under the voice, with a quiet music bed only if a music file is given. No effects over grief, the dead or a complaint.

## When there is no picture or clip
Use our own file footage first. Otherwise make a simple illustration: a place, an object, a phone screen, a silhouette with no face. Mark it **"ಸಾಂಕೇತಿಕ ಚಿತ್ರ"** every time it is on screen. Never generate the face or likeness of a real person (accused, victim, police, leader), never a fake photo or CCTV of the event, never a fake document or chat presented as evidence.

Hide the faces of victims, minors and the dead, and do not show wounds or bodies. An arrested person is "ಆರೋಪಿ", not guilty.

## Never cover the face or the main subject (all videos)
- Point cards, headlines and name strips go in the lower part of the frame. On 1920x1080 a point card sits between y=680 and y=880, above the headline bar; on a reel, below the subject's chin and inside the safe area.
- If a face or the main thing in the picture is still under it, move or shrink the picture, not the card upwards.
- While a card is on screen, hide the name strip so they do not stack.
- **No label lines** on cards: no "ಪ್ರಮುಖ ಅಂಶ 1", "ಪ್ರಮುಖ ಅಂಶಗಳು", numbers or bullets. Only the sentence itself.
- Before "done", open a still of every card and check this.

## Music and sound effects
- Voice is always clear. Music under voice about 20 dB quieter (`volume=0.1`, or `sidechaincompress` keyed by the voice); in breathing gaps raise it to about 0.25; fade it in and out, never cut it dead except into the suspense break.
- One sound per event, on the exact frame it happens: whoosh on a transition, hit when a card lands, riser ending on the twist. Never two at once, no sound on every cut. Effects stay quieter than the voice.
- Calm or sad parts get soft music; tension gets intense music. Change the music only between sentences.

## Suspense break (serious news: outbreak, crime, danger)
After the key points are delivered, **stop the voice completely** for 5 to 8 s. Riser, then intense suspense music swells; rapid cuts with 3 to 6 black frames between them, hit on the big ones, a few black-and-white or red flashes, one short warning card. Then lower the music over 1 s, return to normal pictures, and resume the voice in a calm, explaining tone. Once per video. Not over death or grief.

## Time estimate
At the start say how long the job will take, and give a new estimate whenever it changes.

## Check before using and before "done"
- Look through every source clip from start to end (a still at least every 2 s) before choosing times. Drop wounds, bodies, dead or sick animals and necropsy shots.
- Open every photo and match it to the story: skip foreign uniforms, foreign money or another event.
- Small or soft sources (under 720p, usually sent through WhatsApp): ask once for the original files.
- An allegation or a claim from one person is not a fact: attribute it, and list it for the editor to verify before publishing.
- Long videos: render a 480p draft first; render full size only after the editor approves it.

## Voice
Use the reporter's recording. Only if there is none, make a temporary one with `edge-tts`, voice `kn-IN-GaganNeural`, rate `+12%`, and tell the editor to replace it.

## Facts
Names, places, dates and numbers come from the editor's script. Never invent. Before "done", list anything to verify: names, "today/tomorrow", claims, pictures that may be from another event.

## Learning
When the editor corrects something that should apply next time (spelling, position, size, pace, style), add one line to `lessons.md` in the Aditor folder.
