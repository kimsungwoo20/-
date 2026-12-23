"""이름 없는 것의 몸과 머리를 3D(부호 거리 함수)로 조각해 도트로 찍습니다. seal_art.py가 불러 씁니다."""
import math
import numpy as np
from PIL import Image
RAMP = [(10, 6, 18), (26, 18, 32), (58, 53, 72), (111, 124, 147), (168, 178, 196), (227, 232, 239)]
RED = [(10, 6, 18), (63, 38, 20), (142, 39, 48), (142, 39, 48), (216, 67, 58), (255, 143, 168)]
BONE = [(10, 6, 18), (63, 38, 20), (110, 67, 37), (168, 178, 196), (241, 230, 207), (241, 230, 207)]
WARM = [(10, 6, 18), (26, 18, 32), (26, 18, 32), (63, 38, 20), (110, 67, 37), (154, 98, 54)]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - .47
v = lambda *a: np.array(a, np.float32)
def ln(p): return np.sqrt((p * p).sum(-1))
def ell(p, c, r): q = (p - v(*c)) / v(*r); k = ln(q); return (k - 1) * min(r) * .9
def cap(p, a, b, r0, r1=None):
    a, b = v(*a), v(*b); ba = b - a; h = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1); r1 = r0 if r1 is None else r1
    return ln(p - a - h[..., None] * ba) - (r0 + (r1 - r0) * h)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rx(p, a): c, s = math.cos(a), math.sin(a); return np.stack([p[..., 0], c * p[..., 1] + s * p[..., 2], -s * p[..., 1] + c * p[..., 2]], -1)
def ry(p, a): c, s = math.cos(a), math.sin(a); return np.stack([c * p[..., 0] - s * p[..., 2], p[..., 1], s * p[..., 0] + c * p[..., 2]], -1)
def rz(p, a): c, s = math.cos(a), math.sin(a); return np.stack([c * p[..., 0] + s * p[..., 1], -s * p[..., 0] + c * p[..., 1], p[..., 2]], -1)
def noise(p, f): x, y, z = p[..., 0] * f, p[..., 1] * f, p[..., 2] * f; return (np.sin(x * 1.7 + np.sin(y * 1.3 + z)) + np.sin(y * 2.1 + np.sin(z * 1.9 + x * .7)) + np.sin(z * 1.5 + np.sin(x * 2.3))) / 3
SEG = lambda pts, rs: list(zip(pts[:-1], pts[1:], rs[:-1], rs[1:]))
def horn_segs(sd):
    a = [(.3, .88, .1), (.6, 1.05, .04), (.86, 1.24, -.02), (.92, 1.56, .02), (.74, 1.98, .12)]; b = [(.87, 1.3, .0), (1.16, 1.42, .08), (1.24, 1.82, .16)]; c = [(.9, 1.6, .02), (1.06, 1.8, -.05)]
    m = lambda P: [(sd * x, y, z) for x, y, z in P]
    return SEG(m(a), [.15, .12, .1, .075, .012]) + SEG(m(b), [.085, .06, .01]) + SEG(m(c), [.05, .01])

