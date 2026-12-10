"""Narrated version: beats follow narration timings, subtitles on the divider."""
import json, math, os, re, subprocess, sys
import cairo
from base import (W, H, FPS, BG, WHITE, GRAY, DARK, PINK, RED, FONT, clamp, prog, ease_out,
                    ease_io, back_out, lerp, POSES, mix_pose, stick, text, rrect, icon_video,
                    icon_paper, ruler, RX0, PX)

TM = json.load(open(sys.argv[2]))
L = TM["lines"]
DUR = TM["total"]
S = lambda i: L[i]["start"]
E = lambda i: L[i]["end"]


def panel(ctx, t, top):
    oy = 0 if top else 960
    la = ease_out(prog(t, 0.05 if top else 0.25, 0.5 if top else 0.7))
    lab = "思ってる平均" if top else "本当の平均"
    ly = oy + (150 if top else 190)
    ext = text(ctx, lab, W / 2, ly - (1 - la) * 30, 76, GRAY if top else WHITE, la)
    if not top:
        ctx.set_source_rgba(*PINK, la)
        ctx.rectangle(W / 2 - ext.width / 2 * la, ly + 22, ext.width * la, 9); ctx.fill()

    ix, iy = 700, oy + 330 + (0 if top else 30)
    ik = back_out(prog(t, 0.5 if top else 0.7, 1.0 if top else 1.2))
    if top:
        dim = ease_io(prog(t, S(5) + 0.2, S(5) + 0.8))
        sh = math.sin(t * 40) * 10 * prog(t, S(5) + 0.2, S(5) + 0.5) * (1 - prog(t, S(5) + 0.5, S(5) + 0.9))
        ctx.save(); ctx.translate(sh, 0)
        icon_video(ctx, ix, iy, ik * lerp(1, 0.8, dim), lerp(1, 0.3, dim))
        ctx.restore()
    else:
        pulse = 1 + 0.12 * math.sin(prog(t, S(5) + 0.4, S(5) + 1.2) * math.pi)
        icon_paper(ctx, ix, iy, ik * pulse, 1)

    ry = oy + 560 + (0 if top else 30)
    ra = ease_out(prog(t, 0.3, 0.9))
    if top:
        v = 18.0 * ease_out(prog(t, S(0) + 0.6, E(0)))
        dz = prog(t, S(1) + 0.9, S(1) + 1.5)
        col = tuple(lerp(c, g, dz) for c, g in zip(PINK, (0.35, 0.35, 0.35)))
    else:
        v = 13.1 * ease_out(prog(t, S(2) + 0.3, S(3) + 1.3))
        col = PINK
    ruler(ctx, ry, v, col, 1, ra)
    if v > 0.05:
        num = f"{v:.1f}" if not top else f"{v:.0f}"
        bx = RX0 + v * PX
        g = lerp(1, 0.45, dz) if top else 1
        e = text(ctx, num, bx, ry - 62, 92, (g, g, g), 1)
        text(ctx, "cm", bx + e.width / 2 + 34, ry - 62, 42, (g, g, g), 1)

    fa = back_out(prog(t, 0.3 if top else 0.5, 0.8 if top else 1.0))
    gy = oy + 820 + (0 if top else 40)
    dy = 0
    if top:
        p = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, E(0) - 0.9, E(0) - 0.2)))
        p = mix_pose(p, POSES["deflate"], ease_io(prog(t, S(1) + 1.2, S(1) + 1.9)))
    else:
        p = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, S(1), S(1) + 0.6)))
        p = mix_pose(p, POSES["neutral"], ease_io(prog(t, S(3), S(3) + 0.6)))
        p = mix_pose(p, POSES["proud"], ease_io(prog(t, S(6), S(6) + 0.5)))
        if S(6) + 0.5 < t < DUR - 0.7:
            ph = (t - S(6) - 0.5) % 0.9 / 0.9
            dy = -abs(math.sin(ph * math.pi)) * 46
    if fa > 0:
        ctx.save(); ctx.translate(200, gy); ctx.scale(fa, fa); ctx.translate(-200, -gy)
        stick(ctx, 200, gy + dy, p, scale=0.95)
        ctx.restore()
        if not top:
            wa = prog(t, S(1) + 0.5, S(1) + 0.9) * (1 - prog(t, S(3), S(3) + 0.4))
            if wa > 0:
                ctx.set_source_rgba(0.5, 0.8, 1, wa)
                for i, (sx, sy) in enumerate(((268, gy - 470), (128, gy - 450))):
                    bob = math.sin(t * 6 + i) * 6
                    ctx.move_to(sx, sy - 22 + bob); ctx.curve_to(sx + 16, sy + bob, sx + 12, sy + 16 + bob, sx, sy + 16 + bob)
                    ctx.curve_to(sx - 12, sy + 16 + bob, sx - 16, sy + bob, sx, sy - 22 + bob); ctx.fill()

    if top:
        xs = prog(t, S(1) + 0.9, S(1) + 1.3)
        if xs > 0:
            k = lerp(2.2, 1.0, ease_out(xs))
            sh = math.sin(t * 60) * 8 * (1 - prog(t, S(1) + 1.3, S(1) + 1.7))
            ctx.save(); ctx.translate(RX0 + 18 * PX - 20 + sh, ry); ctx.scale(k * 0.75, k * 0.75)
            ctx.set_source_rgba(*RED, clamp(xs * 2)); ctx.set_line_width(26)
            ctx.move_to(-80, -80); ctx.line_to(80, 80); ctx.stroke()
            ctx.move_to(80, -80); ctx.line_to(-80, 80); ctx.stroke()
            ctx.restore()
        ga = prog(t, S(4), S(4) + 0.5) * (1 - prog(t, E(4) + 0.6, E(4) + 1.0))
        if ga > 0:
            x13 = RX0 + 13.1 * PX; x18 = RX0 + 18 * PX
            ctx.set_source_rgba(*RED, ga)
            ctx.set_line_width(7)
            w = ease_out(prog(t, S(4), S(4) + 0.6))
            ctx.move_to(x13, ry); ctx.line_to(lerp(x13, x18, w), ry); ctx.stroke()
            ctx.set_line_width(5); ctx.set_dash([14, 10])
            ctx.move_to(x13, ry - 40); ctx.line_to(x13, ry + 70); ctx.stroke(); ctx.set_dash([])
            text(ctx, "+4.9cm", (x13 + x18) / 2, ry + 180, 54, RED, ga)
    else:
        cs = prog(t, E(3) - 0.5, E(3) - 0.1)
        if cs > 0:
            k = back_out(cs)
            ctx.save(); ctx.translate(850, iy); ctx.scale(k, k)
            ctx.set_source_rgba(*PINK, 1); ctx.arc(0, 0, 62, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*WHITE, 1); ctx.set_line_width(14)
            ctx.move_to(-28, 2); ctx.line_to(-6, 26); ctx.line_to(30, -22); ctx.stroke()
            ctx.restore()
        na = ease_out(prog(t, S(2) + 0.5, S(2) + 1.1))
        if na > 0:
            text(ctx, "15,521人の実測データ", 700, ry + 205 - (1 - na) * 20, 46, WHITE, na)


