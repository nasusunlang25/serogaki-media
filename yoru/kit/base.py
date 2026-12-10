import cairo, math, subprocess, sys, os

W, H, FPS, DUR = 1080, 1920, 30, 20.0
BG = (0, 0, 0)
WHITE = (1, 1, 1)
GRAY = (0.55, 0.55, 0.55)
DARK = (0.18, 0.18, 0.18)
PINK = (1.0, 0.31, 0.55)
RED = (1.0, 0.23, 0.23)
FONT = "Noto Sans CJK JP"


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return clamp((t - a) / (b - a))


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_io(x):
    return 3 * x * x - 2 * x * x * x


def back_out(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def lerp(a, b, x):
    return a + (b - a) * x


# ---------- stick figure ----------
POSES = {
    #        L arm(up,fore) R arm(up,fore)  legs(L,R) headdx headdy lean
    "neutral": dict(la=(18, 12), ra=(18, 12), ll=14, rl=14, hx=0, hy=0, lean=0, fist=0),
    "proud": dict(la=(145, 160), ra=(145, 160), ll=18, rl=18, hx=0, hy=-6, lean=0, fist=1),
    "worried": dict(la=(135, 250), ra=(135, 250), ll=12, rl=12, hx=0, hy=6, lean=0, fist=0),
    "deflate": dict(la=(10, 6), ra=(10, 6), ll=10, rl=10, hx=6, hy=22, lean=6, fist=0),
    "guts": dict(la=(35, 165), ra=(165, 178), ll=24, rl=24, hx=0, hy=-6, lean=0, fist=1),
}


def mix_pose(p, q, x):
    out = {}
    for k in p:
        if isinstance(p[k], tuple):
            out[k] = tuple(lerp(a, b, x) for a, b in zip(p[k], q[k]))
        else:
            out[k] = lerp(p[k], q[k], x)
    return out


def dirv(theta, side):
    r = math.radians(theta)
    return (side * math.sin(r), math.cos(r))


def stick(ctx, cx, ground, pose, scale=1.0, alpha=1.0, color=WHITE):
    s = scale
    lw = 13 * s
    upper, fore, thigh, shin = 78 * s, 72 * s, 92 * s, 92 * s
    torso = 150 * s
    head_r = 40 * s
    lean = math.radians(pose["lean"])
    hip = (cx, ground - thigh - shin + 6 * s)
    neck = (hip[0] + math.sin(lean) * torso, hip[1] - math.cos(lean) * torso)
    shoulder = (neck[0] + math.sin(lean) * -14 * s, neck[1] + 14 * s)
    head = (neck[0] + pose["hx"] * s, neck[1] - head_r - 8 * s + pose["hy"] * s)
    ctx.set_source_rgba(*color, alpha)
    ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # torso
    ctx.move_to(*hip); ctx.line_to(*neck); ctx.stroke()
    # legs
    for side, ang in ((-1, pose["ll"]), (1, pose["rl"])):
        d = dirv(ang, side)
        knee = (hip[0] + d[0] * thigh, hip[1] + d[1] * thigh)
        d2 = dirv(ang * 0.7, side)
        foot = (knee[0] + d2[0] * shin, knee[1] + d2[1] * shin)
        ctx.move_to(*hip); ctx.line_to(*knee); ctx.line_to(*foot); ctx.stroke()
    # arms
    for side, (a1, a2) in ((-1, pose["la"]), (1, pose["ra"])):
        d = dirv(a1, side)
        elbow = (shoulder[0] + d[0] * upper, shoulder[1] + d[1] * upper)
        d2 = dirv(a2, side)
        hand = (elbow[0] + d2[0] * fore, elbow[1] + d2[1] * fore)
        ctx.move_to(*shoulder); ctx.line_to(*elbow); ctx.line_to(*hand); ctx.stroke()
        if pose["fist"] > 0.01:
            ctx.arc(hand[0], hand[1], 11 * s * pose["fist"], 0, 2 * math.pi); ctx.fill()
    # head
    ctx.set_source_rgba(*BG, 1)
    ctx.arc(head[0], head[1], head_r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*color, alpha)
    ctx.arc(head[0], head[1], head_r, 0, 2 * math.pi); ctx.stroke()


# ---------- helpers ----------
def text(ctx, s, x, y, size, color=WHITE, alpha=1.0, align="center", bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    if align == "center":
        x0 = x - ext.width / 2 - ext.x_bearing
    elif align == "right":
        x0 = x - ext.width - ext.x_bearing
    else:
        x0 = x
    ctx.set_source_rgba(*color, alpha)
    ctx.move_to(x0, y)
    ctx.show_text(s)
    return ext


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def icon_video(ctx, cx, cy, k, alpha):
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    ctx.set_line_width(8)
    ctx.set_source_rgba(*WHITE, alpha)
    rrect(ctx, -80, -55, 160, 110, 16); ctx.stroke()
    ctx.move_to(-20, -50 + 55); ctx.rel_move_to(0, -28)
    ctx.move_to(-22, -30); ctx.line_to(32, 0); ctx.line_to(-22, 30); ctx.close_path()
    ctx.set_source_rgba(*PINK, alpha); ctx.fill()
    ctx.set_source_rgba(*WHITE, alpha); ctx.set_line_width(8)
    ctx.move_to(-30, 75); ctx.line_to(30, 75); ctx.stroke()
    ctx.move_to(0, 55); ctx.line_to(0, 75); ctx.stroke()
    ctx.restore()


def icon_paper(ctx, cx, cy, k, alpha):
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    ctx.set_line_width(8)
    ctx.set_source_rgba(*WHITE, alpha)
    ctx.move_to(-60, -75); ctx.line_to(30, -75); ctx.line_to(60, -45)
    ctx.line_to(60, 75); ctx.line_to(-60, 75); ctx.close_path(); ctx.stroke()
    ctx.move_to(30, -75); ctx.line_to(30, -45); ctx.line_to(60, -45); ctx.stroke()
    ctx.set_line_width(7)
    for i, w in enumerate((80, 80, 60, 80)):
        y = -25 + i * 26
        ctx.move_to(-38, y); ctx.line_to(-38 + w, y); ctx.stroke()
    # tiny bar chart
    ctx.set_source_rgba(*PINK, alpha)
    for i, h in enumerate((14, 26, 18)):
        ctx.rectangle(14 + i * 14, 72 - 10 - h, 10, h); ctx.fill()
    ctx.restore()


RX0, RX1, CM_MAX = 400, 1000, 20.0
PX = (RX1 - RX0) / CM_MAX


def ruler(ctx, y, val, color, alpha, show_alpha):
    # track
    ctx.set_source_rgba(*DARK, show_alpha)
    rrect(ctx, RX0, y - 30, RX1 - RX0, 60, 14); ctx.fill()
    # ticks
    ctx.set_source_rgba(*GRAY, show_alpha)
    for c in range(0, 21):
        x = RX0 + c * PX
        L = 26 if c % 5 == 0 else 12
        ctx.set_line_width(4 if c % 5 == 0 else 3)
        ctx.move_to(x, y + 42); ctx.line_to(x, y + 42 + L); ctx.stroke()
        if c % 5 == 0:
            text(ctx, str(c), x, y + 112, 30, GRAY, show_alpha, bold=False)
    # fill
    if val > 0.05:
        w = val * PX
        ctx.set_source_rgba(*color, alpha)
        rrect(ctx, RX0, y - 30, max(w, 28), 60, 14); ctx.fill()


def panel(ctx, t, top):
    oy = 0 if top else 960
    # label
    la = ease_out(prog(t, 0.2 if top else 0.6, 0.9 if top else 1.3))
    lab = "思ってる平均" if top else "本当の平均"
    ext = text(ctx, lab, W / 2, oy + 150 - (1 - la) * 30, 76,
               GRAY if top else WHITE, la)
    if not top:
        ctx.set_source_rgba(*PINK, la)
        ctx.rectangle(W / 2 - ext.width / 2 * la, oy + 172, ext.width * la, 9); ctx.fill()

    # icons
    ik = back_out(prog(t, 1.2 if top else 1.6, 1.8 if top else 2.2))
    ix, iy = 700, oy + 330
    if top:
        icon_video(ctx, ix, iy, ik, 1)
    else:
        icon_paper(ctx, ix, iy, ik, 1)

    # ruler
    ry = oy + 560
    ra = ease_out(prog(t, 1.0, 1.8))
    if top:
        v = 18.0 * ease_out(prog(t, 3.0, 6.0))
        col = PINK
        # myth: bar desaturates after X
        dz = prog(t, 11.6, 12.4)
        col = tuple(lerp(c, g, dz) for c, g in zip(PINK, (0.35, 0.35, 0.35)))
    else:
        v = 13.1 * ease_out(prog(t, 6.6, 9.6))
        col = PINK
    ruler(ctx, ry, v, col, 1, ra)
    if v > 0.05:
        num = f"{v:.1f}" if not top else f"{v:.0f}"
        bx = RX0 + v * PX
        nc = WHITE if not top else tuple(lerp(1, 0.45, prog(t, 11.6, 12.4)) for _ in range(3))
        e = text(ctx, num, bx, ry - 62, 92, nc, 1)
        text(ctx, "cm", bx + e.width / 2 + 34, ry - 62, 42, nc, 1)

    # stick figure
    fa = back_out(prog(t, 1.0 if top else 1.4, 1.6 if top else 2.0))
    gy = oy + 820
    if top:
        p = POSES["neutral"]
        p = mix_pose(p, POSES["proud"], ease_io(prog(t, 4.5, 5.3)))
        p = mix_pose(p, POSES["deflate"], ease_io(prog(t, 15.0, 16.0)))
        dy = 0
    else:
        p = POSES["neutral"]
        p = mix_pose(p, POSES["worried"], ease_io(prog(t, 5.0, 5.8)))
        p = mix_pose(p, POSES["neutral"], ease_io(prog(t, 10.0, 10.6)))
        p = mix_pose(p, POSES["proud"], ease_io(prog(t, 15.0, 15.6)))
        # hop
        dy = 0
        if t > 15.6:
            ph = (t - 15.6) % 0.9 / 0.9
            if t < 18.3:
                dy = -abs(math.sin(ph * math.pi)) * 46
    if fa > 0:
        ctx.save()
        ctx.translate(200, gy); ctx.scale(fa, fa); ctx.translate(-200, -gy)
        stick(ctx, 200, gy + dy, p, scale=0.95)
        ctx.restore()
        # sweat drops when worried (bottom) / sad cloud (top)
        if not top:
            wa = prog(t, 5.6, 6.0) * (1 - prog(t, 9.8, 10.2))
            if wa > 0:
                ctx.set_source_rgba(0.5, 0.8, 1, wa)
                for i, (sx, sy) in enumerate(((268, gy - 470), (128, gy - 450))):
                    bob = math.sin(t * 6 + i) * 6
                    ctx.move_to(sx, sy - 22 + bob); ctx.curve_to(sx + 16, sy + bob, sx + 12, sy + 16 + bob, sx, sy + 16 + bob)
                    ctx.curve_to(sx - 12, sy + 16 + bob, sx - 16, sy + bob, sx, sy - 22 + bob); ctx.fill()

    # gap marker (between panels, on top panel bar)
    if top:
        ga = prog(t, 10.2, 10.8) * (1 - prog(t, 11.4, 11.8))
        if ga > 0:
            x13 = RX0 + 13.1 * PX; x18 = RX0 + 18 * PX
            ctx.set_source_rgba(*RED, ga)
            ctx.set_line_width(5); ctx.set_dash([14, 10])
            ctx.move_to(x13, ry - 50); ctx.line_to(x13, 960 + 560 - 40); ctx.stroke()
            ctx.set_dash([])
            ctx.set_line_width(7)
            ctx.move_to(x13, ry + 0); ctx.line_to(x18, ry); ctx.stroke()
            text(ctx, "+4.9cm", (x13 + x18) / 2, ry + 180, 54, RED, ga)
        # X stamp
        xs = prog(t, 11.6, 12.0)
        if xs > 0:
            k = lerp(2.2, 1.0, ease_out(xs))
            a = clamp(xs * 2)
            cx, cy = RX0 + 18 * PX - 20, ry
            sh = math.sin(t * 60) * 8 * (1 - prog(t, 12.0, 12.4))
            ctx.save(); ctx.translate(cx + sh, cy); ctx.scale(k * 0.75, k * 0.75)
            ctx.set_source_rgba(*RED, a); ctx.set_line_width(26)
            ctx.move_to(-80, -80); ctx.line_to(80, 80); ctx.stroke()
            ctx.move_to(80, -80); ctx.line_to(-80, 80); ctx.stroke()
            ctx.restore()
    else:
        # check + sample size
        cs = prog(t, 12.8, 13.3)
        if cs > 0:
            k = back_out(cs)
            cx, cy = 700 + 150, oy + 330
            ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
            ctx.set_source_rgba(*PINK, 1)
            ctx.arc(0, 0, 62, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*WHITE, 1); ctx.set_line_width(14)
            ctx.move_to(-28, 2); ctx.line_to(-6, 26); ctx.line_to(30, -22); ctx.stroke()
            ctx.restore()
        na = ease_out(prog(t, 13.4, 14.0))
        if na > 0:
            text(ctx, "15,521人の実測データ", 700, ry + 210 - (1 - na) * 20, 46, WHITE, na)


def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    # divider
    da = ease_out(prog(t, 0.0, 0.6))
    ctx.set_source_rgba(*DARK, 1)
    ctx.rectangle(W / 2 - W / 2 * da, 958, W * da, 4); ctx.fill()
    panel(ctx, t, True)
    panel(ctx, t, False)
    # end card hint
    ea = ease_out(prog(t, 17.0, 17.6))
    if ea > 0:
        text(ctx, "詳しくはキャプションへ ↓", W / 2, 1870, 40, GRAY, ea, bold=False)
    # fade out last 0.4s
    fo = prog(t, DUR - 0.4, DUR)
    if fo > 0:
        ctx.set_source_rgba(0, 0, 0, fo); ctx.paint()
    return surf


def render(out):
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp],
        stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)


