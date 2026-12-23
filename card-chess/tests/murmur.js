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
  const snd = await p.evaluate(async () => { const res = {}; for (const n of ['more', 'murmur', 'say', 'scream']) { SFX.ctx = new OfflineAudioContext(2, 44100 * 4, 44100); SEALSND.play(n); const o = await SFX.ctx.startRendering(); let k = 0; for (const v of o.getChannelData(0)) k = Math.max(k, Math.abs(v)); res[n] = +k.toFixed(3); } return res; });
  const ok = r.one === '' && r.two === 'more' && r.sub && /^murmur(,murmur)+$/.test(r.hold) && r.again === 'more' && r.oppOne === '' && /murmur/.test(r.meOne) && !/more/.test(r.meOne) && snd.more > .02 && snd.murmur > .005 && snd.scream < 1 && snd.more < snd.scream && !errs.length;
  console.log(JSON.stringify(r), JSON.stringify(snd), errs); console.log(ok ? 'murmur ok' : 'murmur FAIL'); await b.close(); process.exit(ok ? 0 : 1);
})();
