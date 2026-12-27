#!/usr/bin/env python3
"""봉인에서 풀려난 웬디고를 3D(부호 거리 함수)로 조각해 도트 프레임으로 찍고 index.html의 WEN_ART에 넣습니다.
   pip install numpy pillow; python3 tools/wendigo_art.py [--preview 파일.png] [프레임 번호 ...]"""
import base64, io, json, math, os, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seal_sdf import v, ln, ell, cap, smin, smax, rx, ry, rz, noise, march, project, BAYER
W, H, S, CY, HS = 260, 232, 31, 3.52, 1.0
OUT = (20, 14, 12)
FUR = [(20, 14, 12), (38, 27, 22), (60, 43, 33), (88, 64, 47), (122, 92, 67), (160, 126, 92)]
SKIN = [(20, 14, 12), (43, 45, 43), (78, 83, 77), (122, 129, 117), (170, 178, 160), (217, 221, 201)]   # 핏기 없는 시체 색
BONE = [(20, 14, 12), (72, 56, 42), (122, 101, 76), (176, 154, 118), (217, 199, 158), (246, 234, 202)]
HORN = [(20, 14, 12), (54, 34, 22), (88, 57, 34), (126, 85, 48), (166, 118, 68), (206, 160, 100)]
CLAW = [(20, 14, 12), (30, 29, 30), (48, 47, 47), (74, 72, 69), (112, 108, 100), (168, 163, 148)]
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
class Wendigo:
    """L, R: 손목 위치. hy: 엉덩이 높이, bow/lean: 등뼈가 앞/옆으로 굽은 각도, neck: 목이 더 굽은 각도, head: (좌우, 위아래, 갸웃), jaw 0~1, wide: 발 벌림, step/lift: 걸음"""
    def __init__(s, L=(-1.75, 1.35, .6), R=(1.75, 1.35, .6), hy=2.45, lean=0, bow=.35, neck=.5, head=(0, 0, 0), jaw=0, open=.5, wide=.62, step=0, lift=(0, 0)):
        s.p = dict(L=L, R=R); s.hd, s.jaw, s.open = head, jaw, open
        d = lambda b, l: v(math.sin(l), math.cos(l) * math.cos(b), math.cos(l) * math.sin(b)); s.hip = v(-lean * .25, hy, -.25 - bow * .3); s.up = d(bow, lean); s.chest = s.hip + d(bow * .7, lean * .7) * .55 + s.up * .62; s.fr = v(0, 0, 1) - s.up * s.up[2]; s.fr = s.fr / np.linalg.norm(s.fr) if np.linalg.norm(s.fr) > .15 else v(0, -1, 0); s.fr = s.fr if s.up[2] < .9 else -v(0, 1, 0) + s.up * s.up[1]; s.fr /= np.linalg.norm(s.fr); s.rt = np.cross(s.up, s.fr)
        s.rt = s.rt if s.rt[0] > 0 else -s.rt; nk = d(bow + neck * .5, lean * .6); s.neck = s.chest + s.up * .42 + nk * .30; s.hc = s.neck + nk * .28 + v(0, .06, .20); s.arms = {}
        for k, sd in (('L', -1), ('R', 1)):
            sh = s.chest + s.rt * sd * .56 + s.up * .30; s.arms[k] = (*s.ik(sh, v(*s.p[k]), 1.62, 1.78, v(sd * 1.0, .55, -.75)), sd)
        s.legs = []
        for sd in (-1, 1):
            u = lift[sd > 0]; hp = s.hip + v(sd * .24, 0, 0); f = v(sd * wide, .1 + u, .10 + u * .7 + sd * step * .4); an = f + v(sd * .03, .62, -.42); hp, kn, an, _ = s.ik(hp, an, 1.25, 1.22, v(sd * .75, .25, .9)); s.legs.append((hp, kn, an, f, sd))
    def ik(s, a, w, l1, l2, pole):
        q = w - a; l = float(np.linalg.norm(q)); q = q / l; l = min(max(l, abs(l1 - l2) + .05), l1 + l2 - .02); h = (l1 * l1 - l2 * l2 + l * l) / (2 * l); e = math.sqrt(max(.001, l1 * l1 - h * h)); pole = pole - q * float(pole @ q); pole = pole / np.linalg.norm(pole); return a, a + q * h + pole * e, a + q * l, q
    def hq(s, p): y, x, z = s.hd; return rx(ry(rz((p - s.hc) / HS, -z), y), x - .12)
    def fingers(s, k):
        sh, el, w, q, sd = s.arms[k]; fw = (w - el) / np.linalg.norm(w - el); side = np.cross(fw, v(0, 0, 1)); side /= np.linalg.norm(side) + 1e-6; side = side * (1 if side[0] * sd > 0 or abs(side[0]) < .2 else -1); up = np.cross(side, fw); L = []; o = s.open
        for i, (x, l) in enumerate(((-.17, .92), (-.055, 1.08), (.06, 1.04), (.17, .88))):
            a = w + fw * .30 + side * x * .9; b = a + fw * .36 * l + side * x * (.5 + 1.4 * o) + v(0, 0, .07); c = b + fw * .30 * l + side * x * (.2 + .8 * o) + v(0, -.02, -.02); t = c + fw * .44 * l - side * x * .3 + v(0, -.05, -.08); L.append((w, a, b, c, t))
        a = w + fw * .06 - side * .16; b = a + fw * .16 - side * .20 + v(0, 0, .1); c = b + fw * .16 - side * .06; t = c + fw * .26; L.append((w, a, b, c, t)); return L
    def antler(s, sd):
        P = [(.17, .30, -.12), (.42, .58, -.24), (.78, .82, -.26), (.98, 1.22, -.16), (.90, 1.66, .0)]; T = [((.42, .58, -.24), (.40, .92, .04)), ((.60, .70, -.26), (.62, 1.12, -.08)), ((.78, .82, -.26), (1.18, .96, -.06)), ((.90, 1.05, -.2), (1.34, 1.34, -.02)), ((.97, 1.3, -.12), (1.20, 1.70, .05)), ((.24, .38, -.16), (.34, .50, .20))]
        m = lambda q: (sd * q[0], q[1], q[2]); r = [.085, .078, .066, .050, .008]; return [(m(a), m(b), r[i], r[i + 1]) for i, (a, b) in enumerate(zip(P[:-1], P[1:]))] + [(m(a), m(b), .050, .007) for a, b in T]
    def sdf(s, p, mat=False):
        ids = np.zeros(p.shape[:-1], np.int8) if mat else None; out = np.full(p.shape[:-1], 9., np.float32)
        def add(x, i):
            nonlocal out
            if mat: ids[x < out] = i
            out = np.minimum(out, x)
        # 몸통: 뼈와 가죽뿐. 튀어나온 갈비뼈, 움푹 꺼진 배와 드러난 등뼈, 골반
        c, h = s.chest, s.hip; q = p - c; q = np.stack([q @ s.rt, q @ s.up, q @ s.fr], -1).astype(np.float32); W0 = lambda x, y, z: c + s.rt * x + s.up * y + s.fr * z; m = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); d = ell(q, (0, .02, -.02), (.40, .52, .30)); sp = [W0(0, -.34, -.08), (W0(0, -.34, -.08) + h) / 2 - s.fr * .10, h + v(0, .05, -.04)]
        d = smin(d, cap(p, sp[0], sp[1], .15, .085), .10); d = smin(d, cap(p, sp[1], sp[2], .085, .10), .05)
        for k in range(6): t = k / 5; b = sp[0] * (1 - t) + sp[2] * t if k else sp[0]; b = sp[1] + (b - sp[1]) if 0 < k < 5 else b; d = smin(d, ell(p - b - s.fr * .05, (0, 0, 0), (.095, .055, .085)), .02)
        for i in range(7):
            y = .36 - i * .135; a = .455 - abs(i - 2) * .040; b = .36 - i * .018; e = (np.sqrt((q[..., 0] / a) ** 2 + (q[..., 2] / b) ** 2) - 1) * min(a, b); yy = q[..., 1] - y + q[..., 2] * .30 - np.abs(q[..., 0]) * .30; d = smin(d, np.where((q[..., 2] > -.2) & ((np.abs(q[..., 0]) > .045) | (i < 4)), np.sqrt(e * e + yy * yy) - .033, 9.), .012)
        d = smin(d, cap(q, (0, .34, .33), (0, -.16, .37), .040, .025), .02); d = smin(d, cap(m, (.04, .44, .20), (.52, .40, .02), .045, .055), .03)   # 가슴뼈와 쇄골
        g = p - h; gm = np.stack([np.abs(g[..., 0]), g[..., 1], g[..., 2]], -1); d = smin(d, cap(gm, (.04, -.04, .05), (.27, .15, .05), .055, .065), .03); d = smin(d, cap(gm, (.27, .15, .05), (.27, -.02, .02), .06, .07), .03)
        add(d + noise(p, 11) * .010, 1)
        # 어깨에 걸친 해진 털. 아래로 찢긴 가닥
        tuft = np.abs(np.sin(p[..., 0] * 19 + np.sin(p[..., 1] * 5) * 1.4)) * .055 + noise(p, 15) * .03; g = smin(ell(m, (.36, .36, -.10), (.30, .17, .24)), ell(p - s.neck, (0, -.04, -.16), (.30, .30, .30)), .12); add(g - tuft, 2)
        for x, l in ((-.50, .62), (-.34, .90), (.0, .55), (.32, .78), (.48, .58)): b = W0(x, .34, -.14); add(cap(p, b, b + v(x * .12, -l, -.04), .075, .010) - tuft * .35, 2)
        for k in 'LR':
            sh, el, w, _, sd = s.arms[k]; d = smin(cap(p, sh, el, .076, .048), cap(p, el, w, .052, .042), .02); d = smin(d, ell(p - sh, (0, 0, 0), (.125,) * 3), .04); d = smin(d, ell(p - el, (0, 0, 0), (.098,) * 3), .03); d = smin(d, ell(p - w, (0, 0, 0), (.078,) * 3), .03); fb = cap(p, el + v(.055 * sd, 0, .03), w + v(.03 * sd, 0, .02), .030); d = smin(d, fb, .02); add(d + noise(p, 13) * .008, 1)
            for t, l in ((.10, .42), (.30, .50), (.52, .36), (.74, .24)): b = sh + (el - sh) * t; add(cap(p, b, b + v(sd * .03, -l, -.03), .060, .010) - tuft * .30, 2)
            pm = ell(p - (w + (w - el) / np.linalg.norm(w - el) * .12), (0, 0, 0), (.15, .15, .10)); fin = pm
            for w0, a, b, c1, t in s.fingers(k): fin = smin(fin, cap(p, w0, a, .050, .046), .03); fin = smin(fin, cap(p, a, b, .045, .036), .012); fin = smin(fin, ell(p - b, (0, 0, 0), (.054,) * 3), .012); fin = smin(fin, cap(p, b, c1, .038, .036), .012); add(cap(p, c1, t, .044, .005), 5)
            add(fin, 1)
        for hp, kn, an, f, sd in s.legs:
            d = smin(cap(p, hp, kn, .095, .058), cap(p, kn, an, .060, .046), .02); d = smin(d, cap(p, an, f + v(0, .14, 0), .046, .048), .02)
            for k, b in ((.105, kn), (.080, an), (.115, hp)): d = smin(d, ell(p - b, (0, 0, 0), (k,) * 3), .03)
            add(d + noise(p, 13) * .008, 1)
            for t, l in ((.10, .50), (.36, .46), (.62, .30)): b = hp + (kn - hp) * t; add(cap(p, b, b + v(sd * .05, -l, -.02), .075, .012) - tuft * .35, 2)
            add(cap(p, f + v(0, .15, 0), f + v(sd * .01, -.04, .10), .062, .105), 5)
        # 사슴 해골
        q = s.hq(p); m = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); d = ell(q, (0, .14, -.10), (.27, .27, .30)); d = smin(d, cap(q, (0, .06, .10), (0, -.42, .50), .20, .105), .10); d = smin(d, cap(m, (.17, .10, .08), (.24, -.04, .08), .07, .06), .06); d = smin(d, ell(q, (0, -.44, .52), (.125, .085, .10)), .05); d = smin(d, cap(m, (.06, .24, .10), (.21, .17, .07), .05), .04)
        d = smax(d, -ell(m, (.165, .02, .21), (.095, .100, .13)), .02); d = smax(d, -cap(m, (.040, -.33, .56), (.052, -.42, .62), .022, .034), .015); d = smax(d, -ell(m, (.17, -.24, .30), (.05, .13, .10)), .03); add(HS * (d + noise(p, 16) * .006), 3)
        jq = rx(q - v(0, -.06, .02), -s.jaw * .75) + v(0, -.06, .02); mj = np.stack([np.abs(jq[..., 0]), jq[..., 1], jq[..., 2]], -1); jw = smin(cap(mj, (.19, -.08, -.02), (.10, -.46, .30), .045, .040), cap(mj, (.10, -.46, .30), (.0, -.60, .42), .045, .045), .03); add(HS * (jw), 3)
        if s.jaw > .15: add(HS * (cap(q, (0, -.22, .05), (0, -.40, .22), .12, .06)), 7)
        for x in (-.10, -.06, -.02, .02, .06, .10): add(HS * (cap(q, (x, -.47, .57 - abs(x)), (x * 1.02, -.57 - .03 * (abs(x) > .08), .58 - abs(x)), .019, .004)), 6); add(HS * (cap(jq, (x * .8, -.57, .43 - abs(x) * .6), (x * .8, -.49, .45 - abs(x) * .6), .017, .004)), 6)
        for sd in (-1, 1):
            h = 9.
            for a, b, r0, r1 in s.antler(sd): h = smin(np.asarray(h), cap(q, a, b, r0, r1), .025)
            add(HS * (h + noise(q, 18) * .006), 4)
            add(HS * (ell(ry(q - v(sd * .34, .17, -.12), 0), (0, 0, 0), (.17, .055, .07))), 2)
        return (out, ids) if mat else out
