"""夜の保健体育 レンダラー。
使い方:
  python3 yoru.py video  yoru02 work/yoru02_timing.json work/yoru02_video.mp4
  python3 yoru.py stills yoru02 work/yoru02_timing.json 3.0 9.5 ...
  python3 yoru.py thumb  yoru02 work/yoru02_timing.json work/yoru02_thumb.png
場面は scenes.py の SCENES[エピソードID] に書く。
"""
import json, math, os, re, subprocess, sys
import cairo
from base import (W, H, FPS, BG, WHITE, GRAY, DARK, PINK, RED, FONT, clamp, prog, ease_out,
                  ease_io, back_out, lerp, rrect, text)

TOK = re.compile(r"(\d[\d.,万千〜%]*(?:cm|人|%|歳|年|時間|割|種類)?)")


class Beat:
    def __init__(self, tm):
        self.L = tm["lines"]; self.dur = tm["total"]

    def S(self, i): return self.L[i]["start"]
    def E(self, i): return self.L[i]["end"]


def labels(ctx, t, top_label, bottom_label, top_gray=True):
    for top, lab in ((True, top_label), (False, bottom_label)):
        oy = 0 if top else 960
        la = ease_out(prog(t, 0.05 if top else 0.25, 0.5 if top else 0.7))
        ly = oy + (150 if top else 190)
        ext = text(ctx, lab, W / 2, ly - (1 - la) * 30, 76, GRAY if (top and top_gray) else WHITE, la)
        if not top:
            ctx.set_source_rgba(*PINK, la)
            ctx.rectangle(W / 2 - ext.width / 2 * la, ly + 22, ext.width * la, 9); ctx.fill()


def subtitle(ctx, t, b, cy=960):
    L = b.L; cur = None
    for i, l in enumerate(L):
        nxt = L[i + 1]["start"] if i + 1 < len(L) else b.dur
        if l["start"] - 0.05 <= t < min(nxt - 0.02, l["end"] + 0.6):
            cur = l
    if not cur:
        return
    a = ease_out(prog(t, cur["start"] - 0.05, cur["start"] + 0.12))
    rows = cur["sub"].split("\n")
    fs, lh = 52, 70
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(fs)
    widths = [ctx.text_extents(r).x_advance for r in rows]
    if max(widths) > W - 110:
        fs = fs * (W - 110) / max(widths); ctx.set_font_size(fs)
        widths = [ctx.text_extents(r).x_advance for r in rows]
    bw = max(widths) + 70; bh = lh * len(rows) + 34
    y0 = cy - bh / 2
    ctx.set_source_rgba(0, 0, 0, 0.92 * a)
    rrect(ctx, W / 2 - bw / 2, y0, bw, bh, 22); ctx.fill()
    ctx.set_source_rgba(*PINK, a); ctx.set_line_width(4)
    rrect(ctx, W / 2 - bw / 2, y0, bw, bh, 22); ctx.stroke()
    for k, (r, wdt) in enumerate(zip(rows, widths)):
        x = W / 2 - wdt / 2
        y = y0 + 17 + lh * k + lh * 0.5 + fs * 0.36
        for seg in TOK.split(r):
            if not seg:
                continue
            ctx.set_source_rgba(*(PINK if TOK.fullmatch(seg) else WHITE), a)
            ctx.move_to(x, y); ctx.show_text(seg)
            x += ctx.text_extents(seg).x_advance


def doctor_frame(scene, t, b, subs=True):
    """新形式(2027-01 リブランド): 上=説明(臓器・数字)、左下=医師キャラ常駐、字幕は y≈1150。"""
    from doctor import doctor, blink_at
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    scene["draw"](ctx, t, b)
    # 今の行の表情
    expr = "normal"
    for i, l in enumerate(b.L):
        if l["start"] - 0.1 <= t: expr = b.expr[i]
    fi = int(t * FPS)
    m = b.env[fi] if b.env and fi < len(b.env) else 0.0
    bob = math.sin(t * 2 * math.pi / 2.4) * 6 - (8 if m > 0 else 0)
    app = back_out(prog(t, 0.0, 0.45))
    doctor(ctx, 270, H + 30 + (1 - app) * 400, 0.7, scene.get("variant", "A"), expr, m, blink_at(t), bob)
    if subs:
        subtitle(ctx, t, b, cy=1150)
        ea = ease_out(prog(t, b.E(len(b.L) - 1) + 0.3, b.E(len(b.L) - 1) + 0.8))
        if ea > 0:
            text(ctx, scene.get("cta", "保存して見返してね"), 770, 1800, 44, WHITE, ea)
        fo = prog(t, b.dur - 0.4, b.dur)
        if fo > 0:
            ctx.set_source_rgba(0, 0, 0, fo); ctx.paint()
    return surf


def frame(scene, t, b, subs=True):
    if scene.get("layout") == "doctor":
        return doctor_frame(scene, t, b, subs)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    da = ease_out(prog(t, 0.0, 0.4))
    ctx.set_source_rgba(*DARK, 1)
    ctx.rectangle(W / 2 - W / 2 * da, 958, W * da, 4); ctx.fill()
    labels(ctx, t, *scene["labels"])
    scene["draw"](ctx, t, b)
    if subs:
        subtitle(ctx, t, b)
        ea = ease_out(prog(t, b.E(len(b.L) - 1) + 0.3, b.E(len(b.L) - 1) + 0.8))
        if ea > 0:
            text(ctx, "詳しくはキャプションへ ↓", W / 2, 1870, 40, GRAY, ea, bold=False)
        fo = prog(t, b.dur - 0.4, b.dur)
        if fo > 0:
            ctx.set_source_rgba(0, 0, 0, fo); ctx.paint()
    return surf


def thumb(scene, ep, b, out):
    tt = scene.get("thumb_t", lambda b: b.E(4))
    surf = frame(scene, tt(b) if callable(tt) else tt, b, subs=False)
    ctx = cairo.Context(surf)
    ctx.set_source_rgba(0, 0, 0, 0.86)
    ctx.rectangle(0, 250, W, 420); ctx.fill()
    l1, l2 = ep["cover"]

    def fit(s, size):
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
        w = ctx.text_extents(s).x_advance
        return size * min(1, (W - 100) / w)
    text(ctx, l1, W / 2, 420, fit(l1, 96), WHITE)
    text(ctx, l2, W / 2, 575, fit(l2, 118), PINK)
    surf.write_to_png(out)


def render(scene, b, out):
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(b.dur * FPS)):
        p.stdin.write(bytes(frame(scene, i / FPS, b).get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)


if __name__ == "__main__":
    from scenes import SCENES
    mode, epid, tmf = sys.argv[1:4]
    b = Beat(json.load(open(tmf)))
    scene = SCENES[epid]
    ep = json.load(open(f"episodes/{epid}.json"))
    b.expr = [l.get("expr", "normal") for l in ep["lines"]]
    b.env = None
    if scene.get("layout") == "doctor":
        from lipsync import envelope
        wav = tmf.replace("_timing", "_voice").replace(".json", ".wav")
        if os.path.exists(wav):
            b.env = envelope(wav, FPS)
    if mode == "stills":
        for t in map(float, sys.argv[4:]):
            frame(scene, t, b).write_to_png(f"work/{epid}_{t:05.1f}.png")
    elif mode == "thumb":
        thumb(scene, ep, b, sys.argv[4])
    else:
        render(scene, b, sys.argv[4])
