"""各エピソードの場面(中央のアニメーション)。文字は数字・単位・ラベルだけ。"""
import math
import cairo
from base import (W, H, WHITE, GRAY, DARK, PINK, RED, BG, clamp, prog, ease_out, ease_io,
                  back_out, lerp, rrect, text, stick, POSES, mix_pose)
from figure2 import person2, head_flat, SKIN, HAIR, PANTS

SHIRT_TOP = (0.45, 0.48, 0.58)   # 上(よくある状態): くすんだ色
SHIRT_BOT = (0.95, 0.36, 0.56)   # 下(良い状態): ピンク
GRAY_HAIR = (0.72, 0.72, 0.72)

AMBER = (1.0, 0.75, 0.3)
BLUE = (0.45, 0.75, 1.0)
FAT = (1.0, 0.84, 0.35)


# ---------- 共通パーツ ----------
def pop(t, a, d=0.5):
    return back_out(prog(t, a, a + d))


def gauge(ctx, x, y, w, val, color, alpha=1.0, label="T", show_alpha=1.0):
    """横向きのメーター(0〜1)。左にラベル。"""
    ctx.set_source_rgba(*DARK, show_alpha)
    rrect(ctx, x, y - 26, w, 52, 14); ctx.fill()
    if val > 0.01:
        ctx.set_source_rgba(*color, alpha * show_alpha)
        rrect(ctx, x, y - 26, max(w * val, 28), 52, 14); ctx.fill()
    if label:
        text(ctx, label, x - 34, y + 17, 46, WHITE, show_alpha)


def zzz(ctx, x, y, t, a):
    if a <= 0: return
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        text(ctx, "z", x + ph * 50 + i * 4, y - ph * 90, 30 + i * 10 + ph * 10, BLUE, a * (1 - ph))


def bed(ctx, x, y, w, a=1.0):
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y - 70); ctx.line_to(x, y + 40)
    ctx.move_to(x, y); ctx.line_to(x + w, y)
    ctx.move_to(x + w, y - 30); ctx.line_to(x + w, y + 40); ctx.stroke()
    rrect(ctx, x + 14, y - 34, 70, 26, 10); ctx.stroke()  # pillow


def lying(ctx, hx, hy, pose="neutral", scale=0.7, color=WHITE, a=1.0, shirt=SHIRT_BOT, hair=HAIR):
    """寝ている人(布団つき)。(hx, hy)=頭の中心。"""
    if a <= 0: return
    ctx.new_path()
    # blanket
    ctx.set_source_rgba(*shirt, a)
    rrect(ctx, hx + 30, hy - 30, 290, 62, 24); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.25 * a)
    ctx.rectangle(hx + 30, hy - 30, 40, 62); ctx.fill()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-math.pi / 2)
    head_flat(ctx, 0, 0, 32, a, hair, True, "sleep")
    ctx.restore()


def calendar(ctx, cx, cy, day, a=1.0, k=1.0, unit="日目"):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(7)
    rrect(ctx, -60, -55, 120, 115, 14); ctx.stroke()
    ctx.set_source_rgba(*PINK, a); rrect(ctx, -60, -55, 120, 32, 14); ctx.fill()
    ctx.set_source_rgba(*WHITE, a)
    for dx in (-30, 30):
        ctx.move_to(dx, -70); ctx.line_to(dx, -45); ctx.stroke()
    text(ctx, str(day), 0, 42, 62, WHITE, a)
    text(ctx, unit, 0, 100, 30, GRAY, a, bold=False)
    ctx.restore()


def clock(ctx, cx, cy, ang, a=1.0, r=60):
    if a <= 0: return
    ctx.new_path()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(8)
    ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx, cy); ctx.line_to(cx + math.sin(ang) * r * 0.5, cy - math.cos(ang) * r * 0.5); ctx.stroke()
    ctx.move_to(cx, cy); ctx.line_to(cx, cy - r * 0.75); ctx.stroke()


def moon(ctx, cx, cy, r, a):
    if a <= 0: return
    ctx.set_source_rgba(*AMBER, a); ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*BG, 1); ctx.arc(cx + r * 0.45, cy - r * 0.3, r * 0.85, 0, 2 * math.pi); ctx.fill()


def checkmark(ctx, cx, cy, k, color=PINK, r=46):
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    ctx.set_source_rgba(*color, 1); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*WHITE, 1); ctx.set_line_width(r * 0.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-r * .45, 0); ctx.line_to(-r * .1, r * .38); ctx.line_to(r * .48, -r * .35); ctx.stroke()
    ctx.restore()


def xmark(ctx, cx, cy, k, r=50):
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    ctx.set_source_rgba(*RED, 1); ctx.set_line_width(r * 0.32); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-r, -r); ctx.line_to(r, r); ctx.move_to(r, -r); ctx.line_to(-r, r); ctx.stroke()
    ctx.restore()


def figure(ctx, cx, ground, pose, appear, scale=0.95, dy=0, color=WHITE, shirt=None, belly=0.0, hair=HAIR):
    if appear <= 0: return
    ctx.save(); ctx.translate(cx, ground); ctx.scale(appear, appear); ctx.translate(-cx, -ground)
    person2(ctx, cx, ground + dy, pose, scale=scale, style="D", shirt=shirt or SHIRT_BOT, belly=belly, hair=hair)
    ctx.restore()


def hop(t, start, end, h=40):
    if start < t < end:
        return -abs(math.sin(((t - start) % 0.9) / 0.9 * math.pi)) * h
    return 0


# ---------- 02 睡眠 ----------
def draw02(ctx, t, b):
    S, E = b.S, b.E
    for top in (True, False):
        oy = 0 if top else 960
        base_y = oy + 600 + (0 if top else 40)
        ap = ease_out(prog(t, 0.3 if top else 0.5, 0.9 if top else 1.1))
        wake = ease_io(prog(t, S(5), S(5) + 0.6)) if not top else 0
        # bed + sleeping figure (bottom figure gets up at the end)
        bed(ctx, 70, base_y, 380, ap * (1 - wake * 0.6))
        if wake < 1:
            ctx.save(); ctx.translate(0, 0)
            hair = lerp_col(HAIR, GRAY_HAIR, prog(t, S(3), S(3) + 0.8)) if top else HAIR
            if ap > 0 and wake == 0:
                lying(ctx, 110, base_y - 40, "neutral", 0.6, WHITE, ap, SHIRT_TOP if top else SHIRT_BOT, hair)
            ctx.restore()
        if wake > 0:
            figure(ctx, 230, base_y + 40, POSES["proud"], wake, 0.85, hop(t, S(5) + 0.6, b.dur - 0.6), shirt=SHIRT_BOT)
        zzz(ctx, 150, base_y - 90, t, ap * (1 - wake) * (0.4 if top else 1))
        # hours label above bed
        hrs = "5" if top else "8"
        text(ctx, hrs, 200, base_y - 170, 110, WHITE if not top else GRAY, ap * (1 - wake))
        text(ctx, "時間", 300, base_y - 170, 44, WHITE if not top else GRAY, ap * (1 - wake))
        # calendar counts 1 -> 7 during line 1
        ca = ease_out(prog(t, S(1), S(1) + 0.4)) * (1 - prog(t, S(5) - 0.2, S(5) + 0.2))
        day = 1 + int(6 * clamp((t - S(1) - 0.6) / max(E(1) - S(1) - 1.0, 0.1)))
        calendar(ctx, 870, oy + 330 + (0 if top else 30), day, ca, 1.0)
        # T gauge
        ga = ease_out(prog(t, S(0) + 0.6, S(0) + 1.2))
        val = 1.0
        if top:
            val = lerp(1.0, 0.875, ease_out(prog(t, S(2) + 0.3, S(2) + 1.6)))
        else:
            # refill sparkle during line 4
            pass
        gx, gy, gw = 560, base_y - 20, 420
        gauge(ctx, gx, gy, gw, val, PINK if not top else lerp_col(PINK, (0.55, 0.55, 0.55), prog(t, S(2) + 1.0, S(2) + 1.8)), 1, "T", ga)
        if top:
            da = ease_out(prog(t, S(2) + 1.0, S(2) + 1.5))
            if da > 0:
                text(ctx, "−10〜15%", gx + gw * 0.55, gy + 110, 56, RED, da)
            aa = ease_out(prog(t, S(3) + 0.3, S(3) + 0.9))
            if aa > 0:
                text(ctx, "+10〜15歳", 260, base_y - 260, 60, RED, aa)
        else:
            # particles flowing into gauge while sleeping (line 4)
            pa = prog(t, S(4), S(4) + 0.4) * (1 - prog(t, E(4) + 0.3, E(4) + 0.8))
            if pa > 0:
                for i in range(10):
                    ph = (t * 0.7 + i / 10) % 1
                    x = lerp(260, gx + gw * 0.5, ph); y = lerp(base_y - 80, gy, ph) - math.sin(ph * math.pi) * 120
                    ctx.set_source_rgba(*PINK, pa * (1 - abs(ph - 0.5) * 1.6))
                    ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.fill()
                moon(ctx, 120, base_y - 300, 46, pa)
    # line 5: clock rewinds 1 hour on top panel
    ca = ease_out(prog(t, S(5), S(5) + 0.4))
    if ca > 0:
        ang = -2 * math.pi / 12 * ease_io(prog(t, S(5) + 0.4, S(5) + 1.6)) + 2 * math.pi * 11 / 12
        clock(ctx, 870, 330, ang, ca)
        text(ctx, "−1", 870, 450, 56, PINK, ca)


def lerp_col(a, c, x):
    return tuple(lerp(p, q, x) for p, q in zip(a, c))


# ---------- 03 脂肪 ----------
def draw03(ctx, t, b):
    S, E = b.S, b.E
    RX0, PX = 420, 42.0  # 0..13cm -> 546px
    for top in (True, False):
        oy = 0 if top else 960
        ap = ease_out(prog(t, 0.3 if top else 0.5, 0.9 if top else 1.1))
        gy = oy + 820 + (0 if top else 40)
        # figure with belly
        belly = (1.0 if top else 0.35)
        if top:
            belly = lerp(1.0, 0.55, ease_io(prog(t, S(4), S(4) + 1.5)))
        pose = POSES["neutral"]
        if not top and t > S(5):
            pose = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(5), S(5) + 0.5)))
        figure(ctx, 200, gy, pose, ap, 0.95, hop(t, S(5) + 0.5, b.dur - 0.6) if not top else 0,
               shirt=SHIRT_TOP if top else SHIRT_BOT, belly=belly)
        # bar: actual length (dashed outline) + visible part + fat block
        ry = oy + 560 + (0 if top else 40)
        ra = ease_out(prog(t, 0.4, 1.0))
        full = 13.0
        ctx.set_source_rgba(*GRAY, ra); ctx.set_line_width(4); ctx.set_dash([12, 10])
        rrect(ctx, RX0, ry - 30, full * PX, 60, 14); ctx.stroke(); ctx.set_dash([])
        hidden = 0.0
        fa = ease_out(prog(t, S(1) + 0.3, S(1) + 1.2))
        if top:
            hidden_amt = lerp(3.0, 2.2, ease_io(prog(t, S(4), S(4) + 1.5)))
        else:
            hidden_amt = 2.2
        hidden = hidden_amt * fa
        vis_a = ease_out(prog(t, S(0) + 0.5, S(0) + 1.2))
        ctx.set_source_rgba(*PINK, vis_a)
        rrect(ctx, RX0 + hidden * PX, ry - 30, (full - hidden) * PX, 60, 14); ctx.fill()
        if fa > 0:
            ctx.set_source_rgba(*FAT, 0.95 * fa)
            rrect(ctx, RX0 - 40, ry - 70, 40 + hidden * PX + 6, 140, 22); ctx.fill()
            # dots texture
            ctx.set_source_rgba(1, 1, 1, 0.35 * fa)
            for i in range(int(hidden * 3)):
                ctx.arc(RX0 - 20 + (i * 37) % (hidden * PX + 20), ry - 40 + (i * 53) % 80, 6, 0, 2 * math.pi); ctx.fill()
        # same-length bracket during line 2
        sa = prog(t, S(2), S(2) + 0.4) * (1 - prog(t, E(2) + 0.2, E(2) + 0.6))
        if sa > 0:
            ctx.set_source_rgba(*WHITE, sa); ctx.set_line_width(5)
            ctx.move_to(RX0, ry - 85); ctx.line_to(RX0, ry - 100); ctx.line_to(RX0 + full * PX, ry - 100); ctx.line_to(RX0 + full * PX, ry - 85); ctx.stroke()
            text(ctx, "=", RX0 + full * PX / 2, ry - 120, 70, WHITE, sa)
        # numbers (line 3): visible length 12.1 -> 12.9 (study)
        na = ease_out(prog(t, S(3) + 0.8, S(3) + 1.4))
        if na > 0:
            v = 12.1 if top else 12.9
            text(ctx, f"{v}", RX0 + full * PX - 70, ry + 130, 84, WHITE if not top else GRAY, na)
            text(ctx, "cm", RX0 + full * PX + 40, ry + 130, 40, WHITE if not top else GRAY, na)
            if not top:
                pa = ease_out(prog(t, S(3) + 2.6, S(3) + 3.2))
                if pa > 0:
                    text(ctx, "+0.8", RX0 + full * PX - 70, ry + 210, 64, PINK, pa)
                    text(ctx, "46人の平均", RX0 + 170, ry + 130, 40, GRAY, pa)
    # line 5: juice -> water icon on top panel
    ja = ease_out(prog(t, S(5), S(5) + 0.4))
    if ja > 0:
        sw = ease_io(prog(t, S(5) + 0.8, S(5) + 1.4))
        cx, cy = 860, 300
        ctx.set_source_rgba(*WHITE, ja); ctx.set_line_width(7)
        ctx.move_to(cx - 45, cy - 70); ctx.line_to(cx - 35, cy + 70); ctx.line_to(cx + 35, cy + 70); ctx.line_to(cx + 45, cy - 70); ctx.stroke()
        col = lerp_col((1.0, 0.55, 0.15), BLUE, sw)
        ctx.set_source_rgba(*col, ja * 0.9)
        ctx.move_to(cx - 40, cy - 30); ctx.line_to(cx - 34, cy + 64); ctx.line_to(cx + 34, cy + 64); ctx.line_to(cx + 40, cy - 30); ctx.fill()


# ---------- 04 骨盤底筋 ----------
def chair(ctx, x, y, a):
    ctx.set_source_rgba(*GRAY, a); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 70, y); ctx.line_to(x + 70, y)
    ctx.move_to(x + 70, y); ctx.line_to(x + 70, y - 170)
    ctx.move_to(x - 60, y); ctx.line_to(x - 60, y + 110)
    ctx.move_to(x + 60, y); ctx.line_to(x + 60, y + 110); ctx.stroke()


SIT = dict(la=(15, 40), ra=(15, 40), ll=80, rl=80, hx=0, hy=0, lean=0, fist=0)


