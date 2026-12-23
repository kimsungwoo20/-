// 여러 창 크기에서 게임 화면이 스크롤되지 않고, 판과 이름표가 창 안에 다 들어오는지 확인
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), bad = [];
  for (const [w, h] of [[1280, 720], [1366, 625], [1536, 730], [1920, 950], [1024, 600], [390, 760], [360, 640], [844, 390]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } }); await p.goto('file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'index.html')));
    const m = await p.evaluate(async () => {
      newGame(); enterGame(); G.hands.w = ['sealhorn', 'sealheart', 'trojan'].filter(i => CARDS[i]); for (let i = 0; i < 40; i++) addLog('w', '기록 ' + i); render(); fitBoard(); await new Promise(r => setTimeout(r, 250)); document.querySelector('#hand .card')?.click(); await new Promise(r => setTimeout(r, 250));
      const d = document.scrollingElement; scrollTo(0, 500); const r = q => document.querySelector(q).getBoundingClientRect(), B = r('#board');
      return { y: scrollY, over: getComputedStyle(document.body).overflowY, top: Math.round(r('#barTop').top), bottom: Math.round(r('#barBottom').bottom), board: Math.round(B.width), sq: Math.abs(B.width - B.height) < 3 };
    });
    await p.mouse.move(w / 2, h / 2); await p.mouse.wheel(0, 400); await p.waitForTimeout(150); const y = await p.evaluate(() => scrollY);
    const ok = !y && !m.y && m.over === 'hidden' && m.top >= 0 && m.bottom <= h && m.board >= 150 && m.sq; if (!ok) bad.push([w, h]); console.log(w + 'x' + h, ok ? 'ok' : 'FAIL', JSON.stringify(m));
    if (process.env.SHOT && (w === 1280 || w === 1366)) await p.screenshot({ path: process.env.SHOT + '/lay' + w + '.png' }); await p.close();
  }
  await b.close(); console.log(bad.length ? 'layout FAIL' : 'layout ok'); process.exit(bad.length ? 1 : 0);
})();
