"""칸에 깔리는 바닥 그림(불길·물·구멍·균열·벨트·게이트·과녁…)을 높낮이와 빛으로 계산해 도트로 찍고 index.html의 FLOOR_ART에 넣습니다.
python3 tools/floor_art.py [--preview 파일.png]    투박(c) = 16점, 정교(f) = 32점. 여러 장이면 가로로 이어 붙임"""
import base64, io, json, os, re, sys
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seal_sdf import BAYER
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
R = {k: [hx(c) for c in v.split()] for k, v in dict(fire='8e2730 d8433a ff5a1e ff8a2e ffd23f fff1a8', sea='123c7a 2a4f9a 2a4f9a 4f8de8 9fe3ff ffffff', deep='1d3358 123c7a 2a4f9a 2a4f9a 4f8de8 9fe3ff', pit='2a180d 3f2614 3f2614 6e4325 9a6236 d39a62', steel='3a3548 3a3548 6f7c93 6f7c93 a8b2c4 e3e8ef', gold='6e4325 c08a1e ffb02e ffd23f fff1a8 fff1a8',
    p0='123c7a 2a4f9a 4f8de8 4fc3ff 9fe3ff ffffff', p1='3a2a6a 5b3f9a 8a63d2 b48cf0 e0c8ff ffffff', p2='1f4a2c 2f7a35 4fae5a 7be08c b4ec8e ffffff', p3='6e2a14 a8481c e8752a ff9f5f ffd6a8 ffffff', stone='3a3548 6f7c93 6f7c93 a8b2c4 e3e8ef ffffff').items()}