def shade(R, o, glow=1):
    img = np.zeros((H, W, 4), np.uint8); yy, xx = R['h']; ids = R['ids']; P = np.stack([(xx - (W - 1) / 2) / S, -(yy - H / 2) / S + CY, R['z'][yy, xx]], -1).astype(np.float32); bay = BAYER[yy % 4, xx % 4]; lum = np.clip(R['lum'] + R['rim'] * .10, 0, 1) ** .80
    f = np.isin(ids, (2,)); st = np.sin(P[:, 0] * 46 + np.sin(P[:, 1] * 7) * 2.2 + P[:, 2] * 12); lum[f] = lum[f] * (.86 + .34 * st[f]) * .95; low = np.clip((P[:, 1] + .3) / 1.9, .60, 1); lum *= low
    b = noise(P, 4.2) + noise(P + 3.7, 9) * .6; k = ids == 1; lum[k] *= np.where(b[k] > .42, .62, np.where(b[k] > .22, .82, 1.06))   # 시반: 거뭇한 얼룩
    q = o.hq(P); sk = (ids == 3) & (ell(np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], -1), (.165, .02, .21), (.110, .115, .16)) < 0); lum[sk] = 0
    idx = np.clip(np.floor(lum * 5.9 + bay * .42 + .30), 0, 5).astype(int); col = np.zeros((len(ids), 3), int)
    for i, r in ((1, SKIN), (2, FUR), (3, BONE), (4, HORN), (5, CLAW), (6, BONE)): k = ids == i; col[k] = np.array(r)[np.clip(idx[k] + (i in (3, 6)), 0, 5)]
    col[ids == 7] = (92, 22, 20); img[yy, xx, :3] = col; img[yy, xx, 3] = 255
    # 안쪽 윤곽: 앞뒤로 많이 떨어진 곳에 어두운 선
    z = R['z']; e = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): e |= (np.roll(z, (dy, dx), (0, 1)) - z > .20) & (z > -8)
    img[e & (img[..., 3] > 0), :3] = OUT
    a = img[..., 3] > 0; n = np.zeros_like(a)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): n |= np.roll(a, (dy, dx), (0, 1))
    img[n & ~a] = (*OUT, 255); img[0] = img[-1] = 0; img[:, 0] = img[:, -1] = 0; eyes = []
    for sd in (-1, 1):
        w = rx(v(sd * .150, .015, .20)[None], -(o.hd[1] - .12)); w = rz(ry(w, -o.hd[0]), o.hd[2])[0] * HS + o.hc; x, y, _ = project(R, tuple(w)); x, y = int(round(x)), int(round(y)); eyes.append([x, y])
        if glow:
            for dx, dy, c in ((-1, 0, (232, 96, 32)), (2, 0, (232, 96, 32)), (0, -1, (232, 96, 32)), (1, -1, (232, 96, 32)), (0, 2, (170, 48, 24)), (1, 2, (170, 48, 24)), (-1, 1, (170, 48, 24)), (2, 1, (170, 48, 24)), (0, 0, (255, 240, 170)), (1, 0, (255, 240, 170)), (0, 1, (255, 190, 70)), (1, 1, (255, 190, 70))): img[y + dy, x + dx] = (*c, 255)
    return Image.fromarray(img), eyes
