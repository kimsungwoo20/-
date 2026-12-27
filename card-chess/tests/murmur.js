// 이름 없는 것의 속삭임: 언제, 누구에게 들리는지 확인
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, '..', 'index.html'));
  const r = await p.evaluate(() => {
    const heard = [], op = SFX.play, st = window.setTimeout, rd = Math.random; SFX.play = n => { if (/^seal/.test(n)) heard.push(n.slice(4)); }; window.setTimeout = (f, t) => (t >= 1500 && t < 2600 ? (f(), 0) : st(f, t));
    const take = () => heard.splice(0).join(), out = {}, turns = n => { for (let i = 0; i < n; i++) { G.turns[G.turn]++; ui.revealed = true; sealMurmur(); } };
    newGame(); enterGame(); render(); Math.random = () => 0; G.turn = 'w'; take();
    G.hands.w = ['sealhorn']; sealMurmur(); turns(8); out.one = take();                 // 한 기기, 1개: 상대가 눈치채면 안 되므로 조용
    G.hands.w.push('sealclaw'); sealMurmur(); sealMurmur(); out.two = take(); out.sub = !!document.querySelector('.sealsub'); turns(8); out.hold = take();
    G.hands.w = []; sealMurmur(); G.hands.w = ['sealhorn', 'sealheart']; sealMurmur(); out.again = take();
    G.hands.w = []; NET = { me: 'b' }; sealMurmur(); take(); G.hands.w = ['sealhorn']; turns(8); out.oppOne = take(); // 온라인: 상대가 1개 든 건 내게 안 들림
    G.hands.b = ['sealheart']; G.turn = 'b'; turns(8); out.meOne = take(); NET = null; Math.random = rd; window.setTimeout = st; SFX.play = op; return out;
  });
  // 실제 합성도 오류 없이 도는지
  const snd = await p.evaluate(async () => { const res = {}; for (const n of ['more', 'murmur', 'part', 'slam', 'chomp']) { SFX.ctx = new OfflineAudioContext(2, 44100 * 4, 44100); SEALSND.play(n); const o = await SFX.ctx.startRendering(); let k = 0; for (const v of o.getChannelData(0)) k = Math.max(k, Math.abs(v)); res[n] = +k.toFixed(3); } return res; });
  const leg = await p.evaluate(async () => { const res = {}; for (const n of ['wing', 'land', 'droar', 'deep', 'sky', 'rain', 'slam', 'volc', 'lava', 'slow', 'fall', 'pact', 'grim', 'bell', 'reap', 'drag2']) { SFX.ctx = new OfflineAudioContext(2, 44100 * 3, 44100); SEALSND.play(n); const o = await SFX.ctx.startRendering(); let k = 0; for (const h of [0, 1]) for (const v of o.getChannelData(h)) k = Math.max(k, Math.abs(v)); res[n] = +k.toFixed(2); } return res; });
  // 끝나는 장면: 결과 창이 장면 뒤에 뜨고, 누르면 건너뛰고, 진 킹이 쓰러져 있어야 함
  const fin = await p.evaluate(async () => { const zz = t => new Promise(f => setTimeout(f, t)), hid = () => document.querySelector('#overlay').hidden, go = () => { newGame(); enterGame(); G.slot = null; ui.revealed = true; render(); G.over = { winner: 'w', reason: '흑 기권' }; fx(G, 'win', null); render(); }, o = {}; SFX.ctx = null; ui.fxUntil = 0;
    go(); o.wait = hid(); await zz(900); o.play = !!ui.mate && hid(); document.dispatchEvent(new Event('pointerdown')); await zz(50); o.skip = !ui.mate && !hid(); o.fell = document.querySelectorAll('.pc.felled').length === 1; ui.fxUntil = 0; go(); await zz(4300); o.end = !ui.mate && !hid(); newGame(); render(); o.clean = !document.querySelector('.pc.felled'); return o; });
  // 봉인 해제: 상대 말이 전부 쓸려 나가고 내 말은 남고, 결과 창은 장면 뒤에. 누르면 건너뜀
  Object.assign(fin, await p.evaluate(async () => { const zz = t => new Promise(f => setTimeout(f, t)), o = {}, go = () => { newGame(); enterGame(); G.turns.w = 8; G.hands.w = ['sealhorn', 'sealheart']; G.slot = { col: 'w', cards: ['sealclaw', 'dud', 'guard'], ply: G.ply, id: G.nid++ }; ui.fxUntil = 0; pickSlot(0); }, seen = c => [...document.querySelectorAll('#board .pc.' + c)].filter(e => +getComputedStyle(e).opacity > .05).length;
    go(); await zz(400); o.sealPlays = !!ui.cine && document.querySelector('#overlay').hidden && !!document.querySelector('#sealcine canvas'); await zz(22200); o.sealSwept = !!ui.cine && seen('b') === 0 && seen('w') === 16; await zz(2800); o.sealEnds = !ui.cine && !document.querySelector('#sealcine') && !document.querySelector('#overlay').hidden && !!document.querySelector('.demon-win');
    go(); await zz(1600); document.querySelector('#sealcine').dispatchEvent(new Event('pointerdown')); await zz(80); o.sealSkips = !ui.cine && !document.querySelector('#overlay').hidden; newGame(); render(); o.sealClean = seen('b') === 16; return o; }));
  console.log(JSON.stringify(leg), JSON.stringify(fin)); errs.push(...Object.keys(leg).filter(k => !(leg[k] > .08 && leg[k] < 1)).map(k => '소리 크기 ' + k), ...Object.keys(fin).filter(k => !fin[k]).map(k => '끝 장면 ' + k));
  const ok = r.one === '' && r.two === 'more' && r.sub && /^murmur(,murmur)+$/.test(r.hold) && r.again === 'more' && r.oppOne === '' && /murmur/.test(r.meOne) && !/more/.test(r.meOne) && snd.more > .02 && snd.murmur > .005 && snd.part > .05 && snd.part < 1 && snd.chomp > .05 && snd.chomp < 1 && snd.slam < 1 && snd.more < snd.slam && !errs.length;
  console.log(JSON.stringify(r), JSON.stringify(snd), errs); console.log(ok ? 'murmur ok' : 'murmur FAIL'); await b.close(); process.exit(ok ? 0 : 1);
})();