def grid(N): g = (np.arange(N) + .5) / N; return np.meshgrid(g, g)
def vn(x, y, px, py, seed):   # 이어 붙는 값 잡음 (px, py 주기)
    rs = np.random.RandomState(seed).rand(py, px); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); g = lambda a, b: rs[b % py, a % px]
    return (g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy
def ink(N, ramp, l, a, dith=.5):   # 밝기 l(0~1) -> 6단 색, a = 불투명 여부
    b = BAYER[np.arange(N)[:, None] % 4, np.arange(N)[None] % 4]; k = np.clip(l * 5.2 + (b - .5) * dith + .4, 0, 5).astype(int); im = np.zeros((N, N, 4), np.uint8); im[..., :3] = np.array(R[ramp])[k]; im[..., 3] = 255 * a; return im
def over(a, b): m = b[..., 3:] > 0; return np.where(m, b, a)
def lit(h, N, z=.35):   # 높이 -> 왼쪽 위 빛
    p = np.pad(h, 1, 'edge'); gx = (p[1:-1, 2:] - p[1:-1, :-2]) * N / 2; gy = (p[2:, 1:-1] - p[:-2, 1:-1]) * N / 2; n = 1 / np.sqrt(gx * gx * z * z + gy * gy * z * z + 1); return np.clip((gx * .55 * z + gy * .6 * z + .62) * n, 0, 1)
def seg(x, y, a, b): ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return np.hypot(x - ax - dx * t, y - ay - dy * t)
def fire(N, t):
    x, y = grid(N); up = t / 4; n = .62 * vn(x * 4, (y + up) * 4, 4, 4, 3) + .38 * vn(x * 8, (y + up * 1) * 8, 8, 8, 5)
    char = np.hypot((x - .5) * .95, (y - .74) * 1.5) + (vn(x * 5, y * 5, 5, 5, 8) - .5) * .12; im = ink(N, 'pit', .2 + vn(x * 7, y * 7, 7, 7, 2) * .35, char < .4); f = np.full_like(x, -1.)
    for i, (cx, h, w) in enumerate(((.24, .5, .13), (.76, .56, .13), (.5, .84, .19))):   # 혓바닥 셋: 위로 갈수록 좁아지고 끝이 흔들림
        hh = h * (1 + .13 * np.sin(np.pi / 2 * (t + i * 1.4))); u = np.clip((.92 - y) / hh, 0, 1.2); mx = cx + .07 * u * u * np.sin(np.pi / 2 * (t + i) + u * 3.2); ww = w * np.sqrt(np.clip(1 - u, 0, 1)) * (.72 + .5 * u) + 1e-6; f = np.maximum(f, np.where((y < .95) & (u < 1), 1 - np.abs(x - mx) / ww - np.clip(y - .86, 0, 1) * 5, -1))
    return over(im, ink(N, 'fire', np.clip(f * (.55 + y * .55) + (n - .5) * .22 + .1, 0, 1), f > .04, .35))
def water(ramp, seed, foam):
    def g(N, t):
        x, y = grid(N); s = t / 4; h = np.sin(2 * np.pi * (y * 3 + .3 * np.sin(2 * np.pi * (x + s)) + .1 * np.sin(2 * np.pi * (2 * x - s)))) * .5 + .5; n = vn((x + s) * 4, y * 4, 4, 4, seed); l = .18 + h * .34 + n * .22; im = ink(N, ramp, l, np.ones_like(x, bool), .7)
        c = (h > (.93 if N > 16 else .88)) & (vn((x + s) * 6, y * 6, 6, 6, seed + 1) > foam); im[c, :3] = R[ramp][5 if foam < .55 else 4]; return im
    return g
def kraken(N, t):   # 어두운 바다 밑으로 빨판 달린 다리 그림자가 꿈틀댐
    im = water('deep', 21, .62)(N, t); x, y = grid(N); cx = .5 + .2 * np.sin(2 * np.pi * (y + t / 4)); d = np.abs(x - cx); w = .13; m = d < w; l = np.clip(.75 - (x - cx + w) / (2 * w) * .55, 0, 1); im = over(im, ink(N, 'p1', l * .55, m, .4))
    q = (np.abs(x - cx - .035) < .04) & (((y * 4 + t) % 1) < .5); im[q & m, :3] = R['p1'][4]; return im
def void(N, t):
    x, y = grid(N); e = lambda s, a: .055 + .05 * vn(a * 6, a * 0 + s, 6, 6, 11); l, r, tp, bt = e(0, y), 1 - e(1, y), e(2, x) + .02, 1 - e(3, x); ins = (x > l) & (x < r) & (y > tp) & (y < bt); im = ink(N, 'pit', np.full_like(x, .72) - (x + y) * .12, np.ones_like(x, bool))
    dep = np.clip((y - tp) / .34, 0, 1); wall = ins & (y - tp < .34); st = ((x * 5).astype(int) % 2) * .1; im = over(im, ink(N, 'pit', np.zeros_like(x) + .02 + .06 * vn(x * 4, y * 4, 4, 4, 5), ins, .2)); im = over(im, ink(N, 'pit', .56 - dep * .5 + st - .04, wall)); edge = ins & (y > bt - 1.5 / N); im[edge, :3] = R['pit'][4]; return im
CR = [((.5, .5), (.36, .3), (.4, .12), (.27, 0)), ((.5, .5), (.7, .4), (.8, .22), (1, .16)), ((.5, .5), (.62, .7), (.55, .86), (.66, 1)), ((.5, .5), (.3, .62), (.14, .58), (0, .7)), ((.7, .4), (.86, .52), (1, .5)), ((.62, .7), (.8, .8), (.9, 1)), ((.36, .3), (.18, .3), (.06, .16)), ((.3, .62), (.28, .8), (.16, .94))]
def crack(N, t):
    x, y = grid(N); d = np.min([seg(x, y, a, b) * (1 if i < 4 else 1.5) for i, c in enumerate(CR) for a, b in zip(c, c[1:])], 0); w = (.034 if N > 16 else .042) + .016 * t; im = np.zeros((N, N, 4), np.uint8); hi = np.roll(np.roll(d < w, 1, 0), 1, 1) & (d >= w); im[hi] = (*R['pit'][5], 255); im = over(im, ink(N, 'pit', np.clip(d / w, 0, 1) * .22, d < w, .2)); return im
def belt(N, t):
    x, y = grid(N); s = t / 4; rail = (y < .13) | (y > .87); k = ((x - s) * 2 + np.abs(y - .5) * 1.1) % 1; im = ink(N, 'steel', .2 + .12 * vn(x * 8, y * 8, 8, 8, 4) + .22 * (((x - s) * 4 % 1) < .16), np.ones_like(x, bool)); ch = (k < .24) & (np.abs(y - .5) < .27); im = over(im, ink(N, 'gold', .72 - np.abs(y - .5) * .9, ch)); im = over(im, ink(N, 'steel', np.where(y < .5, .85 - y * 4, .85 - (y - .87) * 5), rail)); b = rail & (np.abs((x * 2 % 1) - .5) < .1) & (np.abs(np.where(y < .5, y - .065, y - .935)) < .035); im[b, :3] = R['steel'][1]; return im
def portal(ramp):
    def g(N, t):
        x, y = grid(N); dx, dy = x - .5, y - .5; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); sw = np.cos(3 * a + 15 * r - t * np.pi / 2) * .5 + .5; im = ink(N, ramp, np.clip(.86 - r * 1.75 + sw * .38 - .12, 0, 1), r < .36, .5)
        ring = (r >= .34) & (r < .47); bl = np.abs(((a / (2 * np.pi) * 8) % 1) - .5) > .44; l = np.clip(.55 - (dx + dy) * .75, 0, 1); im = over(im, ink(N, 'stone', np.where(bl, .05, l), ring)); im[(r >= .47) & (r < .47 + 1.1 / N)] = (*R['stone'][0], 255); return im
    return g
