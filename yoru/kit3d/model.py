"""3Dモデル生成(すべて自作。距離関数を滑らかにつないで造形 → メッシュ化)。
python3 model.py → models/*.glb(体・パンツ・心臓・脳・先生の顔/髪/体)"""
import sys
from pathlib import Path
import numpy as np, trimesh
from skimage.measure import marching_cubes

OUT = Path(__file__).parent / "models"; OUT.mkdir(exist_ok=True)
A = np.array
smin = lambda a, b, k: (lambda h: b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k, 0, 1))
smax = lambda a, b, k: -smin(-a, -b, k)


class G:
    """点群 P 上の距離関数"""
    def __init__(s, P, sym=False):
        s.P = P.copy()
        if sym: s.P[..., 0] = np.abs(s.P[..., 0])
    def ell(s, c, r, rot=0.0, rotx=0.0):
        q = s.P - A(c, 'f4')
        if rot:
            a = np.radians(rot); x, y = q[..., 0].copy(), q[..., 1].copy()
            q = q.copy(); q[..., 0] = x*np.cos(a)+y*np.sin(a); q[..., 1] = -x*np.sin(a)+y*np.cos(a)
        if rotx:
            a = np.radians(rotx); y, z = q[..., 1].copy(), q[..., 2].copy()
            q = q.copy(); q[..., 1] = y*np.cos(a)+z*np.sin(a); q[..., 2] = -y*np.sin(a)+z*np.cos(a)
        r = A(r, 'f4'); k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1)+1e-9
        return k0*(k0-1)/k1
    def cone(s, a, b, r1, r2):
        a, b = A(a, 'f4'), A(b, 'f4'); ab = b-a; q = s.P-a
        h = np.clip((q@ab)/(ab@ab), 0, 1)
        return np.linalg.norm(q-h[..., None]*ab, axis=-1)-(r1+(r2-r1)*h)


