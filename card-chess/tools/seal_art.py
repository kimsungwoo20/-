#!/usr/bin/env python3
"""봉인된 마왕 그림을 다각형으로 그려 index.html의 SEAL_ART에 넣습니다.  python3 tools/seal_art.py [미리보기.png]"""
import base64, io, os, re, sys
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

def horn(L, sides):
    for sd in sides:
        L.one([(12, 28), (24, 28), (34, 22), (39, 12), (37, 1), (46, 11), (47, 23), (41, 33), (29, 40), (15, 38)], 'n', sd)
        L.one([(12, 28), (24, 28), (34, 22), (39, 12), (37, 1), (42, 10), (42, 20), (36, 29), (26, 34), (14, 33)], 'b', sd)
        L.one([(14, 29), (24, 29), (34, 23), (39, 13), (38, 4), (40, 12), (37, 22), (27, 31), (15, 31)], 'c', sd)
        for a, b in (((19, 28), (20, 39)), ((26, 27), (30, 38)), ((32, 23), (38, 34)), ((37, 17), (45, 24))): L.line([a, b], 'N', 1, (sd,))
def claws(L, sides):
    for sd in sides:
        for i in range(4):
            x = 48 + i * 8
            L.one([(x, 119), (x + 6, 119), (x + 5, 127), (x + 1, 135), (x, 127)], 'g', sd); L.one([(x, 119), (x + 3, 119), (x + 2, 130), (x + 1, 134)], 'w', sd)
def core(L):
    L.both([(0, 77), (6, 81), (9, 88), (6, 95), (0, 100)], 'e'); L.both([(0, 80), (4, 83), (6, 88), (4, 93), (0, 97)], 'F'); L.both([(0, 84), (2, 86), (3, 89), (0, 93)], 'w')