class Head:
    """jaw 0~1 턱 벌림, grin 0~1 입이 찢어진 너비"""
    def __init__(s, jaw=0, grin=1, horns=(1, -1), teeth=True): s.jaw, s.grin, s.horns, s.teeth = jaw, grin, horns, teeth; s.w = .2 + .37 * grin; s.build()
    def curve(s, x): return -.62 + (np.abs(x) / .57) ** 2 * .34 * (.25 + .75 * s.grin)
    def build(s):
        rng = np.random.RandomState(5); s.up, s.lo = [], []; gap = .05 + s.jaw * .1
        n = 9
        for i in range(-n, n + 1):
            x = i / n * s.w * .93; y = float(s.curve(x)); z = .66 - x * x * .95; e = 1 - abs(i) / (n + 2)
            s.up.append(((x, y + .07, z), (x * .97 + rng.uniform(-.015, .015), y - (.05 + s.jaw * .13) * rng.uniform(.6, 1.25) * (.4 + e), z + .05), .028, .004))
        n = 7
        for i in range(-n, n + 1):
            x = i / n * s.w * .8; y = float(s.curve(x)); z = .64 - x * x * .95; e = 1 - abs(i) / (n + 2)
            s.lo.append(((x, y - .09, z), (x * .95 + rng.uniform(-.015, .015), y + (.03 + s.jaw * .12) * rng.uniform(.6, 1.3) * (.4 + e), z + .03), .026, .004))
        s.ang = s.jaw * .66
    def jawp(s, p): q = p - v(0, -.18, -.05); q = rx(q, s.ang); return q + v(0, -.18 + s.jaw * .34, -.05)
    def sdf(s, p, mat=False):
        ax = np.abs(p[..., 0]); m = np.stack([ax, p[..., 1], p[..., 2]], -1); j = s.jawp(p); mj = np.stack([np.abs(j[..., 0]), j[..., 1], j[..., 2]], -1)
        d = smin(ell(p, (0, .48, -.12), (.68, .76, .78)), ell(p, (0, -.15, .14), (.47, .72, .52)), .22)
        d = smin(d, ell(m, (.4, -.16, .4), (.17, .1, .2)), .1); d = smin(d, cap(m, (.08, .24, .66), (.48, .2, .4), .075), .1); d = smin(d, cap(p, (0, .2, .64), (0, -.14, .7), .06, .05), .09)
        d = smax(d, -ell(m, (.52, -.5, .42), (.17, .27, .3)), .16); d = smax(d, -ell(m, (.62, .32, .42), (.14, .22, .25)), .14)     # 꺼진 볼과 관자놀이
        jw = smin(ell(j, (0, -.93, .3), (.27, .25, .3)), cap(mj, (.42, -.3, .0), (.2, -.9, .3), .09, .08), .14); jw = smin(jw, ell(j, (0, -.72, .36), (.33, .16, .3)), .1)
        d = smin(d, jw, .1 if s.jaw < .1 else .07)
        for sd in (1, -1):   # 살갗이 늘어나 붙은 힘줄
            for a in (.44, .36): d = smin(d, cap(p, (sd * a, -.3, .3), tuple(s.pt((sd * a * .72, -.86, .4))), .025, .018), .06)
        d = np.minimum(d, 9) + noise(p, 7) * .012 + noise(p, 19) * .005 + np.where(p[..., 1] > .35, np.abs(np.sin(p[..., 1] * 26 + np.sin(p[..., 0] * 5) * 1.5)) * .007, 0)
        eL = ell(p, (.265, .01, .66), (.185, .2, .36)); eR = ell(p, (-.275, -.03, .66), (.2, .225, .36)); d = smax(d, -np.minimum(eL, eR), .05)
        d = smax(d, -cap(m, (.05, -.26, .8), (.075, -.38, .72), .035, .05), .03)
        yc = s.curve(p[..., 0]); th = .03 + .015 * s.grin; top = p[..., 1] - yc - th; bot = yc - th - j[..., 1]
        slit = np.maximum(np.maximum(top, bot), np.maximum(ax - s.w - .03, .12 - p[..., 2])); d = smax(d, -slit, .025)
        out = d; ids = np.zeros(d.shape, np.int8) if mat else None
        def add(x, i):
            nonlocal out
            if mat: ids[x < out] = i
            out = np.minimum(out, x)
        if s.teeth:
            for a, b, r0, r1 in s.up: add(cap(p, a, b, r0, r1), 1)
            for a, b, r0, r1 in s.lo: add(cap(j, a, b, r0, r1), 1)
        if s.jaw > .3: add(ell(p, (0, -.74 - s.jaw * .3, .1), (.13, .115, .1)), 4)      # 목구멍 속의 눈
        nk = np.minimum(cap(p, (0, -.4, -.25), (0, -2.6, -.35), .2, .24), 9); nk = smin(nk, cap(m, (.22, -.5, -.05), (.1, -2.4, -.1), .045), .06); add(nk, 0)
        for i, sd in ((2, 1), (3, -1)):
            if sd in s.horns or i == 3 and 1 in s.horns:
                if sd not in s.horns: add(cap(p, (sd * .3, .9, .1), (sd * .5, 1.02, .08), .15, .12) , 5); continue
                h = 9.0
                for a, b, r0, r1 in horn_segs(sd): h = smin(np.asarray(h), cap(p, a, b, r0, r1), .03)
                add(h + np.sin(ln(p - v(sd * .3, .9, .1)) * 34) * .008 + noise(p, 13) * .006, i)
        return (out, ids) if mat else out
    def pt(s, q): p = v(*q) - v(0, -.18 + s.jaw * .34, -.05); p = rx(p[None], -s.ang)[0]; return p + v(0, -.18, -.05)