def sitting(ctx, x, seat_y, a, glow, color=WHITE, shirt=SHIRT_BOT):
    if a <= 0: return
    s = 0.85
    hip = (x, seat_y - 14)
    neck = (x, hip[1] - 150 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # legs
    knee = (hip[0] - 100 * s, hip[1] + 4); foot = (knee[0] - 4, knee[1] + 118)
    ctx.set_source_rgba(*PANTS, a); ctx.set_line_width(34 * s)
    ctx.move_to(*hip); ctx.line_to(*knee); ctx.stroke(); ctx.set_line_width(30 * s); ctx.move_to(*knee); ctx.line_to(*foot); ctx.stroke()
    ctx.set_source_rgba(0.95, 0.95, 0.95, a)
    ctx.save(); ctx.translate(foot[0] - 10, foot[1] + 6); ctx.scale(1.7, 0.75); ctx.arc(0, 0, 13, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # torso
    ctx.set_source_rgba(*shirt, a)
    rrect(ctx, x - 32 * s, neck[1] + 4, 64 * s, hip[1] - neck[1] + 14, 22 * s); ctx.fill()
    # arm resting on thigh
    sho = (x, neck[1] + 20); el = (x - 40 * s, neck[1] + 85); hand = (x - 95 * s, neck[1] + 112)
    ctx.set_line_width(26 * s); ctx.move_to(*sho); ctx.line_to(*el); ctx.stroke()
    ctx.set_source_rgba(*SKIN, a); ctx.set_line_width(19 * s); ctx.move_to(*el); ctx.line_to(*hand); ctx.stroke()
    ctx.arc(hand[0], hand[1], 11 * s, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(18 * s); ctx.move_to(*neck); ctx.line_to(neck[0], neck[1] - 20); ctx.stroke()
    head_flat(ctx, neck[0] - 4, neck[1] - 50 * s, 38 * s, a, HAIR, True, "smile" if glow > 0.5 else "flat")
    if glow > 0:
        for r, al in ((60, 0.25), (40, 0.45), (22, 0.9)):
            ctx.set_source_rgba(*PINK, glow * al); ctx.arc(hip[0], hip[1] + 10, r * (0.8 + 0.2 * glow), 0, 2 * math.pi); ctx.fill()


def draw04(ctx, t, b):
    S, E = b.S, b.E
    # top panel: how-to (sitting + squeeze)
    ap = ease_out(prog(t, 0.3, 0.9))
    chair(ctx, 300, 640, ap)
    glow = 0.0
    if t > S(1) + 0.4:
        glow = 0.5 + 0.5 * math.sin((t - S(1)) * 4)
        glow *= prog(t, S(1) + 0.4, S(1) + 0.8)
        if t > E(1) + 0.3 and t < S(4):
            glow *= 0.35
    if t >= S(4):
        ph = ((t - S(4)) % 2.4) / 2.4
        glow = 1.0 if ph < 0.65 else 0.15
    sitting(ctx, 300, 640, ap, glow)
    # hold timer ring (line 4)
    ha = ease_out(prog(t, S(4), S(4) + 0.4))
    if ha > 0:
        ph = ((t - S(4)) % 2.4) / 2.4
        fill = min(ph / 0.65, 1.0) if ph < 0.65 else 0
        cx, cy = 760, 420
        ctx.set_source_rgba(*DARK, ha); ctx.set_line_width(22); ctx.arc(cx, cy, 110, 0, 2 * math.pi); ctx.stroke()
        if fill > 0:
            ctx.set_source_rgba(*PINK, ha); ctx.arc(cx, cy, 110, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fill); ctx.stroke()
        sec = 1 + int(fill * 3) if fill > 0 else 0
        text(ctx, str(min(sec, 3)) if fill > 0 else "0", cx, cy + 30, 96, WHITE, ha)
        text(ctx, "秒", cx, cy + 180, 40, GRAY, ha)
    # line 0 question: dim figure
    # bottom panel: 55 people results
    oy = 960
    ga = ease_out(prog(t, S(2), S(2) + 0.6))
    n = 55
    cols = 11
    cell = 64
    gx0, gy0 = W / 2 - cols * cell / 2 + cell / 2, oy + 330
    col_at = [PINK] * 22 + [(1.0, 0.65, 0.78)] * 19 + [(0.4, 0.4, 0.4)] * 14
    reveal = ease_out(prog(t, S(3) + 0.3, S(3) + 1.6))
    for i in range(n):
        r, c = divmod(i, cols)
        a = clamp((t - S(2) - 0.2 - i * 0.02) / 0.3) * ga
        if a <= 0: continue
        x = gx0 + c * cell; y = gy0 + r * cell * 1.25
        col = lerp_col((0.75, 0.75, 0.75), col_at[i], reveal)
        ctx.set_source_rgba(*col, a)
        ctx.arc(x, y - 16, 12, 0, 2 * math.pi); ctx.fill()
        rrect(ctx, x - 14, y, 28, 34, 10); ctx.fill()
    # calendar months during line 2-3
    ca = ease_out(prog(t, S(2) + 0.6, S(2) + 1.0)) * (1 - prog(t, S(4), S(4) + 0.4))
    m = 1 + int(5 * clamp((t - S(2) - 1.0) / 3.0))
    calendar(ctx, 900, 330, m, ca, 0.85, "ヶ月")
    if reveal > 0:
        la = ease_out(prog(t, S(3) + 1.0, S(3) + 1.6))
        ys = oy + 330 + 5 * cell * 1.25 + 60
        text(ctx, "40%", 250, ys, 72, PINK, la)
        text(ctx, "正常", 250, ys + 60, 36, GRAY, la, bold=False)
        text(ctx, "35%", 540, ys, 72, (1.0, 0.65, 0.78), la)
        text(ctx, "改善", 540, ys + 60, 36, GRAY, la, bold=False)
        text(ctx, "25%", 830, ys, 72, (0.55, 0.55, 0.55), la)
        text(ctx, "変化なし", 830, ys + 60, 36, GRAY, la, bold=False)
    sa = ease_out(prog(t, S(2) + 0.2, S(2) + 0.8))
    if sa > 0:
        text(ctx, "55人", W / 2, oy + 290, 44, GRAY, sa)


# ---------- 05 サプリ ----------
def bottle(ctx, x, y, s, col, a):
    ctx.set_source_rgba(*col, a)
    rrect(ctx, x - 13 * s, y - 20 * s, 26 * s, 40 * s, 6 * s); ctx.fill()
    ctx.rectangle(x - 8 * s, y - 28 * s, 16 * s, 8 * s); ctx.fill()


def draw05(ctx, t, b):
    S, E = b.S, b.E
    # top: supplement guy, coins flying, gauge flat
    ap = ease_out(prog(t, 0.3, 0.9))
    gy = 800
    p = POSES["neutral"]
    if t > S(5):
        p = mix_pose(p, POSES["proud"], ease_io(prog(t, S(5) + 0.8, S(5) + 1.3)))
    figure(ctx, 200, gy, p, ap, 0.95, hop(t, S(5) + 1.3, b.dur - 0.6), shirt=lerp_col(SHIRT_TOP, SHIRT_BOT, prog(t, S(5), S(5) + 0.8)))
    hold = 1 - ease_io(prog(t, S(5), S(5) + 0.6))
    if ap > 0 and hold > 0:
        bottle(ctx, 300, 520, 2.2, PINK, ap * hold)
    # coins flying away from figure
    coa = prog(t, S(0) + 0.6, S(0) + 1.0) * (1 - prog(t, S(5), S(5) + 0.5))
    if coa > 0:
        for i in range(6):
            ph = (t * 0.6 + i / 6) % 1
            x = lerp(320, 980, ph); y = 300 - math.sin(ph * math.pi) * 140 + i * 6
            ctx.set_source_rgba(*AMBER, coa * (1 - ph))
            ctx.arc(x, y, 22, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(0.6, 0.4, 0.1, coa * (1 - ph)); ctx.set_line_width(4)
            ctx.arc(x, y, 14, 0, 2 * math.pi); ctx.stroke()
    ga = ease_out(prog(t, S(0) + 0.8, S(0) + 1.4))
    wob = 0.5 + 0.01 * math.sin(t * 3)
    gauge(ctx, 520, 580, 450, wob, (0.55, 0.55, 0.55), 1, "T", ga)
    # moon + dumbbell at end
    ea = ease_out(prog(t, S(5) + 0.4, S(5) + 0.9))
    if ea > 0:
        moon(ctx, 620, 330, 50, ea)
        cx, cy = 830, 330
        ctx.set_source_rgba(*WHITE, ea); ctx.set_line_width(12)
        ctx.move_to(cx - 60, cy); ctx.line_to(cx + 60, cy); ctx.stroke()
        for dx in (-60, 60):
            rrect(ctx, cx + dx - 16, cy - 40, 32, 80, 8); ctx.fill()
    # bottom: 50 bottles grid
    oy = 960
    cols, cell = 10, 84
    x0, y0 = W / 2 - cols * cell / 2 + cell / 2, oy + 420
    claim = prog(t, S(2) + 0.2, S(2) + 1.4)
    data = prog(t, S(3) + 0.4, S(3) + 1.2)
    nodata = prog(t, S(4) + 0.3, S(4) + 1.1)
    order = [(i * 7) % 50 for i in range(50)]
    rank = {v: k for k, v in enumerate(order)}
    for i in range(50):
        r, c = divmod(i, cols)
        a = clamp((t - S(1) - 0.3 - i * 0.025) / 0.3)
        if a <= 0: continue
        x = x0 + c * cell; y = y0 + r * cell * 1.15
        k = rank[i]
        col = (0.7, 0.7, 0.7)
        dim = 1.0
        if data > 0 or nodata > 0:
            if k < 12:
                col = PINK
            elif k < 12 + 31:
                dim = lerp(1, 0.3, nodata)
        bottle(ctx, x, y, 1.15, col, a * dim)
        # claim tag (45 of 50)
        if k < 45 and claim * 45 > k and data == 0:
            ctx.set_source_rgba(*PINK, 0.9)
            ctx.move_to(x + 16, y - 40); ctx.line_to(x + 30, y - 22); ctx.line_to(x + 2, y - 22); ctx.close_path(); ctx.fill()
        if 12 <= k < 43 and nodata > 0:
            text(ctx, "?", x, y + 14, 40, WHITE, nodata)
        if k < 12 and data > 0:
            checkmark(ctx, x + 20, y - 26, back_out(data), PINK, 14)
    # labels
    if claim > 0 and data == 0:
        text(ctx, "90%", W / 2, oy + 300, 60, PINK, ease_out(claim))
    if data > 0:
        text(ctx, "25%", 300, oy + 300, 64, PINK, ease_out(data))
        text(ctx, "根拠あり", 300, oy + 340, 32, GRAY, ease_out(data), bold=False)
    if nodata > 0:
        text(ctx, "62%", 780, oy + 300, 64, WHITE, ease_out(nodata))
        text(ctx, "データなし", 780, oy + 340, 32, GRAY, ease_out(nodata), bold=False)
    sa = ease_out(prog(t, S(1) + 0.4, S(1) + 1.0))
    if sa > 0 and claim == 0:
        text(ctx, "50種類", W / 2, oy + 300, 50, GRAY, sa)


SCENES = {
    "yoru02": dict(labels=("5時間睡眠", "8時間睡眠"), draw=draw02),
    "yoru03": dict(labels=("脂肪を減らす前", "脂肪を減らした後"), draw=draw03),
    "yoru04": dict(labels=("やり方", "55人の結果"), draw=draw04),
    "yoru05": dict(labels=("サプリを飲む男", "50種類を調べたら"), draw=draw05),
}


# ---------- 06 時間 ----------
def stopwatch(ctx, cx, cy, r, frac, a=1.0, col=PINK):
    if a <= 0: return
    ctx.new_path()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(10)
    ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.stroke()
    rrect(ctx, cx - 18, cy - r - 34, 36, 24, 6); ctx.fill()
    if frac > 0:
        ctx.set_source_rgba(*col, a * 0.85)
        ctx.move_to(cx, cy); ctx.arc(cx, cy, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ang = -math.pi / 2 + 2 * math.pi * frac
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ang) * (r - 20), cy + math.sin(ang) * (r - 20)); ctx.stroke()


def draw06(ctx, t, b):
    S, E = b.S, b.E
    # top: stopwatch counting to 5.4 min with couple figures
    ap = ease_out(prog(t, 0.3, 0.9))
    ctx.save(); ctx.translate(0, 0)
    figure(ctx, 150, 800, POSES["neutral"], ap, 0.8, shirt=SHIRT_BOT)
    figure(ctx, 280, 800, POSES["neutral"], ap, 0.8, shirt=(0.55, 0.75, 1.0), hair=(0.35, 0.2, 0.12))
    ctx.restore()
    if ap > 0:
        ctx.set_source_rgba(*PINK, ap); heart(ctx, 215, 470, 26)
    sw = ease_out(prog(t, S(1), S(1) + 0.5))
    frac = 5.4 / 10 * ease_out(prog(t, S(1) + 0.5, S(2) + 0.6))
    stopwatch(ctx, 720, 520, 170, frac, sw)
    mins = 10 * frac
    if sw > 0:
        na = ease_out(prog(t, S(2), S(2) + 0.4))
        text(ctx, f"{mins:.1f}", 720, 790, 84, WHITE if na > 0 else GRAY, sw)
        text(ctx, "分", 840, 790, 40, WHITE, sw)
        ga = ease_out(prog(t, S(1) + 0.3, S(1) + 0.9))
        text(ctx, "500組", 720, 300, 44, GRAY, ga)
    # bottom: age bars (line 3) then range (line 4)
    oy = 960
    aa = ease_out(prog(t, S(3), S(3) + 0.5)) * (1 - prog(t, S(4) - 0.1, S(4) + 0.3))
    if aa > 0:
        rows = [("18〜30歳", 6.5), ("31〜50歳", 5.4), ("51歳〜", 4.3)]
        for i, (lab, v) in enumerate(rows):
            y = oy + 380 + i * 150
            g = ease_out(prog(t, S(3) + 0.3 + i * 0.5, S(3) + 1.0 + i * 0.5))
            text(ctx, lab, 250, y + 16, 40, WHITE, aa, align="right")
            ctx.set_source_rgba(*DARK, aa); rrect(ctx, 290, y - 28, 600, 56, 14); ctx.fill()
            ctx.set_source_rgba(*PINK, aa); rrect(ctx, 290, y - 28, max(600 * v / 7 * g, 28), 56, 14); ctx.fill()
            text(ctx, f"{v}", 290 + 600 * v / 7 * g + 70, y + 18, 50, WHITE, aa * g)
    ra = ease_out(prog(t, S(4), S(4) + 0.5))
    if ra > 0:
        # log-scale range 0.55..44.1 min with 80x
        def X(m): return 140 + 800 * (math.log(m) - math.log(0.4)) / (math.log(60) - math.log(0.4))
        y = oy + 520
        span = ease_out(prog(t, S(4) + 0.3, S(4) + 2.0))
        x0, x1 = X(0.55), lerp(X(0.55), X(44.1), span)
        ctx.set_source_rgba(*PINK, ra); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
        for xx, lab in ((x0, "33秒"), (X(44.1), "44分")):
            if xx <= x1 + 1:
                ctx.set_source_rgba(*WHITE, ra); ctx.arc(xx, y, 20, 0, 2 * math.pi); ctx.fill()
                text(ctx, lab, xx, y + 90, 46, WHITE, ra)
        xm = X(5.4)
        ctx.set_source_rgba(*GRAY, ra); ctx.set_line_width(4); ctx.move_to(xm, y - 60); ctx.line_to(xm, y + 30); ctx.stroke()
        text(ctx, "5.4分", xm, y - 80, 36, GRAY, ra)
        ka = ease_out(prog(t, S(4) + 2.0, S(4) + 2.6))
        if ka > 0:
            text(ctx, "80倍", W / 2, oy + 380, 110, PINK, ka)
    # line 5: two figures with heart (bottom)
    fa = ease_out(prog(t, S(5), S(5) + 0.6))
    if fa > 0:
        ctx.set_source_rgba(0, 0, 0, fa); ctx.rectangle(0, oy + 230, W, 690); ctx.fill()
        p = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(5) + 0.4, S(5) + 0.9)))
        figure(ctx, 420, oy + 860, p, fa, 0.95, hop(t, S(5) + 0.9, b.dur - 0.6), shirt=SHIRT_BOT)
        figure(ctx, 660, oy + 860, p, fa, 0.95, hop(t, S(5) + 1.2, b.dur - 0.6), shirt=(0.55, 0.75, 1.0), hair=(0.35, 0.2, 0.12))
        ctx.set_source_rgba(*PINK, fa); heart(ctx, 540, oy + 420, 50 + 6 * math.sin(t * 5))