def demon():
    wing = Layer()
    wing.both([(16, 66), (34, 34), (54, 6), (60, 14), (70, 10), (79, 16), (75, 30), (79, 44), (73, 56), (77, 72), (64, 78), (40, 82)], 'R')
    wing.both([(22, 66), (38, 40), (54, 16), (58, 34), (52, 52), (44, 72)], 'j'); wing.both([(60, 22), (70, 18), (71, 32), (62, 50), (54, 68), (58, 44)], 'j'); wing.both([(72, 40), (72, 54), (68, 68), (58, 74), (64, 56)], 'j')
    wing.line([(20, 66), (54, 7)], 'r', 2); wing.line([(54, 8), (50, 70)], 'r'); wing.line([(57, 10), (62, 72)], 'r'); wing.line([(54, 7), (77, 40)], 'r')
    wing.outline()
    b = Layer()
    b.both([(0, 58), (16, 58), (38, 64), (54, 74), (54, 96), (44, 116), (40, 135), (0, 135)], 'R')            # 몸통
    b.both([(2, 72), (22, 68), (38, 76), (38, 88), (26, 98), (11, 97), (2, 101)], 'r'); b.both([(6, 73), (22, 70), (34, 76), (24, 77), (9, 79)], 'e')  # 가슴
    b.both([(2, 104), (14, 101), (17, 109), (2, 112)], 'r'); b.both([(2, 115), (15, 112), (16, 120), (2, 123)], 'r'); b.both([(2, 126), (14, 123), (15, 135), (2, 135)], 'r')
    b.both([(20, 102), (34, 96), (30, 108), (22, 114)], 'r')
    for y0 in (112, 123): b.line([(2, y0), (15, y0 - 3)], 'o')
    b.line([(0, 70), (0, 135)], 'o', 1, (1,)); b.line([(4, 100), (26, 99), (39, 89)], 'o')
    b.both([(0, 74), (8, 79), (12, 88), (8, 97), (0, 103)], 'Y'); b.both([(0, 77), (6, 81), (9, 88), (6, 95), (0, 100)], 'o')                       # 심장 자리
    b.outline()
    arm = Layer()
    arm.both([(54, 72), (70, 76), (78, 90), (78, 108), (52, 110), (50, 90)], 'R'); arm.both([(56, 78), (68, 80), (74, 92), (72, 104), (62, 104), (55, 92)], 'r'); arm.both([(58, 80), (66, 82), (70, 90), (62, 88)], 'e')
    arm.both([(46, 108), (79, 106), (79, 122), (46, 122)], 'r'); arm.both([(47, 110), (78, 108), (78, 112), (47, 113)], 'e')
    for i in range(1, 4): arm.line([(46 + i * 8, 113), (46 + i * 8, 122)], 'o')
    arm.both([(50, 99), (79, 97), (79, 106), (49, 108)], 'k'); arm.both([(50, 100), (79, 98), (79, 100), (50, 102)], 'g'); arm.both([(56, 102), (60, 102), (60, 106), (56, 106)], 'y'); arm.both([(68, 101), (72, 101), (72, 105), (68, 105)], 'y')
    arm.outline()
    sh = Layer()                                                                                                # 어깨 갑옷
    sh.both([(38, 58), (40, 38), (48, 54)], 'c'); sh.both([(50, 54), (61, 34), (61, 58)], 'c'); sh.both([(62, 60), (79, 48), (72, 68)], 'c'); sh.both([(43, 46), (40, 39), (47, 55)], 'b'); sh.both([(59, 42), (61, 35), (61, 58)], 'b'); sh.both([(70, 58), (78, 49), (72, 68)], 'b')
    sh.both([(24, 64), (38, 54), (56, 52), (70, 60), (76, 74), (72, 84), (56, 82), (40, 74), (26, 72)], 'k'); sh.both([(30, 63), (40, 56), (56, 55), (66, 61), (54, 61), (40, 63)], 'd'); sh.both([(36, 60), (42, 57), (54, 56), (48, 59)], 'l')
    sh.line([(25, 72), (40, 75), (56, 83), (72, 84), (76, 74)], 'y', 2); sh.line([(28, 69), (42, 71), (57, 78), (70, 79)], 'o'); sh.both([(48, 65), (54, 63), (58, 69), (53, 74), (47, 71)], 'r'); sh.both([(50, 66), (54, 65), (54, 69)], 'f')
    sh.outline()
    hd = Layer()
    hd.both([(0, 20), (12, 24), (19, 32), (20, 46), (16, 58), (10, 68), (4, 74), (0, 75)], 'r')
    hd.both([(15, 28), (19, 32), (20, 46), (16, 58), (10, 68), (6, 72), (12, 58), (14, 44)], 'R')
    hd.both([(0, 74), (5, 73), (3, 80), (0, 88)], 'j'); hd.both([(6, 71), (10, 67), (9, 79)], 'j')                                                    # 턱수염
    hd.both([(1, 27), (8, 29), (13, 34), (3, 38)], 'e'); hd.both([(0, 38), (3, 40), (4, 52), (0, 54)], 'e')
    hd.both([(1, 42), (8, 38), (20, 31), (19, 41), (13, 43), (4, 48)], 'o')                                                                            # 눈두덩
    hd.both([(1, 51), (4, 52), (3, 55), (1, 54)], 'o')
    hd.both([(0, 59), (6, 57), (14, 51), (13, 60), (8, 68), (0, 71)], 'o'); hd.both([(0, 66), (5, 65), (3, 69), (0, 70)], 'R')                          # 입
    hd.both([(8, 56), (12, 53), (10, 64)], 'w'); hd.both([(3, 58), (6, 57), (5, 62)], 'c'); hd.both([(0, 59), (2, 58), (1, 62)], 'c'); hd.both([(5, 68), (8, 67), (6, 60)], 'w'); hd.both([(1, 70), (4, 69), (2, 65)], 'c')
    hd.both([(14, 49), (17, 47), (16, 54), (14, 57)], 'r')
    hd.both([(0, 8), (3, 17), (4, 25), (0, 28)], 'y'); hd.both([(5, 25), (8, 12), (11, 27), (8, 30)], 'y'); hd.both([(12, 28), (17, 18), (17, 32)], 'y'); hd.both([(0, 24), (12, 27), (18, 33), (18, 36), (11, 31), (0, 28)], 'Y'); hd.both([(0, 23), (2, 25), (2, 29), (0, 31)], 'r')
    hd.outline()
    hr = Layer(); horn(hr, (1,)); hr.outline()          # 남아 있던 뿔
    cr = Layer(); claws(cr, (1,)); cr.outline()
    hl = Layer(); horn(hl, (-1,)); hl.outline(); cl = Layer(); claws(cl, (-1,)); cl.outline(); co = Layer(); core(co)
    st = Layer(); st.one([(12, 28), (18, 28), (20, 32), (17, 34), (19, 38), (15, 38)], 'n', -1); st.outline()  # 부러진 자리
    ey = Layer(); ey.both([(4, 48), (15, 42), (18, 41), (14, 47), (7, 50)], 'y'); ey.both([(7, 48), (13, 44), (11, 47)], 'w')
    base = stack(wing, hr, st, b, sh, arm, cr, hd)
    stone = base.copy(); sp = stone.load()
    ramp = [rgb(c) for c in ('#1a1220', '#3a3548', '#3a3548', '#6f7c93', '#6f7c93', '#a8b2c4', '#a8b2c4')]
    for y in range(H):
        for x in range(W):
            r, g, bb, a = sp[x, y]
            if a: l = (r * 3 + g * 6 + bb) / 10; sp[x, y] = ramp[min(6, int(l / 37))]
    d = ImageDraw.Draw(stone)
    for pts in ([(60, 78), (66, 92), (62, 104), (70, 120)], [(104, 70), (98, 84), (108, 96), (104, 116)], [(86, 28), (90, 38), (86, 46)], [(30, 60), (36, 68), (32, 78)]): d.line(pts, fill=rgb('#1a1220'))
    return dict(body=base, stone=stone, horn=hl.im, claw=cl.im, core=co.im, eyes=ey.im)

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
    a = Layer(32, 32, 0)
    a.one([(3, 25), (13, 26), (21, 20), (25, 11), (23, 1), (30, 10), (30, 20), (24, 28), (14, 31), (4, 31)], 'n'); a.one([(3, 25), (13, 26), (21, 20), (25, 11), (23, 1), (27, 10), (26, 19), (20, 26), (12, 29), (4, 28)], 'b'); a.one([(4, 26), (13, 26), (21, 21), (25, 12), (24, 5), (24, 15), (19, 23), (12, 27)], 'c')
    for p in (((9, 25), (10, 31)), ((16, 24), (19, 29)), ((21, 19), (27, 23)), ((24, 13), (30, 15))): a.line(p, 'N', 1, (1,))
    a.one([(1, 23), (4, 25), (3, 27), (5, 29), (3, 31), (0, 31), (0, 25)], 'R'); a.one([(1, 25), (3, 26), (2, 29), (1, 29)], 'e'); a.outline(); chain(a, 7, 22, 12, 31); chain(a, 21, 9, 31, 14); paper(a, 14, 17)
    h = Layer(32, 32, 0)
    h.one([(6, 8), (11, 5), (16, 9), (21, 5), (27, 9), (28, 17), (22, 25), (15, 30), (8, 24), (4, 16)], 'R'); h.one([(7, 9), (11, 7), (16, 11), (21, 7), (25, 10), (25, 16), (20, 23), (15, 27), (9, 22), (6, 15)], 'r'); h.one([(8, 10), (11, 8), (14, 11), (11, 15), (8, 15)], 'f')
    h.one([(9, 1), (13, 1), (13, 8), (10, 8)], 'R'); h.one([(18, 0), (22, 1), (21, 8), (17, 9)], 'r'); h.one([(24, 3), (28, 4), (26, 9), (23, 8)], 'R')
    for p in (((16, 11), (18, 16), (15, 20), (17, 25)), ((18, 16), (23, 18)), ((15, 20), (10, 19))): h.line(p, 'F', 1, (1,))
    h.outline(); chain(h, 4, 12, 28, 21); paper(h, 12, 10)
    c = Layer(32, 32, 0)
    c.one([(8, 31), (7, 22), (4, 17), (8, 15), (12, 18), (24, 17), (27, 20), (25, 31)], 'R'); c.one([(10, 31), (9, 22), (12, 19), (22, 18), (24, 21), (22, 31)], 'r'); c.one([(11, 21), (20, 20), (20, 22), (11, 23)], 'e')
    for x, y, t in ((3, 16, 5), (9, 17, 1), (15, 17, 0), (21, 18, 3)): c.one([(x, y), (x + 1, y - 8), (x + 5, y - 6), (x + 5, y)], 'r'); c.one([(x, y - 6), (x + 1, t), (x + 4, t + 5), (x + 5, y - 6)], 'g'); c.one([(x, y - 6), (x + 1, t + 1), (x + 2, y - 6)], 'w')
    c.outline(); chain(c, 5, 24, 27, 24); paper(c, 12, 18)
    return dict(iHorn=a.im, iHeart=h.im, iClaw=c.im)

art = demon(); art.update(icons())
if len(sys.argv) > 1:
    bg = (90, 60, 50, 255); full = art['body'].copy()
    for k in ('horn', 'claw', 'core', 'eyes'): full.alpha_composite(art[k])
    o = Image.new('RGBA', (W * 2 + 40, H + 0), bg); o.alpha_composite(full, (0, 0)); o.alpha_composite(art['stone'], (W, 0))
    for i, k in enumerate(('iHorn', 'iHeart', 'iClaw')): o.alpha_composite(art[k], (W * 2 + 4, 4 + i * 42))
    o.resize((o.width * 4, o.height * 4), 0).save(sys.argv[1]); sys.exit()
def uri(im):
    b = io.BytesIO(); im.quantize(32).save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
P = os.path.join(os.path.dirname(__file__), '..', 'index.html'); s = open(P, encoding='utf-8').read()
js = 'const SEAL_ART = { ' + ', '.join("%s: '%s'" % (k, uri(v)) for k, v in art.items()) + ' };'
s, n = re.subn(r'^const SEAL_ART = \{.*\};$', lambda m: js, s, flags=re.M); assert n == 1
open(P, 'w', encoding='utf-8').write(s); print('SEAL_ART', len(js) // 1024, 'KB')
