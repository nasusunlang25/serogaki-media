"""リアル寄りの人物(3スタイル)。関節の計算は base.stick と同じ。"""
import math, cairo
from base import BG, WHITE, PINK

def joints(cx, ground, pose, s):
    upper, fore, thigh, shin, torso, head_r = 78*s, 72*s, 92*s, 92*s, 150*s, 40*s
    lean = math.radians(pose["lean"])
    hip = (cx, ground - thigh - shin + 6*s)
    neck = (hip[0] + math.sin(lean)*torso, hip[1] - math.cos(lean)*torso)
    sh = (neck[0] - math.sin(lean)*14*s, neck[1] + 14*s)
    head = (neck[0] + pose["hx"]*s, neck[1] - head_r - 8*s + pose["hy"]*s)
    def dv(th, side):
        r = math.radians(th); return (side*math.sin(r), math.cos(r))
    legs, arms = [], []
    for side, ang in ((-1, pose["ll"]), (1, pose["rl"])):
        d = dv(ang, side); knee = (hip[0]+d[0]*thigh, hip[1]+d[1]*thigh)
        d2 = dv(ang*0.7, side); foot = (knee[0]+d2[0]*shin, knee[1]+d2[1]*shin)
        legs.append((side, hip, knee, foot))
    for side, (a1, a2) in ((-1, pose["la"]), (1, pose["ra"])):
        d = dv(a1, side); sho = (sh[0] + side*30*s, sh[1] + 4*s)
        el = (sho[0]+d[0]*upper, sho[1]+d[1]*upper)
        d2 = dv(a2, side); hand = (el[0]+d2[0]*fore, el[1]+d2[1]*fore)
        arms.append((side, sho, el, hand))
    return dict(hip=hip, neck=neck, sh=sh, head=head, head_r=head_r, legs=legs, arms=arms, s=s)

def seg(ctx, a, b, w):
    ctx.set_line_width(w); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()

def torso_path(ctx, J, sw=34, hw=24, belly=0.0):
    s = J["s"]; (nx, ny), (hx, hy) = J["neck"], J["hip"]
    b = belly * 70
    ctx.move_to(nx - sw*s, ny + 8*s); ctx.line_to(nx + sw*s, ny + 8*s)
    ctx.curve_to(nx + (sw + b*0.6)*s, ny + 60*s, hx + (hw + b)*s, hy - 50*s, hx + (hw + b*0.3)*s, hy + 6*s)
    ctx.line_to(hx - (hw + b*0.3)*s, hy + 6*s)
    ctx.curve_to(hx - (hw + b)*s, hy - 50*s, nx - (sw + b*0.6)*s, ny + 60*s, nx - sw*s, ny + 8*s); ctx.close_path()