def heart(ctx, cx, cy, s):
    ctx.new_path()
    ctx.move_to(cx, cy + s * 0.9)
    ctx.curve_to(cx - s * 1.6, cy - s * 0.2, cx - s * 0.7, cy - s * 1.3, cx, cy - s * 0.45)
    ctx.curve_to(cx + s * 0.7, cy - s * 1.3, cx + s * 1.6, cy - s * 0.2, cx, cy + s * 0.9)
    ctx.fill()


# ---------- 07 朝立ち ----------
def draw07(ctx, t, b):
    S, E = b.S, b.E
    # top: sleeping person + hypnogram with REM blocks
    ap = ease_out(prog(t, 0.3, 0.9))
    wake = ease_io(prog(t, S(3) + 0.3, S(3) + 1.0))
    bed(ctx, 70, 330, 380, ap)
    if wake < 1:
        lying(ctx, 110, 290, "neutral", 0.6, WHITE, ap * (1 - wake), SHIRT_BOT, HAIR)
        zzz(ctx, 150, 250, t, ap * (1 - wake))
    if wake > 0:
        figure(ctx, 230, 380, POSES["neutral"], wake, 0.6, shirt=SHIRT_BOT)
        sa = wake
        ctx.set_source_rgba(*AMBER, sa); ctx.arc(110, 150, 40, 0, 2 * math.pi); ctx.fill()
        ctx.set_line_width(6)
        for k in range(8):
            a2 = k * math.pi / 4
            ctx.move_to(110 + math.cos(a2) * 55, 150 + math.sin(a2) * 55); ctx.line_to(110 + math.cos(a2) * 75, 150 + math.sin(a2) * 75); ctx.stroke()
    # hypnogram (right/top area) — REM periods ~ every 90 min, getting longer
    ha = ease_out(prog(t, S(1), S(1) + 0.6))
    gx0, gx1, gy = 120, 980, 640
    if ha > 0:
        draw = ease_out(prog(t, S(1) + 0.3, S(2) + 1.5))
        ctx.set_source_rgba(*GRAY, ha); ctx.set_line_width(3)
        ctx.move_to(gx0, gy + 120); ctx.line_to(gx1, gy + 120); ctx.stroke()
        text(ctx, "入眠", gx0, gy + 165, 30, GRAY, ha, bold=False)
        text(ctx, "朝", gx1, gy + 165, 30, GRAY, ha, bold=False)
        rem = [(0.17, 0.05), (0.37, 0.07), (0.58, 0.09), (0.80, 0.11), (0.97, 0.03)]
        # stage line
        pts = []
        for i in range(101):
            x = i / 100
            depth = 0.5 + 0.5 * math.cos(2 * math.pi * x / 0.21)
            depth *= (1 - 0.6 * x)
            r_on = any(s0 <= x <= s0 + w for s0, w in rem)
            y = gy - 10 if r_on else gy + 20 + depth * 80
            pts.append((gx0 + (gx1 - gx0) * x, y))
        n = int(len(pts) * draw)
        if n > 1:
            ctx.set_source_rgba(*WHITE, ha); ctx.set_line_width(5)
            ctx.move_to(*pts[0])
            for p_ in pts[1:n]: ctx.line_to(*p_)
            ctx.stroke()
        hl = ease_out(prog(t, S(2), S(2) + 0.8))
        for s0, w in rem:
            if s0 <= draw:
                x = gx0 + (gx1 - gx0) * s0; ww = (gx1 - gx0) * w
                ctx.set_source_rgba(*PINK, ha * (0.35 + 0.5 * hl)); rrect(ctx, x, gy - 60, ww, 40, 10); ctx.fill()
                if hl > 0:
                    text(ctx, "↑", x + ww / 2, gy - 75, 44, PINK, hl)
        if hl > 0:
            text(ctx, "レム睡眠", gx0 + 60, gy - 110, 36, PINK, hl, align="left")
        # morning wake marker
        if wake > 0:
            x = gx0 + (gx1 - gx0) * 0.985
            ctx.set_source_rgba(*AMBER, wake); ctx.arc(x, gy - 40, 22, 0, 2 * math.pi); ctx.fill()
    # bottom: age decline (illustrative)
    oy = 960
    ba = ease_out(prog(t, S(4), S(4) + 0.5))
    if ba > 0:
        ages = ["20代", "40代", "60代", "70代"]
        vals = [1.0, 0.8, 0.6, 0.45]
        for i, (ag, v) in enumerate(zip(ages, vals)):
            x = 230 + i * 210
            g = ease_out(prog(t, S(4) + 0.3 + i * 0.35, S(4) + 1.0 + i * 0.35))
            h = 380 * v * g
            ctx.set_source_rgba(*PINK, ba * (1 - i * 0.15)); rrect(ctx, x - 60, oy + 800 - h, 120, h, 14); ctx.fill()
            text(ctx, ag, x, oy + 860, 40, WHITE, ba)
        text(ctx, "イメージ", 980, oy + 340, 28, GRAY, ba, align="right", bold=False)
    # intro bottom figure (lines 0-3): healthy man, check
    ia = ease_out(prog(t, 0.5, 1.1)) * (1 - prog(t, S(4) - 0.2, S(4) + 0.2))
    if ia > 0:
        figure(ctx, 300, oy + 860, POSES["neutral"], ia, 0.95, shirt=SHIRT_BOT)
        ck = back_out(prog(t, S(1) + 1.0, S(1) + 1.5))
        if ck > 0:
            checkmark(ctx, 720, oy + 560, ck, PINK, 90)
            text(ctx, "健康な男性", 720, oy + 730, 46, WHITE, ck)
    # end: moon + sun + checklist icons
    ea = ease_out(prog(t, S(5), S(5) + 0.5))
    if ea > 0:
        ctx.set_source_rgba(0, 0, 0, ea); ctx.rectangle(0, oy + 300, W, 620); ctx.fill()
        p = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(5) + 0.4, S(5) + 0.9)))
        figure(ctx, 300, oy + 860, p, ea, 0.95, hop(t, S(5) + 0.9, b.dur - 0.6), shirt=SHIRT_BOT)
        moon(ctx, 720, oy + 500, 70, ea)
        ctx.set_source_rgba(*WHITE, ea); ctx.set_line_width(12)
        cx, cy = 720, oy + 700
        ctx.move_to(cx - 60, cy); ctx.line_to(cx + 60, cy); ctx.stroke()
        for dx in (-60, 60):
            rrect(ctx, cx + dx - 16, cy - 40, 32, 80, 8); ctx.fill()


# ---------- 08 有酸素運動 ----------
RUN_A = dict(la=(150, 60), ra=(20, 120), ll=40, rl=-10, hx=6, hy=0, lean=8, fist=1)
RUN_B = dict(la=(20, 120), ra=(150, 60), ll=-10, rl=40, hx=6, hy=0, lean=8, fist=1)
SIT2 = dict(la=(25, 70), ra=(25, 70), ll=70, rl=70, hx=0, hy=10, lean=-6, fist=0)


def draw08(ctx, t, b):
    S, E = b.S, b.E
    # top: blood vessel (artery) narrowing vs open, then sofa guy
    ap = ease_out(prog(t, 0.3, 0.9))
    # vessel graphic top-right
    va = ease_out(prog(t, S(1), S(1) + 0.5))
    def vessel(cx, cy, open_, a, label):
        if a <= 0: return
        ctx.set_source_rgba(0.85, 0.25, 0.3, a); rrect(ctx, cx - 220, cy - 60, 440, 120, 60); ctx.fill()
        ctx.set_source_rgba(*FAT, a); rrect(ctx, cx - 220, cy - 60, 440, 60 * (1 - open_), 30); ctx.fill()
        rrect(ctx, cx - 220, cy + 60 - 60 * (1 - open_), 440, 60 * (1 - open_), 30); ctx.fill()
        for i in range(5):
            ph = (t * (0.3 + 0.7 * open_) + i / 5) % 1
            ctx.set_source_rgba(1, 0.55, 0.6, a); ctx.arc(cx - 200 + 400 * ph, cy, 12 + 10 * open_, 0, 2 * math.pi); ctx.fill()
        text(ctx, label, cx, cy + 120, 36, GRAY, a, bold=False)
    vessel(680, 480, 0.35, va, "血管")
    figure(ctx, 200, 800, mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, S(1), S(1) + 0.6))), ap, 0.95, shirt=SHIRT_TOP)
    # bottom: running guy + weekly blocks
    oy = 960
    ra = ease_out(prog(t, 0.5, 1.1))
    run = t > S(3)
    if run:
        ph = (math.sin((t - S(3)) * 9) + 1) / 2
        p = mix_pose(RUN_A, RUN_B, ph)
        dy = -abs(math.sin((t - S(3)) * 9)) * 14
    else:
        p = POSES["neutral"]; dy = 0
    if t > S(5) + 0.6:
        p = mix_pose(p, POSES["proud"], ease_io(prog(t, S(5) + 0.6, S(5) + 1.1)))
    figure(ctx, 200, oy + 860, p, ra, 0.95, dy, shirt=SHIRT_BOT)
    wa = ease_out(prog(t, S(3), S(3) + 0.5))
    if wa > 0:
        days = ["月", "火", "水", "木", "金", "土", "日"]
        on = [0, 2, 4, 5]
        for i, d in enumerate(days):
            x = 440 + i * 85; y = oy + 420
            fill = ease_out(prog(t, S(3) + 0.6 + on.index(i) * 0.6, S(3) + 1.2 + on.index(i) * 0.6)) if i in on else 0
            ctx.set_source_rgba(*DARK, wa); rrect(ctx, x - 34, y, 68, 200, 12); ctx.fill()
            if fill > 0:
                ctx.set_source_rgba(*PINK, wa); rrect(ctx, x - 34, y + 200 * (1 - fill), 68, 200 * fill, 12); ctx.fill()
                text(ctx, "40", x, y - 18, 34, WHITE, fill)
            text(ctx, d, x, y + 250, 34, WHITE, wa, bold=False)
        ta = ease_out(prog(t, S(4), S(4) + 0.6))
        if ta > 0:
            text(ctx, "160", 640, oy + 800, 110, PINK, ta)
            text(ctx, "分/週", 800, oy + 800, 44, WHITE, ta, align="left")
        ma = ease_out(prog(t, S(3) + 2.6, S(3) + 3.2))
        calendar(ctx, 930, oy + 330, 6 if ma > 0 else 0, ma, 0.8, "ヶ月")
    # top vessel opens while running
    oa = ease_out(prog(t, S(4), S(4) + 0.6))
    if oa > 0:
        ctx.set_source_rgba(0, 0, 0, oa); ctx.rectangle(440, 380, 520, 260); ctx.fill()
        vessel(680, 480, lerp(0.35, 1.0, ease_io(prog(t, S(4), S(4) + 1.5))), oa, "血管")


# ---------- 09 サウナ ----------
def thermometer(ctx, cx, cy, level, a, col=RED):
    if a <= 0: return
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(8)
    rrect(ctx, cx - 26, cy - 200, 52, 230, 26); ctx.stroke()
    ctx.arc(cx, cy + 50, 44, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*col, a); ctx.arc(cx, cy + 50, 32, 0, 2 * math.pi); ctx.fill()
    h = 200 * level
    rrect(ctx, cx - 14, cy + 20 - h, 28, h + 20, 14); ctx.fill()


def draw09(ctx, t, b):
    S, E = b.S, b.E
    # top: sauna guy with heat waves, thermometer, calendar 3 months
    ap = ease_out(prog(t, 0.3, 0.9))
    ctx.set_source_rgba(0.45, 0.28, 0.16, ap)
    for i in range(4):
        rrect(ctx, 40, 860 - i * 30 - 6, 400, 12, 6); ctx.fill()
    figure(ctx, 230, 800, POSES["neutral"], ap, 0.85, shirt=(0.95, 0.95, 0.95))
    if ap > 0:
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1
            x = 120 + i * 110
            ctx.set_source_rgba(1, 0.5, 0.3, ap * (1 - ph) * 0.8); ctx.set_line_width(7)
            ctx.move_to(x, 380 - ph * 120)
            for k in range(1, 6):
                ctx.line_to(x + (14 if k % 2 else -14), 380 - ph * 120 - k * 24)
            ctx.stroke()
    ta = ease_out(prog(t, S(1), S(1) + 0.5))
    thermometer(ctx, 600, 520, 0.85, ta)
    if ta > 0:
        text(ctx, "80〜90℃", 600, 820, 44, WHITE, ta)
        text(ctx, "15分×週2", 840, 340, 42, WHITE, ta)
        m = 1 + int(2 * clamp((t - S(1) - 1.0) / 3.5))
        calendar(ctx, 840, 560, m, ta, 0.9, "ヶ月")
    # line 3: +3℃
    pa = ease_out(prog(t, S(3), S(3) + 0.5))
    if pa > 0:
        text(ctx, "+3℃", 600, 260, 84, RED, pa)
    # bottom: sperm count bar 223 -> 93 -> back
    oy = 960
    ba = ease_out(prog(t, S(1) + 1.0, S(1) + 1.6))
    if ba > 0:
        v = 223.0
        v = lerp(223, 93, ease_io(prog(t, S(2) + 0.5, S(2) + 2.5)))
        v = lerp(v, 223, ease_io(prog(t, S(4) + 0.3, S(4) + 1.8)))
        x0, wmax, y = 160, 760, oy + 560
        ctx.set_source_rgba(*DARK, ba); rrect(ctx, x0, y - 40, wmax, 80, 18); ctx.fill()
        col = lerp_col(PINK, (0.55, 0.55, 0.55), prog(t, S(2) + 0.5, S(2) + 2.5) * (1 - prog(t, S(4) + 0.3, S(4) + 1.8)))
        ctx.set_source_rgba(*col, ba); rrect(ctx, x0, y - 40, wmax * v / 223, 80, 18); ctx.fill()
        text(ctx, f"{int(round(v))}", x0 + wmax * v / 223 - 60, y - 70, 80, WHITE, ba)
        text(ctx, "百万", x0 + wmax * v / 223 + 40, y - 70, 36, GRAY, ba, align="left")
        text(ctx, "精子の数", x0, y + 100, 40, GRAY, ba, align="left", bold=False)
        # tadpoles
        n = int(12 * v / 223)
        for i in range(12):
            al = ba if i < n else ba * 0.12
            x = 220 + (i % 6) * 120 + math.sin(t * 4 + i) * 10; yy = oy + 760 + (i // 6) * 80
            ctx.set_source_rgba(1, 1, 1, al); ctx.arc(x, yy, 13, 0, 2 * math.pi); ctx.fill()
            ctx.set_line_width(5); ctx.move_to(x - 13, yy)
            ctx.curve_to(x - 35, yy - 12 * math.sin(t * 8 + i), x - 50, yy + 12 * math.sin(t * 8 + i), x - 70, yy); ctx.stroke()
        ra = ease_out(prog(t, S(4) + 0.3, S(4) + 0.8))
        if ra > 0:
            calendar(ctx, 960, oy + 340, 6, ra, 0.75, "ヶ月後")
    # end: sauna dimmed, couple heart
    ea = ease_out(prog(t, S(5), S(5) + 0.5))
    if ea > 0:
        ctx.set_source_rgba(0, 0, 0, ea); ctx.rectangle(0, 200, W, 720); ctx.fill()
        figure(ctx, 380, 820, mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(5) + 0.4, S(5) + 0.9))), ea, 0.85, shirt=SHIRT_BOT)
        figure(ctx, 620, 820, POSES["neutral"], ea, 0.85, shirt=(0.55, 0.75, 1.0), hair=(0.35, 0.2, 0.12))
        ctx.set_source_rgba(*PINK, ea); heart(ctx, 500, 400, 46)


