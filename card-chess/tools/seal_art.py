#!/usr/bin/env python3
"""봉인된 마왕 그림을 다각형으로 그려 index.html의 SEAL_ART에 넣습니다.  python3 tools/seal_art.py [미리보기.png]"""
import base64, io, os, random, re, sys
from PIL import Image, ImageDraw
C = dict(o='#1a1220', w='#ffffff', l='#e3e8ef', g='#a8b2c4', d='#6f7c93', k='#3a3548', y='#ffd23f', Y='#c08a1e', p='#fff1a8', f='#ff8a2e', F='#ffb02e', e='#ff5a1e',
         r='#d8433a', R='#8e2730', n='#9a6236', N='#6e4325', j='#3f2614', b='#d39a62', c='#f1e6cf')
W, H, CX = 160, 136, 80
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)
class Layer:
    def __init__(s, w=W, h=H, cx=CX): s.im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.cx = cx
    def one(s, pts, c, side=1): s.d.polygon([(s.cx + side * x - (1 if side < 0 else 0), y) for x, y in pts], fill=rgb(C[c]))
    def both(s, pts, c): s.one(pts, c, 1); s.one(pts, c, -1)
    def line(s, pts, c, w=1, sides=(1, -1)):
        for sd in sides: s.d.line([(s.cx + sd * x - (1 if sd < 0 else 0), y) for x, y in pts], fill=rgb(C[c]), width=w)
    def outline(s, c='o'):
        a = s.im.split()[3]; px = a.load(); out = s.im.load(); w, h = s.im.size
        for y in range(h):
            for x in range(w):
                if not px[x, y] and any(0 <= x+i < w and 0 <= y+j < h and px[x+i, y+j] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[x, y] = rgb(C[c])
        return s
def stack(*ls):
    o = Image.new('RGBA', ls[0].im.size, (0, 0, 0, 0))
    for l in ls: o.alpha_composite(l.im)
    return o

RNG = random.Random(13)
def horn(L, sides):   # 썩은 나뭇가지처럼 비틀리고 갈라진 뿔
    for sd in sides:
        L.one([(6, 30), (13, 27), (22, 25), (28, 18), (27, 9), (32, 1), (32, 10), (34, 17), (43, 11), (50, 2), (48, 13), (37, 23), (30, 29), (18, 34), (9, 36)], 'j', sd)
        L.one([(7, 30), (13, 28), (22, 26), (29, 19), (28, 9), (31, 4), (30, 18), (24, 27), (12, 32)], 'N', sd); L.one([(35, 18), (44, 11), (48, 6), (45, 13), (36, 21)], 'N', sd)
        L.line([(9, 31), (22, 27), (29, 20), (29, 9)], 'n', 1, (sd,)); L.line([(37, 18), (46, 9)], 'n', 1, (sd,))
        for p, q in (((13, 28), (14, 34)), ((20, 26), (22, 32)), ((26, 22), (31, 27))): L.line([p, q], 'o', 1, (sd,))
def hand(L, sides):   # 마디가 하나씩 더 있는 긴 손가락
    for sd in sides:
        for n, pts in enumerate((((49, 104), (42, 112), (41, 122), (36, 134)), ((53, 106), (50, 116), (51, 125), (47, 135)), ((58, 106), (59, 117), (62, 125), (60, 135)), ((63, 104), (68, 113), (73, 121), (72, 134)))):
            L.line(pts[:3], 'd', 4, (sd,)); L.line(pts[:3], 'g', 2, (sd,)); x, y = pts[2]; tx, ty = pts[3]
            L.one([(x - 2, y), (x + 2, y), (tx, ty)], 'j', sd); L.one([(x - 1, y), (x + 1, y), (tx, ty)], 'c', sd)
            for q in pts[1:3]: L.one([(q[0] - 2, q[1] - 1), (q[0] + 2, q[1] - 1), (q[0] + 2, q[1] + 1), (q[0] - 2, q[1] + 1)], 'l', sd)
        L.one([(48, 98), (64, 98), (65, 106), (57, 109), (47, 106)], 'd', sd); L.one([(50, 99), (61, 99), (60, 104), (52, 105)], 'g', sd)
def core(L):
    L.both([(0, 77), (6, 79), (9, 85), (6, 92), (0, 98)], 'R'); L.both([(0, 79), (5, 81), (6, 86), (0, 94)], 'r')
    L.one([(-7, 86), (-3, 82), (3, 82), (7, 86), (3, 90), (-3, 90)], 'c'); L.one([(-2, 83), (2, 83), (2, 89), (-2, 89)], 'r'); L.one([(-1, 83), (1, 83), (1, 89), (-1, 89)], 'o')   # 심장에 박힌 눈
def grin(L, x1, y0, rise, th, n, sides=(1, -1), rng=RNG):  # 귀까지 찢어진 입과 바늘 이빨
    f = lambda x: y0 - (x / x1) ** 2 * rise
    for sd in sides:
        xs = [x1 * q / 12 for q in range(13)]
        L.one([(x, f(x) - th * (1 - x / x1 * .8)) for x in xs] + [(x, f(x) + th * (1 - x / x1 * .8)) for x in reversed(xs)], 'o', sd)
        for q in range(n):
            x = (q + .5) * x1 * .9 / n; h = th * (1 - x / x1 * .8); w = max(.6, x1 / n * .38)
            L.one([(x - w, f(x) - h), (x + w, f(x) - h), (x + rng.uniform(-1, 1), f(x) + h * rng.uniform(.1, .7))], 'c', sd); L.one([(x - w * .3, f(x) + h), (x + w * 1.5, f(x) + h), (x + w * .6, f(x) - h * rng.uniform(0, .5))], 'g', sd)
def demon():
    hair = Layer()   # 등 뒤로 늘어진 머리카락과 넝마
    hair.both([(0, 18), (12, 20), (20, 36), (22, 60), (40, 66), (54, 78), (62, 110), (70, 135), (0, 135)], 'o')
    for q in range(26): x = q * 2.6; hair.one([(x, 60 + q), (x + 3, 60 + q), (x + RNG.uniform(-3, 6), 136 - RNG.random() * 14)], 'o', 1 if q % 2 else -1)
    b = Layer()
    b.both([(0, 64), (3, 64), (4, 74), (0, 76)], 'd'); b.both([(3, 72), (20, 70), (40, 66), (46, 69), (44, 75), (22, 76), (4, 78)], 'd'); b.both([(5, 72), (22, 71), (40, 67), (42, 69), (22, 73), (6, 75)], 'g')   # 목과 빗장뼈
    b.both([(0, 76), (26, 77), (27, 92), (20, 110), (12, 118), (0, 120)], 'k')
    for q, y in enumerate((80, 86, 92, 98, 104, 110)): w = 25 - q * 2.4; b.line([(3, y), (w * .6, y - 2), (w, y + 3), (w - 2, y + 6)], 'd', 3); b.line([(3, y), (w * .6, y - 2), (w, y + 3)], 'g')   # 갈비뼈
    b.both([(0, 76), (2, 76), (2, 135), (0, 135)], 'd')
    for y in range(78, 134, 5): b.both([(0, y), (3, y + 1), (0, y + 3)], 'l')
    b.both([(0, 74), (8, 78), (11, 86), (7, 95), (0, 100)], 'j'); b.both([(0, 76), (6, 79), (9, 86), (6, 93), (0, 98)], 'o')
    b.both([(3, 120), (14, 124), (18, 135), (3, 135)], 'k'); b.outline()
    arm = Layer()
    arm.line([(43, 71), (55, 84), (56, 99)], 'd', 6); arm.line([(43, 71), (54, 84), (55, 99)], 'g', 2); arm.both([(51, 81), (58, 81), (59, 87), (52, 88)], 'l'); arm.outline()
    hd = Layer()
    hd.both([(0, 20), (9, 22), (15, 31), (16, 43), (13, 55), (7, 66), (0, 70)], 'd'); hd.both([(0, 21), (8, 24), (12, 33), (12, 45), (9, 56), (4, 65), (0, 67)], 'g'); hd.both([(0, 23), (5, 26), (6, 34), (3, 48), (0, 52)], 'l')
    hd.both([(3, 38), (7, 35), (13, 37), (14, 43), (9, 48), (4, 45)], 'o'); hd.line([(8, 47), (8, 56)], 'o'); hd.line([(11, 46), (11, 51)], 'R'); hd.both([(1, 48), (2, 47), (2, 51)], 'o')
    grin(hd, 14, 60, 9, 3.4, 7); hd.line([(2, 24), (6, 32)], 'd'); hd.outline()
    hr = Layer(); horn(hr, (1,)); hr.outline(); hl = Layer(); horn(hl, (-1,)); hl.outline()
    cr = Layer(); hand(cr, (1,)); cr.outline(); cl = Layer(); hand(cl, (-1,)); cl.outline(); co = Layer(); core(co)
    st = Layer(); st.one([(5, 30), (12, 27), (15, 31), (12, 32), (14, 35), (8, 36)], 'R', -1); st.outline()
    ey = Layer(); ey.one([(8, 40), (10, 40), (10, 42), (8, 42)], 'r'); ey.one([(8, 40), (9, 40), (9, 41), (8, 41)], 'w'); ey.one([(7, 41), (9, 41), (9, 43), (7, 43)], 'r', -1); ey.one([(7, 41), (8, 41), (8, 42), (7, 42)], 'w', -1)
    base = stack(hair, hr, st, b, arm, cr, hd); stone = base.copy(); sp = stone.load(); ramp = [rgb(c) for c in ('#1a1220', '#3a3548', '#3a3548', '#6f7c93', '#6f7c93', '#6f7c93')]
    for y in range(H):
        for x in range(W):
            r, g, bb, al = sp[x, y]
            if al: sp[x, y] = ramp[min(5, int((r * 3 + g * 6 + bb) / 10 / 40))]
    return dict(body=base, stone=stone, horn=hl.im, claw=cl.im, core=co.im, eyes=ey.im)

FW, FH = 150, 190
def face(open_):   # 코앞까지 다가오는 얼굴. 좌우가 미묘하게 어긋나 있음
    rng = random.Random(4); L = Layer(FW, FH, FW // 2); dy = 26 if open_ else 0
    for q in range(60): x = rng.uniform(0, 58); L.one([(x, 4 + x * .5), (x + 5, 4 + x * .5), (x + rng.uniform(-2, 12), rng.uniform(110, 188))], 'o' if q % 4 else 'j', 1 if q % 2 else -1)
    jaw = [(36, 100), (25, 126 + dy), (12, 146 + dy), (0, 151 + dy)]
    L.both([(0, 4), (20, 7), (37, 21), (46, 46), (45, 74)] + jaw, 'k'); L.both([(0, 5), (18, 9), (33, 23), (41, 46), (40, 74), (32, 100), (22, 124 + dy), (10, 142 + dy), (0, 147 + dy)], 'd')
    L.both([(0, 7), (15, 11), (27, 24), (34, 44), (33, 80), (25, 96), (16, 120 + dy), (7, 138 + dy), (0, 142 + dy)], 'g'); L.both([(0, 9), (11, 14), (19, 28), (17, 40), (6, 50), (5, 74), (0, 78)], 'l'); L.both([(20, 78), (32, 76), (29, 86), (20, 89)], 'l'); L.both([(0, 128 + dy), (6, 128 + dy), (4, 138 + dy), (0, 140 + dy)], 'l')
    for sd, o in ((1, 0), (-1, 3)):   # 눈구멍: 한쪽이 더 크고 처져 있음
        L.one([(5, 52 + o), (14, 40), (29, 40), (39, 52), (38, 66 + o), (26, 76 + o), (12, 71 + o)], 'd', sd); L.one([(8, 53 + o), (16, 43), (28, 43), (36, 53), (35, 65 + o), (25, 73 + o), (13, 68 + o)], 'o', sd)
        for q in range(7):
            x = 11 + q * 3.6; y = 68 + o; h = rng.uniform(6, 44); L.line([(x, y), (x + rng.uniform(-1, 1), y + h)], 'o' if q % 3 else 'R', 1 + (q % 2), (sd,))   # 눈에서 흐르는 검은 것
        for q in range(4): L.line([(37 + q, 46 + q * 7), (43 + q, 42 + q * 8)], 'k', 1, (sd,))
        L.one([(1, 80), (5, 78), (6, 88), (2, 90)], 'o', sd)
    for pts in ([(3, 8), (7, 18), (4, 27), (9, 36)], [(-12, 12), (-9, 22), (-15, 31)], [(-26, 80), (-21, 90), (-25, 97)], [(18, 16), (22, 26)]): L.line(pts, 'k', 1, (1,))
    if not open_:
        grin(L, 43, 118, 32, 7, 17, rng=rng)
        for q in range(8): x = 4 + q * 5; y = 118 - (x / 43) ** 2 * 32; L.line([(x, y - 8), (x + 1, y + 8)], 'R', 1, (1 if q % 2 else -1,))
    else:
        L.both([(43, 84), (34, 95), (18, 101), (0, 103), (0, 166), (14, 160), (27, 138), (36, 112)], 'o'); L.both([(0, 118), (12, 118), (20, 130), (12, 150), (0, 156)], 'j'); L.both([(0, 122), (9, 123), (14, 132), (8, 146), (0, 150)], 'R')
        L.one([(-11, 134), (-5, 127), (5, 127), (11, 134), (5, 141), (-5, 141)], 'c'); L.one([(-4, 128), (4, 128), (4, 140), (-4, 140)], 'r'); L.one([(-1, 128), (2, 128), (2, 140), (-1, 140)], 'o')   # 목구멍 안의 눈
        for sd in (1, -1):
            for q in range(13): x = q * 3.1 + 1; y = 103 - (x / 43) ** 2 * 18; L.one([(x - 1.5, y - 1), (x + 1.5, y - 1), (x * .93, y + rng.uniform(9, 24) * (1 - x / 60))], 'c' if q % 3 else 'g', sd)
            for q in range(9): x = q * 3.2 + 1; y = 166 - (x / 34) ** 2 * 34; L.one([(x - 1.5, y), (x + 2, y), (x * .9, y - rng.uniform(8, 20))], 'g' if q % 3 else 'c', sd)
    return L.im

def chain(L, x0, y0, x1, y1):
    n = max(1, round((abs(x1 - x0) + abs(y1 - y0)) / 5))
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        L.d.rectangle([x - 2, y - 2, x + 2, y + 1], fill=rgb(C['o'])); L.d.rectangle([x - 1, y - 1, x + 1, y], fill=rgb(C['g' if i % 2 else 'l']))
        if i % 2 == 0: L.d.point((x, y), fill=rgb(C['k']))
def paper(L, x, y):
    L.d.rectangle([x, y, x + 8, y + 13], fill=rgb(C['o'])); L.d.rectangle([x + 1, y + 1, x + 7, y + 12], fill=rgb(C['p'])); d = L.d; r = rgb(C['r'])
    d.line([(x + 4, y + 2), (x + 4, y + 11)], fill=r); d.line([(x + 2, y + 3), (x + 6, y + 3)], fill=r); d.rectangle([x + 2, y + 5, x + 6, y + 7], outline=r); d.line([(x + 2, y + 10), (x + 6, y + 10)], fill=r)
def icons():
    a = Layer(32, 32, 0)   # 뿌리째 뽑힌 뿔
    a.one([(1, 25), (8, 22), (15, 19), (18, 12), (16, 4), (20, 0), (22, 9), (23, 13), (28, 8), (31, 3), (30, 12), (25, 19), (20, 24), (11, 28), (3, 31)], 'j'); a.one([(4, 25), (15, 21), (19, 13), (18, 4), (20, 3), (21, 14), (17, 22), (6, 28)], 'N'); a.line([(5, 26), (15, 22), (20, 14), (19, 4)], 'n', 1, (1,)); a.line([(24, 14), (29, 8)], 'n', 1, (1,))
    a.one([(0, 24), (5, 24), (6, 29), (3, 31), (0, 31)], 'R'); a.one([(0, 26), (3, 26), (2, 30)], 'r'); a.outline(); a.line([(3, 30), (3, 31)], 'r', 1, (1,)); chain(a, 11, 14, 27, 23); paper(a, 13, 15)
    h = Layer(32, 32, 0)   # 눈이 박힌 심장
    h.one([(6, 8), (11, 5), (16, 9), (21, 5), (27, 9), (28, 17), (22, 25), (15, 31), (8, 24), (4, 16)], 'R'); h.one([(7, 10), (11, 7), (16, 11), (21, 7), (25, 10), (24, 15), (18, 13), (9, 16)], 'r'); h.one([(9, 1), (13, 1), (13, 8), (10, 8)], 'j'); h.one([(18, 0), (22, 1), (21, 8), (17, 9)], 'R'); h.one([(24, 3), (28, 4), (26, 9), (23, 8)], 'j')
    for p in (((8, 20), (12, 24), (12, 28)), ((25, 18), (21, 23), (17, 25)), ((7, 13), (4, 17))): h.line(p, 'j', 1, (1,))
    h.outline(); h.one([(6, 17), (11, 12), (20, 12), (26, 17), (20, 22), (11, 22)], 'o'); h.one([(8, 17), (12, 14), (19, 14), (24, 17), (19, 20), (12, 20)], 'c'); h.one([(14, 14), (18, 14), (18, 20), (14, 20)], 'r'); h.one([(15, 14), (16, 14), (16, 20), (15, 20)], 'o'); h.line([(9, 17), (12, 16)], 'r', 1, (1,)); h.line([(20, 18), (23, 17)], 'r', 1, (1,)); chain(h, 4, 25, 26, 25)
    c = Layer(32, 32, 0)   # 잘려서도 움켜쥐는 손
    c.one([(9, 31), (9, 25), (7, 20), (10, 17), (21, 17), (24, 21), (22, 25), (22, 31)], 'd'); c.one([(11, 31), (11, 24), (10, 20), (19, 18), (19, 31)], 'g')
    for p in (((9, 19), (4, 14), (5, 7)), ((13, 18), (11, 11), (13, 4)), ((17, 18), (18, 10), (21, 4)), ((21, 19), (25, 13), (29, 9)), ((23, 23), (28, 21), (31, 17))): c.line(p[:2] + (p[2],), 'd', 3, (1,)); c.line(p, 'g', 1, (1,)); x, y = p[2]; c.one([(x - 1, y), (x + 1, y), (x, y - 5)], 'c'); q = p[1]; c.one([(q[0] - 1, q[1] - 1), (q[0] + 1, q[1] - 1), (q[0] + 1, q[1] + 1), (q[0] - 1, q[1] + 1)], 'l')
    c.one([(8, 29), (23, 29), (23, 31), (8, 31)], 'R'); c.outline(); chain(c, 6, 25, 25, 25); paper(c, 11, 17)
    return dict(iHorn=a.im, iHeart=h.im, iClaw=c.im)

def grab():   # 판 밑에서 올라오는 팔
    c = Layer(32, 52, 0)
    c.one([(12, 51), (13, 34), (11, 25), (20, 25), (18, 34), (20, 51)], 'k'); c.one([(13, 51), (14, 34), (13, 26), (16, 26), (16, 51)], 'd'); c.one([(9, 26), (8, 20), (11, 16), (21, 16), (24, 20), (21, 26), (15, 28)], 'd'); c.one([(11, 24), (10, 20), (12, 18), (19, 18), (17, 25)], 'g')
    for p in (((9, 20), (3, 16), (4, 8)), ((12, 17), (9, 9), (12, 2)), ((17, 17), (18, 8), (16, 1)), ((21, 18), (26, 11), (24, 4)), ((22, 23), (28, 21), (29, 15))):
        c.line(p, 'd', 3, (1,)); c.line(p, 'g', 1, (1,)); x, y = p[2]; c.one([(x - 1, y + 1), (x + 1, y + 1), (x + (1 if x < 15 else -1), max(0, y - 5))], 'c'); q = p[1]; c.one([(q[0] - 1, q[1] - 1), (q[0] + 1, q[1] - 1), (q[0] + 1, q[1] + 1), (q[0] - 1, q[1] + 1)], 'l')
    return c.outline().im

art = demon(); art.update(icons()); art['grab'] = grab(); art['face'] = face(False); art['scream'] = face(True)
if len(sys.argv) > 1:
    o = Image.new('RGBA', (W * 2 + 44 + FW * 2, FH), rgb('#3a2020')); full = art['body'].copy()
    for q in ('horn', 'claw', 'core', 'eyes'): full.alpha_composite(art[q])
    o.alpha_composite(full, (0, 0)); o.alpha_composite(art['stone'], (W, 0)); o.alpha_composite(art['face'], (W * 2 + 40, 0)); o.alpha_composite(art['scream'], (W * 2 + 42 + FW, 0))
    for q, n in enumerate(('iHorn', 'iHeart', 'iClaw')): o.alpha_composite(art[n], (W * 2 + 4, 4 + q * 42))
    o.resize((o.width * 3, o.height * 3), 0).save(sys.argv[1]); sys.exit()
def uri(im):
    b = io.BytesIO(); im.quantize(32).save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
P = os.path.join(os.path.dirname(__file__), '..', 'index.html'); s = open(P, encoding='utf-8').read()
js = 'const SEAL_ART = { ' + ', '.join("%s: '%s'" % (k, uri(v)) for k, v in art.items()) + ' };'
s, n = re.subn(r'^const SEAL_ART = \{.*\};$', lambda m: js, s, flags=re.M); assert n == 1
open(P, 'w', encoding='utf-8').write(s); print('SEAL_ART', len(js) // 1024, 'KB')