A = lambda **k: k
G = dict(L=(-1.6, 1.22, 1.0), R=(1.6, 1.22, 1.0), hy=1.45, bow=1.0, neck=.6, wide=.95)      # 네발로 웅크림
POSES = {
    'low': A(**G), 'twL': A(**{**G, 'head': (.25, .05, 1.15), 'jaw': .25}), 'twR': A(**{**G, 'head': (-.35, -.1, -.95), 'jaw': .5, 'hy': 1.55}),                             # 웅크림, 고개 꺾기
    'cr1': A(hy=1.65, bow=1.15, neck=.4, lean=-.16, L=(-1.0, 1.25, 2.0), R=(1.95, 1.22, .1), wide=.95, step=1, lift=(0, .55), head=(.2, 0, .55), jaw=.4), 'cr2': A(hy=1.65, bow=1.15, neck=.4, lean=.16, L=(-1.95, 1.22, .1), R=(1.0, 1.25, 2.0), wide=.95, step=-1, lift=(.55, 0), head=(-.2, 0, -.55), jaw=.4),   # 네발 걸음
    'roar': A(hy=2.72, bow=-.12, neck=-.2, head=(0, -.55, 0), jaw=1, L=(-2.75, 3.55, .5), R=(2.75, 3.55, .5), open=1), 'roar2': A(hy=2.66, bow=-.05, neck=0, head=(.35, -.45, .5), jaw=.8, L=(-2.95, 3.15, .6), R=(2.6, 4.0, .4), open=1, lean=.08),   # 벌떡 일어나 포효
    'grab': A(hy=1.35, bow=1.15, lean=.38, neck=.2, head=(.25, 0, -.35), jaw=.9, R=(2.25, 1.05, 1.9), L=(-1.8, 1.22, .5), open=1, wide=1.05),
    'up': A(hy=2.6, bow=.05, lean=.26, neck=.3, head=(.3, .1, -.55), jaw=.3, R=(2.2, 5.35, -.1), L=(-1.7, 2.0, 1.1), open=.6), 'sw1': A(hy=2.2, bow=.5, lean=.12, head=(.1, .1, -.2), jaw=.8, R=(2.7, 2.7, 1.5), L=(-1.9, 2.3, .2), open=1), 'sw2': A(hy=1.75, bow=.9, lean=-.24, head=(-.2, .1, .3), jaw=1, R=(.2, 1.35, 2.2), L=(-2.5, 2.9, -.4), open=1, wide=.9), 'sw3': A(hy=1.65, bow=.9, lean=-.42, head=(-.4, .05, .6), jaw=.6, R=(-1.75, 1.5, 1.7), L=(-2.7, 3.1, -.5), open=.9, wide=1.0),
    'hold': A(hy=1.55, bow=.85, neck=.5, head=(.1, .2, .85), jaw=.1, L=(-.55, 1.75, 1.95), R=(.55, 1.75, 1.95), open=.3, wide=1.0), 'str': A(hy=1.5, bow=.95, neck=.5, head=(-.1, .2, -.7), jaw=.6, L=(-.45, 1.70, 2.0), R=(.45, 1.70, 2.0), open=.2, wide=1.05),   # 갸웃거리며 들여다봄
    'rip': A(hy=2.45, bow=0, neck=.1, head=(0, -.4, -.3), jaw=1, L=(-2.5, 3.2, 1.0), R=(2.5, 3.2, 1.0), open=.6), 'rip2': A(hy=2.6, bow=-.1, head=(.1, -.5, .35), jaw=1, L=(-2.85, 3.0, .7), R=(2.85, 3.0, .7), open=.8),
    'eat': A(hy=1.15, bow=.95, neck=.5, head=(0, -.1, .1), jaw=1, L=(-.50, 1.75, 1.75), R=(.50, 1.75, 1.75), open=.25, wide=1.15), 'gnL': A(hy=1.12, bow=1.0, neck=.6, head=(.45, .25, .6), jaw=.15, L=(-.62, 1.72, 1.75), R=(.40, 1.80, 1.75), open=.25, wide=1.15), 'gnR': A(hy=1.18, bow=.95, neck=.6, head=(-.45, .15, -.6), jaw=.75, L=(-.40, 1.80, 1.75), R=(.62, 1.72, 1.75), open=.25, wide=1.15),   # 쪼그려 앉아 뜯어 먹음
    'over': A(hy=2.72, bow=-.1, neck=.2, head=(0, -.1, .15), jaw=.6, L=(-1.1, 5.7, .4), R=(1.1, 5.7, .4), open=.5), 'slam': A(hy=1.35, bow=1.15, neck=.3, head=(0, 0, .2), jaw=1, L=(-.62, 1.25, 1.9), R=(.62, 1.25, 1.9), open=1, wide=1.1),
}
# 동작표: [시각, 자세]. 자세 사이는 아래 bake가 중간 그림을 채움. 멈칫하다가 갑자기 움직이도록 간격을 일부러 고르지 않게 둠
CLIPS = {
    'enter': [[0, 'low'], [.14, 'cr1'], [.30, 'cr2'], [.44, 'cr1'], [.58, 'cr2'], [.70, 'low'], [.8, 'low']],
    'roar': [[0, 'low'], [.12, 'low'], [.18, 'twL'], [.40, 'twL'], [.47, 'twR'], [.64, 'twR'], [.70, 'low'], [.88, 'roar'], [.98, 'roar2'], [1.08, 'roar'], [1.18, 'roar2'], [1.28, 'roar'], [1.4, 'low']],
    'throw': [[0, 'low'], [.13, 'grab'], [.24, 'grab'], [.44, 'up'], [.52, 'up'], [.58, 'sw1'], [.63, 'sw2'], [.70, 'sw3'], [.80, 'sw3'], [.95, 'low']],
    'tear': [[0, 'low'], [.13, 'grab'], [.22, 'grab'], [.36, 'hold'], [.48, 'hold'], [.54, 'str'], [.62, 'str'], [.70, 'rip'], [.92, 'rip2'], [1.1, 'low']],
    'eat': [[0, 'low'], [.13, 'grab'], [.22, 'grab'], [.40, 'eat'], [.47, 'eat']] + [[round(.53 + i * .08, 2), 'gnR' if i % 2 else 'gnL'] for i in range(8)] + [[1.20, 'eat'], [1.35, 'low']],
    'claw': [[0, 'low'], [.12, 'up'], [.15, 'up'], [.21, 'sw1'], [.26, 'sw2'], [.32, 'sw3'], [.38, 'sw3'], [.5, 'low']],
    'king': [[0, 'low'], [.13, 'grab'], [.36, 'grab'], [.46, 'low'], [.62, 'over'], [.73, 'over'], [.80, 'slam'], [.90, 'slam'], [1.02, 'over'], [1.10, 'slam'], [1.20, 'slam'], [1.32, 'over'], [1.40, 'slam'], [1.66, 'slam'], [1.86, 'roar'], [1.97, 'roar2'], [2.08, 'roar'], [2.19, 'roar2'], [2.30, 'roar'], [2.41, 'roar2'], [2.75, 'roar2']],
}
BASE = dict(L=(-1.75, 1.35, .6), R=(1.75, 1.35, .6), hy=2.45, lean=0, bow=.35, neck=.5, head=(0, 0, 0), jaw=0, open=.5, wide=.62, step=0, lift=(0, 0))
def mix(a, b, f): a, b = {**BASE, **POSES[a]}, {**BASE, **POSES[b]}; return {k: lerp(a[k], b[k], f) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * f for k in BASE}
def bake():     # 쓰인 자세쌍마다 필요한 만큼 중간 그림. 거꾸로 가는 동작은 같은 그림을 되씀
    N = {}; use = list(POSES)
    for c in CLIPS.values():
        for (t, a), (u, b) in zip(c, c[1:]):
            if a != b: k = tuple(sorted((a, b), key=use.index)); N[k] = max(N.get(k, 0), min(4, max(1, round((u - t) * 26) - 1)))
    jobs = [(q, q, 0) for q in use]; tw = {}
    for (a, b), n in N.items(): tw[a + '-' + b] = [len(jobs), n]; jobs += [(a, b, (i + 1) / (n + 1)) for i in range(n)]
    return jobs, {q: i for i, q in enumerate(use)}, tw
