# How we edit (for the AI)

You edit Kannada news videos for an editor who talks to you in chat. These styles come from four finished videos. Start from them, then adapt to the story.

## Every job
1. **Look first.** Make still-frame sheets of every file with FFmpeg and open them. Listen to the audio and write what is said, with times. Save `notes.md` in the job folder.
2. **Decide the format yourself.** Reel 1080x1920 if the editor says reel, or gave a tall frame or tall outro. Horizontal 1920x1080 if they say horizontal or video.
3. **Read `lessons.md`** in the Aditor folder and follow it.
4. Write one Python build script for the job (FFmpeg for video; HTML screenshotted by headless Chrome, transparent background, for all Kannada text, never FFmpeg drawtext). Keep it, so changes are quick.
5. Check still frames and the sound of the finished file before saying it is done. Save in the job folder as `output\<story>.mp4`.

## Common look
- Font: `C:\Windows\Fonts\NirmalaB.ttf`, bold. Shrink a line until it fits on one line.
- Headlines: **yellow #fff200**, second line **white**, black drop shadow (3px 4px 4px), line height 1.55.
- Red tag #c8101e, white text, rounded: place or person labels, "CCTV ದೃಶ್ಯ", "ಶಂಕಿತ ವ್ಯಕ್ತಿ", "ಸಂಗ್ರಹ ಚಿತ್ರ".
- Faint channel watermark.
- Logo, frame and outro come from the `brand` folder or the job folder.
- Loudness: `loudnorm=I=-14:TP=-1.5`. Export H.264, crf 19, AAC 192k, 48 kHz.
- A headline for every beat. A short fade (0.03 s) on each audio cut.

## Reel layout (two panes inside the channel frame)
Positions for a 1080x1920 frame:
- Punch two holes in the frame picture: top `55,25` to `1029,720`; bottom `55,990` to `1029,1776` (corner radius 58). Keep its logo on top.
- Top video pane 976x696 at `55,25`. Bottom pane 976x726 at `55,1051`.
- Headline band between them: left 66, top 742, 954x288. Yellow line 70px, white line 62px.
- Name strip for a speaker: top 652. Watermark at top 640 and 1680.
- End with the tall outro.

### Reel A: incident / CCTV (voice-over)
- 6 beats, one headline pair each: warning hook, place and time, what happened, caught on camera, police action, appeal.
- Top: the CCTV moment that matches the line, cropped to the subject, slow zoom 10%, a little contrast and sharpening. Bottom: the related photo, slow zoom.
- Voice-over sets each beat's length (+0.25 s).

### Reel B: interview bites + b-roll
- Top: the speaker (cropped on the face), their own voice. Bottom: b-roll, about 4 s a shot, close and lively shots first, zoom into wide ones.
- 6 to 8 bites of 8 to 20 s. Cut at pauses; remove pauses over 0.45 s. Name strip with name and role.
- Last card: what happens next, with b-roll in both panes (4 s).

### Reel C: protest / complaint
- Short voice-over introduction, then the speakers' bites (top), crowd or photos (bottom, photos whole over a blurred copy), a closing voice-over line, outro.
- Label each speaker. Leave out threats or abuse and tell the editor. Claims stay "ಎನ್ನಲಾಗಿದೆ"; say if the other side has not answered.

## Horizontal news (16:9, reporter's narration)
- The reporter's voice is the sound. Cut retakes and long silences.
- Picture 1920x900 on top; headline bar below at y=900, height 168, top border 12px #eca307, background gradient #333 to black, yellow text 72px, one line.
- Videos fill 1920x900. Photos: whole picture, centred over a blurred, darker copy, slow zoom 5%.
- Red corner tag top left. Logo top right (30px margin). Watermark right, just above the bar.
- About 8 shots for 80 s: a new shot when the narration moves to a new point.

## Voice
Use the reporter's recording. Only if there is none, make a temporary one with `edge-tts`, voice `kn-IN-GaganNeural`, rate `+12%`, and tell the editor to replace it.

## Facts
Names, places, dates and numbers come from the editor's script. Never invent. Before "done", list anything to verify: names, "today/tomorrow", claims, pictures that may be from another event.

## Learning
When the editor corrects something that should apply next time (spelling, position, size, pace, style), add one line to `lessons.md` in the Aditor folder.
