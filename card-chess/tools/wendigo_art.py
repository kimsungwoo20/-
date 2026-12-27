#!/usr/bin/env python3
"""봉인에서 풀려난 웬디고를 평면 도트로 그려 index.html의 WEN_ART에 넣습니다. 뼈대(관절 자리)만 계산하고,
   뼈 하나하나는 외곽선 + 단색 3단 명암으로 직접 칠합니다(빛 계산 없음).
   pip install numpy pillow; python3 tools/wendigo_art.py [--preview 파일.png] [자세 이름 ...]"""
import base64, io, json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
W, H, S, CY = 260, 232, 31, 3.52
OUT = (20, 14, 12)
# 색: 그늘, 바탕, 밝은 면
SKIN, BONE, HORN = [(92, 102, 95), (158, 168, 149), (212, 218, 196)], [(158, 134, 98), (224, 208, 168), (250, 241, 212)], [(98, 62, 36), (152, 103, 58), (202, 152, 90)]
FUR, CLAW, DARK = [(34, 24, 20), (60, 43, 33), (92, 67, 49)], [(38, 36, 36), (74, 71, 67), (128, 122, 110)], [(30, 26, 25), (44, 42, 39), (44, 42, 39)]
def v(*a): return np.array(a, float)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def px(p): return (W / 2 + p[0] * S, H / 2 - (p[1] - CY) * S)
def roll(m, dx, dy): r = np.zeros_like(m); r[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]; return r
class Pad:      # 도트 도화지. part()로 한 조각씩 겹쳐 그림
    def __init__(s): s.a = np.zeros((H, W, 4), np.uint8); s.new()
    def new(s): s.m = Image.new('1', (W, H)); s.d = ImageDraw.Draw(s.m)
    def poly(s, pts): s.d.polygon([(round(x), round(y)) for x, y in pts], fill=1)
    def dot(s, p, rx, ry=None): ry = rx if ry is None else ry; s.d.ellipse((round(p[0] - rx), round(p[1] - ry), round(p[0] + rx), round(p[1] + ry)), fill=1)
    def bar(s, a, b, r0, r1):
        x, y = b[0] - a[0], b[1] - a[1]; l = math.hypot(x, y) or 1; nx, ny = -y / l, x / l
        s.poly([(a[0] + nx * r0, a[1] + ny * r0), (b[0] + nx * r1, b[1] + ny * r1), (b[0] - nx * r1, b[1] - ny * r1), (a[0] - nx * r0, a[1] - ny * r0)]); s.d.line([(round(a[0]), round(a[1])), (round(b[0]), round(b[1]))], fill=1, width=max(1, round(min(r0, r1) * 2)))
    def part(s, pal, shade=2, light=1, line=True):   # 오른쪽 아래는 그늘, 왼쪽 위 가장자리는 밝은 면
        m = np.array(s.m, bool); s.new()
        if line: o = roll(m, 1, 0) | roll(m, -1, 0) | roll(m, 0, 1) | roll(m, 0, -1); s.a[o & ~m] = (*OUT, 255)
        s.a[m] = (*pal[1], 255)
        if light: s.a[m & ~(roll(m, light, 0) & roll(m, 0, light))] = (*pal[2], 255)
        if shade: s.a[m & ~(roll(m, -shade, 0) & roll(m, 0, -shade))] = (*pal[0], 255)
        return m
    def flat(s, c): m = np.array(s.m, bool); s.new(); s.a[m] = (*c, 255)
    def set(s, x, y, c):
        x, y = round(x), round(y)
        if 0 <= x < W and 0 <= y < H: s.a[y, x] = (*c, 255)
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
    def fingers(s, k):
        sh, el, w, q, sd = s.arms[k]; fw = (w - el) / np.linalg.norm(w - el); side = np.cross(fw, v(0, 0, 1)); side /= np.linalg.norm(side) + 1e-6; side = side * (1 if side[0] * sd > 0 or abs(side[0]) < .2 else -1); up = np.cross(side, fw); L = []; o = s.open
        for i, (x, l) in enumerate(((-.17, .92), (-.055, 1.08), (.06, 1.04), (.17, .88))):
            a = w + fw * .30 + side * x * .9; b = a + fw * .36 * l + side * x * (.5 + 1.4 * o) + v(0, 0, .07); c = b + fw * .30 * l + side * x * (.2 + .8 * o) + v(0, -.02, -.02); t = c + fw * .44 * l - side * x * .3 + v(0, -.05, -.08); L.append((w, a, b, c, t))
        a = w + fw * .06 - side * .16; b = a + fw * .16 - side * .20 + v(0, 0, .1); c = b + fw * .16 - side * .06; t = c + fw * .26; L.append((w, a, b, c, t)); return L
    def antler(s, sd):
        P = [(.17, .30, -.12), (.42, .58, -.24), (.78, .82, -.26), (.98, 1.22, -.16), (.90, 1.66, .0)]; T = [((.42, .58, -.24), (.40, .92, .04)), ((.60, .70, -.26), (.62, 1.12, -.08)), ((.78, .82, -.26), (1.18, .96, -.06)), ((.90, 1.05, -.2), (1.34, 1.34, -.02)), ((.97, 1.3, -.12), (1.20, 1.70, .05)), ((.24, .38, -.16), (.34, .50, .20))]
        m = lambda q: (sd * q[0], q[1], q[2]); r = [.085, .078, .066, .050, .008]; return [(m(a), m(b), r[i], r[i + 1]) for i, (a, b) in enumerate(zip(P[:-1], P[1:]))] + [(m(a), m(b), .050, .007) for a, b in T]
    def draw(s, only=None):
        P = Pad(); J = []; add = lambda z, f, tag='': J.append((z, tag, f))
        def bone(a, b, r0, r1, pal=SKIN, k0=0, k1=0):
            def f(): P.bar(px(a), px(b), r0, r1); [P.dot(px(q), k) for q, k in ((a, k0), (b, k1)) if k]; P.part(pal, 2 if r0 > 2 else 1, 1)
            return f
        def rags(a, b, n, L):   # 뼈에 걸린 해진 털 가닥
            def f():
                for i in range(n): t = (i + .5) / n; q = px(a + (b - a) * t); l = L * (.6 + .5 * abs(math.sin(i * 2.4 + 1))); P.poly([(q[0] - 3, q[1] - 2), (q[0] + 3, q[1] - 2), (q[0] + 1, q[1] + l), (q[0], q[1] + l)])
                P.part(FUR, 1, 1)
            return f
        for hp, kn, an, f, sd in s.legs:
            z = hp[2] - 1.2; add(z, bone(an, f + v(0, .12, 0), 2.2, 2, k0=3)); add(z + .02, bone(kn, an, 2.8, 2, k0=4)); add(z + .04, bone(hp, kn, 3.4, 2.6, k0=4, k1=4)); add(z + .05, rags(hp + (kn - hp) * .05, hp + (kn - hp) * .75, 4, 15))
            def hoof(f=f): x, y = px(f); P.poly([(x - 2, y - 4), (x + 2, y - 4), (x + 4, y + 3), (x - 4, y + 3)]); P.part(CLAW, 2, 1)
            add(z + .06, hoof)
        c = s.chest; at = lambda x, y, z=0: px(c + s.rt * x + s.up * y + s.fr * z)
        def torso():
            h, b = s.hip, c - s.up * .42; n = 5
            for i in range(n + 1): q = px(b + (h - b) * i / n); P.dot(q, 3.6, 2); P.part(SKIN, 1, 1)
            for sd in (-1, 1): P.poly([px(h + v(0, -.08, 0)), px(h + v(sd * .34, .20, 0)), px(h + v(sd * .38, .04, 0)), px(h + v(sd * .16, -.16, 0))]); P.part(SKIN, 1, 1)
            P.poly([at(-.34, .46), at(.34, .46), at(.46, .12), at(.40, -.34), at(.12, -.52), at(-.12, -.52), at(-.40, -.34), at(-.46, .12)]); P.part(DARK, 0, 0)
            for i in range(6):   # 갈비뼈: 한 줄씩 밝은 선과 그 아래 그늘 선
                y = .36 - i * .145; a = (.40, .45, .46, .44, .39, .32)[i]
                for sd in (-1, 1):
                    L = [at(sd * a * t, y - .10 * math.sin(t * 1.57) + .03, .32 * (1 - t * t)) for t in (1, .8, .55, .3, .06)]; Q = [(round(x), round(y)) for x, y in L]
                    P.d.line([(x, y + 1) for x, y in Q], fill=1, width=1); P.flat(SKIN[0]); P.d.line(Q, fill=1, width=1); P.flat(SKIN[2] if i < 3 else SKIN[1])
            P.bar(at(0, .40, .30), at(0, -.22, .36), 1.4, .8); P.part(SKIN, 1, 0, False)
            for sd in (-1, 1): P.bar(at(sd * .05, .44, .2), at(sd * .56, .36, 0), 1.6, 2); P.part(SKIN, 1, 1)
        add(c[2] - .3, torso)
        def cloak():    # 어깨와 목덜미를 덮은 털
            n = px(s.neck); P.dot(n, 10, 8); L = [at(-.66, .30), at(-.50, .52), at(0, .62), at(.50, .52), at(.66, .30)]; P.poly(L + [at(.44, .22), at(.20, .40), at(0, .34), at(-.20, .40), at(-.44, .22)]); P.dot(at(-.55, .32), 5.5); P.dot(at(.55, .32), 5.5)
            for i, x in enumerate((-.72, -.62, -.52, -.42, .42, .52, .62, .72)): q = at(x, .24); l = (15, 22, 13, 18, 16, 14, 24, 13)[i]; P.poly([(q[0] - 3, q[1] - 3), (q[0] + 3, q[1] - 3), (q[0] + 1, q[1] + l), (q[0], q[1] + l)])
            P.part(FUR, 2, 1)
            for i, x in enumerate((-.5, -.3, -.08, .14, .34, .54)): q = at(x, .44); P.d.line([(round(q[0]), round(q[1])), (round(q[0]) + (i % 2), round(q[1]) + 5)], fill=1)
            P.flat(FUR[0])
        add(c[2] + .1, cloak)
        for k in 'LR':
            sh, el, w, q, sd = s.arms[k]; add((sh[2] + el[2]) / 2 + .15, bone(sh, el, 2.8, 2.1, k0=4, k1=3.6)); add((sh[2] + el[2]) / 2 + .16, rags(sh + (el - sh) * .08, el, 5, 14)); add((el[2] + w[2]) / 2 + .2, bone(el, w, 2.4, 1.8, k0=3.4, k1=2.8))
            def hand(k=k, w=w, el=el):
                F = s.fingers(k); pm = w + (w - el) / np.linalg.norm(w - el) * .14
                for _, a, b, c1, t in F:
                    A, B, C, T = map(px, (a, b, c1, t)); P.bar(px(w), A, 1.4, 1.2); P.bar(A, B, 1.3, 1); P.dot(B, 1.4); P.bar(B, C, 1, .9); P.part(SKIN, 1, 0); P.bar(C, T, 1.1, .4); P.part(CLAW, 0, 0); P.set(*T, CLAW[2])
                P.dot(px(pm), 4, 3.4); P.part(SKIN, 2, 1)
            add(w[2] + .35, hand, 'hand')
        add(s.hc[2] + .25, lambda: s.head(P, 'horn'), 'horn'); add(s.hc[2] + .3, lambda: s.head(P), 'head'); J.sort(key=lambda j: j[0])
        for _, tag, f in J:
            if only is None or tag == only: f()
        return P.a
    def head(s, P, what=None):   # 사슴 해골. y: 옆으로 돌림, x: 숙임(+)과 젖힘(-), z: 갸웃
        y, x, z = s.hd; cx, cy = px(s.hc); m = min(1.12, max(.42, 1 + x * .95)); c, n = math.cos(z), math.sin(z)
        def T(a, b): a += y * 16 * max(0, b) / 24 + y * 3; b = b * (m if b > 4 else 1); return (cx + a * c - b * n, cy + a * n + b * c)
        if what == 'horn':
            for sd in (-1, 1):
                for a, b, r0, r1 in s.antler(sd): P.bar(T(a[0] * 33, -a[1] * 33 - 1), T(b[0] * 33, -b[1] * 33 - 1), r0 * 32, max(.6, r1 * 30))
                P.part(HORN, 1, 1)
            return
        for sd in (-1, 1): P.poly([T(sd * 9, -6), T(sd * 15, -10), T(sd * 20, -7), T(sd * 15, -3), T(sd * 9, -2)]); P.part(FUR, 1, 1)
        J = s.jaw * 21; jt = lambda a, b: (lambda q: (q[0] - J * n, q[1] + J * c))(T(a, b))
        if s.jaw > .08: P.poly([T(-6, 7), T(6, 7), jt(5, 20), jt(-5, 20)]); P.part([(70, 16, 16), (112, 28, 24), (112, 28, 24)], 0, 0)
        P.poly([T(-8, 4), T(-5, 6), jt(-2, 19), jt(2, 19), T(5, 6), T(8, 4), jt(5, 21), jt(3, 25), jt(-3, 25), jt(-5, 21)]); P.part(BONE, 1, 0)
        if s.jaw > .2:
            for a in (-3, 0, 3): q = jt(a, 19); P.bar(q, (q[0] + 3 * n, q[1] - 3 * c), .8, .4); P.flat(BONE[2])
        P.poly([T(-9, -9), T(-5, -13), T(5, -13), T(9, -9), T(11, -2), T(9, 4), T(6, 8), T(5.5, 15), T(5, 23), T(-5, 23), T(-5.5, 15), T(-6, 8), T(-9, 4), T(-11, -2)]); P.part(BONE, 3, 1)
        P.poly([T(-5, 9), T(-2.5, 11), T(-3, 17), T(-4.5, 16)]); P.flat(BONE[0]); P.poly([T(0, -11), T(1, -6), T(0, -1), T(.6, -6)]); P.flat(BONE[0])
        for sd in (-1, 1):
            q = T(sd * 5.8, .4); P.poly([T(sd * 2.2, .5), T(sd * 5, -3), T(sd * 9.4, -5), T(sd * 9.6, 0), T(sd * 7.4, 4.2), T(sd * 4, 4)]); P.part([OUT] * 3, 0, 0); P.dot(T(sd * 1.7, 19), 1, 1.6); P.flat(OUT); X, Y = round(q[0]), round(q[1])
            for dx, dy, col in ((-1, 0, 1), (0, 1, 1), (1, 1, 2), (-1, 1, 2), (1, 0, 1), (0, 0, 0)): P.set(X + dx, Y + dy, ((255, 244, 190), (255, 160, 52), (196, 66, 28))[col])
        for a in (-4, -1.3, 1.3, 4): q = T(a, 23); P.bar(q, (q[0] - 3.4 * n, q[1] + 3.4 * c), .9, .3); P.flat(BONE[2]); P.set(q[0] - 1, q[1], OUT)
    def mouth(s): y, x, z = s.hd; X, Y = px(s.hc); b = 24 * min(1.12, max(.42, 1 + x * .95)) + s.jaw * 9; a = y * 19; return X + a * math.cos(z) - b * math.sin(z), Y + a * math.sin(z) + b * math.cos(z)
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
            if a != b: k = tuple(sorted((a, b), key=use.index)); N[k] = max(N.get(k, 0), min(6, max(1, round((u - t) * 34) - 1)))
    jobs = [(q, q, 0) for q in use]; tw = {}
    for (a, b), n in N.items(): tw[a + '-' + b] = [len(jobs), n]; jobs += [(a, b, (i + 1) / (n + 1)) for i in range(n)]
    return jobs, {q: i for i, q in enumerate(use)}, tw