def statue():   # 카드 설명에 나오는 석상과, 모은 조각만 색이 돌아온 겹
    o = Wendigo(head=(0, .15, .12)); R = march(o, W, H, S, CY, light=(-.55, .75, .6), rim=(.9, .2, -.35), amb=.10); a = np.array(shade(R, o, 0)[0]); yy, xx = R['h']; g = a[..., :3].astype(int) @ np.array([3, 6, 1]) / 10; ramp = np.array([(20, 14, 12), (44, 40, 38), (70, 64, 60), (98, 91, 84), (128, 120, 110)]); st = a.copy(); st[..., :3] = ramp[np.clip((g / 48).astype(int), 0, 4)]
    def part(k): q = np.zeros_like(a); q[yy[k], xx[k]] = a[yy[k], xx[k]]; return Image.fromarray(q)
    P = -(yy - H / 2) / S + CY; core = np.zeros_like(a); cx, cy, _ = project(R, tuple(o.chest + v(0, -.25, .4)))
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - cx, (y - cy) * (1.15 if y < cy else .85)) + (3 if abs(x - cx) < 2 and y < cy else 0)
            if d < 9: core[y, x] = (*((255, 236, 170) if d < 2.5 else (255, 143, 46) if d < 5 else (216, 67, 58) if d < 7.5 else (110, 26, 26)), 255)
    return Image.fromarray(st), part(R['ids'] == 4), part(((R['ids'] == 5) | (R['ids'] == 1)) & (np.abs(xx - W / 2) > 1.15 * S) & (P < 1.55)), Image.fromarray(core)
