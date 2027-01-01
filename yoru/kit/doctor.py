"""固定キャラ: アニメの医師トレーナー(バストアップ)。
doctor(ctx, cx, base_y, scale, variant, expr, mouth, blink)
  variant: "A" / "B" / "C"(候補。確定後は1つに絞る)
  expr:    normal / surprised / serious / smile / troubled
  mouth:   0(閉)〜1(開)  … ナレーションの音量で口パク
  blink:   0(開)〜1(閉)
"""
import math
import cairo

WHITE = (1, 1, 1)
INK = (0.10, 0.09, 0.12)
PINK = (1.0, 0.31, 0.55)
COAT = (0.96, 0.97, 1.0)
COAT_SH = (0.80, 0.83, 0.92)

VARIANTS = {
    # A: 黒髪短髪+四角メガネ。知的なマッチョ
    "A": dict(skin=(1.0, 0.86, 0.74), skin_sh=(0.93, 0.72, 0.60), hair=(0.12, 0.12, 0.16),
              hair_style="spiky", glasses="square", shirt=(0.12, 0.12, 0.15), beard=False,
              iris=(0.25, 0.35, 0.55), head_k=1.0, body_k=1.0),
    # B: 銀髪オールバック+あごひげ+日焼け。兄貴系
    "B": dict(skin=(0.87, 0.66, 0.50), skin_sh=(0.76, 0.54, 0.40), hair=(0.82, 0.83, 0.88),
              hair_style="slick", glasses=None, shirt=(0.16, 0.18, 0.24), beard=True,
              iris=(0.55, 0.35, 0.20), head_k=1.0, body_k=1.08),
    # C: ちびキャラ(頭大きめ)+丸メガネ。かわいさ寄り
    "C": dict(skin=(1.0, 0.87, 0.76), skin_sh=(0.94, 0.74, 0.62), hair=(0.40, 0.26, 0.18),
              hair_style="soft", glasses="round", shirt=(0.14, 0.13, 0.17), beard=False,
              iris=(0.35, 0.22, 0.15), head_k=1.38, body_k=0.82),
}


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _outline(ctx, w=7):
    ctx.set_line_width(w); _rgb(ctx, INK); ctx.stroke()


def _fill_out(ctx, col, w=7):
    _rgb(ctx, col); ctx.fill_preserve(); _outline(ctx, w)