def bezier(a, b, c, n=6): return [tuple((1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(b) + t * t * np.array(c)) for t in np.linspace(0, 1, n)]
class Body:
    def __init__(s, horn=True, claw=True, core=True): s.head = Head(0, .85, (1, -1) if horn else (1,)); s.claw, s.core = claw, core
    def hp(s, p): q = (p - v(0, 2.02, .42)) / .52; return rx(rz(q, .1), .16)
    def hand(s, sd):
        L = []; w = (sd * 1.72, -.42, .95)
        for i, (dx, l, sp) in enumerate(((-.24, 1.0, -.22), (-.08, 1.16, -.06), (.08, 1.12, .08), (.24, .96, .24))):
            k = (w[0] + sd * dx, w[1] - .2, w[2] + .1); a = (k[0] + sd * sp, k[1] - .36 * l, k[2] + .22); b = (a[0] + sd * sp * .5, a[1] - .34 * l, a[2] - .02); t = (b[0] - sd * .02, b[1] - .36 * l, b[2] - .1)
            L += [(w, k, .1, .06), (k, a, .058, .044), (a, b, .05, .034), (b, t, .036, .004)]
        t0 = (w[0] - sd * .16, w[1] - .02, w[2] + .08); t1 = (t0[0] - sd * .3, t0[1] - .26, t0[2] + .12); t2 = (t1[0] - sd * .06, t1[1] - .36, t1[2]); return L + [(t0, t1, .06, .045), (t1, t2, .046, .005)]
    def sdf(s, p, mat=False):
        m = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = ell(p, (0, .15, -.12), (.62, 1.0, .34))          # 살갗만 남은 몸통
        d = smin(d, ell(p, (0, -1.3, -.15), (.36, .8, .22)), .3); d = smin(d, cap(m, (.1, .98, .2), (1.2, 1.12, -.02), .085, .1), .1); d = smin(d, ell(m, (1.22, 1.08, -.02), (.2, .2, .2)), .1)
        for i in range(7):   # 갈비뼈
            y = .78 - i * .22; a = .7 - abs(i - 2.2) * .055; b = .46 - i * .012; q = (np.sqrt((p[..., 0] / a) ** 2 + ((p[..., 2] + .08) / b) ** 2) - 1) * min(a, b); yy = p[..., 1] - y + p[..., 2] * .34 + np.abs(p[..., 0]) * -.12
            d = smin(d, np.sqrt(q * q + yy * yy) - .05, .045)
        d = smin(d, cap(p, (0, .9, .36), (0, -.2, .4), .07, .04), .05)
        for i in range(8): d = smin(d, ell(p, (0, -.45 - i * .2, .1), (.1, .075, .12)), .06)
        d = smin(d, cap(m, (1.24, 1.06, 0), (1.62, .3, .35), .1, .085), .06); d = smin(d, ell(m, (1.63, .28, .36), (.13, .15, .13)), .05); d = smin(d, cap(m, (1.63, .26, .36), (1.72, -.36, .92), .09, .07), .05)
        d = smin(d, cap(m, (.12, 1.5, .1), (.3, 1.0, .2), .05), .08)
        d = d + noise(p, 6) * .014 + noise(p, 17) * .006; hole = ell(p, (.04, .42, .42), (.26, .31, .42)); d = smax(d, -hole, .05)
        out = d; ids = np.zeros(d.shape, np.int8) if mat else None
        def add(x, i):
            nonlocal out
            if mat: ids[x < out] = i
            out = np.minimum(out, x)
        for sd in (1, -1):
            if sd == -1 and not s.claw: continue
            h = 9.0
            for a, b, r0, r1 in s.hand(sd): h = smin(np.asarray(h), cap(p, a, b, r0, r1), .03)
            add(h, 6 if sd == 1 else 7)
        if s.core: c = smin(ell(p, (-.02, .46, .3), (.2, .2, .17)), ell(p, (.05, .3, .3), (.13, .2, .14)), .1); c = smin(c, cap(p, (-.08, .6, .28), (-.14, .84, .2), .06), .06); c = smin(c, cap(p, (.08, .6, .28), (.16, .8, .2), .05), .06); add(c + noise(p, 12) * .012, 8); add(ell(p, (0, .4, .46), (.115, .09, .07)), 9)
        hd = s.head.sdf(s.hp(p), mat); add((hd[0] if mat else hd) * .52, 20)
        if mat: k = ids == 20; ids[k] = hd[1][k]
        return (out, ids) if mat else out

def march(obj, W, H, scale, cy, pose=(0, 0, 0), light=(-.35, -.75, .75), rim=(.8, .35, -.35), amb=.05, zoom=1):
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); x = (xs - (W - 1) / 2) / scale; y = -(ys - H / 2) / scale + cy; o = np.stack([x, y, np.full_like(x, 3.0)], -1); yaw, pitch, roll = pose
    def inv(p): return rx(ry(rz(p, roll), yaw), pitch)
    f = lambda p, **k: obj.sdf(inv(p), **k); t = np.zeros((H, W), np.float32); alive = np.ones((H, W), bool); d3 = v(0, 0, -1)
    for _ in range(80):
        i = np.nonzero(alive)
        if not len(i[0]): break
        d = f(o[i] + d3 * t[i][:, None]); t[i] += d * .75; alive[i] = (d > .003) & (t[i] < 5.6)
    hit = t < 5.5; P = o + d3 * t[..., None]; h = np.nonzero(hit); p = P[h]; e = .006; n = np.stack([f(p + v(*[e * (k == a) for k in range(3)])) - f(p - v(*[e * (k == a) for k in range(3)])) for a in range(3)], -1); n /= ln(n)[:, None] + 1e-6
    L = v(*light); L /= ln(L); Rm = v(*rim); Rm /= ln(Rm); ao = np.ones(len(p), np.float32)
    for q in (.06, .16, .34): ao -= np.clip(q - f(p + n * q), 0, q) / q * .3
    sh = np.ones(len(p), np.float32); tt = .05
    for _ in range(14): ds = f(p + n * .02 + L * tt); sh = np.minimum(sh, np.clip(ds * 9 / tt, 0, 1)); tt += .07
    dif = np.clip(n @ L, 0, 1) * (.25 + .75 * sh); front = np.clip(n[:, 2], 0, 1); rimv = np.clip(n @ Rm, 0, 1) ** 1.5 * (1 - front * .7)
    _, ids = f(p, mat=True); lum = (amb + dif * .82 + front * .16) * np.clip(ao, 0, 1); lum += np.clip(n @ ((L + v(0, 0, 1)) / ln(L + v(0, 0, 1))), 0, 1) ** 24 * .22 * sh
    return dict(h=h, lum=lum, rim=rimv, ids=ids, q=inv(p), n=n, z=np.where(hit, P[..., 2], -9), W=W, H=H, inv=inv, scale=scale, cy=cy, pose=pose, obj=obj)

