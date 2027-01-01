"""3Dの回の共通部品。各回は yoruXX.py で Ep(...) を作り、look(t, e, s, T) に見せ方を書く。
python3 yoruXX.py voice | stills 秒… | thumb | video   (README参照)"""
import json, math, os, subprocess, sys
from pathlib import Path
KIT = Path(__file__).parent; sys.path.insert(0, str(KIT/"../kit"))
FPS = 30
cl = lambda x: max(0., min(1., x))
P = lambda t, a, b: cl((t-a)/(b-a)); io = lambda x: x*x*(3-2*x); out = lambda x: 1-(1-x)**3
back = lambda x: 1+2.7*(x-1)**3+1.7*(x-1)**2
mix = lambda a, b, k: [x+(y-x)*k for x, y in zip(a, b)]
def col(a, b, k): return sum(int((a >> s & 255)*(1-k)+(b >> s & 255)*k) << s for s in (16, 8, 0))
TONE = dict(blue=(0x1a2f6a, 0x5fa8ff), red=(0x5a1230, 0xff7a6a), green=(0x12505a, 0x58e0d0))


class Ep:
    """cap: 行ごとの字幕 [(文字, 読みの長さの目安), …] / tone: 行ごとの色 / keys(e): カメラ [(時刻, 位置, 見る点, 向き), …]
    hook: 冒頭の大きい文字 [(文字, y, 大きさ), …] / point: 先生が指す行 / cover: 表紙の文字"""
    def __init__(s, id, cap, tone, keys, hook, look, point=(), src={}, cover=(), cover_expr="troubled", cta=("保存して", "{見返してね}")):
        s.__dict__.update(id=id, cap=cap, tone=tone, hook=hook, look=look, point=point, src=src, cover=cover, cover_expr=cover_expr, cta=cta, keysf=keys)
        s.ep = json.load(open(f"episodes/{id}.json"))
    def load(s):
        from lipsync import envelope
        tm = json.load(open(f"work/{s.id}_timing_t.json")); s.L, s.dur = tm["lines"], tm["total"]; s.env = envelope(f"work/{s.id}_voice_t.wav", FPS); s.keys = s.keysf(s)
    S = lambda s, i: s.L[i]["start"]
    E = lambda s, i: s.L[i]["end"]
    def on(s, t, i, j=None, d=.3):
        """i行目から j行目の終わりまで表示する時の濃さ"""
        j = i if j is None else j; return out(P(t, s.S(i)+.1, s.S(i)+.1+d))*(1-P(t, s.E(j)-.05, s.E(j)+.15))
    def cap_at(s, i, n):
        """i行目の字幕 n個目が出る時刻"""
        w = [q for _, q in s.cap[i]]; return s.S(i)+(s.E(i)-s.S(i))*sum(w[:n])/sum(w)
    def state(s, t):
        L = s.L; i = max([0]+[j for j, l in enumerate(L) if t >= l["start"]-.02]); l = L[i]; last = len(L)-1
        for a, b in zip(s.keys, s.keys[1:]):
            if a[0] <= t <= b[0]: break
        k = io(P(t, a[0], b[0])); f = min(int(t*FPS), len(s.env)-1); bl = (t+1.9) % 3.3
        k2 = io(P(t, l["start"], l["start"]+.7)); c0, c1 = TONE[s.tone[max(0, i-1)]], TONE[s.tone[i]]
        r = (s.tone[max(0, i-1)] == "red")*(1-k2)+(s.tone[i] == "red")*k2
        st = dict(t=t, xray=1, cam=mix(a[1], b[1], k), look=mix(a[2], b[2], k), rot=a[3]+(b[3]-a[3])*k, bg=col(c0[0], c1[0], k2), glow=col(c0[1], c1[1], k2), clog=r, vessel=1+.35*r, heart=1, bloom=.45)
        pt = sum(io(P(t, s.S(q)+.25, s.S(q)+.65))*(1-io(P(t, s.E(q)-.2, s.E(q)+.2))) for q in s.point)
        st["doc"] = dict(box=[-20, 1150, 640, 770], mouth=(s.env[f]+s.env[max(0, f-1)])/2 if t < s.E(last)+.05 else 0, expr=s.ep["lines"][i]["expr"], blink=1-abs(bl/.07-1) if bl < .14 else 0, point=min(1, pt),
                         lookX=.6*min(1, pt), hy=.10*math.sin(t*1.1)+.12*min(1, pt), hz=.05*math.sin(t*.9), hx=.03*math.sin(t*1.7), by=.05*math.sin(t*.8))
        T = []; h = 1-P(t, s.S(1)-.15, s.S(1)+.05)
        if h > 0: T += [dict(s=x, y=y, px=px, a=h, k=.9+.1*back(P(t, 0, .25))) for x, y, px in s.hook]
        for n, (x, w) in enumerate(s.cap[i]):
            c = s.cap_at(i, n); d = s.cap_at(i, n+1)-c
            if x and c <= t < c+d+(.35 if n == len(s.cap[i])-1 and i == last else 0): T.append(dict(s=x, y=1120, px=88, k=.86+.14*back(P(t, c, c+.14))))
        e = P(t, s.E(last)+.2, s.E(last)+.5)
        if e > 0: T += [dict(s=x, x=800, y=1480+100*n, px=72, a=e, max=520) for n, x in enumerate(s.cta)]
        if i in s.src: st["src"] = "出典: "+s.src[i]
        st["fade"] = P(t, s.dur-.3, s.dur); st["text"] = T; s.look(t, s, st, i); return st
    def thumb(s):
        st = dict(t=.35, xray=1, cam=[0, 1.42, 2.3], look=[0, 1.10, 0], rot=.25, bg=0x1a2f6a, glow=0x5fa8ff, bloom=.45, heart=1,
                  doc=dict(box=[90, 830, 900, 1090], mouth=0, expr=s.cover_expr, blink=0, point=0, hz=.06), text=[dict(s=x, y=y, px=px) for x, y, px in s.cover])
        return st
    def main(s):
        m, I, py = sys.argv[1], s.id, sys.executable; r = lambda *a: subprocess.run(list(map(str, a)), check=True)
        if m == "voice":
            os.makedirs("work", exist_ok=True)
            r(py, "../kit/tts_cloud.py", f"episodes/{I}.json", f"work/{I}_voice.wav", f"work/{I}_timing.json"); r(py, "../kit/tighten.py", f"work/{I}_voice.wav", f"work/{I}_timing.json", f"work/{I}_voice_t.wav", f"work/{I}_timing_t.json"); return
        s.load()
        if m == "stills":
            ts = sys.argv[2:]; json.dump({f"{I}_{n}": s.state(float(t)) for n, t in enumerate(ts)}, open("work/t.json", "w")); r("node", "shot.cjs", "work/t.json"); return
        json.dump({f"{I}_thumb": s.thumb()}, open("work/t.json", "w")); r("node", "shot.cjs", "work/t.json")
        r("ffmpeg", "-y", "-loglevel", "error", "-i", f"work/{I}_thumb.jpg", f"../thumbs/{I}_thumb.png")
        if m == "thumb": return
        json.dump([s.state(n/FPS) for n in range(int(s.dur*FPS))], open("work/frames.json", "w"))
        r("node", "render.cjs", "work/frames.json", f"work/{I}_video.mp4", *sys.argv[2:3]); r(py, "../kit/mix.py", f"work/{I}_video.mp4", f"work/{I}_voice_t.wav", f"work/{I}_final.mp4")
        # 表紙を最初の1コマに入れた投稿用
        r("ffmpeg", "-y", "-loglevel", "error", "-i", f"work/{I}_final.mp4", "-loop", 1, "-framerate", 30, "-t", .0333, "-i", f"../thumbs/{I}_thumb.png", "-f", "lavfi", "-t", .0333, "-i", "anullsrc=r=48000:cl=stereo",
          "-filter_complex", "[1:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30[c];[0:v]setsar=1,fps=30[m];[0:a]aformat=channel_layouts=stereo[x];[c][2:a][m][x]concat=n=2:v=1:a=1[v][a]",
          "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", 20, "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"../videos/{I}.mp4")