def body(ctx, v):
    """首から下。原点=首の付け根、下方向が+y。幅は約 ±300"""
    k = v["body_k"]
    ctx.save(); ctx.scale(k, k)
    # 首
    ctx.move_to(-55, -70); ctx.line_to(-62, 30); ctx.line_to(62, 30); ctx.line_to(55, -70); ctx.close_path()
    _fill_out(ctx, v["skin"])
    ctx.move_to(-58, -10); ctx.curve_to(-20, 12, 20, 12, 58, -10); ctx.line_to(60, 30); ctx.line_to(-60, 30); ctx.close_path()
    _rgb(ctx, v["skin_sh"]); ctx.fill()
    # 僧帽筋〜肩(Tシャツ)
    ctx.move_to(-60, 10)
    ctx.curve_to(-140, 30, -250, 40, -290, 110)
    ctx.curve_to(-320, 170, -320, 300, -315, 420)
    ctx.line_to(315, 420)
    ctx.curve_to(320, 300, 320, 170, 290, 110)
    ctx.curve_to(250, 40, 140, 30, 60, 10)
    ctx.curve_to(30, 45, -30, 45, -60, 10); ctx.close_path()
    _fill_out(ctx, v["shirt"])
    # 胸筋のライン
    ctx.set_line_width(8); _rgb(ctx, (1, 1, 1), 0.32)
    ctx.move_to(-150, 190); ctx.curve_to(-90, 235, -30, 225, -4, 190); ctx.stroke()
    ctx.move_to(150, 190); ctx.curve_to(90, 235, 30, 225, 4, 190); ctx.stroke()
    ctx.move_to(0, 120); ctx.line_to(0, 200); ctx.stroke()
    # 白衣(左右)
    for s in (-1, 1):
        ctx.move_to(s * 95, 28)
        ctx.curve_to(s * 180, 30, s * 265, 50, s * 300, 110)
        ctx.curve_to(s * 335, 180, s * 338, 300, s * 340, 420)
        ctx.line_to(s * 175, 420)
        ctx.line_to(s * 150, 260)      # 襟の折り返し下端
        ctx.line_to(s * 120, 150)
        ctx.close_path()
        _fill_out(ctx, COAT)
        # 襟
        ctx.move_to(s * 95, 28); ctx.line_to(s * 165, 60); ctx.line_to(s * 150, 150); ctx.line_to(s * 120, 150); ctx.close_path()
        _fill_out(ctx, COAT_SH, 6)
        # 腕の影
        ctx.move_to(s * 300, 160); ctx.curve_to(s * 310, 250, s * 312, 330, s * 312, 420)
        ctx.set_line_width(5); _rgb(ctx, COAT_SH); ctx.stroke()
    # 胸ポケット+ペン
    ctx.rectangle(-290 + 30, 280, 90, 70); _fill_out(ctx, COAT, 5)
    ctx.rectangle(-240, 255, 14, 40); _fill_out(ctx, PINK, 4)
    # 聴診器(ピンク)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-85, 20); ctx.curve_to(-120, 140, -95, 230, -40, 270)
    ctx.move_to(85, 20); ctx.curve_to(120, 140, 95, 230, 40, 270)
    ctx.set_line_width(16); _rgb(ctx, INK); ctx.stroke_preserve()
    ctx.set_line_width(9); _rgb(ctx, PINK); ctx.stroke()
    ctx.move_to(-40, 270); ctx.curve_to(-10, 300, 10, 300, 40, 270)
    ctx.set_line_width(16); _rgb(ctx, INK); ctx.stroke_preserve()
    ctx.set_line_width(9); _rgb(ctx, PINK); ctx.stroke()
    ctx.move_to(0, 296); ctx.line_to(0, 330); ctx.set_line_width(16); _rgb(ctx, INK); ctx.stroke_preserve()
    ctx.set_line_width(9); _rgb(ctx, PINK); ctx.stroke()
    ctx.arc(0, 350, 26, 0, 2 * math.pi); _fill_out(ctx, (0.85, 0.86, 0.9), 6)
    ctx.arc(0, 350, 12, 0, 2 * math.pi); _rgb(ctx, PINK); ctx.fill()
    # 名札(十字)
    ctx.rectangle(190, 250, 90, 46); _fill_out(ctx, WHITE, 5)
    _rgb(ctx, PINK); ctx.rectangle(200, 266, 22, 8); ctx.fill(); ctx.rectangle(207, 259, 8, 22); ctx.fill()
    ctx.set_line_width(5); _rgb(ctx, INK); ctx.move_to(232, 266); ctx.line_to(268, 266); ctx.move_to(232, 280); ctx.line_to(260, 280); ctx.stroke()
    ctx.restore()


def face_shape(ctx):
    # 原点=頭の中心。幅±120、あご y=150
    ctx.move_to(-122, -40)
    ctx.curve_to(-126, 40, -110, 95, -60, 130)
    ctx.curve_to(-30, 150, 30, 150, 60, 130)
    ctx.curve_to(110, 95, 126, 40, 122, -40)
    ctx.curve_to(120, -170, -120, -170, -122, -40); ctx.close_path()


def ears(ctx, v):
    for s in (-1, 1):
        ctx.save(); ctx.translate(s * 122, 10)
        ctx.scale(1, 1.4); ctx.arc(0, 0, 24, 0, 2 * math.pi); ctx.restore()
        _fill_out(ctx, v["skin"], 6)


