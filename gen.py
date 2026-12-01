import json, sys, base64, pathlib
from playwright.sync_api import sync_playwright
FD = "/mnt/skills/examples/canvas-design/canvas-fonts/"
def f64(n): return "data:font/ttf;base64," + base64.b64encode(open(FD + n, "rb").read()).decode()
FONTS = f"""@font-face{{font-family:G;src:url({f64('BricolageGrotesque-Bold.ttf')})}}
@font-face{{font-family:R;src:url({f64('BricolageGrotesque-Regular.ttf')})}}
@font-face{{font-family:S;src:url({f64('InstrumentSerif-Italic.ttf')})}}"""
TH = {  # fond, texte, accent, halo
 "sombre": ("#17111B", "#FBF3E8", "#EE9CAB", "#EE9CAB"),
 "nuit":   ("#1B1530", "#FBF3E8", "#B9A3D9", "#B9A3D9"),
 "creme":  ("#F3E7D8", "#2A1E2E", "#C4603F", "#E8B79F"),
 "rose":   ("#EE9CAB", "#2A1E2E", "#6E46A8", "#F7C9D2"),
 "lilas":  ("#E6DCF4", "#2A1E2E", "#6E46A8", "#F2C6D8"),
}
SZ = {"pin": (1000, 1500), "post": (1080, 1350), "story": (1080, 1920)}
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def html(sp):
    W, H = SZ[sp["fmt"]]; bg, fg, ac, halo = TH[sp["th"]]
    big = sp.get("big", 112 if sp["fmt"] != "pin" else 104)
    parts = []
    if sp.get("n"): parts.append(f'<div class="n">{esc(sp["n"])}</div>')
    if sp.get("k"): parts.append(f'<div class="k">{esc(sp["k"])}</div>')
    t = "".join(f"<div>{esc(x)}</div>" for x in sp.get("l", []))
    if sp.get("i"): t += f'<div class="i">{esc(sp["i"])}</div>'
    if t: parts.append(f'<div class="t">{t}</div>')
    if sp.get("items"):
        parts.append('<ol>' + "".join(f'<li><b>{j+1}</b><span>{esc(x)}</span></li>' for j, x in enumerate(sp["items"])) + '</ol>')
    if sp.get("s"): parts.append(f'<div class="s">{esc(sp["s"])}</div>')
    pad = 80 if W > 1000 else 70
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:{bg};color:{fg};position:relative;font-family:R}}
.halo{{position:absolute;width:{W}px;height:{W}px;right:-{W*0.25}px;bottom:-{W*0.15}px;border-radius:50%;background:radial-gradient(circle,{halo} 0%,transparent 65%);opacity:.55}}
.box{{position:absolute;left:{pad}px;right:{pad}px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.k{{font-size:30px;letter-spacing:6px;text-transform:uppercase;opacity:.75}}
.n{{font-family:G;font-size:44px;color:{ac}}}
.t{{font-family:G;font-size:{big}px;line-height:1.02;letter-spacing:-2px}}
.i{{font-family:S;font-weight:400;color:{ac};font-size:1.12em;letter-spacing:-1px;line-height:1.0}}
.s{{font-size:42px;line-height:1.35;opacity:.85}}
ol{{list-style:none;display:flex;flex-direction:column;gap:26px}}
li{{display:flex;gap:26px;font-size:44px;line-height:1.3}} li b{{font-family:G;color:{ac};min-width:40px}}
.h{{position:absolute;left:{pad}px;bottom:{70 if sp['fmt']!='story' else 260}px;font-size:30px;opacity:.75}}
.p{{position:absolute;right:{pad}px;top:60px;font-size:28px;opacity:.6}}
</style></head><body><div class="halo"></div><div class="box">{''.join(parts)}</div>
<div class="h">@jerecommence.encore</div>{f'<div class="p">{esc(sp["page"])}</div>' if sp.get("page") else ''}</body></html>"""
specs = json.load(open(sys.argv[1], encoding="utf-8")); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for sp in specs:
        W, H = SZ[sp["fmt"]]; pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(html(sp)); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
        # rétrécit le titre s'il déborde
        for _ in range(12):
            over = pg.evaluate("(()=>{const b=document.querySelector('.box');const h=[...b.children].reduce((a,c)=>a+c.offsetHeight+34,0);return h>b.clientHeight-220||[...document.querySelectorAll('.t div')].some(d=>d.scrollWidth>d.clientWidth+2)})()")
            if not over: break
            pg.evaluate("(()=>{const t=document.querySelector('.t');if(t)t.style.fontSize=(parseFloat(getComputedStyle(t).fontSize)*0.92)+'px'})()")
        pg.screenshot(path=str(out / f"{sp['name']}.jpg"), type="jpeg", quality=92); pg.close()
        print(sp["name"])
    b.close()