def statue():   # 카드 설명에 나오는 석상과, 모은 조각만 색이 돌아온 겹
    o = Wendigo(head=(0, .15, .12)); a = o.draw(); st = a.copy(); g = a[..., :3].astype(int) @ np.array([3, 6, 1]) / 10; ramp = np.array([OUT, (52, 47, 44), (80, 74, 69), (110, 103, 95), (138, 130, 120)]); st[..., :3] = ramp[np.clip((g / 46).astype(int), 0, 4)]; st[a[..., 3] == 0] = 0
    core = np.zeros_like(a); cx, cy = map(round, px(o.chest + v(0, -.10, .3)))
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - cx, (y - cy) * (1.15 if y < cy else .85)) + (3 if abs(x - cx) < 2 and y < cy else 0)
            if d < 9: core[y, x] = (*((255, 236, 170) if d < 2.5 else (255, 143, 46) if d < 5 else (216, 67, 58) if d < 7.5 else (110, 26, 26)), 255)
    return tuple(Image.fromarray(q) for q in (st, o.draw('horn'), o.draw('hand'), core))
def icon(kind):   # 조각 카드 40×40: 부러진 뿔 한 짝, 잘린 손
    P = Pad()
    if kind == 'iHorn':
        for a, b, r0, r1 in Wendigo().antler(1): P.bar((4 + (a[0] - .1) * 26, 38 - (a[1] - .25) * 24), (4 + (b[0] - .1) * 26, 38 - (b[1] - .25) * 24), r0 * 34, max(.7, r1 * 28))
        P.part(HORN, 2, 1)
    else:
        P.bar((20, 40), (20, 28), 3, 2.6); P.part(SKIN, 2, 1)
        for x, sp, l in ((14, -4, 20), (18, -1.5, 25), (22, 1.5, 24), (26, 5, 19)): b = (x + sp, 27 - l * .42); c = (x + sp * 1.3, 27 - l * .68); P.bar((x * .6 + 8, 27), b, 1.8, 1.4); P.dot(b, 1.8); P.bar(b, c, 1.4, 1.2); P.part(SKIN, 1, 1); P.bar(c, (x + sp * 1.1, 27 - l), 1.4, .4); P.part(CLAW, 1, 0)
        P.bar((15, 29), (8, 23), 1.8, 1.4); P.part(SKIN, 1, 1); P.bar((8, 23), (7, 15), 1.4, .4); P.part(CLAW, 1, 0); P.dot((20, 26), 6.5, 4.5); P.part(SKIN, 2, 1)
    return Image.fromarray(P.a[:40, :40])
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
    o = Wendigo(**(POSES[q] if isinstance(q, str) else mix(*q))); P = []
    for k in 'LR': sh, el, w, _, _ = o.arms[k]; P += [int(round(x)) for x in px(w + (w - el) / np.linalg.norm(w - el) * .42)]
    return Image.fromarray(o.draw()), P + [int(round(x)) for x in o.mouth()]   # 두 손과 입의 자리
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
