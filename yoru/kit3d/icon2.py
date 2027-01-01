"""先生なしのプロフィール画像の候補。python3 icon2.py → ../chara/icon_D〜G.png"""
import json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = dict(t=.2, xray=1, bloom=.45, heart=1, vessel=1)
S = {"D": dict(B, bg=0x1a2f6a, glow=0x5fa8ff, cam=[0, 1.56, 2.35], look=[0, 1.545, 0], rot=.22),
     "E": dict(B, bg=0x2a50c8, glow=0x5fa8ff, body=0, vessel=0, brain=0, cam=[.036, 1.366, 1.36], look=[.036, 1.360, 0], rot=.15),
     "F": dict(B, bg=0x1a2f6a, glow=0x5fa8ff, cam=[0, 1.40, 1.5], look=[0, 1.33, 0], rot=0)}
json.dump({f"icon_{k}": v for k, v in S.items()}, open("work/t.json", "w")); subprocess.run(["node", "shot.cjs", "work/t.json"])
I = {k: Image.open(f"work/icon_{k}.jpg").crop((0, 420, 1080, 1500)) for k in S}
PK = (255, 79, 140); fp = next(l.split(":")[0] for l in subprocess.run(["fc-list"], capture_output=True, text=True).stdout.split("\n") if "NotoSansCJK-Black" in l)
def font(px):
    return ImageFont.truetype(fp, px, index=0)
# E: ♂ の輪の中に心臓
im = I["E"].resize((2160, 2160), 3); d = ImageDraw.Draw(im); cx, cy, r, w = 1000, 1180, 560, 120
q = math.sqrt(.5); a, b = (cx+r*q, cy-r*q), (1740, 440)
d.ellipse((cx-r-w/2, cy-r-w/2, cx+r+w/2, cy+r+w/2), outline="white", width=w)
d.line((a[0]-10, a[1]+10, *b), fill="white", width=w); d.line((b[0]-370, b[1], b[0]+w/2, b[1]), fill="white", width=w); d.line((b[0], b[1]-w/2, b[0], b[1]+370), fill="white", width=w)
for x, y in ((b[0]-370, b[1]), (b[0], b[1]+370)): d.ellipse((x-w/2, y-w/2, x+w/2, y+w/2), fill="white")
I["E"] = im.resize((1080, 1080), 3)
# F: 透ける体に文字 / G: 文字だけ
im = Image.blend(I["F"], Image.new("RGB", (1080, 1080), (6, 10, 40)), .45); d = ImageDraw.Draw(im)
d.text((540, 385), "男の", font=font(250), fill="white", anchor="mm", stroke_width=26, stroke_fill=(6, 8, 30)); d.text((540, 665), "保健室", font=font(270), fill=PK, anchor="mm", stroke_width=26, stroke_fill=(6, 8, 30)); I["F"] = im
im = Image.new("RGB", (1080, 1080), PK); d = ImageDraw.Draw(im)
d.text((540, 380), "男の", font=font(260), fill="white", anchor="mm"); d.text((540, 675), "保健室", font=font(285), fill=(16, 20, 60), anchor="mm"); I["G"] = im
sh = Image.new("RGB", (1880, 700), "white")
for i, (k, im) in enumerate(I.items()):
    im.save(f"../chara/icon_{k}.png")
    ImageDraw.Draw(sh).text((i*470+45, 12), k, font=font(44), fill=(20, 20, 30))
    for s, y in ((420, 60), (110, 535)):
        m = Image.new("L", (s*4, s*4)); ImageDraw.Draw(m).ellipse((0, 0, s*4, s*4), fill=255); sh.paste(im.resize((s, s), 3), (i*470+235-s//2, y), m.resize((s, s), 3))
sh.save("work/icon_candidates2.png")
