"""카드 그림을 3D로 조각해 40x40 도트로 찍고 index.html의 CARD_SHEET에 넣습니다.
pip install numpy pillow; python3 tools/card_art.py [--preview 파일.png] [카드 id ...]   (카드별 모양은 card_shapes.py)"""
import base64, io, json, math, os, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seal_sdf import BAYER, cap, ell, ln, noise, rx, ry, rz, smin, smax, v
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
OUT = hx('1a1220')
RAMPS = {k: [hx(c) for c in s.split()] for k, s in dict(
    w='3a3548 6f7c93 a8b2c4 e3e8ef ffffff ffffff', s='1a1220 3a3548 6f7c93 a8b2c4 e3e8ef ffffff', k='0a0612 1a1220 1a1220 3a3548 6f7c93 a8b2c4', y='3f2614 6e4325 c08a1e ffb02e ffd23f fff1a8',
    r='3f2614 8e2730 8e2730 d8433a d8433a ff8fa8', b='1a1220 123c7a 2a4f9a 4f8de8 4fc3ff 9fe3ff', c='123c7a 2a4f9a 4fc3ff 9fe3ff ffffff ffffff', g='1a1220 2f7a35 2f7a35 6cc04a 6cc04a b4ec8e',
    n='1a1220 3f2614 6e4325 9a6236 d39a62 f1e6cf', t='3f2614 6e4325 d39a62 ffd6a8 f1e6cf ffffff', p='3f2614 8e2730 d8433a ff8fa8 ffd6a8 ffffff', o='3f2614 8e2730 ff5a1e ff8a2e ffb02e ffd23f', e='1a1220 3a3548 3a3548 6f7c93 a8b2c4 f1e6cf',
    F='8e2730 d8433a ff5a1e ff8a2e ffd23f fff1a8', Y='c08a1e ffb02e ffd23f fff1a8 ffffff ffffff', C='2a4f9a 4f8de8 4fc3ff 9fe3ff ffffff ffffff', G='2f7a35 2f7a35 6cc04a 6cc04a b4ec8e ffffff', x='0a0612 0a0612 0a0612 1a1220 1a1220 3a3548', A='3a3548 6f7c93 a8b2c4 e3e8ef ffffff ffffff', Z='0a0612 1a1220 3a3548 3a3548 6f7c93 a8b2c4').items()}
GLOW = 'FYCG'   # 스스로 빛나는 재질: 그림자 대신 가운데가 밝음
# ---- 도형 (모두 점 배열 -> 거리) ----
def E(x, y, z, a, b=None, c=None): b = b or a; c = c or a; return lambda p: ell(p, (x, y, z), (a, b, c))
def C(a, b, r0, r1=None): return lambda p: cap(p, a, b, r0, r1)
def P(pts, r0, r1=None):
    r1 = r0 if r1 is None else r1; n = len(pts) - 1
    return U(.02, *[C(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n) for i in range(n)])
def B(x, y, z, a, b, c, r=.03):
    def f(p): q = np.abs(p - v(x, y, z)) - v(a - r, b - r, c - r); return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
    return f
AX = {'y': (0, 2, 1), 'z': (0, 1, 2), 'x': (1, 2, 0)}
def Cy(x, y, z, r, h, ax='y', rd=.03):
    i, j, k = AX[ax]
    def f(p): q = p - v(x, y, z); a = np.hypot(q[..., i], q[..., j]) - r + rd; b = np.abs(q[..., k]) - h + rd; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - rd
    return f
def T(x, y, z, R, r, ax='z'):
    i, j, k = AX[ax]
    def f(p): q = p - v(x, y, z); return np.hypot(np.hypot(q[..., i], q[..., j]) - R, q[..., k]) - r
    return f