def person(ctx, cx, ground, pose, scale=0.95, color=WHITE, style="A", a=1.0):
    J = joints(cx, ground, pose, scale); s = scale
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if style == "A":   # ピクトグラム(塗りつぶしシルエット)
        ctx.set_source_rgba(*color, a)
        for side, hip, knee, foot in J["legs"]:
            seg(ctx, (hip[0]+side*12*s, hip[1]), knee, 30*s); seg(ctx, knee, foot, 26*s)
        torso_path(ctx, J); ctx.fill()
        for side, sho, el, hand in J["arms"]:
            seg(ctx, sho, el, 24*s); seg(ctx, el, hand, 20*s)
            ctx.arc(hand[0], hand[1], 13*s, 0, 2*math.pi); ctx.fill()
        seg(ctx, J["neck"], (J["head"][0], J["head"][1] + J["head_r"]), 18*s)
        ctx.arc(*J["head"], J["head_r"], 0, 2*math.pi); ctx.fill()
    elif style == "B":  # デッサン人形(輪郭+関節)
        line = 6*s
        def capsule(p, q, w):
            ctx.set_source_rgba(*BG, 1); seg(ctx, p, q, w)
            ctx.set_source_rgba(*color, a); ctx.set_line_width(w); ctx.move_to(*p); ctx.line_to(*q)
            ctx.stroke_preserve(); ctx.set_source_rgba(*BG, 1); ctx.set_line_width(w - 2*line); ctx.stroke()
        for side, hip, knee, foot in J["legs"]:
            capsule((hip[0]+side*12*s, hip[1]), knee, 34*s); capsule(knee, foot, 28*s)
        torso_path(ctx, J); ctx.set_source_rgba(*BG, 1); ctx.fill_preserve(); ctx.set_source_rgba(*color, a); ctx.set_line_width(line); ctx.stroke()
        for side, sho, el, hand in J["arms"]:
            capsule(sho, el, 26*s); capsule(el, hand, 22*s)
        for p in [k for _, h, k, f in J["legs"]] + [e for _, sh, e, h in J["arms"]] + [h for *_, h in J["arms"]]:
            ctx.set_source_rgba(*color, a); ctx.arc(p[0], p[1], 9*s, 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgba(*BG, 1); ctx.arc(*J["head"], J["head_r"], 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgba(*color, a); ctx.set_line_width(line); ctx.arc(*J["head"], J["head_r"], 0, 2*math.pi); ctx.stroke()
    else:  # C: 立体シルエット(グラデーション+手足)
        hx, hy = J["head"]
        def grad():
            g = cairo.LinearGradient(cx - 80*s, 0, cx + 80*s, 0)
            g.add_color_stop_rgba(0, *[c*0.65 for c in color], a); g.add_color_stop_rgba(0.45, *color, a); g.add_color_stop_rgba(1, *[c*0.75 for c in color], a)
            return g
        ctx.set_source(grad())
        for side, hip, knee, foot in J["legs"]:
            seg(ctx, (hip[0]+side*12*s, hip[1]), knee, 32*s); seg(ctx, knee, foot, 25*s)
            ctx.save(); ctx.translate(foot[0] + side*10*s, foot[1] + 4*s); ctx.scale(1.6, 0.8); ctx.arc(0, 0, 14*s, 0, 2*math.pi); ctx.restore(); ctx.fill()
        torso_path(ctx, J, 38, 26); ctx.fill()
        for side, sho, el, hand in J["arms"]:
            seg(ctx, sho, el, 25*s); seg(ctx, el, hand, 20*s)
            ctx.save(); ctx.translate(*hand); ctx.scale(0.9, 1.2); ctx.arc(0, 0, 14*s, 0, 2*math.pi); ctx.restore(); ctx.fill()
        seg(ctx, J["neck"], (hx, hy + J["head_r"]), 20*s)
        ctx.save(); ctx.translate(hx, hy); ctx.scale(0.88, 1.05); ctx.arc(0, 0, J["head_r"], 0, 2*math.pi); ctx.restore(); ctx.fill()


SKIN = (0.96, 0.80, 0.66); HAIR = (0.15, 0.12, 0.12); SHIRT = (0.22, 0.42, 0.85); PANTS = (0.2, 0.22, 0.3); SHOE = (0.95, 0.95, 0.95)


def person2(ctx, cx, ground, pose, scale=0.95, style="D", a=1.0, shirt=SHIRT, belly=0.0, hair=HAIR):
    J = joints(cx, ground, pose, scale); s = scale
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hx, hy = J["head"]; r = J["head_r"]
    if style == "D":  # フラットイラスト(服・髪・顔)
        for side, hip, knee, foot in J["legs"]:
            ctx.set_source_rgba(*PANTS, a); seg(ctx, (hip[0]+side*13*s, hip[1]), knee, 34*s); seg(ctx, knee, foot, 30*s)
            ctx.set_source_rgba(*SHOE, a); ctx.save(); ctx.translate(foot[0]+side*12*s, foot[1]+6*s); ctx.scale(1.7, 0.75); ctx.arc(0, 0, 15*s, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(*shirt, a); torso_path(ctx, J, 38, 28, belly); ctx.fill()
        for side, sho, el, hand in J["arms"]:
            ctx.set_source_rgba(*shirt, a); seg(ctx, sho, (lerp2(sho, el, 0.6)), 28*s)
            ctx.set_source_rgba(*SKIN, a); seg(ctx, lerp2(sho, el, 0.55), el, 20*s); seg(ctx, el, hand, 18*s)
            ctx.arc(hand[0], hand[1], 12*s, 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgba(*SKIN, a); seg(ctx, J["neck"], (hx, hy + r), 18*s)
        ctx.save(); ctx.translate(hx, hy); ctx.scale(0.9, 1.05); ctx.arc(0, 0, r, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(*hair, a)  # hair cap
        ctx.save(); ctx.translate(hx, hy); ctx.scale(0.95, 1.0); ctx.arc(0, -4*s, r*1.02, math.pi*1.05, math.pi*1.95); ctx.close_path(); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(0.1, 0.1, 0.1, a)
        for dx in (-13, 13):
            ctx.arc(hx + dx*s, hy + 6*s, 4*s, 0, 2*math.pi); ctx.fill()
        ctx.set_line_width(3.5*s); ctx.arc(hx, hy + 14*s, 9*s, 0.2*math.pi, 0.8*math.pi); ctx.stroke()
    elif style == "E":  # ネオン線画(ピンクに光る輪郭)
        def draw_shape():
            for side, hip, knee, foot in J["legs"]:
                ctx.move_to(hip[0]+side*12*s, hip[1]); ctx.line_to(*knee); ctx.line_to(*foot)
            for side, sho, el, hand in J["arms"]:
                ctx.move_to(*sho); ctx.line_to(*el); ctx.line_to(*hand)
            ctx.move_to(*J["neck"]); ctx.line_to(hx, hy + r)
        for w, al in ((40, 0.06), (26, 0.12), (16, 0.25)):
            ctx.set_source_rgba(*PINK, a*al); ctx.set_line_width(w*s); draw_shape(); ctx.stroke()
            torso_path(ctx, J); ctx.stroke(); ctx.arc(hx, hy, r, 0, 2*math.pi); ctx.stroke()
        ctx.set_source_rgba(1, 0.85, 0.92, a); ctx.set_line_width(5*s)
        for side, hip, knee, foot in J["legs"]:
            ctx.move_to(hip[0]+side*12*s, hip[1]); ctx.line_to(*knee); ctx.line_to(*foot); ctx.stroke()
        for side, sho, el, hand in J["arms"]:
            ctx.move_to(*sho); ctx.line_to(*el); ctx.line_to(*hand); ctx.stroke()
        torso_path(ctx, J); ctx.stroke(); ctx.new_path(); ctx.arc(hx, hy, r, 0, 2*math.pi); ctx.stroke()
    else:  # F: マスコット(丸い体・顔)
        body_c = (cx, ground - 120*s)
        ctx.set_source_rgba(*WHITE, a)
        for side in (-1, 1):
            seg(ctx, (cx + side*28*s, ground - 60*s), (cx + side*34*s, ground - 4*s), 22*s)
        up = pose["la"][0] > 90
        for side in (-1, 1):
            end = (cx + side*120*s, ground - (320 if up else 120)*s)
            seg(ctx, (cx + side*70*s, ground - 170*s), end, 20*s)
        ctx.save(); ctx.translate(cx, ground - 170*s); ctx.scale(1, 1.08); ctx.arc(0, 0, 105*s, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(0.08, 0.08, 0.08, a)
        for dx in (-34, 34):
            ctx.save(); ctx.translate(cx + dx*s, ground - 195*s); ctx.scale(0.8, 1.1); ctx.arc(0, 0, 13*s, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(*PINK, a*0.6)
        for dx in (-62, 62):
            ctx.save(); ctx.translate(cx + dx*s, ground - 160*s); ctx.scale(1.4, 0.8); ctx.arc(0, 0, 12*s, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(0.08, 0.08, 0.08, a); ctx.set_line_width(6*s)
        if up:
            ctx.arc(cx, ground - 165*s, 16*s, 0.1*math.pi, 0.9*math.pi); ctx.stroke()
        else:
            ctx.move_to(cx - 12*s, ground - 158*s); ctx.line_to(cx + 12*s, ground - 158*s); ctx.stroke()


def lerp2(p, q, t):
    return (p[0] + (q[0]-p[0])*t, p[1] + (q[1]-p[1])*t)


def head_flat(ctx, hx, hy, r, a=1.0, hair=HAIR, face=True, mood="smile"):
    ctx.set_source_rgba(*SKIN, a)
    ctx.save(); ctx.translate(hx, hy); ctx.scale(0.9, 1.05); ctx.arc(0, 0, r, 0, 2*math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(*hair, a)
    ctx.save(); ctx.translate(hx, hy); ctx.scale(0.95, 1.0); ctx.arc(0, -4, r*1.02, math.pi*1.05, math.pi*1.95); ctx.close_path(); ctx.restore(); ctx.fill()
    if face:
        k = r / 38
        ctx.set_source_rgba(0.1, 0.1, 0.1, a)
        if mood == "sleep":
            ctx.set_line_width(3*k)
            for dx in (-13, 13):
                ctx.arc(hx + dx*k, hy + 4*k, 5*k, 0.1*math.pi, 0.9*math.pi); ctx.stroke()
        else:
            for dx in (-13, 13):
                ctx.arc(hx + dx*k, hy + 6*k, 4*k, 0, 2*math.pi); ctx.fill()
            ctx.set_line_width(3.5*k)
            if mood == "smile":
                ctx.arc(hx, hy + 14*k, 9*k, 0.2*math.pi, 0.8*math.pi); ctx.stroke()
            else:
                ctx.arc(hx, hy + 26*k, 8*k, 1.2*math.pi, 1.8*math.pi); ctx.stroke()