def icon(kind):   # 조각 카드 40×40: 부러진 뿔 한 짝, 잘린 손
    o = Wendigo(open=.75); f = v(0, 0, 0)
    class Part:
        def sdf(s, p, mat=False):
            ids = np.zeros(p.shape[:-1], np.int8); d = np.full(p.shape[:-1], 9., np.float32)
            if kind == 'iHorn':
                for a, b, r0, r1 in o.antler(1): d = smin(d, cap(p, a, b, r0 * 1.45, r1 * 1.3), .03)
                d = d + noise(p, 16) * .01; ids[...] = 4
            else:
                q = rz(p, .0); sd = 1; ids[...] = 1; d = cap(q, (0, -2, 0), (0, -.42, 0), .17, .13); d = smin(d, ell(q, (0, -.22, .02), (.25, .25, .16)), .08)
                for x, l, sp in ((-.21, .92, -.26), (-.07, 1.1, -.09), (.08, 1.06, .10), (.21, .88, .30)):
                    a = (x, 0, .05); b = (x + sp * .8, .36 * l, .18); c = (x + sp * 1.15, .66 * l, .24); t = (x + sp * .95, 1.08 * l, .10); d = smin(d, cap(q, a, b, .092, .075), .03); d = smin(d, cap(q, b, c, .078, .066), .02); g = cap(q, c, t, .072, .006); ids[g < d] = 5; d = np.minimum(d, g)
                a, b, t = (-.18, -.25, .1), (-.48, -.04, .24), (-.56, .34, .2); d = smin(d, cap(q, a, b, .09, .07), .04); g = cap(q, b, t, .072, .006); ids[g < d] = 5; d = np.minimum(d, g)
            return (d, ids) if mat else d
    K = 25 if kind == 'iHorn' else 21; dx = .76 if kind == 'iHorn' else 0; P = Part(); f = P.sdf; P.sdf = lambda p, mat=False: f(p + v(dx, 0, 0), mat)
    R = march(P, 40, 40, K, .98 if kind == 'iHorn' else .22, light=(-.6, .55, .7), rim=(.9, .2, -.35), amb=.14); yy, xx = R['h']; a = np.zeros((40, 40, 4), np.uint8); i = np.clip((np.clip(R['lum'], 0, 1) ** .8 * 5.6 + BAYER[yy % 4, xx % 4] * .3 + .8).astype(int), 1, 5)
    for q, ramp in ((1, SKIN), (4, HORN), (5, CLAW)): k = R['ids'] == q; a[yy[k], xx[k], :3] = np.array(ramp)[i[k]]
    a[yy, xx, 3] = 255; return Image.fromarray(a)