def project(R, q):   # 모형 좌표 → 화면 좌표
    yaw, pitch, roll = R['pose']; p = v(*q)[None]; p = rz(ry(rx(p, -pitch), -yaw), -roll)[0]; return ((p[0]) * R['scale'] + (R['W'] - 1) / 2, -(p[1] - R['cy']) * R['scale'] + R['H'] / 2, p[2])

def shade(R, headspace, red_rim=True, tears=True):
    W, H = R['W'], R['H']; img = np.zeros((H, W, 4), np.uint8); yy, xx = R['h']; lum = R['lum'].copy(); ids = R['ids']; q = headspace(R['q']) if headspace else R['q']; bay = BAYER[yy % 4, xx % 4]
    face = (ids == 0) & (np.abs(q[:, 0]) < .8) & (q[:, 1] > -1.6) & (q[:, 1] < 1.4) & (q[:, 2] > -.2); redm = np.zeros(len(lum), bool)
    sock = (ids == 0) & (np.minimum(ell(q, (.265, .01, .62), (.205, .22, .5)), ell(q, (-.275, -.03, .62), (.225, .25, .5))) < 0); lum[sock] *= .22
    scalp = (ids == 0) & (q[:, 1] > -.5) & ((q[:, 1] - .62 - q[:, 2] * .3 > 0) | (q[:, 2] < .05)); lum[scalp] *= .3
    hd = R['obj']
    if isinstance(hd, Head) and hd.jaw > .05:   # 벌어진 입 안쪽은 어둠
        j = hd.jawp(q); yc = hd.curve(q[:, 0]); gul = (ids == 0) & (q[:, 1] < yc - .01) & (j[:, 1] > yc - .1) & (np.abs(q[:, 0]) < .6); lum[gul] *= .16
    else: gul = np.zeros(len(lum), bool)
    if tears:
        c = np.floor(q[:, 0] * 30).astype(int); rs = np.random.RandomState(9); ln_ = rs.uniform(.1, 1.15, 400)[c % 400]; on = rs.random_sample(400)[c % 400] < .62; ex = np.abs(np.abs(q[:, 0]) - .27)
        st = face & on & (ex < .17) & (q[:, 1] < -.1) & (q[:, 1] > -.12 - ln_ * (1.25 - ex * 4)); rd = rs.random_sample(400)[c % 400] < .3; lum[st & ~rd] *= .18; redm |= st & rd; lum[st & rd] *= .8
        yc = -.62 + (np.abs(q[:, 0]) / .57) ** 2 * .34; mo = face & (np.abs(q[:, 1] - yc) < .1 + .05 * np.sin(q[:, 0] * 41)) & (np.abs(q[:, 0]) < .66); redm |= mo & (noise(q, 11) > -.25); redm &= ~gul
    lum = np.clip(lum, 0, 1) ** .85; idx = np.clip(np.floor(lum * 5.6 + bay * .85 + .25), 0, 5).astype(int); ramp, red, bone, warm = map(np.array, (RAMP, RED, BONE, WARM))
    col = ramp[idx]; k = redm; col[k] = red[np.clip(idx[k], 2, 4)]; k = ids == 1; col[k] = bone[np.clip(idx[k] + 1, 0, 5)]; k = np.isin(ids, (2, 3)); col[k] = warm[np.clip(idx[k] + (bay[k] > .1), 0, 5)]; k = np.isin(ids, (5, 8)); col[k] = red[np.where(idx[k] > 4, 4, np.clip(idx[k], 1, 3))]
    if red_rim: k = (R['rim'] + bay * .3 > .42) & (idx < 3) & ~sock & ~gul; col[k] = (142, 39, 48)
    for w in (4, 9):
        k = ids == w
        if not k.any(): continue
        x, y = xx[k], yy[k]; cx, cy = x.mean(), y.mean(); r = max(1, (x.max() - x.min()) / 2); dd = np.hypot(x - cx, y - cy) / r; sl = np.hypot((x - cx) * 2.6, (y - cy) * .8) / r; sc = np.array([(63, 38, 20), (142, 39, 48), (168, 178, 196), (241, 230, 207), (241, 230, 207), (241, 230, 207)])[np.clip(((1 - dd) * 4.4 + lum[k] * 1.6 + bay[k] * 1.3).astype(int), 0, 5)]; vein = (dd > .5) & (np.sin(np.arctan2(y - cy, x - cx) * 9 + dd * 5) > .75); sc[vein] = (142, 39, 48); col[k] = np.where((sl < .34)[:, None], (10, 6, 18), np.where((dd < .48)[:, None], np.where((dd < .36)[:, None], (216, 67, 58), (142, 39, 48)), sc)) if r > 3 else np.where((dd < .6)[:, None], (10, 6, 18), (241, 230, 207))
    img[yy, xx, :3] = col; img[yy, xx, 3] = 255; return img

