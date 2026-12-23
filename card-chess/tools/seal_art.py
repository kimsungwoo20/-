#!/usr/bin/env python3
"""이름 없는 것 그림을 만들어 index.html의 SEAL_ART에 넣습니다.  pip install numpy pillow; python3 tools/seal_art.py [카드 미리보기.png]"""
import base64, io, json, os, re, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seal_sdf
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

def chain(L, x0, y0, x1, y1):
    n = max(1, round((abs(x1 - x0) + abs(y1 - y0)) / 5))
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        L.d.rectangle([x - 2, y - 2, x + 2, y + 1], fill=rgb(C['o'])); L.d.rectangle([x - 1, y - 1, x + 1, y], fill=rgb(C['g' if i % 2 else 'l']))
        if i % 2 == 0: L.d.point((x, y), fill=rgb(C['k']))
def paper(L, x, y):
    L.d.rectangle([x, y, x + 8, y + 13], fill=rgb(C['o'])); L.d.rectangle([x + 1, y + 1, x + 7, y + 12], fill=rgb(C['p'])); d = L.d; r = rgb(C['r'])
    d.line([(x + 4, y + 2), (x + 4, y + 11)], fill=r); d.line([(x + 2, y + 3), (x + 6, y + 3)], fill=r); d.rectangle([x + 2, y + 5, x + 6, y + 7], outline=r); d.line([(x + 2, y + 10), (x + 6, y + 10)], fill=r)
def main():
    (body, eyes), frames, it = seal_sdf.render_all(); art = dict(body)
    sheet = Image.new('RGBA', (seal_sdf.FW * len(frames), seal_sdf.FH)); [sheet.paste(f, (q * seal_sdf.FW, 0)) for q, (f, _) in enumerate(frames)]; art['head'] = sheet; art['face'] = frames[10][0]
    ey = Image.new('RGBA', body['body'].size)
    for x, y in eyes: [ey.putpixel((x + p, y + q), rgb('#ffffff' if p == q == 0 else '#d8433a')) for p in range(2) for q in range(2)]
    art['eyes'] = ey; art['grab0'], art['grab1'] = it['grab0'], it['grab1']
    for k, cs, pp in (('iHorn', ((10, 21, 21, 37),), (17, 15)), ('iHeart', ((3, 31, 37, 27),), None), ('iClaw', ((9, 31, 31, 31),), (16, 25))):
        L = Layer(40, 40, 0); L.im = it[k]; L.d = ImageDraw.Draw(L.im); L.outline(); [chain(L, *c) for c in cs]
        if pp: paper(L, *pp)
        art[k] = L.im
    if len(sys.argv) > 1:
        o = Image.new('RGBA', (640, 200), rgb('#2b2320')); [o.alpha_composite(art[k].resize((160, 160), 0), (q * 170, 5)) for q, k in enumerate(('iHorn', 'iHeart', 'iClaw'))]; o.save(sys.argv[1])
    P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'); s = open(P, encoding='utf-8').read()
    js = 'const SEAL_ART = { ' + ', '.join("%s: '%s'" % (k, uri(v)) for k, v in art.items()) + ' }, SEAL_EYES = ' + json.dumps([f[1] for f in frames]) + ';'
    s, n = re.subn(r'^const SEAL_ART = \{.*;$', lambda m: js, s, flags=re.M); assert n == 1
    open(P, 'w', encoding='utf-8').write(s); print('SEAL_ART', len(js) // 1024, 'KB')
def uri(im):
    b = io.BytesIO(); im.quantize(40, method=2, dither=0).save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
if __name__ == '__main__': main()
