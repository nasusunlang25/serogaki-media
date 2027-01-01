"""プロフィール画像の候補(1080x1080)。python3 icon.py → ../chara/icon_*.png"""
import json, subprocess
from PIL import Image, ImageDraw
def st(bg, glow, expr, mouth=0, man=False, box=(-165, 385, 1400, 1400), **d):
    far = dict(cam=[0, 1.45, 1.55], look=[0, 1.30, 0], rot=.2) if man else dict(cam=[0, 0, 9], look=[0, 0, 0], crowd=[dict(x=90, c=0)])
    return dict(t=.2, xray=1, bg=bg, glow=glow, bloom=.45, heart=1, vessel=1, doc=dict(box=list(box), mouth=mouth, expr=expr, blink=0, point=0, hz=.05, **d), **far)
S = {"A": st(0x2a55d0, 0x5fa8ff, "smile"), "B": st(0xe0356f, 0xff7ab0, "smile", .55), "C": st(0x1a2f6a, 0x5fa8ff, "serious", man=True)}
json.dump({f"icon_{k}": v for k, v in S.items()}, open("work/t.json", "w")); subprocess.run(["node", "shot.cjs", "work/t.json"])
sh = Image.new("RGB", (1500, 760), "white")
for i, k in enumerate(S):
    im = Image.open(f"work/icon_{k}.jpg").crop((0, 400, 1080, 1480)); im.save(f"../chara/icon_{k}.png")
    for s, y in ((440, 40), (110, 560)):
        m = Image.new("L", (s*4, s*4)); ImageDraw.Draw(m).ellipse((0, 0, s*4, s*4), fill=255); sh.paste(im.resize((s, s), 3), (i*500+250-s//2, y), m.resize((s, s), 3))
sh.save("work/icons.png")
