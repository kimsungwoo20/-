"""러시안 룰렛 컷신용 큰 리볼버와 왕을 3D로 조각해 도트로 찍고 index.html의 ROUL_ART를 갱신합니다.  python3 tools/gun_art.py [--preview out.png]"""
import base64, io, json, os, re, sys
import numpy as np
from math import cos, pi, sin
from PIL import Image
import card_art, card_shapes
from card_art import *
# 컷신은 따뜻한 조명 아래라 색을 조금 누렇게 낮춤
def grade(c, sat, mul): g = c[0] * .3 + c[1] * .59 + c[2] * .11; return tuple(int(max(0, min(255, (g + (x - g) * sat) * m))) for x, m in zip(c, mul))
for _k, _v in RAMPS.items(): RAMPS[_k] = [grade(c, .9, (.98, .92, .8)) if _k in GLOW else grade(c, .78, (.9, .83, .71)) for c in _v]
RAMPS['A'] = [hx(c) for c in '4a3d33 7d6c57 a8967a cdbd9b e2d5b5 f2e8cf'.split()]
RAMPS['Z'] = [hx(c) for c in '140f12 211a1d 332a2c 463b3a 65574f 91816f'.split()]
def uri(im):
    A = np.array(im); px = A.reshape(-1, 4); keys, inv = np.unique(np.where(px[:, 3:] > 0, px, 0), axis=0, return_inverse=True); q = Image.fromarray(inv.reshape(A.shape[:2]).astype(np.uint8), 'P'); q.putpalette([int(x) for k in keys for x in k[:3]]); b = io.BytesIO(); q.save(b, 'PNG', transparency=0, optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
def gun(ph, up):   # 총구가 왼쪽. ph = 약실 회전(0~3), up = 공이치기가 젖혀짐
    a0 = ph * pi / 12; ring = [(a0 + k * pi / 3) for k in range(6)]
    cyl = D(Cy(.12, .3, 0, .33, .3, 'x', .04), U(0, *[C((-.3, .3 + .35 * cos(a), .35 * sin(a)), (.26, .3 + .35 * cos(a), .35 * sin(a)), .085) for a in ring]))
    nots = U(0, *[E(.33, .3 + .335 * cos(a + pi / 6), .335 * sin(a + pi / 6), .055, .03, .04) for a in ring])
    frame = U(.02, B(.12, .69, 0, .46, .06, .12, .03), B(.12, -.1, 0, .5, .08, .14, .03), B(.58, .26, 0, .12, .44, .15, .05), B(-.36, .3, 0, .07, .4, .14, .03), C((.6, .1, 0), (.86, -.12, 0), .15))
    barrel = U(.02, Cy(-1.03, .5, 0, .13, .68, 'x', .02), B(-.98, .64, 0, .66, .04, .05, .01), Cy(-.86, .24, 0, .085, .46, 'x', .02), B(-1.6, .74, 0, .07, .08, .03, .01))
    grip = U(.05, C((.82, -.05, 0), (1.02, -.52, 0), .19, .2), C((1.02, -.52, 0), (1.2, -.98, 0), .2, .25))
    guard = M(T(0, 0, 0, .24, .035, 'z'), at=(.24, -.36, 0)); trig = P([(.22, -.16, 0), (.2, -.32, 0), (.12, -.44, 0)], .045)
    ham = P([(.68, .5, 0), (.92, .66, 0), (1.1, .62, 0)] if up else [(.68, .5, 0), (.76, .8, 0), (.92, .9, 0)], .07, .05)
    return [('s', barrel), ('s', frame), ('k', cyl), ('y', nots), ('k', Cy(-1.71, .5, 0, .075, .03, 'x', .01)), ('n', grip), ('y', U(0, E(1.02, -.5, .2, .06, .06, .04), guard)), ('s', U(0, trig, ham))]
def king(o):
    p = card_shapes.king('A'); old = dict(RAMPS)
    try: return draw([('Z' if c == 'A' and o == 'b' else c, f) for c, f in p], view=(0, .2, 0), S=72, H=108, sc=46, at=(0, .1), dark=.9 if o == 'b' else 1)
    finally: RAMPS.update(old)
if __name__ == '__main__':
    r = {'g%d' % i: draw(gun(i, False), view=(-.12, .12, 0), S=150, H=104, sc=46, at=(-.2, -.1)) for i in range(4)}
    r['gu'] = draw(gun(0, True), view=(-.12, .12, 0), S=150, H=104, sc=46, at=(-.2, -.1)); r['kw'] = king('w'); r['kb'] = king('b')
    if '--preview' in sys.argv:
        o = Image.new('RGB', (620, 220), (40, 30, 45)); x = 0
        for i, k in enumerate(('g0', 'gu', 'kw', 'kb')): o.paste(r[k], (x, 0), r[k]); x += r[k].width + 5
        for i in range(1, 4): o.paste(r['g%d' % i], ((i - 1) * 155, 112), r['g%d' % i])
        o.resize((1240, 440), 0).save(sys.argv[-1])
    F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'); s = open(F, encoding='utf-8').read()
    js = 'const ROUL_ART = ' + json.dumps({k: uri(v) for k, v in r.items()}, separators=(',', ':')) + ';'
    s, n = re.subn(r'^const ROUL_ART = \{.*;$', lambda m: js, s, flags=re.M)
    if n: open(F, 'w', encoding='utf-8').write(s)
    print('ROUL_ART', n, len(js) // 1024, 'KB')