# ---------- 10 禁煙 ----------
def cigarette(ctx, x, y, a, lit=True, t=0):
    if a <= 0: return
    ctx.set_source_rgba(0.95, 0.95, 0.95, a); rrect(ctx, x, y - 12, 150, 24, 6); ctx.fill()
    ctx.set_source_rgba(0.85, 0.55, 0.3, a); rrect(ctx, x, y - 12, 44, 24, 6); ctx.fill()
    if lit:
        ctx.set_source_rgba(1, 0.4, 0.2, a); ctx.arc(x + 152, y, 10, 0, 2 * math.pi); ctx.fill()
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1
            ctx.set_source_rgba(0.7, 0.7, 0.7, a * (1 - ph) * 0.7)
            ctx.arc(x + 160 + math.sin(ph * 6 + i) * 14, y - 30 - ph * 120, 12 + ph * 16, 0, 2 * math.pi); ctx.fill()


def draw10(ctx, t, b):
    S, E = b.S, b.E
    for top in (True, False):
        oy = 0 if top else 960
        ap = ease_out(prog(t, 0.3 if top else 0.5, 0.9 if top else 1.1))
        gy = oy + 820 + (0 if top else 40)
        p = POSES["neutral"]
        if not top:
            p = mix_pose(p, POSES["proud"], ease_io(prog(t, S(2) + 0.5, S(2) + 1.0)))
        else:
            p = mix_pose(p, POSES["worried"], ease_io(prog(t, S(3) + 0.3, S(3) + 0.9)))
        figure(ctx, 200, gy, p, ap, 0.95, hop(t, S(2) + 1.0, S(3)) if not top else 0, shirt=SHIRT_TOP if top else SHIRT_BOT)
        if top:
            cigarette(ctx, 300, gy - 330, ap, True, t)
        else:
            if ap > 0:
                cigarette(ctx, 300, gy - 330, ap * 0.6, False)
                xmark(ctx, 375, gy - 330, back_out(prog(t, S(0) + 1.5, S(0) + 2.0)), 50)
        # 1 year calendar
        ca = ease_out(prog(t, S(1) + 0.3, S(1) + 0.8))
        m = 1 + int(11 * clamp((t - S(1) - 0.8) / max(E(1) - S(1) - 1.0, 0.1)))
        calendar(ctx, 900, oy + 300 + (0 if top else 40), m, ca, 0.8, "ヶ月")
        # result
        ry = oy + 600 + (0 if top else 40)
        if not top:
            ra = ease_out(prog(t, S(2) + 0.2, S(2) + 0.8))
            if ra > 0:
                g = ease_out(prog(t, S(2) + 0.4, S(2) + 1.6))
                ctx.set_source_rgba(*DARK, ra); rrect(ctx, 460, ry - 40, 480, 80, 18); ctx.fill()
                ctx.set_source_rgba(*PINK, ra); rrect(ctx, 460, ry - 40, max(480 * 0.25 * g, 30), 80, 18); ctx.fill()
                text(ctx, "25%以上", 700, ry + 140, 84, PINK, ra)
                text(ctx, "改善", 700, ry + 210, 40, GRAY, ra, bold=False)
        else:
            ra = ease_out(prog(t, S(3), S(3) + 0.6))
            if ra > 0:
                ctx.set_source_rgba(*DARK, ra); rrect(ctx, 460, ry - 40, 480, 80, 18); ctx.fill()
                text(ctx, "0人", 700, ry + 140, 84, GRAY, ra)
                text(ctx, "改善", 700, ry + 210, 40, GRAY, ra, bold=False)
    # line 4: vessel damaged by smoke (top overlay)
    va = ease_out(prog(t, S(4), S(4) + 0.5)) * (1 - prog(t, S(5), S(5) + 0.4))
    if va > 0:
        ctx.set_source_rgba(0, 0, 0, va); ctx.rectangle(420, 200, 660, 720); ctx.fill()
        cx, cy = 720, 480
        ctx.set_source_rgba(0.85, 0.25, 0.3, va); rrect(ctx, cx - 240, cy - 60, 480, 120, 60); ctx.fill()
        ctx.set_source_rgba(0.35, 0.3, 0.3, va)
        for i in range(6):
            ctx.arc(cx - 200 + i * 80, cy - 50 + (i % 2) * 100, 26, 0, 2 * math.pi); ctx.fill()
        for i in range(3):
            ph = (t * 0.25 + i / 3) % 1
            ctx.set_source_rgba(1, 0.55, 0.6, va); ctx.arc(cx - 220 + 440 * ph, cy, 12, 0, 2 * math.pi); ctx.fill()
        text(ctx, "血管", cx, cy + 130, 36, GRAY, va, bold=False)
    # end: -1 per day
    ea = ease_out(prog(t, S(5), S(5) + 0.5))
    if ea > 0:
        cx, cy = 720, 480
        ctx.set_source_rgba(0, 0, 0, ea); ctx.rectangle(420, 200, 660, 720); ctx.fill()
        cigarette(ctx, cx - 75, cy, ea, False)
        text(ctx, "−1本", cx, cy + 140, 90, PINK, ea)
        text(ctx, "/日", cx + 130, cy + 140, 40, WHITE, ea, align="left")


SCENES.update({
    "yoru06": dict(labels=("500組の平均", "人によって全然ちがう"), draw=draw06),
    "yoru07": dict(labels=("寝ている間", "健康な男性なら"), draw=draw07),
    "yoru08": dict(labels=("運動しない", "週160分の有酸素運動"), draw=draw08),
    "yoru09": dict(labels=("サウナに通う", "精子の数"), draw=draw09, thumb_t=lambda b: b.E(3)),
    "yoru10": dict(labels=("吸い続けた人", "やめた人"), draw=draw10),
})


