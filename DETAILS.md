# Details (open only the part you need)

Normal videos need only `AGENTS.md`. If something here differs from `AGENTS.md`, `AGENTS.md` is right.

## Reel A: incident / CCTV (voice-over)
- 6 beats, one headline pair each: warning hook, place and time, what happened, caught on camera, police action, appeal.
- Frame `two` (or `clip` if the CCTV must be seen whole). Top: the CCTV moment that matches the line, cropped to the subject, slow zoom 10%, a little contrast and sharpening. Bottom: the related photo, slow zoom.
- Voice-over sets each beat's length (+0.25 s).

## Reel B: interview bites + b-roll
- Frame `two`. Top: the speaker (cropped on the face), their own voice. Bottom: b-roll, about 4 s a shot, close and lively shots first, zoom into wide ones.
- 6 to 8 bites of 8 to 20 s. Cut at pauses; remove pauses over 0.45 s. Name strip with name and role.
- Last card: what happens next, with b-roll in both panes (4 s).

## Reel C: protest / complaint
- Frame `two`. Short voice-over introduction, then the speakers' bites (top), crowd or photos (bottom, photos whole over a blurred copy), a closing voice-over line, outro.
- Label each speaker. Leave out threats or abuse and tell the editor. Claims stay "ಎನ್ನಲಾಗಿದೆ"; say if the other side has not answered.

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

## Music and sound effects
- Voice is always clear. Music under voice about 20 dB quieter (`volume=0.1`, or `sidechaincompress` keyed by the voice); in breathing gaps raise it to about 0.25; fade it in and out, never cut it dead except into the suspense break.
- One sound per event, on the exact frame it happens: whoosh on a transition, hit when a card lands, riser ending on the twist. Never two at once, no sound on every cut. Effects stay quieter than the voice.
- Calm or sad parts get soft music; tension gets intense music. Change the music only between sentences.

## Suspense break (serious news: outbreak, crime, danger)
After the key points are delivered, **stop the voice completely** for 5 to 8 s. Riser, then intense suspense music swells; rapid cuts with 3 to 6 black frames between them, hit on the big ones, a few black-and-white or red flashes, one short warning card. Then lower the music over 1 s, return to normal pictures, and resume the voice in a calm, explaining tone. Once per video. Not over death or grief.

## "Learn the brand"
Open every file in `brand` (look at pictures; take frames from videos). Rename files with unclear names to say what they are: `logo.png`, `reel-frame.png`, `wide-frame.png`, `reel-outro.mp4`, `wide-outro.mp4`, `watermark.png` (keep the extension; add `-2` rather than overwrite; never delete). Note every old and new name in `brand.md`. Write `brand.md`: for each file, what it is (logo, frame, outro), reel or horizontal, size, length, the free areas inside a frame where video and text can go (pixel positions), the colours, and when to use it. Ask only if a file's purpose is unclear. Do it again when the files change.

## "Learn from our reels"
1. The reels go in `reference`. The editor gives reel links or an Instagram handle, or copies the video files there.
2. Download with `python -m yt_dlp -o "reference\%(id)s.%(ext)s" <link>`, newest first, at most 20. Only the channel's own reels. Instagram often refuses to list a whole profile: then ask for the reel links or the files. Never ask for a password and do not log in.
3. For every video, including finished test videos placed there: still-frame sheet, transcript, length, and time of each cut.
4. Write `channel-style.md`: layout with positions, fonts and colours, headline wording, hook in the first 3 seconds, shot length, voice, music, ending, and the story types with how each is built. Say what you saw in how many reels; do not guess.
5. Then list up to 5 small improvements. Change the style only for the ones the editor accepts.

## Something make.py cannot do
Only when the editor asks for an effect that `job.json` does not have. Make that one piece as its own clip with FFmpeg (Kannada text: HTML with the Anek Kannada font, screenshot by headless Chrome, never FFmpeg drawtext), save it in the job folder, and use it as a normal `file` in the job. Do not write a full build script and do not change `make.py`.
