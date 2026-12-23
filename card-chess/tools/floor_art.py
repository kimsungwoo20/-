"""칸에 깔리는 바닥 그림을 index.html의 FLOOR_ART에 넣습니다. 단순한 모양에 색은 두세 가지만, 점 크기는 말과 같게.
python3 tools/floor_art.py [--preview 파일.png]    투박 = 16점, 정교 = 32점. 여러 장이면 가로로 이어 붙임"""
import base64, io, json, os, re, sys
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def grid(N): g = (np.arange(N) + .5) / N; return np.meshgrid(g, g)
def put(im, m, c): im[m] = (*[int(c[i:i + 2], 16) for i in (0, 2, 4)], 255); return im
def blank(N): return np.zeros((N, N, 4), np.uint8)
def edge(m): p = np.pad(m, 1); return (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m   # 바깥 한 점
def seg(x, y, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(x - a[0] - dx * t, y - a[1] - dy * t)
INK = '1a1220'
def fire(N, t):   # 불꽃 하나, 세 가지 색
    x, y = grid(N); im = blank(N); s = 1 if t else -1
    def drop(cy, r, h): u = np.clip((cy - y) / h, 0, 1); return np.where(y > cy, np.hypot(x - .5, y - cy) < r, (np.abs(x - .5 - s * .07 * u * u * (h / .5)) < r * (1 - u) ** .8) & (y > cy - h))
    a = drop(.63, .27, .5); put(im, edge(a), '8e2730'); put(im, a, 'd8433a'); put(im, drop(.68, .19, .34), 'ff8a2e'); return put(im, drop(.74, .11, .2), 'ffd23f')
def wave(n, c, hi):   # 가로 물결 n줄, 사이로 바닥이 보임
    def g(N, t):
        x, y = grid(N); im = blank(N); k = (y * n + .16 * np.sin(2 * np.pi * (x + t / 4))) % 1; q = 1 / N * n; put(im, k < .5, c); return put(im, k < q * (1 if N < 32 else 1.4), hi)
    return g
def void(N, t):
    x, y = grid(N); im = put(blank(N), x > -1, '4a3220'); e = 1 / 16; put(im, (x > e) & (x < 1 - e) & (y > e) & (y < 1 - e), '1c120a'); return put(im, (x > e) & (x < 1 - e) & (y > e) & (y < e * 3), '2b1d0e')
def crack(N, t):   # 엇갈린 가는 금
    x, y = grid(N); im = blank(N); L = [((0, .3), (.3, .42)), ((.3, .42), (.48, .3)), ((.48, .3), (.72, .52)), ((.72, .52), (1, .46)), ((.3, .42), (.38, .7)), ((.38, .7), (.26, 1)), ((.72, .52), (.66, .78)), ((.66, .78), (.8, 1)), ((.48, .3), (.56, 0))]; return put(im, np.min([seg(x, y, a, b) for a, b in L], 0) < .6 / N * (1 if N < 32 else 1.35), '3f2614')
def belt(N, t):   # 위아래 노란 줄 + 흐르는 화살표 하나
    x, y = grid(N); im = blank(N); e = 1 / 16; put(im, (y < e * 2) | (y > 1 - e * 2), INK); put(im, (y < e) | (y > 1 - e), 'ffd23f'); k = (x - t / 4 + np.abs(y - .5)) % 1; m = (k > .55) & (k < .55 + e * 2.2) & (np.abs(y - .5) < .2); put(im, m, 'ffd23f'); return im
def portal(c):   # 점선 네모가 돌아감
    def g(N, t):
        x, y = grid(N); im = blank(N); e = 1 / 16; d = np.maximum(np.abs(x - .5), np.abs(y - .5)); r = (d < .5 - e) & (d > .5 - e * 3)
        top = (y < x) & (y < 1 - x); rt = (y < x) & ~top; bt = (y >= x) & (y >= 1 - x); p = np.where(top, x, np.where(rt, y, np.where(bt, 1 - x, 1 - y))); m = r & (((p * 3 - t / 4) % 1) < .62); put(im, np.roll(np.roll(m, 1, 0), 1, 1) & ~m, INK); return put(im, m, c)
    return g
def meteor(N, t):   # 빨간 빗금 + 구석의 작은 운석
    x, y = grid(N); im = blank(N); put(im, ((np.round((x + y) * N) / N * 4) % 1) < .45, 'd8433a'); r = np.hypot(x - .2, y - .3) < .13; f = (seg(x, y, (.2, .3), (.4, .1)) < .1 * np.clip(1.25 - (x - .2) * 3, .25, 1)); put(im, edge(r | f), INK); put(im, f, 'ffd23f' if t else 'ff8a2e'); put(im, r, '6f7c93'); return put(im, np.hypot(x - .17, y - .27) < .05, 'a8b2c4')
def banana(N, t):   # 왼쪽 아래 구석의 작은 바나나
    x, y = grid(N); im = blank(N); m = (np.hypot(x - .14, y - .58) < .32) & (np.hypot(x - .08, y - .5) > .285) & (x > .08) & (y > .52); put(im, edge(m), INK); put(im, m, 'ffd23f'); return put(im, m & (y < .6), '6e4325')
def gust(N, t):   # 바람이 지나갈 칸: 굽은 바람 두 줄기
    x, y = grid(N); im = blank(N); w = .045 if N > 16 else .035; m = np.zeros_like(x, bool); s = .06 * t
    for cx, cy, q, L in ((.62, .34, .13, .1), (.72, .66, .11, .2)): d = np.hypot(x - cx - s, y - cy); m |= (np.abs(d - q) < w) & ~((x < cx + s) & (y > cy)); m |= (np.abs(y - cy - q) < w) & (x > L + s) & (x < cx + s)
    put(im, np.roll(np.roll(m, 1, 0), 1, 1) & ~m, '6f7c93'); return put(im, m, 'ffffff')
TW = ["....oooooooooo....", "..oolllllllllloo..", ".ollddddddddddllo.", "ollddddddddddddllo", "olllddddddddddllgo", ".ogllllllllllllgo.", "..oogglllllllggoo.", "..olloooggggooogo.", "..ollllloooogggo..", "...oggllllllggo...", "....oooggggooggo..", "....olloooogggo...", "....ogllllggoo....", ".....ooggggoo.....", ".....olloogggo....", ".....oglllgoo.....", "......oogggo......", "......olloggo.....", ".......oglgo......", "........oggo......", ".......ologo......", ".......oglo.......", "........oo........"]
def tornado(N, t):   # 폭 1.25칸, 높이 1.875칸. 손으로 찍은 투박한 깔때기(테두리·본색·그늘·구멍 네 색), 두 번째 장은 층마다 한 점씩 흔들림
    k = N // 16; im = np.zeros((30, 20, 4), np.uint8); C = dict(o=INK, l='e3e8ef', g='8b96ab', d='4a4a63')
    for y, row in enumerate(TW):
        dx = 0 if t == 0 or y < 7 else (1 if (y - 7) // 4 % 2 == 0 else -1)
        for x, c in enumerate(row):
            if c != '.': put(im, (y + 6, x + 1 + dx), C[c])
    return im.repeat(k, 0).repeat(k, 1)
def iceblock(N, t):   # 말을 가둔 얼음덩이: 테두리와 반짝임만 그리고 속은 CSS로 옅게
    x, y = grid(N); im = blank(N); e = 1 / 16; b = (x > e) & (x < 1 - e) & (y > e) & (y < 1 - e); put(im, b & ((x < e * 2) | (y < e * 2)), 'ffffff'); put(im, b & ((x > 1 - e * 2) | (y > 1 - e * 2)), '4f8de8')
    c = ~b & ~(((x < e) | (x > 1 - e)) & ((y < e) | (y > 1 - e))); put(im, c, '2a4f9a'); s = x + y; return put(im, b & (((s > .5) & (s < .58)) | ((s > .66) & (s < .7))) & (x < .5) & (y < .5), 'ffffff')
T = dict(gust=(gust, 2), tornado=(tornado, 2), iceblock=(iceblock, 1), fire=(fire, 2), levi=(wave(3, '2a4f9a', '9fe3ff'), 4), kraken=(wave(2, '123c7a', '4f8de8'), 4), void=(void, 1), crack=(crack, 1), belt=(belt, 4), portal0=(portal('4fc3ff'), 4), portal1=(portal('b48cf0'), 4), portal2=(portal('7be08c'), 4), portal3=(portal('ff9f5f'), 4), meteor=(meteor, 2), banana=(banana, 1))
def warm(im): c = im[..., :3].astype(float); l = (c @ np.array([.3, .55, .15]))[..., None]; im = im.copy(); im[..., :3] = np.clip((c + (l - c) * .15) * np.array([1, .98, .93]), 0, 255); return im
def strip(k, N): f, n = T[k]; a = np.concatenate([f(N, t) for t in range(n)], 1); return warm(a) if N > 16 else a
def uri(a):   # 뚫린 곳이 있을 때만 0번 색을 투명으로
    px = np.where(a[..., 3:] > 0, a, 0).reshape(-1, 4); keys, inv = np.unique(px, axis=0, return_inverse=True); q = Image.fromarray(inv.reshape(a.shape[:2]).astype(np.uint8), 'P'); q.putpalette([int(x) for k in keys for x in k[:3]]); b = io.BytesIO(); q.save(b, 'PNG', optimize=True, **({'transparency': 0} if keys[0][3] == 0 else {})); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
if __name__ == '__main__':
    if '--preview' in sys.argv:
        o = Image.new('RGB', (1240, len(T) // 2 * 134 + 4), (30, 25, 20))
        for i, k in enumerate(T):
            for j, N in enumerate((16, 32)):
                for t in range(min(T[k][1], 2)): c = Image.fromarray(strip(k, N)[:, t * N:(t + 1) * N]).resize((128, 128), 0); q = Image.new('RGB', (128, 128), (168, 150, 111) if t == 0 else (125, 107, 78)); q.paste(c, (0, 0), c); o.paste(q, ((i % 2) * 620 + j * 270 + t * 132, i // 2 * 134))
        o.save(sys.argv[sys.argv.index('--preview') + 1])
    else:
        d = {k: [T[k][1], uri(strip(k, 16)), uri(strip(k, 32))] for k in T}; js = 'const FLOOR_ART = ' + json.dumps(d, separators=(',', ':')) + '; // tools/floor_art.py'; F = os.path.join(ROOT, 'index.html'); s = open(F, encoding='utf-8').read(); s, n = re.subn(r'^const FLOOR_ART = \{.*$', lambda m: js, s, flags=re.M); assert n == 1; open(F, 'w', encoding='utf-8').write(s); print('FLOOR_ART', len(d), len(js) // 1024, 'KB')