def hair(img, R, seed, n, scale=1, off=(0, 0, 0), length=(1.2, 3.0), front=.12):   # 두피에서 늘어진 젖은 머리카락: 깊이를 비교해 얼굴 뒤로 숨김
    rng = np.random.RandomState(seed); H, W = img.shape[:2]
    for i in range(n):
        a = rng.uniform(-math.pi, math.pi); part = abs(a - 0) < .75
        if part and rng.rand() > front: continue
        y0 = rng.uniform(.55, 1.12); r = .7 * math.sqrt(max(0, 1 - ((y0 - .48) / .78) ** 2)); x, y, z = math.sin(a) * r, y0, math.cos(a) * r * 1.1 - .12; L = rng.uniform(*length); vx, vz = math.sin(a) * .55, math.cos(a) * .45; c = [(10, 6, 18), (10, 6, 18), (26, 18, 32), (26, 18, 32), (58, 53, 72)][rng.randint(5)]; w = 1 + (rng.rand() < .5); steps = int(L * R['scale'] * scale * 1.6)
        for t in np.linspace(0, 1, steps):
            g = min(1, t * 3); px = x + vx * g * .34 + math.sin(t * 9 + i) * .015; py = y - L * t * (.35 + .65 * g) + .06 * (1 - (1 - g) ** 2); pz = z + vz * g * .34
            sx, sy, sz = project(R, (px * scale + off[0], py * scale + off[1], pz * scale + off[2])); sx, sy = int(round(sx)), int(round(sy))
            for k in range(w if t < .8 else 1):
                if 0 <= sx + k < W and 0 <= sy < H and sz > R['z'][sy, sx + k] - .03 * scale: img[sy, sx + k] = (*c, 255)
    return img

