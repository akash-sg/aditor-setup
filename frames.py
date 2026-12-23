"""K Live reel frames. Makes a transparent 1080x1920 PNG that goes over the video, and prints
where each video goes plus a ready FFmpeg filter. Run it once per headline, from the Aditor folder:

  python frames.py two  --l1 "..." --l2 "..." --tag "ಸಾಗರ" --out jobs/x/beat1.png
  python frames.py full|clip|interview ...      (add an ad: --ad-name --ad-offer --ad-phone --ad-image, or --ad-banner)
"""
import argparse, base64, html, io, json, pathlib, subprocess, sys, tempfile
from PIL import Image
HERE = pathlib.Path(__file__).parent.resolve()
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
A, B = "#f6b012", "#0a0a0a"
esc = html.escape

def uri(im):
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def logo_parts():
    """K mark and Kannada name, cut out of the black square logo."""
    sq, frame = HERE / "brand/logo-square.png", HERE / "brand/reel-frame.png"
    if sq.exists(): im = Image.open(sq)
    elif frame.exists() and Image.open(frame).size == (1080, 1920): im = Image.open(frame).crop((815, 50, 1002, 238))
    else: sys.exit("Logo missing: save the black square K Live logo, cropped to the square, as brand/logo-square.png")
    im = Image.new("RGBA", im.size, "black") if im.mode == "P" else im
    base = Image.new("RGBA", im.size, "black"); base.alpha_composite(im.convert("RGBA"))
    g = base.convert("L"); w, h = g.size; out = []
    for l, t, r, b in ((.27, .12, .735, .585), (.075, .645, .925, .885)):
        m = g.crop((int(l*w), int(t*h), int(r*w), int(b*h))).point(lambda v: max(0, min(255, int((v - 25) * 1.45))))
        p = Image.new("RGBA", m.size, (232, 208, 178)); p.putalpha(m); out.append(uri(p))
    return out

def box(x, y, w, h, css="", inner=""): return f'<div style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{css}">{inner}</div>'
def fit(t, y, h, size, color, x=45, w=990, align="center"):
    return box(x, y, w, h, f"display:flex;align-items:center;justify-content:{align}", f'<span class=fit data-w={w} style="font-size:{size}px;color:{color}">{esc(t)}</span>')

def band(y, h, o):
    T, W, H = 104, 400, 104 + h
    shape = f"clip-path:polygon(0 0,{W}px 0,{W+T}px {T}px,100% {T}px,100% 100%,0 100%)"
    s = box(0, y-T-10, 1080, H+20, f"background:{A};{shape}") + box(0, y-T, 1080, H, f"background:{B};{shape}")
    mark, word = logo_parts()
    s += f'<img src="{mark}" style="left:40px;top:{y-T+14}px;width:96px"><img src="{word}" style="left:152px;top:{y-T+22}px;height:76px">'
    if o.tag:
        s += f'<div style="right:0;top:{y-68}px;height:60px;line-height:64px;padding:0 34px 0 78px;background:{A};color:{B};clip-path:polygon(60px 0,100% 0,100% 100%,0 100%);font-size:44px;font-weight:800;font-stretch:88%">{esc(o.tag)}</div>'
    if not o.l2: return s + fit(o.l1, y+14, h-28, 150, A)
    if o.punch == "2":   # small white set-up line, then the big amber punch line
        a = int(h * .42)
        return s + fit(o.l1, y+14, a-8, 88, "#fff") + fit(o.l2, y+a, h-a-16, 140, A)
    a = int(h * .54)
    return s + fit(o.l1, y+14, a-10, 128, A) + fit(o.l2, y+a, h-a-16, 100, "#fff")

def foot(y):   # under Instagram's caption: no information here
    chev = "".join(f'<polygon points="{x},0 {x+110},0 {x-90},200 {x+110},400 {x},400 {x-200},200" fill="{A}" opacity="{q}"/>' for x, q in ((420, .16), (660, .1), (900, .06), (1140, .04)))
    return box(0, y, 1080, 1920-y, f"background:{B}", f"<svg width=1080 height=400>{chev}</svg>")

def ad(o, y=1296, h=240):
    s = box(0, y, 1080, h, "background:#fff") + box(0, y, 74, h, "background:#d9d9d9;display:flex;align-items:center;justify-content:center;color:#222", '<span style="transform:rotate(-90deg);font-size:34px;font-weight:700">ಜಾಹೀರಾತು</span>')
    im = lambda p, x, w, hh: box(x, y + (h-hh)//2, w, hh, f"background:url({uri(Image.open(p).convert('RGBA'))}) center/contain no-repeat")
    if o.ad_banner: return s + im(o.ad_banner, 74, 1006, h)
    x = 316 if o.ad_image else 104
    if o.ad_image: s += im(o.ad_image, 98, 192, 192)
    return s + fit(o.ad_name or "", y+22, 84, 72, "#111", x, 936-x, "flex-start") + fit(o.ad_offer or "", y+104, 54, 42, "#333", x, 936-x, "flex-start") + fit(o.ad_phone or "", y+158, 64, 56, "#111", x, 936-x, "flex-start")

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

def main():
    p = argparse.ArgumentParser(); p.add_argument("frame", choices=["two", "full", "clip", "interview"])
    p.add_argument("--l1", required=True)
    for n in "l2 tag d1 d2 name1 name2 ad-name ad-offer ad-phone ad-image ad-banner".split(): p.add_argument("--" + n, default="")
    p.add_argument("--punch", choices=["1", "2"], default="1", help="which line is the big amber one")
    p.add_argument("--out", required=True); o = p.parse_args()
    a = bool(o.ad_name or o.ad_banner); out = pathlib.Path(o.out).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    body, areas = layout(o, a); body += ad(o) + foot(1530) if a else ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:   # own profile, so several can run at once
        f = pathlib.Path(t) / "f.html"; f.write_text(CSS + body + JS, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", "--window-size=1080,1920",
            "--virtual-time-budget=8000", f"--user-data-dir={t}/c", f"--screenshot={out}", f.as_uri()], check=True, capture_output=True, timeout=60)
    im = Image.open(out); assert im.size == (1080, 1920) and im.mode == "RGBA", "frame did not render"
    for x, y, w, h in areas: assert im.getpixel((x + w//2 + 40, y + h//3))[3] == 0, "video area is not clear"
    # inputs: 0 = video 1, 1 = video 2 (two / interview only), last = this PNG
    n = len(areas); c = ["color=c=0x0a0a0a:s=1080x1920:r=25[b0]"]
    for i, (x, y, w, h) in enumerate(areas):
        cut = f",format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(gte(X,110-110*Y/H),255,0)'" if o.frame == "interview" and i else ""
        c += [f"[{i}:v]fps=25,setpts=PTS-STARTPTS,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}{cut}[v{i}]", f"[b{i}][v{i}]overlay={x}:{y}:shortest=1[b{i+1}]"]
    c.append(f"[b{n}][{n}:v]overlay=0:0,format=yuv420p[out]")
    print(json.dumps({"png": str(out), "video_areas_x_y_w_h": areas, "filter_complex": ";".join(c)}, ensure_ascii=True, indent=1))

if __name__ == "__main__": main()