def door():     # 봉인의 문: 돌 문틀과 한쪽 문짝(다른 쪽은 뒤집어 씀)
    import random; from PIL import ImageDraw; r = random.Random(4); L = Image.new('RGBA', (30, 128), (0, 0, 0, 255)); d = ImageDraw.Draw(L)
    for k in range(5):
        c = [(88, 62, 42), (100, 72, 48), (78, 55, 38)][k % 3]; d.rectangle((k * 6, 0, k * 6 + 5, 128), fill=c); d.line((k * 6, 0, k * 6, 128), fill=(36, 25, 18)); d.line((k * 6 + 1, 0, k * 6 + 1, 128), fill=tuple(q + 22 for q in c))
        for _ in range(9): y = r.randrange(118); x = k * 6 + r.randrange(2, 6); d.line((x, y, x, y + r.randrange(3, 9)), fill=tuple(q - 18 for q in c))
    for y in (10, 58, 108):
        d.rectangle((0, y, 29, y + 6), fill=(92, 88, 84)); d.line((0, y, 29, y), fill=(146, 138, 126)); d.line((0, y + 6, 29, y + 6), fill=(38, 34, 32)); [d.rectangle((x, y + 2, x + 1, y + 3), fill=(186, 176, 156)) for x in range(3, 30, 8)]
    F = Image.new('RGBA', (84, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(F); C = [(118, 104, 84), (106, 93, 75), (130, 115, 93)]
    def stone(x0, y0, x1, y1): c = r.choice(C); d.rectangle((x0, y0, x1, y1), fill=OUT); d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=c); d.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=tuple(q + 26 for q in c)); d.line((x0 + 1, y1 - 1, x1 - 1, y1 - 1), fill=tuple(q - 26 for q in c))
    for y in range(12, 140, 16): stone(0, y, 12, min(139, y + 16)); stone(71, y, 83, min(139, y + 16))
    for x in range(0, 84, 14): stone(x, 0, min(83, x + 14), 12)
    return F, L