def hair_back(ctx, v):
    if v["hair_style"] == "soft":
        ctx.move_to(-140, 20); ctx.curve_to(-160, -190, 160, -190, 140, 20); ctx.line_to(120, 40); ctx.line_to(-120, 40); ctx.close_path()
        _fill_out(ctx, v["hair"])


def hair_front(ctx, v):
    st = v["hair_style"]
    if st == "spiky":
        pts = [(-132, -20), (-140, -95), (-160, -120), (-110, -140), (-115, -185), (-60, -165), (-40, -215),
               (0, -175), (40, -215), (60, -165), (115, -185), (110, -140), (160, -120), (140, -95), (132, -20),
               (112, -70), (80, -95), (60, -70), (20, -100), (-10, -70), (-50, -100), (-80, -70), (-112, -70)]
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.close_path(); _fill_out(ctx, v["hair"])
        ctx.set_line_width(4); _rgb(ctx, (1, 1, 1), 0.25)
        ctx.move_to(-60, -150); ctx.line_to(-30, -120); ctx.move_to(40, -160); ctx.line_to(55, -125); ctx.stroke()
    elif st == "slick":
        ctx.move_to(-128, -10)
        ctx.curve_to(-140, -120, -100, -185, 0, -190)
        ctx.curve_to(100, -185, 140, -120, 128, -10)
        ctx.curve_to(120, -60, 110, -95, 80, -110)
        ctx.curve_to(30, -95, -30, -95, -80, -110)
        ctx.curve_to(-110, -95, -120, -60, -128, -10); ctx.close_path()
        _fill_out(ctx, v["hair"])
        ctx.set_line_width(5); _rgb(ctx, (0.55, 0.56, 0.62))
        for x in (-60, -20, 20, 60):
            ctx.move_to(x * 0.8, -105); ctx.curve_to(x, -150, x * 1.2, -170, x * 1.3, -180); ctx.stroke()
    else:  # soft
        ctx.move_to(-134, 10)
        ctx.curve_to(-150, -215, 150, -215, 134, 10)
        ctx.curve_to(120, -40, 100, -70, 70, -80)
        ctx.curve_to(60, -55, 30, -50, 10, -70)
        ctx.curve_to(-10, -45, -50, -45, -60, -75)
        ctx.curve_to(-90, -60, -120, -40, -132, 10); ctx.close_path()
        _fill_out(ctx, v["hair"])


def eyes(ctx, v, expr, blink):
    for s in (-1, 1):
        ex, ey = s * 52, 10
        ctx.save(); ctx.translate(ex, ey)
        if expr == "smile":
            ctx.move_to(-26, 6); ctx.curve_to(-12, -16, 12, -16, 26, 6)
            ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); _rgb(ctx, INK); ctx.stroke()
            ctx.restore(); continue
        h = {"normal": 30, "surprised": 38, "serious": 20, "troubled": 26}[expr]
        h *= (1 - blink)
        if h < 4:
            ctx.move_to(-26, 0); ctx.line_to(26, 0); ctx.set_line_width(8); _rgb(ctx, INK); ctx.stroke()
            ctx.restore(); continue
        w = 30 if expr != "surprised" else 30
        ctx.save(); ctx.scale(1, h / w); ctx.arc(0, 0, w, 0, 2 * math.pi); ctx.restore()
        _rgb(ctx, WHITE); ctx.fill()
        # 虹彩
        ir = 20 if expr != "surprised" else 14
        ctx.save()
        ctx.save(); ctx.scale(1, h / w); ctx.arc(0, 0, w, 0, 2 * math.pi); ctx.restore(); ctx.clip()
        ctx.arc(0, 2, ir, 0, 2 * math.pi); _rgb(ctx, v["iris"]); ctx.fill()
        ctx.arc(0, 2, ir * 0.5, 0, 2 * math.pi); _rgb(ctx, INK); ctx.fill()
        ctx.arc(-ir * 0.35, -ir * 0.35, ir * 0.3, 0, 2 * math.pi); _rgb(ctx, WHITE); ctx.fill()
        ctx.restore()
        # 上まぶた(太線)
        ctx.save(); ctx.scale(1, h / w); ctx.arc(0, 0, w, math.pi * 1.05, math.pi * 1.95); ctx.restore()
        ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); _rgb(ctx, INK); ctx.stroke()
        ctx.restore()


