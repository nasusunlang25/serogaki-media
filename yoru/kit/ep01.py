"""1本目(平均サイズ)だけは専用の場面(render01.py)。人物をフラットイラストに差し替えて書き出す。
使い方: python3 ep01.py video work/yoru01_timing.json work/yoru01_video.mp4
        python3 ep01.py thumb  work/yoru01_timing.json work/yoru01_thumb.png
        python3 ep01.py stills work/yoru01_timing.json 3 12
"""
import sys
sys.argv_orig = list(sys.argv)
mode, tm = sys.argv[1], sys.argv[2]
sys.argv = ["render01.py", "x", tm]
import base, render01
from figure2 import person2
from scenes import SHIRT_TOP, SHIRT_BOT


def flat(ctx, cx, ground, pose, scale=1.0, alpha=1.0, color=None):
    shirt = SHIRT_TOP if ground < 960 else SHIRT_BOT
    person2(ctx, cx, ground, pose, scale=scale, style="D", shirt=shirt)


render01.stick = flat
base.stick = flat
import cairo
if mode == "video":
    render01.render_noaudio(sys.argv_orig[3])
elif mode == "stills":
    for t in map(float, sys.argv_orig[3:]):
        render01.frame(t).write_to_png(f"work/yoru01_{t:05.1f}.png")
else:
    base.thumb(sys.argv_orig[3])
