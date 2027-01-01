import sys, cairo
sys.path.insert(0, '.')
from doctor import doctor
from base import text, PINK, WHITE
EX = [("normal","通常"),("surprised","驚き"),("serious","真剣"),("smile","笑い"),("troubled","困り")]
NAMES = {"A":"A 黒髪メガネ","B":"B 銀髪ひげ","C":"C ちびキャラ"}
def surf(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.set_source_rgb(0,0,0); c.paint(); return s,c
# 比較
s,c=surf(1920,1080)
for i,v in enumerate("ABC"):
    doctor(c, 320+i*640, 960, 0.95 if v!="C" else 0.95, v, "normal")
    text(c, NAMES[v], 320+i*640, 1030, 52, WHITE)
s.write_to_png("../chara/compare.png")
for v in "ABC":
    s,c=surf(1080,1920)
    doctor(c, 540, 1020, 1.05, v, "normal", mouth_open=0.0)
    text(c, NAMES[v], 540, 90, 64, PINK)
    for j,(e,lab) in enumerate(EX):
        x=110+j*215
        c.save(); c.rectangle(x-105,1080,210,520); c.clip()
        doctor(c, x, 1750 if v!="C" else 1700, 0.42, v, e, mouth_open=0.0)
        c.restore()
        text(c, lab, x, 1640, 40, WHITE)
    # 口パク
    for j,m in enumerate((0.0,0.5,1.0)):
        x=240+j*300
        c.save(); c.rectangle(x-140,1690,280,230); c.clip()
        doctor(c, x, 2150 if v!="C" else 2080, 0.45, v, "normal", mouth_open=m)
        c.restore()
    s.write_to_png(f"../chara/sheet_{v}.png")
