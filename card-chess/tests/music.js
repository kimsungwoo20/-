// 배경음악: 악보, 상황별 세기, 멈춤과 이어짐, 음량을 확인
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, '..', 'index.html')); const wait = ms => p.waitForTimeout(ms);
  const bad = await p.evaluate(async () => {
    const o = [], ok = (n, v) => { if (!v) o.push(n); };
    ok('len', BGM.ch.length === 32 && BGM.mel.length === 32); BGM.mel.forEach((m, i) => { ok('bar ' + i, m.reduce((a, x) => a + +x[1], 0) === 8); m.forEach(([n]) => ok('note ' + i + n, n === 'r' || bgmNote(n) > 60)); });
    const SR = 24000; for (const lv of [0, 1, 2]) { const c = new OfflineAudioContext(1, SR * 42, SR), g = c.createGain(); g.gain.value = BGM.vol; g.connect(c.destination); const K = bgmKit(c, g); let t = .1; for (let i = 0; i < 16; i++) t += bgmBar(K, i, lv, t); const d = (await c.startRendering()).getChannelData(0); let pk = 0; for (const x of d) pk = Math.max(pk, Math.abs(x)); ok('peak ' + lv + ' ' + pk, pk > .1 && pk < .7); }
    return o;
  });
  const play = await p.evaluate(() => { window.BARS = []; const f = bgmBar; window.bgmBar = bgmBar = (K, i, lv, t) => { const d = f(K, i, lv, t); BARS.push([i, lv, t, d]); return d; }; return MUSIC.on; });
  const ok = (n, v) => { if (!v) bad.push(n); }; ok('on by default', play);
  await p.click('[data-menu=settings]'); await p.click('.setlist [data-v=music]'); await p.evaluate(() => { BARS.length = 0; }); await wait(1500); ok('off button', await p.evaluate(() => !MUSIC.on && !MUSIC.run && !BARS.length)); /* 끈 뒤 1.5초 동안 새로 연주한 마디가 없어야 함 */ await p.click('.setlist [data-v=music]'); await wait(700); ok('title plays', await p.evaluate(() => !!MUSIC.run && BARS.length > 0 && BARS[0][1] === 0)); await p.click('[data-act=closeModal]');
  const lv = await p.evaluate(() => { newGame(); enterGame(); const r = {}, clear = () => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][4] = mk(G, 'w', 'K'); G.board[0][3] = mk(G, 'b', 'K'); }; r.start = MUSIC.level(); clear(); G.board[6][0] = mk(G, 'w', 'P'); r.few = MUSIC.level(); G.board[0][0] = mk(G, 'w', 'R'); r.check = MUSIC.level(); clear(); r.kings = MUSIC.level(); newGame(); G.grim = { r: 4, c: 4, target: 'b', left: 9 }; r.grim = MUSIC.level(); G.grim = null; return r; });
  ok('levels ' + JSON.stringify(lv), JSON.stringify(lv) === '{"start":0,"few":1,"check":2,"kings":2,"grim":2}');
  await wait(5200); const gaps = await p.evaluate(() => BARS.slice(1).map((x, i) => +(x[2] - BARS[i][2] - BARS[i][3]).toFixed(3))); ok('gaps ' + gaps, gaps.length >= 2 && gaps.every(x => x === 0));
  const stop = async (n, on, off) => { await p.evaluate(on); await wait(300); ok(n + ' stops', await p.evaluate(() => !MUSIC.run)); await p.evaluate(off); await wait(300); ok(n + ' resumes', await p.evaluate(() => !!MUSIC.run)); };
  await stop('cutscene', 'ui.cine = {}', 'ui.cine = null'); await stop('mate', 'ui.mate = {}', 'ui.mate = null'); await stop('over', "G.over = { winner: 'w', reason: '' }", 'G.over = null');
  await p.evaluate(() => { SFX.on = false; }); await wait(250); ok('separate from effects', await p.evaluate(() => !!MUSIC.run));
  await p.evaluate(() => { localStorage.removeItem('check-and-card-music'); localStorage.setItem('check-and-card-sound', 'off'); }); await p.reload(); ok('silent device stays silent', await p.evaluate(() => !MUSIC.on));
  console.log(JSON.stringify({ bad, errs })); console.log(bad.length || errs.length ? 'music FAIL' : 'music ok'); await b.close(); process.exit(bad.length || errs.length ? 1 : 0);
})();