FW, FH, FS = 160, 212, 57
def fade(img, n):   # 아래쪽을 점무늬로 어둠 속에 녹임
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; img[(H - yy) / n < BAYER[yy % 4, xx % 4] + .5] = 0; return img
def head_frame(jaw=0, grin=1, yaw=0, pitch=0, roll=0, up=True, S=None, cy=.3):
    hd = Head(jaw, grin); R = march(hd, FW, FH, S or FS, cy, (yaw, pitch, roll), light=(-.3, -.8, .7) if up else (-.6, .5, .6)); im = shade(R, None); hair(im, R, 3, 330); e = [project(R, (.265, .01, .52)), project(R, (-.275, -.03, .52))]
    vis = math.cos(yaw) > .45; return Image.fromarray(fade(im, 46)), [[round(float(a[0] - FW / 2), 1), round(float(a[1] - FH / 2), 1)] for a in e] if vis else None

def body_layers(W=170, H=172, S=36):
    def r(**k): o = Body(**k); R = march(o, W, H, S, .68, light=(-.4, -.35, .85), amb=.06); return R, shade(R, o.hp)
    R, full = r(); R0, base = r(horn=False, claw=False, core=False); hk = dict(scale=.52, off=(0, 2.02, .42), length=(1.6, 4.2), front=.05)
    def part(ids):
        o = np.zeros_like(full); yy, xx = R['h']; k = np.isin(R['ids'], ids); o[yy[k], xx[k]] = full[yy[k], xx[k]]; return Image.fromarray(o)
    for q in (base, full): fade(q[:, 45:125], 34)
    parts = part((3,)), part((7,)), part((8, 9)); base = hair(base, R0, 3, 240, **hk); full = hair(full, R, 3, 240, **hk); stone = base.copy(); rgb = stone[..., :3].astype(int); a = stone[..., 3] > 0; g = rgb @ np.array([3, 6, 1]) / 10; idx = np.clip((g / 48).astype(int), 0, 3); stone[a, :3] = np.array(RAMP)[idx[a]]
    q = [project(R, tuple(np.array([0, 2.02, .42]) + .52 * rz(rx(v(*c)[None], -.16), -.1)[0])) for c in ((.265, .01, .6), (-.275, -.03, .6))]
    return dict(body=Image.fromarray(full), stone=Image.fromarray(stone), horn=parts[0], claw=parts[1], core=parts[2]), [(int(round(x)), int(round(y))) for x, y, _ in q]

