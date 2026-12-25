#!/usr/bin/env python3
"""index.html에 쓰인 글자만 골라 갈무리 도트 글꼴을 잘라내고, 파일 안에 base64로 넣습니다.

글자를 새로 추가했거나 문구를 바꿨다면 다시 실행하세요:
    pip install fonttools brotli
    python3 card-chess/tools/embed_fonts.py

글꼴: 갈무리(Galmuri) 2.40.3, SIL Open Font License 1.1 (card-chess/fonts/OFL-Galmuri.md)
"""
import base64, io, os, re, sys, urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, '..', 'index.html')
CACHE = os.path.join(HERE, '.font-cache')
VERSION = '2.40.3'
FACES = [('Galmuri11', 'Galmuri11.woff2'), ('Galmuri11 Bold', 'Galmuri11-Bold.woff2')]
BLOCK = re.compile(r'(<style id="font-embed">)(.*?)(</style>)', re.S)


def fetch(name):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        url = f'https://cdn.jsdelivr.net/npm/galmuri@{VERSION}/dist/{name}'
        print('download', url)
        with urllib.request.urlopen(url) as r, open(path, 'wb') as f:
            f.write(r.read())
    return path


def main():
    html = open(HTML, encoding='utf-8').read()
    text = BLOCK.sub(r'\1\3', html)
    chars = set(text) | {chr(c) for c in range(32, 127)}
    chars |= {bytes([a, b]).decode('euc-kr') for a in range(0xB0, 0xC9) for b in range(0xA1, 0xFF)}  # 닉네임에 쓸 수 있게 자주 쓰는 한글 2350자
    chars = {c for c in chars if ord(c) >= 32}
    rules = []
    for family, file in FACES:
        font = TTFont(fetch(file))
        opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']
        sub = subset.Subsetter(opts); sub.populate(text=''.join(sorted(chars))); sub.subset(font)
        buf = io.BytesIO(); font.flavor = 'woff2'; font.save(buf)
        data = base64.b64encode(buf.getvalue()).decode()
        print(f'{family}: {len(buf.getvalue()) // 1024} KB')
        rules.append(f'@font-face{{font-family:"{family}";src:url(data:font/woff2;base64,{data}) format("woff2");font-display:swap}}')
    out, n = BLOCK.subn(lambda m: m.group(1) + ''.join(rules) + m.group(3), html)
    if n != 1:
        sys.exit('font-embed 블록을 찾지 못했어요')
    open(HTML, 'w', encoding='utf-8').write(out)


if __name__ == '__main__':
    main()