def brows(ctx, v, expr):
    col = v["hair"] if v["hair_style"] != "slick" else (0.55, 0.56, 0.62)
    for s in (-1, 1):
        # (内側y, 外側y)
        iy, oy = {"normal": (-38, -42), "surprised": (-58, -56), "serious": (-26, -46),
                  "smile": (-42, -44), "troubled": (-52, -32)}[expr]
        ctx.move_to(s * 22, iy); ctx.line_to(s * 84, oy)
        ctx.set_line_width(15); ctx.set_line_cap(cairo.LINE_CAP_ROUND); _rgb(ctx, INK); ctx.stroke_preserve()
        ctx.set_line_width(9); _rgb(ctx, col); ctx.stroke()


def glasses(ctx, v):
    g = v["glasses"]
    if not g: return
    ctx.set_line_width(7); _rgb(ctx, INK)
    for s in (-1, 1):
        if g == "square":
            x, y, w, h, r = s * 52 - 42, -18, 84, 58, 10
            ctx.new_sub_path()
            ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
            ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
            ctx.close_path()
        else:
            ctx.new_sub_path(); ctx.arc(s * 52, 10, 40, 0, 2 * math.pi)
        ctx.stroke()
        # レンズの反射
        _rgb(ctx, WHITE, 0.55); ctx.set_line_width(5)
        ctx.move_to(s * 52 + 14, -4); ctx.line_to(s * 52 + 24, 6); ctx.stroke()
        ctx.set_line_width(7); _rgb(ctx, INK)
    ctx.move_to(-10, 4); ctx.curve_to(-4, -2, 4, -2, 10, 4); ctx.stroke()
    ctx.move_to(-94, 0); ctx.line_to(-122, -6); ctx.move_to(94, 0); ctx.line_to(122, -6); ctx.stroke()