# 프레임: 0~7 뒤돌아 있다가 돌아봄 / 8~11 입이 찢어짐 / 12~16 턱이 벌어짐
FRAMES = [dict(grin=.05, yaw=y, pitch=p, roll=r) for y, p, r in ((3.14, .35, 0), (2.75, .4, .1), (2.2, .35, .16), (1.65, .3, .2), (1.1, .22, .16), (.65, .15, .1), (.25, .1, .04), (0, .06, 0))] + \
         [dict(grin=g, pitch=.06, roll=r) for g, r in ((.3, 0), (.55, .06), (.8, .14), (1, .22))] + [dict(jaw=j, grin=1, pitch=-.04 - j * .1, roll=r, S=84, cy=-.42) for j, r in ((.12, .2), (.4, .1), (.75, .02), (1, -.05), (.94, .07))]
class Solid:   # 조각 카드와 바닥에서 솟는 손
    def __init__(s, kind, curl=0): s.kind, s.curl = kind, curl
    def segs(s):
        c = s.curl; L = [((0, -3, 0), (.02, -.55, 0), .2, .15), ((.02, -.55, 0), (0, -.1, .02), .15, .22)]
        for x, l, sp in ((-.26, .92, -.24), (-.09, 1.12, -.08), (.09, 1.06, .1), (.25, .86, .28)):
            k = (x, .14, .06); a = (x + sp * .8, .14 + .44 * l * (1 - c * .3), .16 + c * .3); b = (a[0] + sp * .3 - c * sp * .7, a[1] + .36 * l * (1 - c * 1.3), a[2] + .1 + c * .22); t = (b[0] - sp * .1 - c * sp * .4, b[1] + .4 * l * (1 - c * 1.7), b[2] + .06 - c * .1); L += [((0, -.12, .02), k, .15, .1), (k, a, .085, .062), (a, b, .075, .05), (b, t, .052, .005)]
        return L + [((-.1, -.16, .1), (-.5, .02, .24), .1, .075), ((-.5, .02, .24), (-.62 + c * .5, .42 - c * .1, .34 + c * .2), .07, .006)]
    def sdf(s, p, mat=False):
        ids = np.zeros(p.shape[:-1], np.int8); d = 9.0
        if s.kind == 'hand':
            for a, b, r0, r1 in s.segs(): d = smin(np.asarray(d), cap(p, a, b, r0, r1), .05)
            for x in (-.12, .0, .12): d = smin(d, cap(p, (x * .6, -1.4, .17), (x * 1.6, .1, .2), .02), .05)
            d = d + noise(p, 9) * .012 + noise(p, 21) * .006; ids[...] = 6
        elif s.kind == 'horn':
            for a, b, r0, r1 in horn_segs(1): d = smin(np.asarray(d), cap(p, a, b, r0 * 1.15, r1 * 1.15), .03)
            d = d + np.sin(ln(p - v(.3, .9, .1)) * 34) * .009 + noise(p, 13) * .008; ids[...] = 2; g = ell(p, (.26, .85, .1), (.2, .2, .2)) + noise(p, 15) * .03; ids[g < d] = 8; d = np.minimum(g, d)
        else:
            d = smin(ell(p, (-.1, .12, 0), (.62, .56, .46)), ell(p, (.16, -.34, .04), (.38, .56, .38)), .25); d = smin(d, cap(p, (-.2, .5, 0), (-.34, 1.05, -.05), .16, .13), .12); d = smin(d, cap(p, (.1, .5, .0), (.24, 1.0, .0), .19, .15), .12); d = smin(d, cap(p, (.38, .3, 0), (.68, .66, -.05), .11, .08), .1)
            for pts in (((-.5, .3, .32), (-.2, -.05, .48), (-.05, -.6, .4)), ((.4, .2, .34), (.36, -.2, .4), (.1, -.6, .42)), ((-.2, -.05, .48), (.1, -.2, .5), (.36, -.2, .4))):
                for a, b in zip(pts[:-1], pts[1:]): d = smin(d, cap(p, a, b, .035), .05)
            d = d + noise(p, 8) * .02; ids[...] = 8; g = ell(p, (-.06, .06, .5), (.36, .25, .15)); ids[g < d] = 4; d = np.minimum(g, d)
        return (d, ids) if mat else d