# ---------- 11 考える回数 ----------
def tally(ctx, cx, cy, n, a, press=0.0, s=1.0):
    """手持ちのカウンター(数取器)。press=0〜1でボタンが沈む。"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.set_source_rgba(*PINK, a); rrect(ctx, 20, -150 + 18 * press, 60, 60, 14); ctx.fill()
    ctx.set_source_rgba(0.78, 0.80, 0.85, a); ctx.arc(0, 0, 112, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.55, 0.58, 0.65, a); ctx.set_line_width(8); ctx.arc(0, 0, 112, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(0.08, 0.08, 0.1, a); rrect(ctx, -88, -42, 176, 84, 12); ctx.fill()
    text(ctx, n, 0, 23, 62, WHITE, a)
    ctx.restore()


def onigiri(ctx, cx, cy, s, a):
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(s * 0.5)
    ctx.new_path(); ctx.move_to(cx, cy - s * 0.65); ctx.line_to(cx + s * 0.7, cy + s * 0.55); ctx.line_to(cx - s * 0.7, cy + s * 0.55); ctx.close_path()
    ctx.fill_preserve(); ctx.stroke()
    ctx.set_source_rgba(0.12, 0.2, 0.16, a); ctx.rectangle(cx - s * 0.32, cy + s * 0.15, s * 0.64, s * 0.65); ctx.fill()


def draw11(ctx, t, b):
    S, E = b.S, b.E
    oy = 960
    # 上: 考えごとが止まらない男。ウワサどおりなら8,000回以上
    ap = ease_out(prog(t, 0.3, 0.9))
    pose = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, S(1), S(1) + 0.6)))
    pose = mix_pose(pose, POSES["neutral"], ease_io(prog(t, S(3), S(3) + 0.6)))
    figure(ctx, 230, 830, pose, ap, 0.95, shirt=SHIRT_TOP)
    ba = ease_out(prog(t, 0.5, 1.0))
    false_ = ease_out(prog(t, S(3) + 0.2, S(3) + 0.8))
    if ba > 0:
        ctx.set_source_rgba(*DARK, ba)
        for x, y, r in ((330, 490, 13), (372, 448, 22)):
            ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
        rrect(ctx, 400, 230, 600, 400, 90); ctx.fill()
        # 吹き出しの中: 1個のハート → どんどん増えるハート
        one = 1 - prog(t, S(1), S(1) + 0.3)
        if one > 0:
            ctx.set_source_rgba(*PINK, ba * one); heart(ctx, 590, 430, 64 + 8 * math.sin(t * 6))
            text(ctx, "7", 775, 465, 130, WHITE, ba * one)
            text(ctx, "秒に1回", 775, 545, 46, WHITE, ba * one)
        k = prog(t, S(1) + 0.2, E(1) - 0.3)
        cols, rows = 14, 8
        n = int(cols * rows * k)
        g = lerp_col(PINK, (0.42, 0.42, 0.46), false_)
        ctx.set_source_rgba(*g, ba)
        for i in range(n):
            heart(ctx, 453 + (i % cols) * 38, 282 + (i // cols) * 43, 12)
    ca = ease_out(prog(t, S(1) + 0.1, S(1) + 0.5))
    if ca > 0:
        v = int(8000 * ease_io(prog(t, S(1) + 0.2, E(1) - 0.3)))
        col = lerp_col(WHITE, GRAY, false_)
        text(ctx, f"{v:,}", 640, 765, 100, col, ca)
        text(ctx, "回以上", 850, 765, 44, col, ca)
    xmark(ctx, 700, 432, pop(t, S(3) + 0.4), 120)

    # 下: カウンターで1週間数える
    ia = ease_out(prog(t, 0.6, 1.2)) * (1 - prog(t, S(3) - 0.15, S(3) + 0.15))
    if ia > 0:
        run = clamp((t - S(2) - 0.3) / max(E(2) - S(2) - 0.4, 0.1))
        cnt = int(133 * run)  # 19回×7日のイメージ
        press = max(0, math.sin(19 * run * 2 * math.pi)) if 0 < run < 1 else 0
        ctx.push_group()
        figure(ctx, 230, oy + 850, POSES["neutral"], 1, 0.95, shirt=SHIRT_BOT)
        tally(ctx, 560, oy + 620, f"{cnt:04d}", 1, press, 1.25)
        da = ease_out(prog(t, S(2) + 0.2, S(2) + 0.7))
        calendar(ctx, 880, oy + 600, 1 + int(6 * run), da, 1.0)
        text(ctx, "283人", 560, oy + 400, 64, WHITE, da)
        text(ctx, "イメージ", 560, oy + 835, 32, GRAY, da, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ia)
    # 中央値の棒グラフ
    aa = ease_out(prog(t, S(3) + 0.15, S(3) + 0.45)) * (1 - prog(t, S(4) - 0.15, S(4) + 0.1))
    if aa > 0:
        ctx.push_group()
        for i, (v, st) in enumerate(((19, 0.5), (18, 1.9), (11, 2.6))):
            y = oy + 400 + i * 165
            g = ease_out(prog(t, S(3) + st, S(3) + st + 0.7))
            show = ease_out(prog(t, S(3) + st - 0.3, S(3) + st))
            if i == 0:
                ctx.set_source_rgba(*PINK, show); heart(ctx, 150, y, 40)
            elif i == 1:
                onigiri(ctx, 150, y, 42, show)
            else:
                moon(ctx, 150, y, 40, show)
            c = PINK if i == 0 else (0.5, 0.5, 0.56)
            ctx.set_source_rgba(*DARK, show); rrect(ctx, 230, y - 42, 600, 84, 18); ctx.fill()
            if g > 0.05:
                ctx.set_source_rgba(*c, show); rrect(ctx, 230, y - 42, 600 * v / 20 * g, 84, 18); ctx.fill()
            text(ctx, f"{int(round(v * g))}", 905, y + 30, 84 if i == 0 else 70, WHITE, show)
            text(ctx, "回", 985, y + 28, 38, WHITE, show)
        text(ctx, "男性の1日の回数(中央値)", W / 2, oy + 860, 36, GRAY, 1, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(aa)
    # 1回の人と388回の人
    ra = ease_out(prog(t, S(4) + 0.1, S(4) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.18))
    if ra > 0:
        ctx.push_group()
        ctx.set_source_rgba(*PINK, 1); heart(ctx, 230, oy + 560, 14 * pop(t, S(4) + 0.5))
        text(ctx, "1", 215, oy + 850, 110, WHITE, ease_out(prog(t, S(4) + 0.4, S(4) + 0.8)))
        text(ctx, "回", 290, oy + 850, 44, WHITE, ease_out(prog(t, S(4) + 0.4, S(4) + 0.8)))
        mid = lerp(S(4), E(4), 0.48)
        k = ease_io(prog(t, mid, E(4) - 0.8)); n = int(388 * k)
        ctx.set_source_rgba(*PINK, 1)
        for i in range(n):
            heart(ctx, 432 + (i % 28) * 20.5, oy + 345 + (i // 28) * 28, 8)
        na = ease_out(prog(t, mid + 0.2, mid + 0.4))
        text(ctx, f"{n}", 690, oy + 850, 130, PINK, na)
        text(ctx, "回", 850, oy + 850, 48, WHITE, na)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ra)
    # 最後: 比べなくていい2人
    fa = ease_out(prog(t, S(5) + 0.18, S(5) + 0.6))
    if fa > 0:
        p = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(5) + 0.4, S(5) + 0.9)))
        figure(ctx, 250, oy + 850, p, fa, 0.95, hop(t, S(5) + 0.9, b.dur - 0.6), shirt=SHIRT_BOT)
        figure(ctx, 830, oy + 850, p, fa, 0.95, hop(t, S(5) + 1.2, b.dur - 0.6), shirt=(0.55, 0.75, 1.0), hair=(0.35, 0.2, 0.12))
        m = lerp(S(5), E(5), 0.5)
        c = int(3 * prog(t, m, E(5) + 0.4))
        tally(ctx, 540, oy + 620, f"{c:04d}", fa, max(0, math.sin(3 * prog(t, m, E(5) + 0.4) * 2 * math.pi)), 1.15)


SCENES["yoru11"] = dict(labels=("7秒に1回のウワサ", "数えてみたら"), draw=draw11, thumb_t=lambda b: b.E(3) - 0.3)


# ---------- 12 カップルの平均回数 ----------
SHIRT_2 = (0.55, 0.75, 1.0)
HAIR_2 = (0.35, 0.2, 0.12)


def couple(ctx, x1, x2, ground, pose, a, scale=0.85, dy1=0, dy2=0, dull=False):
    figure(ctx, x1, ground, pose, a, scale, dy1, shirt=SHIRT_TOP if dull else SHIRT_BOT)
    if a > 0:  # 2人目は長めの髪
        ctx.set_source_rgba(*HAIR_2, a)
        s = scale
        hy = ground + dy2 - 372 * s + pose["hy"] * s
        rrect(ctx, x2 - 41 * s + pose["hx"] * s, hy - 10 * s, 82 * s, 84 * s, 22 * s); ctx.fill()
    figure(ctx, x2, ground, pose, a, scale, dy2, shirt=(0.40, 0.47, 0.60) if dull else SHIRT_2, hair=HAIR_2)


def axes12(ctx, x0, y0, w, h, a):
    ctx.set_source_rgba(*GRAY, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0 - h); ctx.line_to(x0, y0); ctx.line_to(x0 + w, y0); ctx.stroke()


def draw12(ctx, t, b):
    S, E = b.S, b.E
    oy = 960
    # ---- 上: 2人と1週間 → 「多いほど幸せ」の思い込み
    ap = ease_out(prog(t, 0.2, 0.8))
    chart_t = S(2) + 0.1
    ng = ease_out(prog(t, S(3) + 0.3, S(3) + 0.9))
    pose = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, chart_t, chart_t + 0.6)))
    pose = mix_pose(pose, POSES["worried"], ease_io(prog(t, S(3) + 0.3, S(3) + 0.9)))
    couple(ctx, 122, 342, 840, pose, ap, 0.85, dull=True)
    wk = ease_out(prog(t, 0.4, 0.9)) * (1 - prog(t, chart_t - 0.2, chart_t + 0.1))
    if wk > 0:
        ctx.push_group()
        ans = prog(t, S(1) + 1.0, S(1) + 1.2)
        for i, d in enumerate("月火水木金土日"):
            x = 462 + i * 80
            k = pop(t, 0.5 + i * 0.07, 0.35)
            if k <= 0: continue
            ctx.set_source_rgba(*DARK, 1); rrect(ctx, x, 560, 70, 110, 14); ctx.fill()
            text(ctx, d, x + 35, 540, 34, GRAY, 1, bold=False)
            if ans <= 0:
                ctx.set_source_rgba(*PINK, 0.35 + 0.65 * max(0, math.sin(t * 5 - i * 0.9))); heart(ctx, x + 35, 615, 20)
            elif i == 5:
                ctx.set_source_rgba(*PINK, 1); heart(ctx, x + 35, 615, 26 * pop(t, S(1) + 1.0))
        text(ctx, "週", 525, 435, 64, WHITE)
        if ans <= 0:
            text(ctx, "?", 715, 440, 190, PINK)
        else:
            text(ctx, "約1", 710, 440, 160, PINK, ans)
        text(ctx, "回", 895, 435, 64, WHITE)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(wk)
    ca = ease_out(prog(t, chart_t + 0.1, chart_t + 0.5))
    if ca > 0:
        x0, y0, w, h = 500, 740, 500, 440
        axes12(ctx, x0, y0, w, h, ca)
        col = lerp_col(PINK, (0.42, 0.42, 0.46), ng)
        g = ease_io(prog(t, chart_t + 0.4, chart_t + 1.8))
        ctx.set_source_rgba(*col, ca); ctx.set_line_width(16)
        if g > 0.01:
            ctx.move_to(x0 + 30, y0 - 40); ctx.line_to(x0 + 30 + 440 * g, y0 - 40 - 360 * g); ctx.stroke()
            heart(ctx, x0 + 30 + 440 * g, y0 - 40 - 360 * g, 34)
        text(ctx, "幸福度", x0 + 8, y0 - h - 22, 34, GRAY, ca, bold=False)
        text(ctx, "回数", x0 + w - 30, y0 + 48, 34, GRAY, ca, bold=False)
        text(ctx, "イメージ", x0 + 60, y0 + 48, 30, GRAY, ca, bold=False)
        xmark(ctx, x0 + 250, y0 - 215, pop(t, S(3) + 0.4), 110)

    # ---- 下1: 3万人
    sw = lerp(S(2), E(2), 0.42)   # 人の群れ → グラフ
    ga = ease_out(prog(t, 0.5, 1.0)) * (1 - prog(t, sw - 0.2, sw + 0.1))
    if ga > 0:
        ctx.push_group()
        cols, rows = 15, 5
        lit = prog(t, S(2), sw - 0.3)
        for i in range(cols * rows):
            x = 120 + (i % cols) * 60; y = oy + 330 + (i // cols) * 88
            on = i < cols * rows * lit
            ctx.set_source_rgba(*(PINK if on else (0.30, 0.30, 0.34)), 1)
            ctx.new_path(); ctx.arc(x, y, 15, 0, 2 * math.pi); ctx.fill()
            rrect(ctx, x - 20, y + 18, 40, 42, 14); ctx.fill()
        na = ease_out(prog(t, S(2), S(2) + 0.3))
        text(ctx, f"{int(30645 * ease_out(lit)):,}", 510, oy + 850, 110, WHITE, na)
        text(ctx, "人", 775, oy + 850, 52, WHITE, na)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ga)
    # ---- 下2: 週1回で頭打ちのグラフ
    gr = ease_out(prog(t, sw + 0.1, sw + 0.4)) * (1 - prog(t, S(4) - 0.15, S(4) + 0.1))
    if gr > 0:
        ctx.push_group()
        x0, y0, w, h = 130, oy + 780, 850, 440
        axes12(ctx, x0, y0, w, h, 1)
        xm, ym = x0 + 430, y0 - 340
        up = ease_io(prog(t, sw + 0.3, E(2) - 0.2))
        fl = ease_io(prog(t, S(3) + 0.5, E(3) - 0.3))
        if up >= 1:
            ctx.set_source_rgba(*WHITE, 0.6); ctx.set_line_width(4); ctx.set_dash([12, 12])
            ctx.move_to(xm, ym); ctx.line_to(xm, y0); ctx.stroke(); ctx.set_dash([])
        ctx.set_line_width(18); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*PINK, 1)
        px, py = x0 + 30, y0 - 50
        ctx.move_to(px, py)
        for i in range(1, 41):
            u = up * i / 40
            px = lerp(x0 + 30, xm, u); py = lerp(y0 - 50, ym, math.sin(u * math.pi / 2) * 0.35 + u * 0.65)
            ctx.line_to(px, py)
        ctx.stroke()
        if fl > 0:
            ctx.set_source_rgba(0.75, 0.75, 0.8, 1)
            px = lerp(xm, x0 + w - 50, fl); py = ym
            ctx.move_to(xm, ym); ctx.line_to(px, py); ctx.stroke()
        ctx.set_source_rgba(*PINK, 1); heart(ctx, px, py, 36)
        text(ctx, "幸福度", x0 + 20, y0 - h - 22, 34, GRAY, bold=False)
        text(ctx, "月1回未満", x0 + 80, y0 + 52, 34, GRAY, bold=False)
        text(ctx, "週1回", xm, y0 + 58, 54, WHITE, prog(t, E(2) - 0.5, E(2) - 0.2))
        text(ctx, "週4回以上", x0 + w - 70, y0 + 52, 34, GRAY, bold=False)
        text(ctx, "イメージ", W / 2, oy + 900, 30, GRAY, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(gr)
    # ---- 下3: 満足度の差の比較(効果量 d=.91 と .42)
    da = ease_out(prog(t, S(4) + 0.1, S(4) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.15))
    if da > 0:
        ctx.push_group()
        mid = lerp(S(4), E(4), 0.50)
        for i, (v, st, l1, c) in enumerate(((0.91, S(4) + 0.4, "月1回未満 → 週1回", PINK),
                                            (0.42, mid, "年収 約2万ドル → 約6万ドル", (0.5, 0.5, 0.56)))):
            y = oy + 450 + i * 220
            sh = ease_out(prog(t, st - 0.25, st)); g = ease_out(prog(t, st, st + 0.9))
            text(ctx, l1, 110, y - 72, 48, WHITE, sh, align="left")
            ctx.set_source_rgba(*DARK, sh); rrect(ctx, 110, y - 42, 860, 92, 18); ctx.fill()
            if g > 0.03:
                ctx.set_source_rgba(*c, sh); rrect(ctx, 110, y - 42, 860 * v * g, 92, 18); ctx.fill()
        text(ctx, "生活満足度の差(335人の調査)", W / 2, oy + 830, 36, GRAY, 1, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(da)
    # ---- 下4: 2人で話す
    fa = ease_out(prog(t, S(5) + 0.15, S(5) + 0.55))
    if fa > 0:
        m = lerp(S(5), E(5), 0.5)
        couple(ctx, 330, 750, oy + 850, POSES["neutral"], fa, 0.95, hop(t, m, b.dur - 0.6, 26), hop(t, m + 0.3, b.dur - 0.6, 26))
        for i, bx in enumerate((330, 750)):
            k = pop(t, m + i * 0.45)
            if k > 0:
                ctx.save(); ctx.translate(bx, oy + 335); ctx.scale(k, k)
                ctx.set_source_rgba(*WHITE, 1); rrect(ctx, -105, -75, 210, 120, 46); ctx.fill()
                ctx.move_to(-20, 40); ctx.line_to(20, 40); ctx.line_to(0, 74); ctx.close_path(); ctx.fill()
                ctx.set_source_rgba(*(PINK if i == 0 else SHIRT_2), 1); heart(ctx, 0, -15, 34)
                ctx.restore()


SCENES["yoru12"] = dict(labels=("多いほど幸せ？", "3万人を調べたら"), draw=draw12, thumb_t=lambda b: b.E(3) - 0.28)


# ---------- 13 精子の数は50年で半分以下に ----------
def tadpole(ctx, x, y, t, i, a, col=WHITE, k=1.0):
    if a <= 0: return
    ctx.new_path()
    ctx.set_source_rgba(*col, a); ctx.arc(x, y, 14 * k, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(5 * k); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    w = math.sin(t * 8 + i)
    ctx.move_to(x - 14 * k, y)
    ctx.curve_to(x - 36 * k, y - 12 * k * w, x - 52 * k, y + 12 * k * w, x - 72 * k, y); ctx.stroke()


def swarm(ctx, x0, y0, t, n_on, a, cols=4, rows=3, dx=150, dy=95, col=WHITE):
    for i in range(cols * rows):
        on = clamp(n_on - i)
        al = a * (0.12 + 0.88 * on)
        x = x0 + (i % cols) * dx + (dx * 0.5 if (i // cols) % 2 else 0) + math.sin(t * 2.2 + i * 1.7) * 12
        y = y0 + (i // cols) * dy + math.cos(t * 1.8 + i) * 8
        tadpole(ctx, x, y, t, i, al, col)


def qmark(ctx, x, y, k, size=150, a=1.0):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    text(ctx, "?", 0, size * 0.36, size, PINK, a)
    ctx.restore()


def draw13(ctx, t, b):
    S, E = b.S, b.E
    oy = 960
    # ---- 上: 1973年
    ap = ease_out(prog(t, 0.2, 0.8))
    figure(ctx, 210, 840, POSES["neutral"], ap, 0.85, shirt=SHIRT_TOP)
    swarm(ctx, 470, 330, t, 12, ap)
    na = ease_out(prog(t, S(2) - 0.1, S(2) + 0.3))
    if na > 0:
        text(ctx, "約1億", 700, 800, 120, WHITE, na)
        text(ctx, "/ml", 930, 800, 44, GRAY, na, bold=False)

    # ---- 下: 2018年
    worried = ease_io(prog(t, S(2) + 1.2, S(2) + 1.8))
    proud = ease_io(prog(t, S(5) + 0.2, S(5) + 0.7))
    pose = mix_pose(POSES["neutral"], POSES["worried"], worried)
    pose = mix_pose(pose, POSES["proud"], proud)
    chart_in, chart_out = S(3) - 0.05, S(4) + 0.05
    man_a = ease_out(prog(t, 0.4, 1.0)) * (1 - prog(t, chart_in - 0.25, chart_in)) + ease_out(prog(t, chart_out, chart_out + 0.3))
    man_a = clamp(man_a)
    figure(ctx, 210, oy + 860, pose, man_a, 0.85,
           hop(t, S(5) + 0.7, b.dur - 0.5, 28), shirt=lerp_col(SHIRT_TOP, SHIRT_BOT, proud))
    # 行0: ?
    qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
    qmark(ctx, 700, oy + 520, pop(t, 0.9, 0.5) * qa, 260)
    # 行1: 53か国・57,168人
    sw = S(2) - 0.15
    ga = ease_out(prog(t, S(1), S(1) + 0.3)) * (1 - prog(t, sw - 0.15, sw + 0.1))
    if ga > 0:
        ctx.push_group()
        cols, rows = 7, 4
        lit = ease_out(prog(t, S(1) + 0.2, E(1) - 0.3))
        for i in range(cols * rows):
            x = 450 + (i % cols) * 85; y = oy + 330 + (i // cols) * 92
            on = i < cols * rows * lit
            ctx.set_source_rgba(*(PINK if on else (0.30, 0.30, 0.34)), 1)
            ctx.new_path(); ctx.arc(x, y, 17, 0, 2 * math.pi); ctx.fill()
            rrect(ctx, x - 22, y + 20, 44, 44, 15); ctx.fill()
        text(ctx, f"{int(57168 * lit):,}", 700, oy + 790, 100, WHITE)
        text(ctx, "人", 930, oy + 790, 48, WHITE)
        text(ctx, "53か国", 950, oy + 280, 40, GRAY, ease_out(prog(t, S(1) + 0.4, S(1) + 0.8)), bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ga)
    # 行2: 1億 → 4900万
    da = ease_out(prog(t, sw, sw + 0.3)) * (1 - prog(t, chart_in - 0.25, chart_in))
    if da > 0:
        ctx.push_group()
        d = ease_io(prog(t, S(2) + 0.4, S(2) + 2.6))
        swarm(ctx, 470, oy + 330, t, lerp(12, 6, d), 1)
        v = lerp(10120, 4900, d)
        if v >= 10000:
            s = "約1億"
        else:
            s = f"約{int(round(v / 100) * 100)}万"
        col = lerp_col(WHITE, PINK, d)
        text(ctx, s, 700, oy + 740, 120 if v >= 10000 else 104, col)
        text(ctx, "/ml", 960, oy + 740, 44, GRAY, 1, bold=False)
        hk = pop(t, S(2) + 2.7, 0.5)
        if hk > 0:
            ctx.save(); ctx.translate(700, oy + 830); ctx.scale(hk, hk)
            text(ctx, "−51.6%", 0, 0, 60, PINK)
            ctx.restore()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(da)
    # 行3: 減るスピード(イメージの折れ線) 1973→2000→2018
    ca = ease_out(prog(t, chart_in, chart_in + 0.3)) * (1 - prog(t, chart_out - 0.2, chart_out + 0.1))
    if ca > 0:
        ctx.push_group()
        x0, y0, w, h = 140, oy + 760, 820, 470
        axes12(ctx, x0, y0, w, h, 1)
        def px(yr): return x0 + 30 + (yr - 1973) / 45 * (w - 60)
        def py(v): return y0 - (v - 20) / 90 * h
        g1 = ease_io(prog(t, chart_in + 0.2, chart_in + 1.3))
        g2 = ease_io(prog(t, chart_in + 1.4, chart_in + 2.4))
        ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(0.75, 0.75, 0.8, 1)
        ex, ey = px(1973 + 27 * g1), py(101 - 26 * g1)
        ctx.move_to(px(1973), py(101)); ctx.line_to(ex, ey); ctx.stroke()
        if g2 > 0:
            ctx.set_source_rgba(*PINK, 1)
            ex, ey = px(2000 + 18 * g2), py(75 - 26 * g2)
            ctx.move_to(px(2000), py(75)); ctx.line_to(ex, ey); ctx.stroke()
        ctx.new_path(); ctx.set_source_rgba(*(PINK if g2 > 0 else WHITE), 1); ctx.arc(ex, ey, 16, 0, 2 * math.pi); ctx.fill()
        for yr in (1973, 2000, 2018):
            text(ctx, str(yr), px(yr), y0 + 52, 36, GRAY, 1, bold=False)
        text(ctx, "年1.2%", px(1986), py(88) - 50, 44, WHITE, ease_out(prog(t, chart_in + 0.8, chart_in + 1.2)))
        k = pop(t, chart_in + 2.2, 0.5)
        if k > 0:
            ctx.save(); ctx.translate(px(2010), py(66) - 70); ctx.scale(k, k)
            text(ctx, "年2.6%", 0, 0, 56, PINK)
            ctx.restore()
        text(ctx, "イメージ", x0 + w - 60, y0 - h + 20, 30, GRAY, 1, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ca)
    # 行4: 原因は不明
    ua = 1 - prog(t, S(5) - 0.1, S(5) + 0.15)
    for i, (x, y, s) in enumerate(((560, oy + 420, 150), (760, oy + 560, 200), (930, oy + 380, 130))):
        qmark(ctx, x, y, pop(t, S(4) + 0.25 + i * 0.25, 0.45) * ua, s)
    # 行5: タバコ・サウナの入りすぎを控える
    for i, x in enumerate((520, 820)):
        k = pop(t, S(5) + 0.3 + i * 0.5, 0.45)
        if k <= 0: continue
        ctx.save(); ctx.translate(x, oy + 520); ctx.scale(k, k)
        if i == 0:
            cigarette(ctx, -85, 0, 1, True, t)
        else:
            thermometer(ctx, 0, -20, 0.9, 1)
        ctx.restore()
        xmark(ctx, x, oy + 510, pop(t, S(5) + 0.6 + i * 0.5, 0.4), 80)
        text(ctx, ("タバコ", "サウナ")[i], x, oy + 760, 50, WHITE, k)


SCENES["yoru13"] = dict(labels=("1973年", "2018年"), draw=draw13, thumb_t=lambda b: b.S(2) + 2.9)


# ---------- 14 痩せると夜の元気が戻る ----------
def draw14(ctx, t, b):
    S, E = b.S, b.E
    for top in (True, False):
        oy = 0 if top else 960
        ap = ease_out(prog(t, 0.3 if top else 0.5, 0.9 if top else 1.1))
        gy = oy + 820 + (0 if top else 40)
        if top:
            belly = 1.0
            pose = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, S(3) + 0.3, S(3) + 0.9)))
            dy = 0
            shirt = SHIRT_TOP
        else:
            belly = lerp(1.0, 0.2, ease_io(prog(t, S(1) + 0.6, S(2) + 0.6)))
            pose = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(2) + 0.6, S(2) + 1.1)))
            dy = hop(t, S(2) + 1.1, S(3)) + hop(t, S(5) + 0.6, b.dur - 0.5, 28)
            shirt = SHIRT_BOT
        figure(ctx, 200, gy, pose, ap, 0.95, dy, shirt=shirt, belly=belly)

        # 行0: ?
        if not top:
            qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
            qmark(ctx, 700, oy + 520, pop(t, 0.9, 0.5) * qa, 260)
        # 行1: 110人 + 2年(24ヶ月)カレンダー
        ca = ease_out(prog(t, S(1) + 0.2, S(1) + 0.7))
        m = 1 + int(23 * clamp((t - S(1) - 0.7) / max(E(1) - S(1) - 0.9, 0.1)))
        cy = oy + 270 + (0 if top else 40)
        calendar(ctx, 900, cy, m, ca, 0.8, "ヶ月")
        if top:
            na = ease_out(prog(t, S(1) + 0.3, S(1) + 0.8))
            text(ctx, "110", 580, 330, 110, WHITE, na)
            text(ctx, "人", 700, 330, 50, WHITE, na, align="left")
        else:
            # BMI 36.9 -> 31.2(行1後半〜行2)
            ba = ease_out(prog(t, S(1) + 0.8, S(1) + 1.2))
            if ba > 0:
                v = lerp(36.9, 31.2, ease_io(prog(t, S(1) + 0.6, S(2) + 0.6)))
                text(ctx, "BMI", 600, oy + 270, 40, GRAY, ba, bold=False)
                text(ctx, f"{v:.1f}", 600, oy + 380, 100, lerp_col(WHITE, PINK, prog(t, S(2), S(2) + 0.6)), ba)
        # 結果バー
        ry = oy + 560 + (0 if top else 40)
        if not top:
            ra = ease_out(prog(t, S(2) + 0.2, S(2) + 0.7))
            if ra > 0:
                g = ease_out(prog(t, S(2) + 0.4, S(2) + 1.6))
                ctx.set_source_rgba(*DARK, ra); rrect(ctx, 460, ry - 40, 480, 80, 18); ctx.fill()
                ctx.set_source_rgba(*PINK, ra); rrect(ctx, 460, ry - 40, max(480 * 0.31 * g, 30), 80, 18); ctx.fill()
                text(ctx, f"{int(round(31 * g))}%", 700, ry + 150, 96, PINK, ra)
                text(ctx, "元に戻った", 700, ry + 220, 38, GRAY, ra, bold=False)
        else:
            ra = ease_out(prog(t, S(3), S(3) + 0.5))
            if ra > 0:
                g = ease_out(prog(t, S(3) + 0.2, S(3) + 0.9))
                ctx.set_source_rgba(*DARK, ra); rrect(ctx, 460, ry - 40, 480, 80, 18); ctx.fill()
                ctx.set_source_rgba(*GRAY, ra); rrect(ctx, 460, ry - 40, max(480 * 0.055 * g, 26), 80, 18); ctx.fill()
                text(ctx, "約5%", 700, ry + 150, 96, GRAY, ra)
                text(ctx, "元に戻った", 700, ry + 220, 38, GRAY, ra, bold=False)

    oy = 960
    # 行4: 運動の時間 週48分 -> 195分(下のコマ右側を覆う)
    va = ease_out(prog(t, S(4), S(4) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.3))
    if va > 0:
        ctx.push_group()
        ctx.set_source_rgba(*BG, 1); ctx.rectangle(420, oy + 215, 660, 705); ctx.fill()
        base_y = oy + 800
        hmax = 420
        for i, (val, col, lab) in enumerate(((48, GRAY, "前"), (195, PINK, "2年後"))):
            x = 560 + i * 280
            g = 1 if i == 0 else ease_out(prog(t, S(4) + 0.5, S(4) + 1.8))
            hh = hmax * val / 195 * g
            ctx.set_source_rgba(*col, 1); rrect(ctx, x - 70, base_y - hh, 140, max(hh, 20), 16); ctx.fill()
            n = int(round(val * g)) if i == 1 else val
            text(ctx, f"{n}分", x, base_y - hh - 30, 64, col)
            text(ctx, lab, x, base_y + 60, 38, GRAY, 1, bold=False)
        text(ctx, "/週", 990, oy + 300, 40, GRAY, 1, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(va)
    # 行5: 1日30分歩く
    ea = ease_out(prog(t, S(5), S(5) + 0.4))
    if ea > 0:
        ctx.set_source_rgba(*BG, 1 * ea); ctx.rectangle(420, oy + 215, 660, 705); ctx.fill()
        frac = 0.5 * ease_io(prog(t, S(5) + 0.4, S(5) + 1.6))
        stopwatch(ctx, 720, oy + 470, 140, frac, ea)
        text(ctx, "30分", 720, oy + 740, 100, PINK, ea)
        text(ctx, "/日", 860, oy + 740, 40, WHITE, ea, align="left")


SCENES["yoru14"] = dict(labels=("アドバイスだけ", "食事と運動で減量"), draw=draw14, thumb_t=lambda b: b.E(3) - 0.2)


# ---------- 15 自転車 ----------
BIKE = (0.82, 0.82, 0.86)
PANTS_FAR = (0.13, 0.14, 0.2)


def ik2(a, c, l1, l2, fwd=1):
    """a→c を長さ l1, l2 の2本でつなぐ関節位置。fwd=1 で x の大きい側に曲げる"""
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = clamp(math.hypot(dx, dy), 1, l1 + l2 - 0.5)
    base_ang = math.atan2(dy, dx)
    al = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    cands = [(a[0] + l1 * math.cos(base_ang + s * al), a[1] + l1 * math.sin(base_ang + s * al)) for s in (1, -1)]
    return max(cands, key=lambda p: p[0] * fwd)


def bike(ctx, cx, g, crank, a=1.0, drop=0.0, col=BIKE, spin=0.0, rise=0.0):
    """横から見た自転車(右向き)。cx=ペダル軸、g=地面。drop=ハンドルの下がり(0〜1)"""
    if a <= 0: return {}
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    rw, fw = (cx - 150, g - 80), (cx + 150, g - 80)
    bb = (cx, g - 72)
    seat = (cx - 34, g - 196)
    head = (cx + 100, g - 188)
    bar = (cx + 112, g - 218 + drop * 70)
    ctx.set_source_rgba(*col, a)
    for w in (rw, fw):
        ctx.set_line_width(11); ctx.arc(w[0], w[1], 78, 0, 2 * math.pi); ctx.stroke()
        ctx.set_line_width(3)
        for i in range(4):
            an = spin + i * math.pi / 4
            ctx.move_to(w[0] + math.cos(an) * 72, w[1] + math.sin(an) * 72)
            ctx.line_to(w[0] - math.cos(an) * 72, w[1] - math.sin(an) * 72)
        ctx.stroke()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(12)
    for p, q in ((rw, bb), (rw, seat), (seat, bb), (seat, head), (head, bb), (head, fw)):
        ctx.move_to(*p); ctx.line_to(*q)
    ctx.stroke()
    ctx.set_line_width(10)
    ctx.move_to(*head); ctx.line_to(*bar); ctx.line_to(bar[0] + 30, bar[1] + 8); ctx.stroke()
    sad = (seat[0] - rise * 18, seat[1] - 18 - rise * 64)
    ctx.move_to(*seat); ctx.line_to(*sad); ctx.stroke()
    rrect(ctx, sad[0] - 38, sad[1] - 10, 72, 18, 8); ctx.fill()
    pedals = []
    for k in (0, math.pi):
        p = (bb[0] + math.cos(crank + k) * 34, bb[1] + math.sin(crank + k) * 34)
        pedals.append(p)
    return dict(bb=bb, sad=(sad[0], sad[1] - 10), bar=(bar[0] + 22, bar[1] + 6), pedals=pedals, seat=seat)


def cyclist(ctx, cx, g, t, a=1.0, k=1.0, stand=0.0, drop=0.0, shirt=SHIRT_BOT, mood="smile", speed=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, g); ctx.scale(k * a, k * a); ctx.translate(-cx, -g)
    crank = t * 5.0 * speed
    sh = -math.sin(crank * 2) * 6 * stand
    thigh, shin, up, fore = 92, 92, 78, 72
    # 先に自転車の位置だけ計算
    rw_dummy = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 1, 1))
    B = bike(rw_dummy, cx, g, crank, 1, drop)
    hip = (lerp(B["sad"][0] - 4, cx - 6, stand), lerp(B["sad"][1] - 8, g - 262 + sh, stand))
    lean = math.radians(lerp(52, 38, stand) + drop * 12)
    shoulder = (hip[0] + math.sin(lean) * 150, hip[1] - math.cos(lean) * 150)
    p_far, p_near = B["pedals"][1], B["pedals"][0]
    # 奥の脚
    kn = ik2(hip, p_far, thigh, shin, 1)
    ctx.set_source_rgba(*PANTS_FAR, 1); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(30); ctx.move_to(*hip); ctx.line_to(*kn); ctx.stroke()
    ctx.set_line_width(27); ctx.move_to(*kn); ctx.line_to(*p_far); ctx.stroke()
    bike(ctx, cx, g, crank, 1, drop, spin=t * 3.0 * speed)
    # 手前の脚
    kn = ik2(hip, p_near, thigh, shin, 1)
    ctx.set_source_rgba(*PANTS, 1)
    ctx.set_line_width(32); ctx.move_to(*hip); ctx.line_to(*kn); ctx.stroke()
    ctx.set_line_width(29); ctx.move_to(*kn); ctx.line_to(*p_near); ctx.stroke()
    ctx.set_source_rgba(0.95, 0.95, 0.95, 1)
    ctx.save(); ctx.translate(p_near[0] + 8, p_near[1] + 4); ctx.scale(1.6, 0.7); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # 胴
    ctx.set_source_rgba(*shirt, 1); ctx.set_line_width(64)
    ctx.move_to(*hip); ctx.line_to(*shoulder); ctx.stroke()
    # 腕
    el = ik2(shoulder, B["bar"], up, fore, -1)
    el = (el[0], max(el[1], shoulder[1] + 10))
    ctx.set_source_rgba(*shirt, 1); ctx.set_line_width(28)
    ctx.move_to(*shoulder); ctx.line_to(lerp(shoulder[0], el[0], 0.55), lerp(shoulder[1], el[1], 0.55)); ctx.stroke()
    ctx.set_source_rgba(*SKIN, 1); ctx.set_line_width(19)
    ctx.move_to(lerp(shoulder[0], el[0], 0.5), lerp(shoulder[1], el[1], 0.5)); ctx.line_to(*el); ctx.line_to(*B["bar"]); ctx.stroke()
    ctx.arc(B["bar"][0], B["bar"][1], 12, 0, 2 * math.pi); ctx.fill()
    # 頭
    hd = (shoulder[0] + 34, shoulder[1] - 46)
    ctx.set_line_width(18); ctx.move_to(shoulder[0] + 10, shoulder[1] - 10); ctx.line_to(*hd); ctx.stroke()
    head_flat(ctx, hd[0], hd[1], 38, 1, HAIR, True, mood)
    ctx.restore()


def bolt(ctx, x, y, s, a, col=AMBER):
    if a <= 0: return
    ctx.set_source_rgba(*col, a)
    pts = [(0, -1), (0.55, -1), (0.2, -0.15), (0.65, -0.15), (-0.25, 1.1), (0.05, 0.15), (-0.4, 0.15)]
    ctx.move_to(x + pts[0][0] * s, y + pts[0][1] * s)
    for px, py in pts[1:]:
        ctx.line_to(x + px * s, y + py * s)
    ctx.close_path(); ctx.fill()


def hbar(ctx, x, y, w, frac, col, a):
    ctx.set_source_rgba(*DARK, a); rrect(ctx, x, y - 36, w, 72, 18); ctx.fill()
    ctx.set_source_rgba(*col, a); rrect(ctx, x, y - 36, max(w * frac, 30), 72, 18); ctx.fill()


def draw15(ctx, t, b):
    S, E = b.S, b.E
    # ---- 上: 自転車に乗る人 ----
    oy = 0
    ap = ease_out(prog(t, 0.3, 0.9))
    mood = "flat" if t < S(2) + 0.4 else "smile"
    cyclist(ctx, 235, oy + 800, t, ap, 0.78, shirt=SHIRT_TOP if t < S(2) + 0.4 else SHIRT_BOT, mood=mood)
    # ---- 下: 水泳・ランニング ----
    oy = 960
    pose = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(2) + 0.4, S(2) + 0.9)))
    figure(ctx, 200, oy + 860, pose, ease_out(prog(t, 0.5, 1.1)), 0.95, shirt=SHIRT_BOT)
    # 行0: ?
    qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
    qmark(ctx, 700, 520, pop(t, 0.7, 0.5) * qa, 260)
    # 行1・2: 人数とスコア(上下)
    top_cover = ease_out(prog(t, S(3), S(3) + 0.4))
    for top in (True, False):
        oy = 0 if top else 960
        dy = 0 if top else 40
        na = ease_out(prog(t, S(1) + (0.3 if top else 1.8), S(1) + (0.8 if top else 2.3)))
        if top:
            na *= 1 - top_cover
        if na > 0:
            num = "2,774" if top else "約1,300"
            text(ctx, num, 690, oy + 330 + dy, 104, WHITE, na)
            text(ctx, "人", 690 + (150 if top else 202), oy + 330 + dy, 50, WHITE, na, align="left")
        ra = ease_out(prog(t, S(2), S(2) + 0.4))
        if top:
            ra *= 1 - top_cover
        if ra > 0:
            g = ease_out(prog(t, S(2) + 0.2, S(2) + 1.3))
            ry = oy + 560 + dy
            text(ctx, "スコア", 460, ry - 80, 38, GRAY, ra, align="left", bold=False)
            hbar(ctx, 460, ry, 480, 0.8 * g, PINK, ra)
            text(ctx, "イメージ", 940, ry + 90, 30, GRAY, ra, align="right", bold=False)
    # 行2: ほぼ同じ(上下の間の小さな ＝)
    # 行3: 上のコマ右側 = 乗る量で比べる
    if top_cover > 0:
        oy = 0
        base_y = oy + 760
        for i, (val, col, lab) in enumerate(((0.62, GRAY, "少し乗る"), (0.82, PINK, "たくさん乗る"))):
            x = 580 + i * 260
            g = ease_out(prog(t, S(3) + 0.3 + i * 0.35, S(3) + 1.3 + i * 0.35))
            hh = 400 * val * g
            ctx.set_source_rgba(*col, top_cover); rrect(ctx, x - 75, base_y - hh, 150, max(hh, 20), 16); ctx.fill()
            text(ctx, lab, x, base_y + 55, 38, col if i else GRAY, top_cover, bold=bool(i))
        text(ctx, "スコア", 460, oy + 300, 38, GRAY, top_cover, align="left", bold=False)
        text(ctx, "イメージ", 980, oy + 300, 30, GRAY, top_cover, align="right", bold=False)
        ck = pop(t, S(3) + 1.8, 0.5)
        if ck > 0:
            checkmark(ctx, 840, base_y - 400 * 0.82 - 90, ck)
    # 行4: 下のコマ右側 = ハンドルとサドル
    oy = 960
    va = ease_out(prog(t, S(4), S(4) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.3))
    if va > 0:
        ctx.push_group()
        ctx.set_source_rgba(*BG, 1); ctx.rectangle(420, oy + 215, 660, 705); ctx.fill()
        drop = ease_io(prog(t, S(4) + 0.5, S(4) + 1.4))
        cx, g = 760, oy + 800
        ctx.save(); ctx.translate(cx, g); ctx.scale(1.15, 1.15); ctx.translate(-cx, -g)
        B = bike(ctx, cx, g, 0.6, 1, 0, rise=drop)
        # サドルの高さの点線
        sy = B["sad"][1]
        ctx.set_source_rgba(*GRAY, 1); ctx.set_line_width(4); ctx.set_dash([12, 10])
        ctx.move_to(cx - 120, sy); ctx.line_to(cx + 190, sy); ctx.stroke(); ctx.set_dash([])
        ctx.restore()
        text(ctx, "サドル", 560, oy + 400, 40, GRAY, 1, bold=False)
        bar_y = g - 218 * 1.15
        text(ctx, "ハンドル", 960, oy + 400, 40, lerp_col(GRAY, RED, drop), 1, bold=drop > 0.5)
        ctx.set_source_rgba(*lerp_col(GRAY, RED, drop), 1); ctx.set_line_width(5)
        ctx.move_to(960, oy + 425); ctx.line_to(cx + 140, bar_y - 20); ctx.stroke()
        ctx.move_to(600, oy + 425); ctx.line_to(cx - 60 - drop * 20, g - (232 + drop * 64) * 1.15); ctx.stroke()
        ba = prog(t, S(4) + 1.4, S(4) + 1.8)
        if ba > 0:
            jit = math.sin(t * 40) * 4
            bolt(ctx, cx - 20 + jit, g - 340 * 1.15, 44, ba)
            bolt(ctx, cx - 115 - jit, g - 325 * 1.15, 30, ba)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(va)
    # 行5: 立ちこぎ
    ea = ease_out(prog(t, S(5), S(5) + 0.4))
    if ea > 0:
        ctx.set_source_rgba(*BG, ea); ctx.rectangle(420, oy + 215, 660, 705); ctx.fill()
        st = ease_io(prog(t, S(5) + 0.3, S(5) + 0.9))
        cyclist(ctx, 650, oy + 840, t, ea, 0.8, stand=st, mood="smile", speed=1.3)
        text(ctx, "20%", 960, oy + 420, 92, PINK, ea)
        text(ctx, "以上", 960, oy + 500, 40, WHITE, ea)
        text(ctx, "立ちこぎ", 960, oy + 300, 40, GRAY, ea, bold=False)


SCENES["yoru15"] = dict(labels=("自転車に乗る人", "水泳・ランニングの人"), draw=draw15, thumb_t=lambda b: b.E(2) - 0.1)


# ---------- 16 夜の元気と心臓 ----------
def dotgrid(ctx, x0, y0, n_on, a, cols=20, rows=15, step=24, r=8):
    """300個の点。左上から n_on 個をピンクに"""
    if a <= 0: return
    for i in range(cols * rows):
        cx = x0 + (i % cols) * step
        cy = y0 + (i // cols) * step
        on = i < n_on
        ctx.set_source_rgba(*(PINK if on else DARK), a)
        ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.fill()


def donut(ctx, cx, cy, r, frac, a, col=PINK):
    if a <= 0: return
    ctx.new_path()
    ctx.set_line_width(r * 0.36)
    ctx.set_source_rgba(*DARK, a); ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.stroke()
    if frac > 0.005:
        ctx.set_source_rgba(*col, a)
        ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); ctx.stroke()


def draw16(ctx, t, b):
    S, E = b.S, b.E
    # ---- 人物 ----
    tp = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, 0.6, 1.2)))
    figure(ctx, 200, 820, tp, ease_out(prog(t, 0.3, 0.9)), 0.95, shirt=SHIRT_TOP)
    happy = ease_io(prog(t, S(5) + 0.3, S(5) + 0.8))
    bp = mix_pose(POSES["neutral"], POSES["proud"], happy)
    bshirt = SHIRT_BOT
    figure(ctx, 200, 1820, bp, ease_out(prog(t, 0.5, 1.1)), 0.95,
           hop(t, S(5) + 0.8, b.dur - 0.4, 30), shirt=bshirt)

    # ---- 上のコマ右 ----
    # 行0: ?
    qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
    qmark(ctx, 700, 520, pop(t, 0.7, 0.5) * qa, 260)
    # 行2: 300個の点のうち 147 がピンク
    swap = ease_out(prog(t, S(3), S(3) + 0.4))
    ga = ease_out(prog(t, S(2) - 0.1, S(2) + 0.3)) * (1 - swap)
    if ga > 0:
        n = int(round(147 * ease_io(prog(t, S(2) + 0.2, S(2) + 1.4))))
        dotgrid(ctx, 482, 290, n, ga)
        pct = int(round(49 * n / 147))
        text(ctx, f"{pct}%", 710, 730, 110, PINK, ga)
    # 行3: 夜の元気が先 約7割
    if swap > 0:
        fr = 0.67 * ease_io(prog(t, S(3) + 0.3, S(3) + 1.4))
        donut(ctx, 700, 500, 150, fr, swap)
        text(ctx, f"{int(round(fr * 100))}%", 700, 535, 92, PINK, swap)
        text(ctx, "夜の元気が先", 700, 770, 40, WHITE, swap)

    # ---- 下のコマ右 ----
    oy = 960
    # 行1: 心臓 + 300人
    ha = ease_out(prog(t, S(1) + 0.2, S(1) + 0.7)) * (1 - prog(t, S(4) - 0.05, S(4) + 0.3))
    if ha > 0:
        beat = 1 + 0.08 * max(0, math.sin(t * 7))
        ctx.set_source_rgba(*RED, ha); heart(ctx, 700, oy + 450, 110 * beat)
        na = ease_out(prog(t, S(1) + 0.6, S(1) + 1.1)) * ha
        text(ctx, "300", 670, oy + 720, 110, WHITE, na)
        text(ctx, "人", 770, oy + 720, 50, WHITE, na, align="left")
    # 行4: 時間の線 夜の元気 → 心臓 平均約3年
    va = ease_out(prog(t, S(4), S(4) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.3))
    if va > 0:
        ctx.push_group()
        ctx.set_source_rgba(*BG, 1); ctx.rectangle(420, oy + 215, 660, 705); ctx.fill()
        ly = oy + 620
        x1, x2 = 500, 960
        g = ease_io(prog(t, S(4) + 0.3, S(4) + 1.3))
        ctx.set_source_rgba(*GRAY, 1); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(450, ly); ctx.line_to(1020, ly); ctx.stroke()
        ctx.move_to(1020, ly); ctx.line_to(995, ly - 18); ctx.move_to(1020, ly); ctx.line_to(995, ly + 18); ctx.stroke()
        # 夜の元気(月)
        moon(ctx, x1, ly - 90, 44, 1)
        ctx.set_source_rgba(*PINK, 1); ctx.arc(x1, ly, 16, 0, 2 * math.pi); ctx.fill()
        # 心臓
        xh = lerp(x1, x2, g)
        if g > 0.02:
            ctx.set_source_rgba(*PINK, 1); ctx.set_line_width(14)
            ctx.move_to(x1, ly); ctx.line_to(xh, ly); ctx.stroke()
        hk = back_out(prog(t, S(4) + 1.2, S(4) + 1.7))
        if hk > 0:
            ctx.set_source_rgba(*RED, 1); heart(ctx, x2, ly - 90, 46 * hk)
            ctx.arc(x2, ly, 16, 0, 2 * math.pi); ctx.fill()
        ya = ease_out(prog(t, S(4) + 0.6, S(4) + 1.1))
        text(ctx, "約3年", 730, ly + 140, 100, PINK, ya)
        text(ctx, "平均38.8か月", 730, ly + 210, 36, GRAY, ya, bold=False)
        text(ctx, "夜の元気", x1, ly - 170, 34, GRAY, 1, bold=False)
        text(ctx, "心臓", x2, ly - 170, 34, GRAY, hk, bold=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(va)
    # 行5: 相談 → チェック
    ea = ease_out(prog(t, S(5), S(5) + 0.4))
    if ea > 0:
        ctx.set_source_rgba(*BG, ea); ctx.rectangle(420, oy + 215, 660, 705); ctx.fill()
        ctx.set_source_rgba(*PINK, ea); heart(ctx, 720, oy + 470, 110 + 6 * math.sin(t * 5))
        checkmark(ctx, 850, oy + 600, pop(t, S(5) + 0.6, 0.5), color=WHITE if False else PINK, r=56)


SCENES["yoru16"] = dict(labels=("夜の元気が落ちた", "心臓の病気の300人"), draw=draw16, thumb_t=lambda b: b.E(4) - 0.2)


# ---------- 17 テストステロンと年齢 ----------
def tape(ctx, cx, cy, k, a, pull=1.0):
    """メジャー(巻き尺)"""
    if a <= 0 or k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    L = 330 * pull
    ctx.set_source_rgba(*AMBER, a); ctx.rectangle(60, 40, L, 56); ctx.fill()
    ctx.set_source_rgba(*BG, a); ctx.set_line_width(5)
    i = 0
    while i * 30 < L - 8:
        x = 75 + i * 30
        ctx.move_to(x, 40); ctx.line_to(x, 40 + (30 if i % 5 == 0 else 16)); ctx.stroke()
        i += 1
    ctx.set_source_rgba(*WHITE, a); rrect(ctx, -110, -110, 220, 220, 46); ctx.fill()
    ctx.set_source_rgba(*PINK, a); ctx.arc(0, 0, 62, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*WHITE, a); ctx.arc(0, 0, 24, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*DARK, a); ctx.rectangle(60 + L - 4, 30, 16, 76); ctx.fill()
    ctx.restore()


def draw17(ctx, t, b):
    S, E = b.S, b.E
    # ---- 人物 ----
    tgray = prog(t, 0.6, 1.6)
    tbelly = ease_io(prog(t, S(3) + 0.2, S(3) + 1.0))
    tp = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, 0.8, 1.4)))
    figure(ctx, 200, 820, tp, ease_out(prog(t, 0.3, 0.9)), 0.95, shirt=SHIRT_TOP,
           belly=0.15 + 0.85 * tbelly, hair=lerp_col(HAIR, GRAY_HAIR, tgray))
    bgray = prog(t, S(1) + 0.3, E(1))
    happy = ease_io(prog(t, S(2) + 0.6, S(2) + 1.1))
    bp = mix_pose(POSES["neutral"], POSES["proud"], happy)
    figure(ctx, 200, 1820, bp, ease_out(prog(t, 0.5, 1.1)), 0.95,
           hop(t, S(4) + 0.3, S(5)) + hop(t, S(5) + 1.0, b.dur - 0.4, 28), shirt=SHIRT_BOT,
           belly=0.15, hair=lerp_col(HAIR, GRAY_HAIR, bgray))

    # ---- 上のコマ右: 思い込みのグラフ(イメージ) → 行3: 下がった人 ----
    swap = ease_out(prog(t, S(3), S(3) + 0.4))
    ga = ease_out(prog(t, 0.6, 1.0)) * (1 - swap)
    if ga > 0:
        x0, y0, x1, y1 = 480, 300, 1010, 740
        ctx.set_source_rgba(*GRAY, ga); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x0, y0); ctx.line_to(x0, y1); ctx.line_to(x1, y1); ctx.stroke()
        text(ctx, "T", x0 - 40, y0 + 20, 44, WHITE, ga)
        text(ctx, "年齢", x1 - 50, y1 + 60, 34, GRAY, ga, bold=False)
        text(ctx, "イメージ", x1, y0 - 30, 32, GRAY, ga, align="right", bold=False)
        g = ease_io(prog(t, 1.0, max(E(0), 2.2)))
        ctx.set_source_rgba(*SHIRT_TOP, ga); ctx.set_line_width(14)
        n = 40
        for i in range(int(n * g) + 1):
            u = min(i / n, g)
            x = lerp(x0 + 20, x1 - 30, u)
            y = lerp(y0 + 40, y1 - 40, u ** 0.6)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        ctx.stroke()
    if swap > 0:
        # T のメーターが下がる
        v = lerp(0.8, 0.4, ease_io(prog(t, S(3) + 0.4, S(3) + 1.4)))
        gauge(ctx, 520, 330, 460, v, SHIRT_TOP, 1, "T", swap)
        text(ctx, "お腹まわり", 740, 520, 46, WHITE, swap)
        text(ctx, "100cm以上", 740, 600, 72, AMBER, swap)
        da = ease_out(prog(t, S(3) + 1.0, S(3) + 1.4))
        text(ctx, "うつが続く", 740, 730, 50, BLUE, da * swap)

    # ---- 下のコマ右 ----
    oy = 960
    # 行0: ?
    qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
    qmark(ctx, 700, oy + 520, pop(t, 0.9, 0.5) * qa, 260)
    # 行1: 1,382人 + 5年
    ha = ease_out(prog(t, S(1) + 0.2, S(1) + 0.7)) * (1 - prog(t, S(2) - 0.05, S(2) + 0.3))
    if ha > 0:
        text(ctx, "1,382", 650, oy + 400, 120, WHITE, ha)
        text(ctx, "人", 830, oy + 400, 50, WHITE, ha, align="left")
        yr = 1 + int(4 * clamp((t - S(1) - 0.6) / max(E(1) - S(1) - 0.8, 0.1)))
        calendar(ctx, 720, oy + 640, yr, ha, 1.35, "年")
    # 行2〜3: 16.2 → 15.6 の棒(0から)
    va = ease_out(prog(t, S(2), S(2) + 0.4)) * (1 - prog(t, S(4) - 0.05, S(4) + 0.3))
    if va > 0:
        ctx.push_group()
        base_y = oy + 790
        hmax = 400
        for i, (val, col, lab) in enumerate(((16.2, WHITE, "最初"), (15.6, PINK, "5年後"))):
            x = 580 + i * 260
            g = 1 if i == 0 else ease_out(prog(t, S(2) + 0.5, S(2) + 1.5))
            hh = hmax * val / 16.2 * g
            ctx.set_source_rgba(*col, 1); rrect(ctx, x - 75, base_y - hh, 150, max(hh, 20), 16); ctx.fill()
            text(ctx, f"{val * g:.1f}", x, base_y - hh - 28, 64, col)
            text(ctx, lab, x, base_y + 60, 38, GRAY, 1, bold=False)
        text(ctx, "nmol/L", 1010, oy + 290, 30, GRAY, 1, align="right", bold=False)
        ca = ease_out(prog(t, S(2) + 1.5, S(2) + 1.9))
        text(ctx, "年1%未満", 710, oy + 280, 60, PINK, ca)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(va)
    # 行4: 下のコマの T は高いまま
    ka = ease_out(prog(t, S(4), S(4) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.3))
    if ka > 0:
        gauge(ctx, 520, oy + 400, 460, 0.78, PINK, 1, "T", ka)
        checkmark(ctx, 750, oy + 620, pop(t, S(4) + 0.4, 0.5), PINK, 70)
    # 行5: メジャー
    ea = ease_out(prog(t, S(5), S(5) + 0.4))
    if ea > 0:
        pull = ease_out(prog(t, S(5) + 0.3, S(5) + 1.2))
        tape(ctx, 590, oy + 520, 0.95, ea, pull)
        text(ctx, "cm", 900, oy + 760, 70, AMBER, ea * pull)


SCENES["yoru17"] = dict(labels=("年をとると一気に減る？", "1,382人を5年追跡"), draw=draw17, thumb_t=lambda b: b.E(2) - 0.2)


# ---------- 18 ちょうどいい時間(平均の真実 第1弾) ----------
def draw18(ctx, t, b):
    S, E = b.S, b.E
    # ---- 人物 ----
    tp = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, 0.8, 1.4)))
    tp = mix_pose(tp, POSES["neutral"], ease_io(prog(t, S(4) + 0.4, S(4) + 1.0)))
    figure(ctx, 200, 820, tp, ease_out(prog(t, 0.3, 0.9)), 0.95, shirt=SHIRT_TOP)
    oy = 960
    happy = ease_io(prog(t, S(4) + 0.6, S(4) + 1.1))
    bp = mix_pose(POSES["neutral"], POSES["proud"], happy)
    figure(ctx, 200, oy + 860, bp, ease_out(prog(t, 0.5, 1.1)), 0.95,
           hop(t, S(4) + 1.1, S(5), 28), shirt=SHIRT_BOT)

    # ---- 上のコマ右: 長いほどいい？(ストップウォッチが30分まで) ----
    sw = ease_out(prog(t, 0.5, 0.9))
    mins = 30 * ease_io(prog(t, 0.8, max(E(0) - 0.2, 2.0)))
    frac = (mins % 10) / 10 if mins < 29.99 else 0.999
    bad = ease_out(prog(t, S(3) + 1.6, S(3) + 2.0))
    col = lerp_col(PINK, RED, bad)
    stopwatch(ctx, 720, 500, 160, frac, sw, col)
    if sw > 0:
        text(ctx, f"{int(mins)}", 700, 780, 96, lerp_col(WHITE, RED, bad), sw)
        text(ctx, "分", 700 + (62 if mins >= 10 else 34), 780, 44, WHITE, sw, align="left")
        text(ctx, "イメージ", 1010, 300, 30, GRAY, sw, align="right", bold=False)
    xmark(ctx, 540, 330, pop(t, S(3) + 1.8, 0.5), 46)

    # ---- 下のコマ右 ----
    # 行0: ?
    qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
    qmark(ctx, 700, oy + 520, pop(t, 0.9, 0.5) * qa, 260)
    # 行1: 専門家34人
    ha = ease_out(prog(t, S(1) + 0.2, S(1) + 0.7)) * (1 - prog(t, S(2) - 0.05, S(2) + 0.3))
    if ha > 0:
        text(ctx, "34", 680, oy + 500, 150, WHITE, ha)
        text(ctx, "人", 790, oy + 500, 56, WHITE, ha, align="left")
        sa = ease_out(prog(t, S(1) + 0.6, S(1) + 1.1)) * ha
        text(ctx, "専門家", 720, oy + 620, 50, PINK, sa)
        text(ctx, "アメリカ・カナダ", 720, oy + 700, 38, GRAY, sa, bold=False)
    # 行2〜4: 時間の帯(0〜30分)
    ga = ease_out(prog(t, S(2), S(2) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.3))
    if ga > 0:
        ctx.push_group()
        x0, wd = 450, 570

        def X(m): return x0 + wd * m / 30
        ay = oy + 800
        ctx.set_source_rgba(*GRAY, 1); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x0, ay); ctx.line_to(x0 + wd, ay); ctx.stroke()
        for m in (0, 10, 20, 30):
            ctx.move_to(X(m), ay - 12); ctx.line_to(X(m), ay + 12); ctx.stroke()
            text(ctx, f"{m}分" if m == 30 else str(m), X(m) - (10 if m == 30 else 0), ay + 58, 34, GRAY, 1, bold=False)
        rows = [("短すぎ", "1〜2分", 1, 2, GRAY, S(3) + 0.1),
                ("十分", "3〜7分", 3, 7, WHITE, S(2) + 0.1),
                ("望ましい", "7〜13分", 7, 13, PINK, S(2) + 1.6),
                ("長すぎ", "10〜30分", 10, 30, RED, S(3) + 1.5)]
        for i, (lab, rng, m0, m1, c, ts) in enumerate(rows):
            y = oy + 340 + i * 125
            g = ease_out(prog(t, ts, ts + 0.7))
            if g <= 0:
                continue
            xs = X(m0)
            ctx.set_source_rgba(*c, g)
            rrect(ctx, xs, y - 28, max((X(m1) - xs) * g, 18), 56, 14); ctx.fill()
            lx = min(xs, 760)
            ext = text(ctx, lab, lx, y - 46, 46, c, g, align="left")
            text(ctx, rng, lx + ext.x_advance + 14, y - 46, 34, GRAY, g, align="left", bold=False)
        # 行4: 実際の平均 5.4分
        ma = ease_out(prog(t, S(4) + 0.2, S(4) + 0.6))
        if ma > 0:
            xm = X(5.4)
            yb = oy + 437 + (ay - oy - 437) * (1 - ease_out(prog(t, S(4) + 0.2, S(4) + 0.9)))
            ctx.set_source_rgba(*PINK, ma); ctx.set_line_width(6); ctx.set_dash([14, 10])
            ctx.move_to(xm, ay); ctx.line_to(xm, yb); ctx.stroke(); ctx.set_dash([])
            ctx.arc(xm, ay, 14, 0, 2 * math.pi); ctx.fill()
            checkmark(ctx, 660, oy + 465, pop(t, S(4) + 0.9, 0.5), PINK, 40)
            ta = ease_out(prog(t, S(4) + 1.0, S(4) + 1.4))
            text(ctx, "平均5.4分", 715, oy + 485, 50, PINK, ta, align="left")
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ga)
    # 行5: ふたりとハート
    fa = ease_out(prog(t, S(5), S(5) + 0.5))
    if fa > 0:
        ctx.set_source_rgba(*BG, fa); ctx.rectangle(0, oy + 230, W, 690); ctx.fill()
        p = mix_pose(POSES["neutral"], POSES["proud"], ease_io(prog(t, S(5) + 0.4, S(5) + 0.9)))
        figure(ctx, 420, oy + 860, p, fa, 0.95, hop(t, S(5) + 0.9, b.dur - 0.6), shirt=SHIRT_BOT)
        figure(ctx, 660, oy + 860, p, fa, 0.95, hop(t, S(5) + 1.2, b.dur - 0.6), shirt=(0.55, 0.75, 1.0), hair=(0.35, 0.2, 0.12))
        ctx.set_source_rgba(*PINK, fa); heart(ctx, 540, oy + 420, 50 + 6 * math.sin(t * 5))


SCENES["yoru18"] = dict(labels=("長いほどいい？", "専門家34人の答え"), draw=draw18, thumb_t=lambda b: b.E(4) - 0.1)


# ---------- 19 悩んでいる人の割合(平均の真実 第2弾) ----------
def draw19(ctx, t, b):
    S, E = b.S, b.E
    oy = 960
    # ---- 人物 ----
    tp = mix_pose(POSES["neutral"], POSES["worried"], ease_io(prog(t, 0.8, 1.4)))
    figure(ctx, 200, 820, tp, ease_out(prog(t, 0.3, 0.9)), 0.95, shirt=SHIRT_TOP)
    relief = ease_io(prog(t, S(2) + 1.0, S(2) + 1.6))
    bp = mix_pose(POSES["worried"], POSES["neutral"], relief)
    bp = mix_pose(bp, POSES["proud"], ease_io(prog(t, S(5) + 0.5, S(5) + 1.0)))
    figure(ctx, 200, oy + 860, bp, ease_out(prog(t, 0.5, 1.1)), 0.95,
           hop(t, S(5) + 1.0, b.dur - 0.4, 28), shirt=SHIRT_BOT)

    # ---- 上のコマ右 ----
    # 行0〜2: 思い込み「自分だけ」(100個の点のうち1個だけ。イメージ)
    swap = ease_out(prog(t, S(3), S(3) + 0.4))
    ia = ease_out(prog(t, 0.7, 1.1)) * (1 - swap)
    if ia > 0:
        x0, y0 = 500, 320
        for i in range(100):
            cx = x0 + (i % 10) * 52
            cy = y0 + (i // 10) * 44
            on = (i == 44)
            ctx.set_source_rgba(*(SHIRT_TOP if on else DARK), ia)
            ctx.arc(cx, cy, 15 if not on else 19, 0, 2 * math.pi); ctx.fill()
        text(ctx, "イメージ", 1010, 270, 30, GRAY, ia, align="right", bold=False)
    # 行3: 完全な不調 40歳 5% → 70歳 15%
    ba = swap * (1 - ease_out(prog(t, S(4), S(4) + 0.4)))
    if ba > 0:
        ctx.push_group()
        base_y = 760
        hmax = 380
        for i, (val, lab, col) in enumerate(((5, "40歳", WHITE), (15, "70歳", SHIRT_TOP))):
            x = 600 + i * 260
            g = ease_out(prog(t, S(3) + 0.3 + i * 0.6, S(3) + 1.1 + i * 0.6))
            hh = hmax * val / 15 * g
            ctx.set_source_rgba(*col, 1); rrect(ctx, x - 75, base_y - hh, 150, max(hh, 18), 16); ctx.fill()
            text(ctx, f"{int(round(val * g))}%", x, base_y - hh - 28, 64, WHITE if i == 0 else AMBER)
            text(ctx, lab, x, base_y + 58, 38, GRAY, 1, bold=False)
        xa = ease_out(prog(t, S(3) + 1.6, S(3) + 2.0))
        text(ctx, "×3", 730, 560, 64, AMBER, xa)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ba)
    # 行4〜: 関係していたこと
    fa = ease_out(prog(t, S(4), S(4) + 0.4))
    if fa > 0:
        items = [("心臓病", RED), ("高血圧", AMBER), ("糖尿病", AMBER), ("うつ", BLUE)]
        for i, (lab, c) in enumerate(items):
            g = ease_out(prog(t, S(4) + 0.15 + i * 0.35, S(4) + 0.55 + i * 0.35)) * fa
            y = 330 + i * 130
            ctx.set_source_rgba(*c, g); ctx.arc(530, y - 16, 22, 0, 2 * math.pi); ctx.fill()
            text(ctx, lab, 580, y, 62, WHITE, g, align="left")

    # ---- 下のコマ右 ----
    # 行0: ?
    qa = 1 - prog(t, S(1) - 0.1, S(1) + 0.15)
    qmark(ctx, 700, oy + 520, pop(t, 0.9, 0.5) * qa, 260)
    # 行1: 1,290人 40〜70歳
    ha = ease_out(prog(t, S(1) + 0.2, S(1) + 0.7)) * (1 - prog(t, S(2) - 0.05, S(2) + 0.3))
    if ha > 0:
        text(ctx, "1,290", 660, oy + 480, 130, WHITE, ha)
        text(ctx, "人", 850, oy + 480, 54, WHITE, ha, align="left")
        sa = ease_out(prog(t, S(1) + 0.6, S(1) + 1.1)) * ha
        text(ctx, "40〜70歳", 720, oy + 620, 60, PINK, sa)
        text(ctx, "アメリカ・ボストン近郊", 720, oy + 710, 36, GRAY, sa, bold=False)
    # 行2〜4: 100個の点のうち52個がピンク
    da = ease_out(prog(t, S(2), S(2) + 0.4)) * (1 - prog(t, S(5) - 0.05, S(5) + 0.3))
    if da > 0:
        ctx.push_group()
        n = int(round(52 * ease_io(prog(t, S(2) + 0.2, S(2) + 1.3))))
        x0, y0 = 500, oy + 280
        for i in range(100):
            cx = x0 + (i % 10) * 52
            cy = y0 + (i // 10) * 44
            ctx.set_source_rgba(*(PINK if i < n else DARK), 1)
            ctx.arc(cx, cy, 15, 0, 2 * math.pi); ctx.fill()
        text(ctx, f"{n}%", 600, oy + 820, 110, PINK, 1)
        ta = ease_out(prog(t, S(2) + 1.4, S(2) + 1.8))
        text(ctx, "2人に1人", 760, oy + 812, 54, WHITE, ta, align="left")
        ctx.pop_group_to_source(); ctx.paint_with_alpha(da)
    # 行5: 健診(ハート+チェック)
    ea = ease_out(prog(t, S(5), S(5) + 0.4))
    if ea > 0:
        ctx.set_source_rgba(*PINK, ea); heart(ctx, 700, oy + 430, 100 + 6 * math.sin(t * 5))
        text(ctx, "血圧", 600, oy + 700, 60, WHITE, ea)
        text(ctx, "血糖", 820, oy + 700, 60, WHITE, ea)
        checkmark(ctx, 600, oy + 790, pop(t, S(5) + 0.8, 0.5), PINK, 40)
        checkmark(ctx, 820, oy + 790, pop(t, S(5) + 1.1, 0.5), PINK, 40)


SCENES["yoru19"] = dict(labels=("自分だけ？", "1,290人を調べたら"), draw=draw19, thumb_t=lambda b: b.E(1) - 0.1)
