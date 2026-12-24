"""Makes K Live videos and thumbnails from a small job.json. Run from the Aditor folder.

  python make.py look "<folder>"     one picture sheet + small sound file per clip, and the facts
  python make.py draft jobs/x/job.json    quick small version, plus one check picture
  python make.py video jobs/x/job.json    full quality into output/
  python make.py thumbs jobs/x/job.json   a thumbnail for every hook in the job
"""
import json, math, pathlib, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import frames as F
HERE = F.HERE; FPS = 30; BRAND = HERE / "brand"
PHOTO = {".jpg", ".jpeg", ".png", ".webp"}; VIDEO = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".mts", ".m4v"}; SOUND = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".opus"}
try: sys.stdout.reconfigure(encoding="utf-8")
except AttributeError: pass

def ff(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-v", "error", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: sys.exit("FFmpeg problem:\n" + r.stderr[-900:])

def info(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:stream_side_data=rotation:format=duration", "-of", "json", str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    d = json.loads(r.stdout or "{}"); s = d.get("streams", []); v = next((x for x in s if x["codec_type"] == "video"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    if any(abs(int(x.get("rotation", 0))) % 180 == 90 for x in v.get("side_data_list", [])): w, h = h, w
    return dict(w=w, h=h, sound=any(x["codec_type"] == "audio" for x in s), sec=float(d.get("format", {}).get("duration", 0) or 0))

# ---------- look ----------
def look(folder):
    src = pathlib.Path(folder); out = HERE / "jobs" / "_look" / re.sub(r"\W+", "-", src.name); out.mkdir(parents=True, exist_ok=True)
    if not src.is_dir(): sys.exit(f"Folder not found: {src}")
    files = sorted(p for p in src.rglob("*") if p.suffix.lower() in PHOTO | VIDEO | SOUND)
    if not files: sys.exit("No photos, videos or sound files in that folder.")
    def one(a):
        n, p = a; k = p.suffix.lower(); i = info(p); line = f"{n}. {p.relative_to(src)}"
        if k in PHOTO: return line + f" | photo {i['w']}x{i['h']}", p
        if k in VIDEO:
            step = max(1, i["sec"] / 20); sh = out / f"{n}.jpg"
            ff("-i", p, "-vf", f"fps=1/{step:.3f},scale=240:240:force_original_aspect_ratio=decrease,pad=240:240:-1:-1,tile=5x4", "-frames:v", 1, "-q:v", 5, sh)
            im = Image.open(sh); d = ImageDraw.Draw(im)
            for q in range(20):
                if q * step < i["sec"]: d.text((q % 5 * 240 + 4, q // 5 * 240 + 2), f"{(q+.5)*step:.0f}s", fill="yellow", font_size=22)
            im.save(sh, quality=80); line += f" | video {i['w']}x{i['h']} {i['sec']:.1f}s | sheet {sh.name}"
        else: line += f" | sound {i['sec']:.1f}s"
        if i["sound"]: ff("-i", p, "-vn", "-ac", 1, "-ar", 16000, "-b:a", "32k", out / f"{n}.mp3"); line += f" | listen {n}.mp3"
        return line, None
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(one, enumerate(files, 1)))
    ph = [p for _, p in res if p]
    if ph:
        rows = math.ceil(len(ph) / 5); sh = Image.new("RGB", (1200, rows * 240))
        for q, p in enumerate(ph):
            im = Image.open(p).convert("RGB"); im.thumbnail((236, 236)); sh.paste(im, (q % 5 * 240, q // 5 * 240))
            ImageDraw.Draw(sh).text((q % 5 * 240 + 4, q // 5 * 240 + 2), str([r[1] for r in res].index(p) + 1), fill="yellow", font_size=26)
        sh.save(out / "photos.jpg", quality=80)
    print(f"Sheets in {out}" + (" | photos.jpg shows all photos by number" if ph else "")); print("\n".join(r[0] for r in res))

# ---------- job ----------
def load(path):
    path = pathlib.Path(path).resolve(); J = json.loads(path.read_text(encoding="utf-8-sig")); J["dir"] = path.parent
    base = pathlib.Path(J.get("folder", path.parent))
    def find(f):
        p = pathlib.Path(f); p = p if p.is_absolute() else base / p
        if not p.exists(): sys.exit(f"File not found: {p}")
        return p
    J["find"] = find; return J

def fitted(c, dur, w, h, n, tag):
    """One clip -> filter that ends in [tag], exactly w x h."""
    p = c["path"]; photo = p.suffix.lower() in PHOTO; slow = float(c.get("slow", 1)); start = float(c.get("start", 0)); f = []
    if photo: inp = ["-loop", 1, "-framerate", FPS, "-t", f"{dur:.3f}", "-i", p]
    else:
        inp = ["-ss", f"{start:.3f}", "-t", f"{(0.2 if c.get('freeze') else dur / slow + .2):.3f}", "-i", p]
        left = (c["info"]["sec"] - start) * slow
        if not c.get("freeze") and left < dur - .1: print(f"WARNING {p.name}: only {max(left,0):.1f}s left from {start}s, but the beat is {dur:.1f}s. The last picture will freeze.")
    rot = {90: "transpose=1", 180: "hflip,vflip", 270: "transpose=2"}.get(int(c.get("rotate", 0)) % 360)
    if rot: f.append(rot)
    f.append(f"setpts={slow}*(PTS-STARTPTS),fps={FPS}")
    if c.get("freeze"): f.append("trim=end_frame=1")
    if not photo: f.append(f"tpad=stop_mode=clone:stop_duration={dur:.3f}")
    s = f"[{n}:v]" + ",".join(f); k = 0
    for bx, by, bw, bh in c.get("blur", []):      # parts of the picture, 0 to 1
        s += f"[{tag}p{k}];[{tag}p{k}]split[{tag}q{k}][{tag}r{k}];[{tag}r{k}]crop=iw*{bw}:ih*{bh}:iw*{bx}:ih*{by},gblur=sigma=28[{tag}s{k}];[{tag}q{k}][{tag}s{k}]overlay=main_w*{bx}:main_h*{by}"; k += 1
    zoom = c.get("zoom", photo); W, H = (w * 2, h * 2) if zoom else (w, h); x, y = c.get("x", .5), c.get("y", .5)
    if c.get("fit") == "whole":
        s += f"[{tag}a];[{tag}a]split[{tag}b][{tag}c];[{tag}b]scale={W//8}:{H//8}:force_original_aspect_ratio=increase,crop={W//8}:{H//8},gblur=sigma=6,scale={W}:{H},eq=brightness=-0.15[{tag}d];[{tag}c]scale={W}:{H}:force_original_aspect_ratio=decrease[{tag}e];[{tag}d][{tag}e]overlay=(W-w)/2:(H-h)/2"
    else: s += f",scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{x}:(ih-{H})*{y}"
    if zoom: N = max(1, round(dur * FPS)); s += f",zoompan=z='1+0.07*on/{N}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s={w}x{h}:fps={FPS}"
    if c.get("flash"): s += f",fade=t=in:st=0:d=0.25:color={c['flash']}"
    if c.get("bw"): s += ",hue=s=0,eq=contrast=1.12"
    return inp, s + f",setsar=1,trim=duration={dur:.3f},setpts=PTS-STARTPTS[{tag}]"

RED = "#b8001f"
def wide_png(J, b, out):
    e = F.esc; logo = next((p for p in (BRAND / "logo-square.png", BRAND / "logo.png") if p.exists()), None); s = ""
    if b.get("tag"): s += f'<div style="left:32px;top:28px;background:{RED};color:#fff;font-weight:700;font-size:38px;line-height:1.25;padding:8px 26px 4px;border-radius:8px">{e(b["tag"])}</div>'
    if logo: s += f'<img src="{logo.as_uri()}" style="right:30px;top:26px;width:138px;height:138px;border:2px solid #eca207">'
    if len(b["clips"]) > 1: s += F.box(955, 0, 10, 900, "background:#eca207")
    if b.get("card"): s += F.box(160, 690, 1600, 150, f"background:{RED};clip-path:polygon(1% 6%,99% 0,100% 92%,2% 100%)") + F.fit(b["card"], 690, 150, 78, "#fff", 210, 1500)
    elif b.get("name1"): s += f'<div style="left:32px;top:808px;background:{RED};color:#fff;font-weight:700;font-size:42px;line-height:1.3;padding:8px 28px 4px;border-radius:8px">{e(b["name1"])}</div>'
    s += F.box(0, 900, 1920, 12, "background:linear-gradient(90deg,#eca207,#fccb33,#eca207)") + F.box(0, 912, 1920, 114, "background:linear-gradient(#353534,#0d0d0d 75%,#030203)")
    s += F.fit(b.get("l1", ""), 912, 114, 72, "#f7ff12", 50, 1820) + F.box(0, 1026, 1920, 54, "background:#0b0b0d")
    F.shot(s, out, 1920, 1080)

def ticker(text, d):
    F.shot(f'<div style="left:0;top:0;line-height:58px;font-size:32px;font-weight:700;color:#fff;padding-right:60px">{F.esc(text)}  •</div>', d / "t.png", 7600, 54)
    im = Image.open(d / "t.png"); w = im.getbbox()[2] + 60; im = im.crop((0, 0, min(w, 7600), 54)); w = im.width
    n = math.ceil(1920 / w) + 1; st = Image.new("RGBA", (w * n, 54))
    for i in range(n): st.paste(im, (i * w, 0))
    st.save(d / "ticker.png")
    F.shot(F.box(0, 1026, 255, 54, f"background:linear-gradient(90deg,{RED},#8e0018);color:#fff;font-weight:700;font-size:31px;display:flex;align-items:center;justify-content:center", "<span>K LIVE ನ್ಯೂಸ್</span>")
        + F.box(1665, 1026, 255, 54, "background:#0b0b0d;border-left:4px solid #eca207;color:#fccb33;font-weight:700;font-size:30px;display:flex;align-items:center;justify-content:center", "<span>klive.news</span>"), d / "caps.png", 1920, 1080)
    F.shot(F.mark(0, 0, 460, 90), d / "wm.png", 460, 90)
    return w

def check_job(J, wide):
    B = J.get("beats") or sys.exit("The job has no beats."); t = 0; cache = {}
    need = {"two": 2, "interview": 2}.get(J["style"], 1)
    for n, b in enumerate(B, 1):
        for c in b["clips"]:
            c["path"] = J["find"](c["file"]); c["info"] = cache.setdefault(c["path"], info(c["path"]))
        if len(b["clips"]) < need: sys.exit(f"Beat {n}: style {J['style']} needs {need} clips.")
        b.setdefault("tag", J.get("tag", ""))
        if b.get("vo"): b.setdefault("seconds", b["vo"][1] - b["vo"][0] + b.get("gap", .25))
        if not b.get("seconds"): sys.exit(f"Beat {n}: give seconds, or vo [from, to].")
        b["sec"] = round(float(b["seconds"]) * FPS) / FPS; b["t"] = t; t += b["sec"]
        words = len((b.get("l1", "") + " " + b.get("l2", "")).split())
        if words > 11: print(f"NOTE beat {n}: headline has {words} words, 6 to 10 reads better.")
    return B, t

def video(path, draft=False):
    t0 = time.time(); J = load(path); wide = J["style"] == "wide"; B, total = check_job(J, wide); W, H = (1920, 1080) if wide else (1080, 1920)
    d = J["dir"] / "work"; d.mkdir(exist_ok=True); A = {f"ad_{k}": v for k, v in (J.get("ad") or {}).items()}
    for k in ("ad_image", "ad_banner"):
        if A.get(k): A[k] = J["find"](A[k])
    if wide: tw = ticker(J.get("ticker") or "  •  ".join(dict.fromkeys(b.get("l1", "") for b in B if b.get("l1"))), d)
    outro = BRAND / ("wide-outro.mp4" if wide else "reel-outro.mp4"); outro = outro if J.get("outro", True) and outro.exists() else None
    if J.get("outro", True) and not outro: print("NOTE no outro file in brand, so the video ends without it.")
    keys = "l1 l2 punch tag d1 d2 name1 name2 card".split(); pics = {}
    for n, b in enumerate(B):                      # same words = same picture, draw it once
        k = json.dumps([b.get(x) for x in keys] + [len(b["clips"])]); b["png"] = pics.setdefault(k, (d / f"f{n}.png", b))[0]
    def draw(v):
        if wide: return wide_png(J, v[1], v[0])
        return F.build(F.options(J["style"], **{x: v[1][x] for x in keys if x in v[1] and x != "card"}, **A), v[0])
    with ThreadPoolExecutor(4) as ex: areas = list(ex.map(draw, pics.values()))[0]
    q = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-video_track_timescale", 30000, "-r", FPS] + (["-preset", "ultrafast", "-crf", 27] if draft else ["-preset", "fast", "-crf", 19])
    small = ",scale=iw/2:-2" if draft else ""
    def seg(a):
        n, b = a; s, inp, chain, last = b["sec"], [], [f"color=c=0x0a0a0a:s={W}x{H}:r={FPS}:d={b['sec']:.3f}[b0]"], "b0"
        ar = ([[0, 0, 1920, 900]] if len(b["clips"]) == 1 else [[0, 0, 960, 900], [960, 0, 960, 900]]) if wide else areas
        for i, (c, (x, y, w, h)) in enumerate(zip(b["clips"], ar)):
            p, f = fitted(c, s, w, h, i, f"v{i}"); inp += p
            if not wide and J["style"] == "interview" and i: f += f";[v{i}]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(gte(X,110-110*Y/H),255,0)'[m{i}]"
            chain += [f, f"[{last}][{'m' if f.endswith(f'[m{i}]') else 'v'}{i}]overlay={x}:{y}:eof_action=repeat[b{i+1}]"]; last = f"b{i+1}"
        k = min(len(b["clips"]), len(ar)); inp += ["-i", b["png"]]
        if wide:
            inp += ["-i", d / "ticker.png", "-i", d / "caps.png", "-i", d / "wm.png"]; T = f"(t+{b['t']:.3f})"
            chain.append(f"[{last}][{k+3}:v]overlay=x='560+500*sin({T}*0.42)':y='420+210*sin({T}*0.57)'[wm];[wm][{k}:v]overlay[o1];[o1][{k+1}:v]overlay=x='-mod({T}*140,{tw})':y=1026[o2];[o2][{k+2}:v]overlay[o]")
        else: chain.append(f"[{last}][{k}:v]overlay[o]")
        end = f",fade=t=out:st={s-.15:.3f}:d=0.15:color=white" if outro and n == len(B) - 1 else ""
        chain.append(f"[o]trim=duration={s:.3f}{end}{small},setsar=1,format=yuv420p[out]")
        ff(*inp, "-filter_complex", ";".join(chain), "-map", "[out]", "-frames:v", round(s * FPS), *q, d / f"s{n}.mp4")
        # voice for this beat: the voice-over part, or the sound of the first clip
        c = b["clips"][0]; vol = float(b.get("sound", 0 if b.get("vo") else 1)); ins, mix = [], []
        if b.get("vo"): v0, v1 = b["vo"]; ins += ["-ss", v0, "-t", f"{v1-v0:.3f}", "-i", J["find"](J["vo"])]; mix.append("[0:a]afade=t=in:d=0.03,areverse,afade=t=in:d=0.04,areverse[a0]")
        if vol and c["info"]["sound"] and not c.get("freeze"):
            sl = float(c.get("slow", 1)); z = len(mix); ins += ["-ss", c.get("start", 0), "-t", f"{s/sl:.3f}", "-i", c["path"]]
            mix.append(f"[{z}:a]volume={vol}" + (f",atempo={max(.5, 1/sl)}" if sl != 1 else "") + f",afade=t=in:d=0.03,afade=t=out:st={s-.05:.3f}:d=0.05[a{z}]")
        b["talk"] = bool(mix); N = len(mix)
        pad = f"aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{s:.4f}"
        if N: ff(*ins, "-filter_complex", ";".join(mix) + ";" + "".join(f"[a{i}]" for i in range(N)) + f"amix={N}:normalize=0,{pad}[o]", "-map", "[o]", d / f"s{n}.wav")
        else: ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{s:.4f}", d / f"s{n}.wav")
    with ThreadPoolExecutor(3) as ex: list(ex.map(seg, enumerate(B)))
    lst = [f"file 's{n}.mp4'" for n in range(len(B))]
    if outro:
        lst.append("file 'outro.mp4'"); ff("-i", outro, "-an", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:-1:-1:white,fps={FPS}{small},setsar=1,format=yuv420p", *q, d / "outro.mp4")
    (d / "v.txt").write_text("\n".join(lst)); (d / "a.txt").write_text("\n".join(f"file 's{n}.wav'" for n in range(len(B))))
    # sound: voice, quiet music that rises where nobody speaks, one effect per beat, then the outro
    inp = ["-f", "concat", "-safe", 0, "-i", d / "a.txt"]; fc = ["[0:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=48000[voice]" if any(b["talk"] for b in B) else "[0:a]anull[voice]"]; mix = ["[voice]"]; k = 1
    if J.get("music"):
        up = "+".join(f"between(t,{b['t']:.2f},{b['t']+b['sec']:.2f})" for b in B if not b["talk"]) or "0"
        inp += ["-stream_loop", -1, "-i", J["find"](J["music"])]
        fc.append(f"[{k}:a]atrim=0:{total:.3f},loudnorm=I=-18:TP=-3,aresample=48000,volume='if({up},0.75,{J.get('music_volume', .13)})':eval=frame,afade=t=in:d=0.4,afade=t=out:st={max(0,total-1):.2f}:d=1[mus]"); mix.append("[mus]"); k += 1
    for b in B:
        if b.get("sfx"):
            p = next((BRAND / "sfx").glob(b["sfx"] + ".*"), None) if (BRAND / "sfx").exists() else None
            if not p: print(f"NOTE sound effect '{b['sfx']}' is not in brand/sfx."); continue
            inp += ["-i", p]; ms = int(b["t"] * 1000); fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.45,adelay={ms}|{ms}[x{k}]"); mix.append(f"[x{k}]"); k += 1
    silent = len(mix) == 1 and not any(b["talk"] for b in B)
    fc.append("".join(mix) + f"amix={len(mix)}:normalize=0:duration=first,apad,atrim=0:{total:.4f}" + ("" if silent else ",loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000") + ",aformat=channel_layouts=stereo[body]"); end = "[body]"
    if outro and info(outro)["sound"]: inp += ["-i", outro]; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo[oa];[body][oa]concat=n=2:v=0:a=1[all]"); end = "[all]"
    out = d / "draft.mp4" if draft else free(HERE / "output", J["name"], ".mp4"); out.parent.mkdir(exist_ok=True)
    ff("-f", "concat", "-safe", 0, "-i", d / "v.txt", *inp, "-filter_complex", ";".join(re.sub(r"\[(\d+):a\]", lambda m: f"[{int(m[1])+1}:a]", x) for x in fc), "-map", "0:v", "-map", end, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    # one picture to check, a still from the middle of every beat
    cw, chh = (384, 216) if wide else (216, 384); cols = 5 if wide else 8; sh = Image.new("RGB", (cols * cw, math.ceil(len(B) / cols) * chh))
    for n, b in enumerate(B):
        ff("-ss", f"{b['sec']/2:.2f}", "-i", d / f"s{n}.mp4", "-frames:v", 1, "-vf", f"scale={cw}:{chh}", d / f"c{n}.jpg"); im = Image.open(d / f"c{n}.jpg")
        ImageDraw.Draw(im).text((4, 2), f"{n+1}  {b['t']:.0f}s", fill="yellow", stroke_width=2, stroke_fill="black", font_size=20); sh.paste(im, (n % cols * cw, n // cols * chh))
    sh.save(J["dir"] / "check.jpg", quality=82)
    if J.get("caption") and not draft: out.with_suffix(".txt").write_text(J["caption"], encoding="utf-8")
    smp = HERE / "samples" / f"{J['style']}.mp4"      # the first good video of a style becomes its sample on the dashboard
    if not draft and not smp.exists(): smp.parent.mkdir(exist_ok=True); ff("-i", out, "-t", 8, "-an", "-vf", "scale=360:-2" if not wide else "scale=640:-2", "-c:v", "libx264", "-crf", 28, "-movflags", "+faststart", smp)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr; lv = re.findall(r"(?:mean|max)_volume: (\S+)", r); i = info(out)
    print(f"DONE {out}\n{i['w']}x{i['h']} {i['sec']:.1f}s, sound mean {lv[0] if lv else '?'} dB, peak {lv[1] if lv else '?'} dB, made in {time.time()-t0:.0f}s\nCheck picture: {J['dir'] / 'check.jpg'}")

def free(folder, name, ext):
    p = folder / f"{name}{ext}"; n = 2
    while p.exists(): p = folder / f"{name}-v{n}{ext}"; n += 1
    return p

# ---------- thumbnails ----------
def thumbs(path):
    J = load(path); T = J.get("thumb") or sys.exit("The job has no thumb part."); wide = J["style"] == "wide"; d = J["dir"] / "work"; d.mkdir(exist_ok=True)
    W, H = (1280, 720) if wide else (1080, 1920); ph = 720 if wide else 1130; src = J["find"](T["file"]); bg = d / "thumb-bg.jpg"
    c = {**T, "path": src, "info": info(src), "zoom": False, "freeze": src.suffix.lower() not in PHOTO, "start": T.get("start", 0)}
    inp, f = fitted(c, .1, W, ph, 0, "v"); ff(*inp, "-filter_complex", f + ";[v]eq=contrast=1.08:saturation=1.18,unsharp=5:5:0.7[o]", "-map", "[o]", "-frames:v", 1, "-q:v", 2, bg)
    def one(a):
        n, hook = a; l1, l2 = (list(hook) + [""])[:2]; o = F.options("full", l1=l1, l2=l2, tag=T.get("tag", J.get("tag", "")), punch="2" if l2 else "1")
        img = f'<img src="{bg.as_uri()}" style="left:0;top:0;width:{W}px;height:{ph}px">'
        if not wide: s = img + F.band(1110, 440, o) + F.foot(1555)     # words stay inside the square and 3:4 crops of the profile page
        else:
            m, w = F.logo_parts()
            s = img + F.box(0, 250, 1280, 470, "background:linear-gradient(transparent,rgba(5,5,5,.93) 62%)") + F.box(0, 708, 1280, 12, f"background:{F.A}")
            s += F.box(1130, 0, 150, 160, f"background:{F.B}") + f'<img src="{m}" style="left:1160px;top:14px;width:90px"><img src="{w}" style="left:1142px;top:116px;width:126px">'
            if o.tag: s += f'<div style="left:0;top:36px;background:{F.A};color:{F.B};font-size:46px;font-weight:800;line-height:72px;padding:4px 60px 0 34px;clip-path:polygon(0 0,100% 0,calc(100% - 40px) 100%,0 100%)">{F.esc(o.tag)}</div>'
            s += F.fit(l1, 420, 105, 88, "#fff", 40, 1130, "flex-start") + F.fit(l2, 530, 160, 142, F.A, 40, 1130, "flex-start") if l2 else F.fit(l1, 480, 200, 150, F.A, 40, 1130, "flex-start")
        p = F.shot(s, d / f"th{n}.png", W, H); out = free(HERE / "output", f"{J['name']}-thumb-{n+1}", ".jpg"); out.parent.mkdir(exist_ok=True); Image.open(p).convert("RGB").save(out, quality=93); return out
    with ThreadPoolExecutor(3) as ex: outs = list(ex.map(one, enumerate(T["hooks"])))
    k = 320 / W; sh = Image.new("RGB", (330 * len(outs), int(H * k)))
    for n, p in enumerate(outs): sh.paste(Image.open(p).resize((320, int(H * k))), (330 * n, 0))
    sh.save(J["dir"] / "thumbs.jpg", quality=85); print("DONE\n" + "\n".join(map(str, outs)) + f"\nCheck picture: {J['dir'] / 'thumbs.jpg'}")

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("look", "draft", "video", "thumbs"): sys.exit(__doc__)
    c, a = sys.argv[1:]
    look(a) if c == "look" else thumbs(a) if c == "thumbs" else video(a, c == "draft")