def solid(kind, W, H, S, cy, pose=(0, 0, 0), curl=0, dx=0):
    o = Solid(kind, curl)
    if dx: f = o.sdf; o.sdf = lambda p, mat=False: f(p + v(dx, 0, 0), mat)
    return Image.fromarray(shade(march(o, W, H, S, cy, pose, light=(-.6, .55, .7), amb=.12), None, tears=False))
JOBS = {'grab0': ('hand', 44, 84, 28, -.15), 'grab1': ('hand', 44, 84, 28, -.15, (0, 0, .06), .75), 'iClaw': ('hand', 40, 40, 19, .22, (.2, 0, -.08), .2), 'iHorn': ('horn', 40, 40, 25, 1.38, (0, 0, 0), 0, .8), 'iHeart': ('heart', 40, 40, 19, .1)}
def one(k): return (k, solid(*JOBS[k])) if isinstance(k, str) else ('body', body_layers()) if k < 0 else (k, head_frame(**FRAMES[k]))
def render_all():
    from multiprocessing import Pool
    with Pool(4) as pool: r = dict(pool.map(one, [-1] + list(range(len(FRAMES))) + list(JOBS), 1))
    return r['body'], [r[k] for k in range(len(FRAMES))], {k: r[k] for k in JOBS}

if __name__ == '__main__':
    import sys, time
    t = time.time(); (b, e), fr, it = render_all(); print(time.time() - t, e, [f[1] for f in fr][5:9])
    o = Image.new('RGB', (FW * 9, FH * 2 + 172), RAMP[0])
    for i, (f, _) in enumerate(fr): o.paste(f, (i % 9 * FW, i // 9 * FH), f)
    for i, k in enumerate(('body', 'stone', 'horn', 'claw', 'core')): o.paste(b[k], (i * 172, FH * 2), b[k])
    for i, k in enumerate(it): o.paste(it[k], (880 + i * 60, FH * 2), it[k])
    o = o.resize((o.width * 2, o.height * 2), 0); o.save(sys.argv[1])