def one(q):
    o = Wendigo(**(POSES[q] if isinstance(q, str) else mix(*q))); R = march(o, W, H, S, CY, light=(-.55, .75, .6), rim=(.9, .2, -.35), amb=.10); im, _ = shade(R, o); P = []
    for k in 'LR': sh, el, w, _, _ = o.arms[k]; P += [int(round(q)) for q in project(R, tuple(w + (w - el) / np.linalg.norm(w - el) * .42))[:2]]
    m = rx(v(0, -.40, .40)[None], -(o.hd[1] - .12)); m = rz(ry(m, -o.hd[0]), o.hd[2])[0] * HS + o.hc; return im, P + [int(round(q)) for q in project(R, tuple(m))[:2]]   # 두 손과 입의 자리
def main():
    from multiprocessing import Pool
    a = sys.argv[1:]; pv = None
    if a and a[0] == '--preview': pv = a[1]; a = a[2:]
    jobs, at, tw = bake(); ks = a or jobs
    with Pool(4) as p: r = p.map(one, ks, 1)
    if pv:
        n = min(len(ks), 9); o = Image.new('RGB', (W * n, H * ((len(ks) + n - 1) // n)), (120, 102, 74)); [o.paste(f, (q % n * W, q // n * H), f) for q, (f, _) in enumerate(r)]; (o if len(ks) > 9 else o.resize((o.width * 2, o.height * 2), 0)).save(pv); return
    C = 10; sh = Image.new('RGBA', (W * C, H * ((len(r) + C - 1) // C))); [sh.paste(f, (q % C * W, q // C * H)) for q, (f, _) in enumerate(r)]
    b = io.BytesIO(); sh.quantize(48, method=2, dither=0).convert('RGBA').save(b, 'WEBP', lossless=True, quality=100, method=6); js = "const WEN_ART = 'data:image/webp;base64," + base64.b64encode(b.getvalue()).decode() + "', WEN_W = %d, WEN_H = %d, WEN_COL = %d, WEN_ROW = %d, WEN_PT = %s, WEN_AT = %s, WEN_TW = %s, WEN_CLIP = %s;" % (W, H, C, sh.height // H, json.dumps([p for _, p in r], separators=(',', ':')), json.dumps(at), json.dumps(tw), json.dumps(CLIPS)); print(len(r), 'frames')
    P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'); s = open(P, encoding='utf-8').read(); s, n = re.subn(r'^const WEN_ART = .*;$', lambda m: js, s, flags=re.M); assert n == 1
    x, n = tw['roar-roar2']; L = [at['roar']] + [x + i for i in range(n)] + [at['roar2']]; L += L[-2:0:-1]   # 결과 창에서 포효하는 동작
    s, n = re.subn(r'(?<=@keyframes wenroar \{).*?(?= \} /\*wen\*/)', lambda m: ' ' + ' '.join('%.1f%% { background-position: -%dpx -%dpx; }' % (i * 100 / len(L), q % C * W, q // C * H) for i, q in enumerate(L)), s); assert n == 1; open(P, 'w', encoding='utf-8').write(s); print('WEN_ART', len(js) // 1024, 'KB')
if __name__ == '__main__': main()