def poly2(x, y, pts):
    d = np.full(x.shape, 1e9, np.float32); s = np.ones(x.shape, np.float32); n = len(pts)
    for i in range(n):
        ax, ay = pts[i]; bx, by = pts[i - 1]; ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay; h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); d = np.minimum(d, (wx - ex * h) ** 2 + (wy - ey * h) ** 2)
        a, b, c = y >= ay, y < by, ex * wy > ey * wx; s = np.where((a & b & c) | (~a & ~b & ~c), -s, s)
    return s * np.sqrt(d)
def X(pts, h, z=0, rd=.03):   # 평면 도형을 두께 h로
    def f(p): a = poly2(p[..., 0], p[..., 1], pts) + rd; b = np.abs(p[..., 2] - z) - h + rd; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - rd
    return f
def L(prof, rd=.015):          # 물레: (반지름, 높이) 옆선을 돌림
    q = [(0, prof[0][1])] + list(prof) + [(0, prof[-1][1])]; q = q + [(-x, y) for x, y in reversed(prof)]
    return lambda p: poly2(np.hypot(p[..., 0], p[..., 2]), p[..., 1], q) - rd
def U(k, *fs):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]: d = smin(d, g(p), k) if k else np.minimum(d, g(p))
        return d
    return f
def D(a, b, k=.02): return lambda p: smax(a(p), -b(p), k)
def I(a, b, k=.02): return lambda p: smax(a(p), b(p), k)
def M(f, at=(0, 0, 0), s=1, yaw=0, pitch=0, roll=0): return lambda p: f(rx(ry(rz((p - v(*at)) / s, roll), yaw), pitch)) * s
def Mx(f): return lambda p: f(np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1))
def N(f, a=.02, k=8): return lambda p: f(p) + noise(p, k) * a
def ring(f, n, ax='z', off=0): return lambda p: np.min([f((rz if ax == 'z' else ry)(p, off + 2 * math.pi * i / n)) for i in range(n)], 0)
def star(n=5, r=.42, R=1): return [((R if i % 2 == 0 else r) * math.sin(math.pi * i / n), (R if i % 2 == 0 else r) * math.cos(math.pi * i / n)) for i in range(2 * n)]
def mv(parts, **k): return [(c, M(f, **k)) for c, f in parts]
SS = 40
def draw(parts, view=(.45, .3, 0), zoom=1, at=(0, 0), fx=(), outline=True, dith=1, S=SS, H=None, sc=None, dark=1):
    W, H = S, H or S; sc = sc or S / 2.15 * zoom; ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); o = np.stack([(xs - (W - 1) / 2) / sc + at[0], -(ys - (H - 1) / 2) / sc + at[1], np.full_like(xs, 3)], -1); yaw, pit, rol = view
    inv = lambda p: rx(ry(rz(p, rol), yaw), pit)
    def f(p, ids=False):
        q = inv(p); a = [g(q) for _, g in parts]
        return (np.min(a, 0), np.argmin(a, 0)) if ids else np.min(a, 0)
    t = np.zeros((H, W), np.float32); d3 = v(0, 0, -1)
    for _ in range(90): t = np.minimum(t + np.clip(f(o + d3 * t[..., None]), -.05, .5) * .7, 6)
    hit = (t < 5.9) & (f(o + d3 * t[..., None]) < .03); img = np.zeros((H, W, 4), np.uint8); h = np.nonzero(hit)
    if len(h[0]):
        p = (o + d3 * t[..., None])[h]; e = .012; n = np.stack([f(p + v(*[e * (k == a) for k in range(3)])) - f(p - v(*[e * (k == a) for k in range(3)])) for a in range(3)], -1); n /= ln(n)[:, None] + 1e-6
        Li = v(-.55, .7, .62); Li /= ln(Li); ao = np.ones(len(p)); sh = np.ones(len(p)); tt = .06
        for q in (.08, .2): ao -= np.clip(q - f(p + n * q), 0, q) / q * .3
        for _ in range(10): sh = np.minimum(sh, np.clip(f(p + n * .03 + Li * tt) * 8 / tt, 0, 1)); tt += .09
        dif = np.clip(n @ Li, 0, 1) * (.35 + .65 * sh); hv = Li + v(0, 0, 1); hv /= ln(hv); spec = np.clip(n @ hv, 0, 1) ** 22 * sh; _, ids = f(p, True); yy, xx = h; bay = BAYER[yy % 4, xx % 4]
        lum = (.17 + dif * .72 + np.clip(n[:, 2], 0, 1) * .13) * np.clip(ao, .2, 1); keys = [c for c, _ in parts]; front = np.clip(n[:, 2], 0, 1)
        for i, c in enumerate(keys):
            k = ids == i
            if not k.any(): continue
            l = front[k] ** 1.4 if c in GLOW else (lum[k] + spec[k] * (.35 if c in 'sykcbgrAZ' else .12)) * (1 if c in 'AZx' else dark); img[yy[k], xx[k], :3] = np.array(RAMPS[c])[np.clip((l * 5.3 + (bay[k] * .55 if dith else .28) + .15).astype(int), 0, 5)]
        img[yy, xx, 3] = 255
    im = Image.fromarray(img)
    if outline:
        a = np.pad(img[..., 3] > 0, 1); e = (a[:-2, 1:-1] | a[2:, 1:-1] | a[1:-1, :-2] | a[1:-1, 2:]) & (img[..., 3] == 0); img[e] = (*OUT, 255); im = Image.fromarray(img)
    for x, y, c in fx:   # 불꽃·별 같은 낱점: 뒤쪽 빈 곳에만 찍으려면 색 앞에 '-'
        back = c[0] == '-'; c = hx(c.lstrip('-'))
        if 0 <= x < W and 0 <= y < H and not (back and im.getpixel((x, y))[3]): im.putpixel((x, y), (*c, 255))
    return im