TOK = re.compile(r"(\d[\d.,万千]*(?:cm|人)?)")


def subtitle(ctx, t):
    cur = None
    for i, l in enumerate(L):
        nxt = L[i + 1]["start"] if i + 1 < len(L) else DUR
        if l["start"] - 0.05 <= t < min(nxt - 0.02, l["end"] + 0.6):
            cur = l
    if not cur:
        return
    a = ease_out(prog(t, cur["start"] - 0.05, cur["start"] + 0.12))
    rows = cur["sub"].split("\n")
    fs, lh = 54, 72
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(fs)
    widths = [ctx.text_extents(r).x_advance for r in rows]
    bw = max(widths) + 70; bh = lh * len(rows) + 34
    y0 = 960 - bh / 2
    ctx.set_source_rgba(0, 0, 0, 0.92 * a)
    rrect(ctx, W / 2 - bw / 2, y0, bw, bh, 22); ctx.fill()
    ctx.set_source_rgba(*PINK, a); ctx.set_line_width(4)
    rrect(ctx, W / 2 - bw / 2, y0, bw, bh, 22); ctx.stroke()
    for r, wdt in zip(rows, widths):
        x = W / 2 - wdt / 2
        y = y0 + 17 + lh * (rows.index(r)) + lh * 0.5 + fs * 0.36
        for seg in TOK.split(r):
            if not seg:
                continue
            ctx.set_source_rgba(*(PINK if TOK.fullmatch(seg) else WHITE), a)
            ctx.move_to(x, y); ctx.show_text(seg)
            x += ctx.text_extents(seg).x_advance


def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    da = ease_out(prog(t, 0.0, 0.4))
    ctx.set_source_rgba(*DARK, 1)
    ctx.rectangle(W / 2 - W / 2 * da, 958, W * da, 4); ctx.fill()
    panel(ctx, t, True)
    panel(ctx, t, False)
    subtitle(ctx, t)
    ea = ease_out(prog(t, E(6) + 0.3, E(6) + 0.8))
    if ea > 0:
        text(ctx, "詳しくはキャプションへ ↓", W / 2, 1870, 40, GRAY, ea, bold=False)
    fo = prog(t, DUR - 0.4, DUR)
    if fo > 0:
        ctx.set_source_rgba(0, 0, 0, fo); ctx.paint()
    return surf


def render_noaudio(out):
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)


def render(wav, out):
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
        "-map", "0:v", "-map", "1:a", "-shortest",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)