def thumb(out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    text(ctx, "みんな勘違いしてる", W / 2, 470, 92, WHITE)
    text(ctx, "平均サイズ", W / 2, 640, 170, PINK)
    ctx.set_source_rgba(*PINK, 1); ctx.rectangle(150, 680, 780, 12); ctx.fill()
    # bars
    y1, y2 = 900, 1160
    text(ctx, "思ってる", 80, y1 + 17, 50, GRAY, align="left")
    ruler(ctx, y1, 18, (0.35, 0.35, 0.35), 1, 1)
    text(ctx, "18", RX0 + 18 * PX, y1 - 62, 80, GRAY)
    ctx.save(); ctx.translate(RX0 + 18 * PX - 20, y1); ctx.scale(0.7, 0.7)
    ctx.set_source_rgba(*RED, 1); ctx.set_line_width(26)
    ctx.move_to(-80, -80); ctx.line_to(80, 80); ctx.stroke(); ctx.move_to(80, -80); ctx.line_to(-80, 80); ctx.stroke()
    ctx.restore()
    text(ctx, "本当は", 80, y2 + 17, 50, WHITE, align="left")
    ruler(ctx, y2, 13.1, PINK, 1, 1)
    text(ctx, "??", RX0 + 13.1 * PX, y2 - 62, 80, WHITE)
    stick(ctx, W / 2, 1560, POSES["worried"], scale=0.7)
    text(ctx, "夜の保健体育", W / 2, 1650, 46, GRAY)
    surf.write_to_png(out)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]):
            frame(t).write_to_png(f"still_{t:05.1f}.png")
    elif sys.argv[1] == "thumb":
        thumb(sys.argv[2])
    else:
        render(sys.argv[2])