def mesh(name, f, lo, hi, step, smooth=4, target=None):
    ax = [np.arange(l, h+step, step, dtype='f4') for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    d = f(P); v, fc, _, _ = marching_cubes(d, 0, spacing=(step,)*3)
    m = trimesh.Trimesh(v+A(lo), fc[:, ::-1]); 
    if m.volume < 0: m.invert()          # 面の向きを外向きにそろえる
    parts = m.split(only_watertight=False)
    if len(parts) > 2:
        big = max(len(q.vertices) for q in parts); m = trimesh.util.concatenate([q for q in parts if len(q.vertices) > big*.2])
    trimesh.smoothing.filter_taubin(m, iterations=smooth)
    _ = m.vertex_normals
    m.export(OUT/f"{name}.glb"); print(name, len(m.vertices), len(parts), flush=True)


# ---------------- 透ける男性の体 ----------------
def man(P, pants=False):
    g = G(P, True); e, c = g.ell, g.cone
    d = e((0, 1.715, -.005), (.077, .098, .093))
    d = smin(d, e((0, 1.645, .025), (.056, .052, .062)), .04)
    d = smin(d, e((0, 1.612, .055), (.03, .02, .026)), .025)           # あご
    d = smin(d, c((0, 1.705, .088), (0, 1.672, .106), .009, .014), .014)   # 鼻
    d = smin(d, e((.028, 1.716, .070), (.028, .010, .018)), .02)           # 眉の骨
    d = smin(d, e((0, 1.643, .083), (.022, .009, .012)), .012)           # 唇
    d = smin(d, e((.079, 1.69, -.005), (.012, .03, .018)), .01)           # 耳
    d = smin(d, c((0, 1.49, -.02), (0, 1.63, -.01), .064, .056), .03)      # 首
    d = smin(d, c((.03, 1.57, -.035), (.17, 1.465, -.03), .035, .04), .05)  # 僧帽筋
    t = e((0, 1.30, -.01), (.165, .21, .105))
    t = smin(t, e((.128, 1.30, -.035), (.060, .150, .065), rot=-12), .06)      # 広背筋
    t = smin(t, e((0, 1.07, 0), (.128, .19, .088)), .07)
    t = smin(t, e((0, .93, -.005), (.150, .11, .098)), .07)
    t = smin(t, e((.080, 1.385, .050), (.100, .070, .050), rot=10), .030)     # 胸筋
    t = smin(t, e((.120, 1.40, .040), (.085, .055, .045), rot=24), .03)
    for i, y in enumerate((1.235, 1.165, 1.095)):
        t = smin(t, e((.034, y, .083-.004*i), (.034, .033, .017)), .018)     # 腹筋
    t = smin(t, e((.032, 1.00, .07), (.032, .06, .02)), .016)
    t = smin(t, e((.108, 1.08, .035), (.032, .10, .045), rot=-8), .025)      # 腹斜筋
    d = smin(d, t, .045)
    d = smin(d, c((.03, 1.475, .05), (.17, 1.485, .015), .012, .013), .025)   # 鎖骨
    d = smin(d, e((.222, 1.425, -.008), (.066, .082, .068), rot=18), .028)      # 三角筋
    arm = c((.235, 1.40, -.01), (.318, 1.15, -.015), .045, .037)
    arm = smin(arm, e((.283, 1.268, .018), (.036, .078, .037), rot=18), .016)
    arm = smin(arm, e((.285, 1.275, -.042), (.040, .088, .034), rot=18), .018)
    fo = c((.320, 1.15, -.015), (.375, .92, .045), .038, .024)
    fo = smin(fo, e((.338, 1.085, .002), (.045, .075, .042), rot=14), .02)
    arm = smin(arm, fo, .025)
    h = e((.388, .868, .058), (.021, .042, .034), rot=12)
    for j, z in enumerate((.034, .052, .070, .086)):
        h = smin(h, c((.394, .84, z), (.398, .775+.012*abs(j-1.5), z+.012), .010, .0075), .007)
    h = smin(h, c((.378, .885, .085), (.372, .825, .112), .012, .009), .012)
    arm = smin(arm, h, .02)
    d = smin(d, arm, .022)
    leg = c((.092, .90, -.005), (.118, .50, .0), .088, .054)
    leg = smin(leg, e((.135, .72, .035), (.055, .155, .055)), .03)
    leg = smin(leg, e((.085, .60, .035), (.034, .065, .035)), .02)
    leg = smin(leg, e((.118, .49, .028), (.040, .045, .035)), .02)
    leg = smin(leg, c((.118, .48, -.005), (.122, .09, -.02), .048, .031), .03)
    leg = smin(leg, e((.125, .34, -.035), (.052, .11, .05)), .03)
    leg = smin(leg, e((.128, .035, .04), (.042, .035, .105)), .03)
    d = smin(d, leg, .025)
    if not pants: return d
    y = P[..., 1]; x = np.abs(P[..., 0])
    sh = smin(e((0, .95, -.005), (.160, .12, .112)), c((.096, .90, 0), (.128, .66, .004), .108, .104), .03)
    sh = np.minimum(sh, d-.010)
    sh = smax(sh, y-1.0+.0*x, .008); sh = smax(sh, .655-y, .008)
    return smax(sh, x-.245, .01)


def heart(P):
    g = G(P); e, c = g.ell, g.cone
    d = e((0, 0, 0), (.046, .058, .042), rot=-28)
    d = smin(d, e((-.022, .028, .004), (.036, .034, .034)), .016)
    d = smin(d, e((.026, .034, -.004), (.032, .030, .030)), .014)
    d = smin(d, c((-.004, .035, .006), (-.008, .088, 0), .016, .015), .01)
    d = smin(d, c((-.008, .088, 0), (.030, .098, -.016), .015, .012), .008)
    d = smin(d, c((.016, .035, .016), (.034, .082, .004), .014, .012), .008)
    d = smin(d, c((-.038, .03, -.004), (-.038, .092, -.006), .011, .010), .008)
    return d


def brain(P):
    g = G(P, True); d = g.ell((.027, 0, 0), (.033, .046, .066))
    d = smin(d, g.ell((.02, -.03, -.035), (.026, .02, .026)), .008)
    q = P*120
    w = np.sin(q[..., 0]*1.1+2*np.sin(q[..., 1]*.55))*np.sin(q[..., 1]*.9+2*np.sin(q[..., 2]*.5))*np.sin(q[..., 2]*.8+1.5*np.sin(q[..., 0]*.6))
    return d+np.abs(w)*-.0035+.002


# ---------------- 先生(候補A: 黒髪ツンツン+四角メガネ)。頭の中心が原点、頭の半径≒1 ----------------
def doc_head(P):
    g = G(P, True); e, c = g.ell, g.cone
    d = e((0, .12, -.05), (.90, .95, .88))
    d = smin(d, e((0, -.42, .10), (.66, .58, .66)), .30)
    d = smin(d, e((0, -.84, .28), (.28, .20, .28)), .22)
    d = smin(d, e((.90, -.08, -.08), (.13, .25, .17)), .06)
    d = smax(d, -e((.985, -.07, .0), (.06, .14, .09)), .05)
    d = smin(d, c((0, -.05, .84), (0, -.22, .93), .05, .095), .09)
    d = smin(d, c((0, -.75, -.12), (0, -1.75, -.18), .44, .50), .12)
    return d


def doc_hair(P):
    g = G(P); e = g.ell; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    cap = e((0, .22, -.12), (.99, .98, .97))
    # 生え際: 前は額の上、横はもみあげ、後ろは首すじまで
    line = np.where(z > .25, .50, np.where(z > -.25, .50-(.25-z)*1.1, -.05-np.clip(-.25-z, 0, .5)*.9))
    d = smax(cap, (line-y)*.7, .06)
    rng = np.random.default_rng(4)
    # 上と後ろの毛束(太めの円錐を大きくなじませる)
    for th, ph, L, r in [(0, 90, .50, .40), (0, 62, .52, .40), (-45, 62, .50, .38), (45, 62, .50, .38), (-85, 52, .46, .36), (85, 52, .46, .36), (180, 62, .46, .4),
                         (-130, 50, .44, .38), (130, 50, .44, .38), (-100, 20, .26, .3), (100, 20, .26, .3), (180, 25, .30, .4), (-145, 20, .28, .36), (145, 20, .28, .36)]:
        t, p = np.radians(th), np.radians(ph)
        n = A([np.sin(t)*np.cos(p), np.sin(p), np.cos(t)*np.cos(p)])
        b = A([0, .22, -.12])+n*.66; tip = b+(n*.75+A([rng.uniform(-.25, .25), .40, .25]))*(L+.16)
        d = smin(d, g.cone(b, tip, r, .05), .12)
    # 前髪(額にかかる短い束)
    for x0, x1, yy in [(-.62, -.74, .36), (-.30, -.44, .42), (.04, -.10, .40), (.36, .26, .43), (.64, .70, .36)]:
        d = smin(d, g.cone((x0, .88, .50), (x1, yy, .84-.25*x1*x1), .26, .025), .07)
    return d


def doc_shirt(P):
    g = G(P, True); e, c = g.ell, g.cone
    d = e((0, -3.1, -.15), (1.10, 1.45, .78))
    d = smin(d, c((.2, -1.78, -.2), (.7, -2.05, -.15), .24, .34), .25)
    d = smin(d, e((.48, -2.50, .30), (.66, .50, .42), rot=8), .16)
    d = smin(d, e((0, -4.4, -.1), (1.0, 1.0, .68)), .3)
    d = smin(d, c((0, -1.5, -.17), (0, -1.9, -.17), .50, .62), .12)
    return smax(d, P[..., 1]+1.50, .05)


def doc_coat(P):
    g = G(P, True); e, c = g.ell, g.cone
    body = e((0, -3.1, -.18), (1.40, 1.68, .93))
    body = smin(body, e((0, -4.7, -.12), (1.28, 1.5, .88)), .4)
    body = smin(body, c((.38, -1.80, -.25), (1.32, -2.08, -.2), .28, .46), .22)
    body = smin(body, e((.50, -2.50, .28), (.78, .62, .48), rot=8), .35)
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    # 前を開ける(V字)
    w = .34+np.clip((y+4.6)/2.9, 0, 1)*.34
    body = smax(body, -np.maximum(x-w, -z-.15), .05)
    body = smax(body, -c((0, -1.2, -.15), (0, -1.95, -.05), .62, .58), .05)
    return body


def doc_lapel(P):
    g = G(P, True); e, c = g.ell, g.cone
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    body = e((0, -3.1, -.18), (1.40, 1.68, .93))
    body = smin(body, c((.38, -1.80, -.25), (1.32, -2.08, -.2), .28, .46), .22)
    body = smin(body, e((.50, -2.50, .28), (.78, .62, .48), rot=8), .35)
    sh = np.abs(body-.05)-.045
    w = .34+np.clip((y+4.6)/2.9, 0, 1)*.34
    t = np.clip((y+3.35)/1.6, 0, 1)
    sh = smax(sh, (w-.02)-x, .03); sh = smax(sh, x-(w+.06+.46*t), .03)
    sh = smax(sh, y+1.72, .03); sh = smax(sh, -3.35-y, .03)
    return smax(sh, -z-.25, .03)


if __name__ == "__main__":
    only = sys.argv[1:]
    def go(n, *a, **k):
        if not only or n in only: mesh(n, *a, **k)
    go("man", man, (-.46, -.02, -.16), (.46, 1.84, .17), .0055)
    go("heart", heart, (-.08, -.08, -.07), (.08, .125, .07), .0022)
    go("brain", brain, (-.08, -.065, -.085), (.08, .065, .085), .0022)
    go("doc_head", doc_head, (-1.2, -2.0, -1.1), (1.2, 1.2, 1.2), .035)
    go("doc_hair", doc_hair, (-1.7, -.6, -1.6), (1.7, 2.1, 1.5), .035)
    go("doc_shirt", doc_shirt, (-1.9, -5.3, -1.2), (1.9, -1.3, 1.1), .05)
    go("doc_coat", doc_coat, (-2.0, -5.3, -1.3), (2.0, -1.2, 1.3), .05)
    go("doc_lapel", doc_lapel, (-2.0, -3.6, -1.3), (2.0, -1.4, 1.4), .035)