def mouth(ctx, v, expr, m):
    ctx.save(); ctx.translate(0, 95)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if m < 0.15:
        ctx.set_line_width(8); _rgb(ctx, INK)
        if expr == "smile":
            ctx.move_to(-34, -6); ctx.curve_to(-14, 16, 14, 16, 34, -6); ctx.stroke()
        elif expr == "troubled":
            ctx.move_to(-26, 6); ctx.curve_to(-10, -6, 10, 2, 26, -4); ctx.stroke()
        elif expr == "serious":
            ctx.move_to(-24, 0); ctx.line_to(24, 0); ctx.stroke()
        elif expr == "surprised":
            ctx.arc(0, 0, 10, 0, 2 * math.pi); ctx.stroke()
        else:
            ctx.move_to(-24, -2); ctx.curve_to(-8, 8, 8, 8, 24, -2); ctx.stroke()
    else:
        w = {"smile": 40, "surprised": 24, "serious": 26, "troubled": 26, "normal": 30}[expr]
        h = (14 + 30 * m) * (1.3 if expr == "surprised" else 1.0)
        if expr == "smile":
            ctx.move_to(-w, -8); ctx.line_to(w, -8); ctx.curve_to(w * 0.8, h, -w * 0.8, h, -w, -8); ctx.close_path()
        else:
            ctx.save(); ctx.scale(1, h / (2 * w)); ctx.arc(0, h * 0.3 / (h / (2 * w)), w, 0, 2 * math.pi); ctx.restore()
        _rgb(ctx, (0.45, 0.10, 0.15)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        ctx.arc(0, h * 1.0, w * 0.7, 0, 2 * math.pi); _rgb(ctx, (0.95, 0.45, 0.5)); ctx.fill()
        ctx.rectangle(-w, -12, 2 * w, 12 if expr == "smile" else 0); _rgb(ctx, WHITE); ctx.fill()
        ctx.restore()
        if expr == "smile":
            ctx.move_to(-w, -8); ctx.line_to(w, -8); ctx.curve_to(w * 0.8, h, -w * 0.8, h, -w, -8); ctx.close_path()
        else:
            ctx.save(); ctx.scale(1, h / (2 * w)); ctx.arc(0, h * 0.3 / (h / (2 * w)), w, 0, 2 * math.pi); ctx.restore()
        ctx.set_line_width(7); _rgb(ctx, INK); ctx.stroke()
    ctx.restore()


def extras(ctx, v, expr):
    # 鼻
    ctx.move_to(4, 40); ctx.line_to(-6, 64); ctx.line_to(8, 66)
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); _rgb(ctx, v["skin_sh"]); ctx.stroke()
    if v["beard"]:
        # 口ひげ+あごひげ(面で)
        ctx.move_to(-118, 20); ctx.curve_to(-118, 80, -100, 110, -60, 133)
        ctx.curve_to(-30, 153, 30, 153, 60, 133); ctx.curve_to(100, 110, 118, 80, 118, 20)
        ctx.curve_to(100, 70, 80, 100, 50, 112); ctx.curve_to(30, 80, -30, 80, -50, 112)
        ctx.curve_to(-80, 100, -100, 70, -118, 20); ctx.close_path()
        _rgb(ctx, v["hair"]); ctx.fill_preserve(); ctx.set_line_width(5); _rgb(ctx, INK); ctx.stroke()
        ctx.move_to(-46, 82); ctx.curve_to(-20, 70, 20, 70, 46, 82); ctx.curve_to(20, 80, -20, 80, -46, 82)
        ctx.set_line_width(12); _rgb(ctx, v["hair"]); ctx.stroke()
    if expr == "smile":
        for s in (-1, 1):
            ctx.save(); ctx.translate(s * 80, 62); ctx.scale(1.6, 1); ctx.arc(0, 0, 16, 0, 2 * math.pi); ctx.restore()
            _rgb(ctx, PINK, 0.35); ctx.fill()
    if expr == "troubled":
        ctx.move_to(112, -60); ctx.curve_to(100, -30, 100, -20, 112, -16); ctx.curve_to(124, -20, 124, -30, 112, -60); ctx.close_path()
        _rgb(ctx, (0.6, 0.85, 1.0)); ctx.fill_preserve(); ctx.set_line_width(4); _rgb(ctx, INK); ctx.stroke()
    if expr == "surprised":
        ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); _rgb(ctx, PINK)
        for a in (-0.5, 0, 0.5):
            x0, y0 = math.sin(a) * 190, -150 - math.cos(a) * 60
            x1, y1 = math.sin(a) * 230, -150 - math.cos(a) * 100
            ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()


def doctor(ctx, cx, base_y, scale=1.0, variant="A", expr="normal", mouth_open=0.0, blink=0.0, bob=0.0, tilt=0.0):
    """base_y = 体の下端。バストアップ全高 ≒ 820*scale"""
    v = VARIANTS[variant]
    ctx.save()
    ctx.translate(cx, base_y + bob); ctx.scale(scale, scale)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    neck_y = -420 * v["body_k"]
    ctx.save(); ctx.translate(0, neck_y); body(ctx, v); ctx.restore()
    hk = v["head_k"]
    ctx.save(); ctx.translate(0, neck_y - 150 * hk - 30); ctx.rotate(tilt); ctx.scale(hk, hk)
    hair_back(ctx, v)
    ears(ctx, v)
    face_shape(ctx); _fill_out(ctx, v["skin"])
    extras(ctx, v, expr)
    eyes(ctx, v, expr, blink)
    brows(ctx, v, expr)
    glasses(ctx, v)
    mouth(ctx, v, expr, mouth_open)
    hair_front(ctx, v)
    ctx.restore()
    ctx.restore()


def blink_at(t, period=3.7, dur=0.14):
    x = (t % period) / dur
    return 1 - abs(2 * x - 1) if x < 1 else 0.0
