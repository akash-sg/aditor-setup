"""K Live reel frames: transparent 1080x1920 pictures that go over the video. make.py uses this file."""
import argparse, base64, html, io, json, pathlib, subprocess, sys, tempfile
from PIL import Image
HERE = pathlib.Path(__file__).parent.resolve()
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
A, B = "#f6b012", "#0a0a0a"
esc = html.escape

def uri(im):
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def runs(flags, gap):
    """Start and end of each stretch of True, joining stretches closer than gap."""
    out = []
    for i, f in enumerate(flags):
        if f and out and i - out[-1][1] <= gap: out[-1][1] = i + 1
        elif f: out.append([i, i + 1])
    return out

_logo = None
def logo_parts():
    """K mark and Kannada name, found inside the black square logo whatever its margins."""
    global _logo
    if _logo: return _logo
    im = None
    for p in ("logo-square.png", "logo.png"):
        q = HERE / "brand" / p
        if q.exists():
            c = Image.open(q)
            if .9 < c.width / c.height < 1.1: im = c; break
    frame = HERE / "brand/reel-frame.png"
    if im is None and frame.exists() and Image.open(frame).size == (1080, 1920): im = Image.open(frame).crop((815, 50, 1002, 238))
    if im is None: sys.exit("Logo missing: save the black square K Live logo as brand/logo.png")
    im = im.convert("RGBA"); base = Image.new("RGBA", im.size, "black"); base.alpha_composite(im)
    e = max(2, im.width // 40); g = base.convert("L").crop((e, e, im.width - e, im.height - e)); w, h = g.size
    b = g.point(lambda v: 255 if v > 90 else 0); px = b.load()
    rows = runs([any(px[x, y] for x in range(w)) for y in range(h)], h // 90)
    rows = [r for r in rows if r[1] - r[0] > h * .05]          # mark, name, (web address)
    if len(rows) < 2: sys.exit("Could not find the K mark and the name in the logo. Use the plain black square logo.")
    out = []
    for t, u in rows[:2]:
        l, _, r, _ = b.crop((0, t, w, u)).getbbox()
        m = g.crop((l, t, r, u)).point(lambda v: max(0, min(255, int((v - 25) * 1.45))))
        q = Image.new("RGBA", m.size, (232, 208, 178)); q.putalpha(m); out.append(uri(q))
    _logo = out; return out

def box(x, y, w, h, css="", inner=""): return f'<div style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{css}">{inner}</div>'
def fit(t, y, h, size, color, x=45, w=990, align="center"):
    return box(x, y, w, h, f"display:flex;align-items:center;justify-content:{align}", f'<span class=fit data-w={w} style="font-size:{size}px;color:{color}">{esc(t)}</span>')

def band(y, h, o):
    k = max(1, h / 330)   # taller band, bigger words
    T, W, H = 104, 400, 104 + h
    shape = f"clip-path:polygon(0 0,{W}px 0,{W+T}px {T}px,100% {T}px,100% 100%,0 100%)"
    s = box(0, y-T-10, 1080, H+20, f"background:{A};{shape}") + box(0, y-T, 1080, H, f"background:{B};{shape}")
    mark, word = logo_parts()
    s += f'<img src="{mark}" style="left:40px;top:{y-T+15}px;width:92px"><img src="{word}" style="left:152px;top:{y-T+28}px;width:250px">'
    if o.tag:
        s += f'<div style="right:0;top:{y-68}px;height:60px;line-height:64px;padding:0 34px 0 78px;background:{A};color:{B};clip-path:polygon(60px 0,100% 0,100% 100%,0 100%);font-size:44px;font-weight:800;font-stretch:88%">{esc(o.tag)}</div>'
    if not o.l2: return s + fit(o.l1, y+14, h-28, 150*k, A)
    if o.punch == "2":   # small white set-up line, then the big amber punch line
        a = int(h * .42)
        return s + fit(o.l1, y+14, a-8, 88*k, "#fff") + fit(o.l2, y+a, h-a-16, 140*k, A)
    a = int(h * .54)
    return s + fit(o.l1, y+14, a-10, 128*k, A) + fit(o.l2, y+a, h-a-16, 100*k, "#fff")

def foot(y):   # under Instagram's caption: no information here
    chev = "".join(f'<polygon points="{x},0 {x+110},0 {x-90},200 {x+110},400 {x},400 {x-200},200" fill="{A}" opacity="{q}"/>' for x, q in ((420, .16), (660, .1), (900, .06), (1140, .04)))
    return box(0, y, 1080, 1920-y, f"background:{B}", f"<svg width=1080 height=400>{chev}</svg>")

def ad(o, y=1296, h=240):
    """Blue and white, so it never looks like K Live news."""
    s = box(0, y, 1080, h, "background:linear-gradient(#f8fbff,#e6f0fb);border-top:5px solid #0d47a1;box-sizing:border-box")
    s += box(0, y, 74, h, "background:#0d47a1;display:flex;align-items:center;justify-content:center;color:#fff", '<span style="transform:rotate(-90deg);font-size:34px;font-weight:700">ಜಾಹೀರಾತು</span>')
    im = lambda p, x, w, hh: box(x, y + (h-hh)//2, w, hh, f"background:url({uri(Image.open(p).convert('RGBA'))}) center/contain no-repeat")
    if o.ad_banner: return s + im(o.ad_banner, 74, 1006, h)
    x = 300 if o.ad_image else 104; w = 1050 - x
    if o.ad_phone: s += box(74, y+168, 1006, h-168, "background:#0b2545")
    if o.ad_image: s += box(74, y+5, 212, h-5, "background:#fff") + im(o.ad_image, 84, 192, 212)
    s += fit(o.ad_name, y+14, 84, 66, "#0b2545", x, w, "flex-start") + fit(o.ad_offer, y+100, 58, 40, "#0d47a1", x, w, "flex-start")
    return s + (fit("ಕರೆ ಮಾಡಿ | " + o.ad_phone, y+172, h-172, 52, "#ffb300", x, 936-x, "flex-start") if o.ad_phone else "")

def layout(o, a):
    """-> html, video areas [x, y, w, h]"""
    if o.frame == "two":
        if a: return band(620, 300, o) + foot(1530), [[0, 0, 1080, 640], [0, 910, 1080, 390]]
        return box(0, 1500, 1080, 420, f"background:linear-gradient(transparent,{B})") + band(820, 330, o), [[0, 0, 1080, 840], [0, 1140, 1080, 780]]
    if o.frame == "full":
        if a: return band(960, 320, o) + foot(1286), [[0, 0, 1080, 980]]
        return band(1190, 350, o) + foot(1546), [[0, 0, 1080, 1210]]
    if o.frame == "clip":
        y, t = (540, 230) if a else (700, 330); dy = y + 608; dh = 1296 - dy if a else 230
        s = box(0, 0, 1080, y, f"background:{B}") + band(t, y-t-10, o) + box(0, dy, 1080, dh, f"background:{A}")
        if a or not o.d2: s += fit(o.d1, dy, dh, 72, B)
        else: s += fit(o.d1, dy+16, 100, 72, B) + fit(o.d2, dy+116, 90, 60, B)
        return s + foot(dy + dh), [[0, y, 1080, 608]]
    h = 960 if a else 1130
    s = box(0, 0, 1080, h, f"background:{A};clip-path:polygon(604px 0,618px 0,508px 100%,494px 100%)")
    for x, n in ((0, o.name1), (560, o.name2)):
        if n: s += f'<div style="left:{x}px;top:{h-200}px;height:62px;line-height:66px;padding:0 26px;background:#fff;color:{B};font-size:42px;font-weight:700">{esc(n)}</div>'
    return s + band(h-20, 330, o) + foot(h+316), [[0, 0, 620, h], [500, 0, 580, h]]

CSS = """<meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Anek+Kannada:wdth,wght@75..125,100..800&display=block" rel=stylesheet>
<style>body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:'Anek Kannada','Nirmala UI'}div,img{position:absolute;white-space:nowrap}.fit{font-weight:800;font-stretch:88%;line-height:1.15}</style>"""
JS = """<script>document.fonts.load('800 50px "Anek Kannada"','ಕ').finally(()=>document.querySelectorAll('.fit').forEach(e=>{let s=parseInt(e.style.fontSize);while(e.offsetWidth>+e.dataset.w&&s>10)e.style.fontSize=--s+'px'}))</script>"""

def shot(body, out, w=1080, h=1920, js=JS):
    """HTML -> transparent PNG with headless Chrome. Own profile, so several can run at once."""
    out = pathlib.Path(out).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        f = pathlib.Path(t) / "f.html"; f.write_text(CSS.replace("width:1080px;height:1920px", f"width:{w}px;height:{h}px") + body + js, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", f"--window-size={w},{h}",
            "--virtual-time-budget=8000", f"--user-data-dir={t}/c", f"--screenshot={out}", f.as_uri()], check=True, capture_output=True, timeout=90)
    im = Image.open(out); assert im.size == (w, h), "frame did not render"
    return out

def mark(x, y, w, h):   # K LIVE.NEWS across the picture, so others cannot reuse it
    return box(x, y, w, h, "display:flex;align-items:center;justify-content:center", '<span style="font:900 58px Arial;letter-spacing:3px;color:rgba(255,255,255,.30);text-shadow:0 2px 6px rgba(0,0,0,.35)">K LIVE.NEWS</span>')

FIELDS = "l1 l2 tag d1 d2 name1 name2 ad-name ad-offer ad-phone ad-image ad-banner".split()
def options(frame, **kw):
    o = argparse.Namespace(frame=frame, punch="1", **{n.replace("-", "_"): "" for n in FIELDS})
    for k, v in kw.items(): setattr(o, k, str(v) if v is not None else "")
    return o

def build(o, out):
    """Draws the frame. Returns the video areas [x, y, w, h]."""
    a = bool(o.ad_name or o.ad_banner); body, areas = layout(o, a)
    marks = mark(0, 0, 1080, areas[0][3]) if o.frame == "interview" else "".join(mark(*r) for r in areas)
    im = Image.open(shot(marks + body + (ad(o) + foot(1530) if a else ""), out)).convert("RGBA")
    for x, y, w, h in areas: assert im.getpixel((x + w//2 + 40, y + h//3))[3] < 90, "video area is not clear"
    return areas

def main():
    p = argparse.ArgumentParser(); p.add_argument("frame", choices=["two", "full", "clip", "interview"])
    for n in FIELDS: p.add_argument("--" + n, default="", required=n == "l1")
    p.add_argument("--punch", choices=["1", "2"], default="1", help="which line is the big amber one")
    p.add_argument("--out", required=True); o = p.parse_args()
    print(json.dumps({"png": o.out, "video_areas_x_y_w_h": build(o, o.out)}))

if __name__ == "__main__": main()