def one(k):
    import card_shapes
    r = card_shapes.CARDS[k](); parts, opt = r if isinstance(r, tuple) else (r, {}); return k, draw(parts, **opt)
def render(ids):
    from multiprocessing import Pool
    with Pool(4) as pool: return dict(pool.imap_unordered(one, ids, 2))
if __name__ == '__main__':
    import card_shapes
    a = sys.argv[1:]; pv = a[a.index('--preview') + 1] if '--preview' in a else None; ids = [x for x in a if x in card_shapes.CARDS] or list(card_shapes.CARDS); r = render(ids)
    if pv:
        W = 12; o = Image.new('RGB', (W * 126, (len(ids) + W - 1) // W * 126), hx('332a22'))
        for i, k in enumerate(ids): q = r[k].resize((120, 120), 0); o.paste(q, (i % W * 126 + 3, i // W * 126 + 3), q)
        o.save(pv)
    else:
        W = 12; sh = Image.new('RGBA', (W * SS, (len(ids) + W - 1) // W * SS)); [sh.paste(r[k], (i % W * SS, i // W * SS)) for i, k in enumerate(ids)]
        b = io.BytesIO(); al = sh.getchannel('A'); q = sh.convert('RGB').quantize(63, dither=0); px = np.array(q); px[np.array(al) == 0] = 63; q2 = Image.fromarray(px.astype(np.uint8), 'P'); q2.putpalette((q.getpalette() + [0] * 192)[:189] + [0, 0, 0]); q2.save(b, 'PNG', transparency=63, optimize=True)
        F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'); s = open(F, encoding='utf-8').read()
        js = "const CARD_SHEET = { cols: %d, rows: %d, ids: '%s'.split(' '), url: 'data:image/png;base64,%s' };" % (W, sh.height // SS, ' '.join(ids), base64.b64encode(b.getvalue()).decode())
        s, n = re.subn(r'^const CARD_SHEET = \{.*;$', lambda m: js, s, flags=re.M); assert n == 1; open(F, 'w', encoding='utf-8').write(s); print('CARD_SHEET', len(ids), len(js) // 1024, 'KB')
