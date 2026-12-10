"""ナレーションの無音(行間・読点の間)を詰める。タイミングも作り直す。
使い方: python3 tighten.py in.wav in_timing.json out.wav out_timing.json [max_gap秒]
"""
import json, sys, wave
import numpy as np

src, tin, dst, tout = sys.argv[1:5]
MAXG = float(sys.argv[5]) if len(sys.argv) > 5 else 0.12
with wave.open(src) as w:
    sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
tm = json.load(open(tin))
win = int(sr * 0.01)
env = np.array([np.abs(x[i:i + win]).max() for i in range(0, len(x), win)])
thr = max(env.max() * 0.03, 200)
loud = env > thr
first = np.argmax(loud); last = len(loud) - np.argmax(loud[::-1])
keep = np.ones(len(env), bool)
i = first
maxg = int(MAXG / 0.01)
while i < last:
    if not loud[i]:
        j = i
        while j < last and not loud[j]:
            j += 1
        if j - i > maxg:
            keep[i + maxg // 2: j - maxg // 2] = False
        i = j
    else:
        i += 1
lead = int(0.4 / 0.01)
keep[:max(first - lead, 0)] = False
# map old time -> new time
cum = np.concatenate([[0], np.cumsum(keep)]) * 0.01
def m(t):
    k = min(int(t / 0.01), len(cum) - 1); return float(cum[k])
y = np.concatenate([x[k * win:(k + 1) * win] for k in range(len(env)) if keep[k]])
tail = int(sr * 2.0)
y = np.concatenate([y[: int(m(tm["lines"][-1]["end"]) * sr) + int(sr * 0.1)], np.zeros(tail, np.float32)])
with wave.open(dst, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.astype(np.int16).tobytes())
lines = [dict(start=round(m(l["start"]), 3), end=round(m(l["end"]), 3), sub=l["sub"]) for l in tm["lines"]]
# keep each line start right before its first loud frame
json.dump(dict(total=round(len(y) / sr, 3), lines=lines), open(tout, "w"), ensure_ascii=False, indent=1)
print(f"{tm['total']:.2f}s -> {len(y)/sr:.2f}s")
