"""見本の場面構成。python3 demo3d.py stills 1 5 9 … / python3 demo3d.py video"""
import json, math, subprocess, sys
sys.path.insert(0, "../kit")
from lipsync import envelope
ID, FPS = "demo3d", 30
ep = json.load(open(f"episodes/{ID}.json")); tm = json.load(open(f"work/{ID}_timing_t.json")); env = envelope(f"work/{ID}_voice_t.wav", FPS)
L, DUR = tm["lines"], tm["total"]
# 字幕: (文字, 読みの長さの目安)
CAP = [[("夜の元気が落ちた", 11), ("それ、{年のせい}だと", 10), ("思ってない？", 6)],
       [("心臓の病気の男性", 12), ("{300人}を調べた研究", 17)],
       [("夜の不調もあった人の", 12), ("{67%}が", 11), ("心臓の症状より", 10), ("{先}だった", 6)],
       [("血管の不調が", 8), ("先に{サイン}として", 9), ("出ている可能性", 11)],
       [("続くなら", 5), ("{年のせい}にせず", 9), ("{病院}で相談を", 11)]]
cl = lambda x: max(0., min(1., x))
P = lambda t, a, b: cl((t-a)/(b-a)); io = lambda x: x*x*(3-2*x); out = lambda x: 1-(1-x)**3
back = lambda x: 1+2.7*(x-1)**3+1.7*(x-1)**2
def mix(a, b, k): return [x+(y-x)*k for x, y in zip(a, b)]
def col(a, b, k): return sum(int(((a >> s & 255)*(1-k)+(b >> s & 255)*k)) << s for s in (16, 8, 0))
# カメラの鍵: (時刻, 位置, 見る点, 体の向き)
KEY = [(0, (0, 1.42, 3.5), (0, 1.14, 0), -.45), (L[0]["end"], (0, 1.38, 2.9), (0, 1.16, 0), .05),
       (L[1]["start"]+.55, (.03, 1.42, 1.12), (.02, 1.25, 0), .10), (L[1]["end"], (.05, 1.40, .98), (.02, 1.25, 0), .32),
       (L[2]["start"]+.6, (0, 1.40, 2.75), (0, 1.14, 0), .22), (L[2]["end"], (0, 1.38, 2.5), (0, 1.15, 0), -.15),
       (L[3]["start"]+.6, (-.1, 1.02, 1.55), (-.03, .96, 0), -.28), (L[3]["end"], (.1, 1.10, 1.45), (0, .98, 0), .15),
       (L[4]["start"]+.7, (0, 1.40, 3.0), (0, 1.14, 0), .0), (DUR, (0, 1.38, 3.3), (0, 1.14, 0), .35)]
def state(t):
    i = max([0]+[j for j, l in enumerate(L) if t >= l["start"]-.02]); l = L[i]
    for a, b in zip(KEY, KEY[1:]):
        if a[0] <= t <= b[0]: break
    k = io(P(t, a[0], b[0])); f = min(int(t*FPS), len(env)-1); bl = (t+1.9) % 3.3
    red = io(P(t, L[3]["start"], L[3]["start"]+.8))*(1-io(P(t, L[4]["start"], L[4]["start"]+.8)))
    ok = io(P(t, L[4]["start"], L[4]["start"]+.8))
    s = dict(t=t, xray=1, cam=mix(a[1], b[1], k), look=mix(a[2], b[2], k), rot=a[3]+(b[3]-a[3])*k,
             bg=col(col(0x1a2f6a, 0x5a1230, red), 0x12505a, ok), glow=col(col(0x5fa8ff, 0xff7a6a, red), 0x58e0d0, ok), clog=red, vessel=1+.35*red, heart=1.3 if i == 1 else 1, bloom=.45)
    mouth = (env[f]+env[max(0, f-1)])/2 if t < L[-1]["end"]+.05 else 0
    s["doc"] = dict(box=[-20, 1150, 640, 770], mouth=mouth, expr=ep["lines"][i]["expr"], blink=1-abs(bl/.07-1) if bl < .14 else 0,
                    point=io(P(t, L[1]["start"]+.3, L[1]["start"]+.7))*(1-io(P(t, L[2]["end"]-.3, L[2]["end"]+.1)))+io(P(t, L[4]["start"]+.9, L[4]["start"]+1.3))*(1-io(P(t, L[4]["end"], L[4]["end"]+.5))),
                    lookX=.6 if i in (1, 2) else 0, hy=.10*math.sin(t*1.1)+(.12 if i in (1, 2) else 0), hz=.05*math.sin(t*.9)+(.06 if i == 0 else 0), hx=.03*math.sin(t*1.7), by=.05*math.sin(t*.8))
    T = []
    hook = out(P(t, 0, .2))*(1-P(t, L[1]["start"]-.15, L[1]["start"]+.05)) if t > 0 else 1
    if hook > 0: T += [dict(s="夜の元気が落ちた", y=230, px=104, a=hook, k=.92+.08*hook), dict(s="{年のせい？}", y=375, px=150, a=hook, k=.92+.08*hook)]
    c, tot = l["start"], sum(w for _, w in CAP[i])
    for txt, w in CAP[i]:
        d = (l["end"]-l["start"])*w/tot
        if not (i == 0 and txt == CAP[0][0][0]) and c <= t < c+d+(.35 if (txt, w) == CAP[i][-1] and i == len(L)-1 else 0): T.append(dict(s=txt, y=1120, px=88, a=1, k=.86+.14*back(P(t, c, c+.14))))
        c += d
    if i == 2 or (i == 3 and t < L[3]["start"]+.3):
        a0 = L[2]["start"]+.2; av = out(P(t, a0, a0+.3))*(1-P(t, L[3]["start"]-.05, L[3]["start"]+.2)); v = out(P(t, L[2]["start"]+1.0, L[2]["start"]+2.0))*.67
        s["ring"] = dict(x=800, y=330, r=165, v=v, a=av, num=f"{{{round(v*100)}%}}", label="心臓より先に不調")
    e = P(t, L[-1]["end"]+.2, L[-1]["end"]+.5)
    if e > 0: T += [dict(s="保存して", y=1480, x=800, px=72, a=e, max=520), dict(s="{見返してね}", y=1580, x=800, px=72, a=e, max=520)]
    if 1 <= i <= 2: s["src"] = "出典: Montorsi et al. 2003 Eur Urol"
    s["fade"] = P(t, DUR-.3, DUR); s["text"] = T
    return s
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        json.dump({f"s{j}": state(float(t)) for j, t in enumerate(sys.argv[2:])}, open("work/t.json", "w")); subprocess.run(["node", "shot.cjs", "work/t.json"])
    else:
        json.dump([state(i/FPS) for i in range(int(DUR*FPS))], open("work/frames.json", "w"))
        subprocess.run(["node", "render.cjs", "work/frames.json", f"work/{ID}_video.mp4"], check=True)
        subprocess.run([sys.executable, "../kit/mix.py", f"work/{ID}_video.mp4", f"work/{ID}_voice_t.wav", f"work/{ID}_final.mp4"], check=True)