def target(N, t):   # 운석이 떨어질 칸: 가운데를 비워 말이 보이게
    x, y = grid(N); dx, dy = np.abs(x - .5), np.abs(y - .5); m = np.maximum(dx, dy); im = np.zeros((N, N, 4), np.uint8); k = .49 - .035 * t; w = .075 if N > 16 else .07; br = (m < k) & (m > k - w) & (np.minimum(dx, dy) > .2); r = np.hypot(dx, dy); b = BAYER[np.arange(N)[:, None] % 4, np.arange(N)[None] % 4]
    glow = (m >= k - w - .16) & (b < (m - .24) * 2.2 + t * .08); im[glow] = (*R['fire'][1], 255); sh = np.roll(np.roll(br, 1, 0), 1, 1) & ~br; im[sh] = (*R['fire'][0], 255); im = over(im, ink(N, 'fire', np.clip(.72 - (x + y - 1) * .3 + t * .12, 0, 1), br)); return im
def banana(N, t):   # 가운데 꼭지에서 네 갈래로 벌어진 껍질
    x, y = grid(N); im = np.zeros((N, N, 4), np.uint8); L = [((.5, .36), (.3, .46), (.14, .7)), ((.5, .36), (.7, .46), (.88, .68)), ((.5, .36), (.42, .6), (.36, .88)), ((.5, .36), (.62, .6), (.7, .88))]
    def leg(p): return np.min([seg(x, y, a, b) - w for a, b, w in zip(p, p[1:], (.085, .065))], 0)
    d = [leg(p) for p in L]; al = np.min([*d, seg(x, y, (.5, .14), (.5, .36)) - .06], 0); im = over(im, ink(N, 'pit', np.zeros_like(x), al < 1.15 / N, 0))
    for q in d: im = over(im, ink(N, 'gold', np.clip(.72 - (x + y - 1.1) * .45 + (q + .03) * -4, .25, 1), q < 0, .3))
    im = over(im, ink(N, 'gold', np.clip(.9 - (x - .46) * 5, .3, 1), seg(x, y, (.5, .2), (.5, .36)) < .06)); im = over(im, ink(N, 'pit', np.full_like(x, .35), seg(x, y, (.5, .13), (.5, .17)) < .05)); return im
T = dict(fire=(fire, 4), levi=(water('sea', 7, .5), 4), kraken=(kraken, 4), void=(void, 1), crack=(crack, 2), belt=(belt, 4), portal0=(portal('p0'), 4), portal1=(portal('p1'), 4), portal2=(portal('p2'), 4), portal3=(portal('p3'), 4), meteor=(target, 2), banana=(banana, 1))
def warm(im): c = im[..., :3].astype(float); l = c @ np.array([.3, .55, .15]); hot = (c[..., 0] > 200) & (c[..., 2] < 180); k = np.where(hot, .08, .2)[..., None]; q = (c + (l[..., None] - c) * k) * np.where(hot[..., None], 1, np.array([1.02, .98, .9])); im = im.copy(); im[..., :3] = np.clip(q, 0, 255); return im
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
