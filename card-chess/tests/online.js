// 온라인 회귀 테스트: 업데이트마다 돌립니다.  node suite.js [html]
const { chromium } = require('playwright'); const B = require('./broker.js'); const fs = require('fs');
const LIB = fs.readFileSync(require.resolve('mqtt').replace(/dist.*|build.*/, '') + 'dist/mqtt.min.js', 'utf8');
const HTML = 'file://' + (process.argv[2] || require('path').resolve(__dirname, '../index.html'));
const U = p => 'ws://127.0.0.1:' + p + '/mqtt';
const sleep = ms => new Promise(r => setTimeout(r, ms));
let fails = 0;
page.n = 10;
async function page(br, ports) {
  const p = await (await br.newContext()).newPage();
  p.on('pageerror', e => { console.log('   PAGEERR', e.stack.split('\n').slice(0,4).join(' | ')); });
  await p.route('https://unpkg.com/**', r => r.fulfill({ body: LIB, contentType: 'application/javascript' }));
  await p.addInitScript(([b, n]) => { window.CC_BROKERS = b; try { if (!localStorage.getItem('check-and-card-names')) localStorage.setItem('check-and-card-names', JSON.stringify({ me: '<i>' + n, pal: '' })); } catch (e) {} }, [ports.map(U), ++page.n]);
  p.on('console', m => { if (m.text().startsWith('BADSPR')) console.log('   ', m.text()); });
  await p.goto(HTML);
  await p.evaluate(() => { const o = spriteOf; window.spriteOf = function (t, w) { if (!SPRITES[t] && !ICONS[t] && t !== 'giant') console.log('BADSPR ' + t + ' ' + new Error().stack.split('\n').slice(2, 6).join(' | ')); return o(t, w); }; });
  return p;
}
const wait = (p, fn, arg, ms) => p.waitForFunction(fn, arg, { timeout: ms || 8000 }).then(() => true, () => false);
async function play(A, J, n, label) {
  // n plies alternating; each must show up on the other side within 3s
  for (let i = 0; i < n; i++) {
    const [me, other] = i % 2 ? [J, A] : [A, J];
    const ply = await me.evaluate(() => G.ply);
    const moved = await me.evaluate(() => { if (!myTurn() || G.over) return false; const m = LEGAL.find(m => !m.card && !m.promo) || LEGAL[0]; if (!m) return false; doMove(m); return true; });
    if (!moved) return 'not my turn at ply ' + ply;
    const t0 = Date.now();
    if (!(await wait(other, p => G.ply > p, ply, 3000))) return 'ply ' + (ply + 1) + ' did not arrive (' + label + ')';
    const dt = Date.now() - t0; if (dt > 2500) return 'ply ' + (ply + 1) + ' slow ' + dt + 'ms';
  }
  return 'ok';
}
async function scenario(name, hostP, joinP, opt = {}) {
  const br = await chromium.launch(); const res = [];
  try {
    const A = await page(br, hostP), J = await page(br, joinP);
    let t0 = Date.now();
    await A.evaluate(() => { showOnline(); netCreate(); });
    if (!(await wait(A, () => NET && NET.code, null, 15000))) throw new Error('create failed: ' + await A.evaluate(() => ($('#netErr') || {}).textContent));
    res.push('create ' + (Date.now() - t0) + 'ms');
    const code = await A.evaluate(() => NET.code);
    if (opt.afterCreate) await opt.afterCreate();
    t0 = Date.now();
    await J.evaluate(c => { showOnline(); netJoin(c); }, code);
    if (!(await wait(J, () => NET && NET.code, null, 15000))) throw new Error('join failed: ' + await J.evaluate(() => ($('#netErr') || {}).textContent));
    res.push('join ' + (Date.now() - t0) + 'ms');
    if (!(await wait(A, () => NET.started, null, 6000))) throw new Error('host never saw the joiner');
    let r = await play(A, J, 6, 'start'); if (r !== 'ok') throw new Error(r); res.push('6 moves ok');
    // emote
    await J.evaluate(() => sendX('emo', { e: Object.keys(EMOTES)[0] }));
    if (!(await wait(A, () => !!document.querySelector('.emote, .emo, [class*=emote]'), null, 3000))) res.push('emote?');
    if (opt.mid) { await opt.mid(A, J); r = await play(A, J, 4, 'after ' + opt.midName); if (r !== 'ok') throw new Error(r); res.push('after ' + opt.midName + ' ok'); }
    // background/foreground (visibility) on joiner
    await J.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
    r = await play(A, J, 2, 'after visibility'); if (r !== 'ok') throw new Error(r);
    if (opt.noReload) { console.log('PASS', name.padEnd(36), res.join(', ')); await br.close(); return; }
    // reload joiner: saved room re-entry
    await J.reload(); await J.evaluate(() => { const o = spriteOf; window.spriteOf = function (t, w) { if (!SPRITES[t] && !ICONS[t] && t !== 'giant') console.log('BADSPR ' + t + ' ' + new Error().stack.split('\n').slice(2, 6).join(' | ')); return o(t, w); }; }); await J.evaluate(() => { const s = savedRoom(); if (s && s.code && !NET) netJoin(s.code, s.seat); });
    if (!(await wait(J, () => NET && NET.started, null, 15000))) throw new Error('rejoin after reload failed');
    r = await play(A, J, 2, 'after reload'); if (r !== 'ok') throw new Error(r); res.push('reload ok');
    if (name.startsWith('2 live')) { // 죽음의 공책과 구미호: 두 화면이 같은 결과를 보고, 비밀은 상대 화면에 안 나옴
      const aT = await A.evaluate(() => myTurn()), [me, ot] = aT ? [A, J] : [J, A], quiet = p => p.evaluate(() => { G.slot = null; G.hands.w = []; G.hands.b = []; G.cardUsed = false; ui.fxUntil = 0; });
      await quiet(me); await me.evaluate(() => { G.hands[G.turn] = ['deathnote']; evaluate(); if (!useCard(0, [])) throw new Error('note refused'); const k = noteKinds(G); noteDo([k[0]]); doMove(LEGAL.find(m => !m.caps.length && !m.promo)); });
      if (!(await wait(ot, () => myTurn() && noteTask(G) === 'guard', null, 8000))) throw new Error('note did not arrive');
      const w = await ot.evaluate(() => G.note.w); await ot.evaluate(() => { ui.noteOpen = noteKey(); render(); const w = G.note.w; noteDo(G.note.opts.filter(t => t !== w).slice(0, noteGuards(G.note))); });
      for (const p of [me, ot]) if (!(await wait(p, () => G.note && G.note.log.length === 1 && !G.note.w && !ui.cine, null, 14000))) throw new Error('note page not resolved');
      const nb = await Promise.all([me, ot].map(p => p.evaluate(() => JSON.stringify(G.board)))); if (nb[0] !== nb[1]) throw new Error('note boards differ');
      await quiet(ot); await ot.evaluate(() => { delete G.note; const me = G.turn, c = allSquares(s => foxHost(G, s, me)).slice(0, 4); G.hands[me] = ['fox']; evaluate(); if (!useCard(0, c)) throw new Error('fox refused ' + CARDS.fox.canUse(G, me)); doMove(LEGAL.find(m => !m.caps.length && !m.promo)); });
      if (!(await wait(me, () => G.fox && document.querySelectorAll('#board .foxeye').length === 4, null, 8000))) throw new Error('fox eyes missing');
      if (await me.evaluate(() => /🦊/.test(boardEl.innerHTML))) throw new Error('fox leaked');
      await me.evaluate(() => { delete G.fox; delete G.note; G.slot = null; evaluate(); render(); doMove(LEGAL.find(m => !m.caps.length && !m.promo) || LEGAL[0]); }); if (!(await wait(ot, () => myTurn() && !G.fox, null, 8000))) throw new Error('after fox sync');
      res.push('note+fox ok (' + w + ')');
    }
    if (name.startsWith('2 live')) { // 빙하기: 진짜 포인터로 당겨 쏘고, 상대 화면도 같은 재생·같은 판이 됩니다
      const aT = await A.evaluate(() => myTurn()), [me, ot] = aT ? [A, J] : [J, A];
      for (const p of [me, ot]) await p.evaluate(() => { const o = iceShotFx; window.ICEN = 0; window.iceShotFx = (f, r) => { window.ICEN++; const m = iceSim(f.b, f.k, f.v[0], f.v[1], f.hop); window.ICEH = JSON.stringify([m.t, m.hits.length, m.falls, m.b.map(q => [q.x, q.y])]); return o(f, r); }; });
      await me.evaluate(() => { G.ice = { by: G.turn, left: 2 }; G.slot = null; evaluate(); render(); });
      for (const [p, q, n] of [[me, ot, 1], [ot, me, 2]]) {
        if (!(await wait(p, () => iceReady(), null, 12000))) throw new Error('ice turn not ready ' + n);
        const g = await p.evaluate(() => { const c = allSquares(s => iceCan(G, s) && 'RNBQ'.includes(pieceAt(G, s).type)), s = c[0] || allSquares(s => iceCan(G, s))[0], d = iceDirs(pieceAt(G, s))[0], b = boardEl.getBoundingClientRect(), z = b.width / 8, [x, y] = iceXY(s[1] + .5, s[0] + .5), k = flipped() ? -1 : 1, l = Math.hypot(d[0], d[1]); return { x: b.left + x * z, y: b.top + y * z, dx: -k * d[0] / l * z * 2.2, dy: -k * d[1] / l * z * 2.2, d, ply: G.ply }; });
        await p.mouse.move(g.x, g.y); await p.mouse.down(); await p.mouse.move(g.x + g.dx, g.y + g.dy, { steps: 3 });
        const dir = await p.evaluate(() => JSON.stringify(ui.ice && ui.ice.dir)); if (dir !== JSON.stringify(g.d)) throw new Error('ice aim ' + dir + ' wanted ' + JSON.stringify(g.d));
        await p.mouse.up();
        for (const w of [p, q]) if (!(await wait(w, n => window.ICEN === n && !ui.icePlay, n, 12000))) throw new Error('ice shot not replayed ' + n);
        const [x, y] = await Promise.all([p, q].map(w => w.evaluate(() => JSON.stringify(G.board) + window.ICEH))); if (x !== y) throw new Error('ice boards differ');
      }
      if (await me.evaluate(() => !!G.ice || !myTurn())) throw new Error('ice did not thaw'); res.push('ice ok');
    }
    if (name.startsWith('2 live')) { // 러시안 룰렛: 번갈아 버튼을 누르고, 양쪽 화면에 컷신과 결과가 뜹니다
      const aT = await A.evaluate(() => myTurn()), [me, ot] = aT ? [A, J] : [J, A];
      for (const p of [me, ot]) await p.evaluate(() => { const o = rouletteFx; window.SAWRL = 0; window.rouletteFx = f => { if (!ui.cine) window.SAWRL++; return o(f); }; });
      await me.evaluate(() => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][4] = mk(G, 'w', 'K', { moved: true }); G.board[0][4] = mk(G, 'b', 'K', { moved: true }); G.slot = null; G.roulette = { by: G.turn, bullet: 1, pull: 0 }; evaluate(); render(); pullTrigger(); });
      if (!(await wait(ot, () => window.SAWRL === 1 && !ui.cine && myTurn() && document.querySelector('#slotCall.gun'), null, 15000))) throw new Error('roulette button not shown to opponent');
      await ot.evaluate(() => document.querySelector('#slotCall.gun').click());
      for (const p of [me, ot]) if (!(await wait(p, () => window.SAWRL === 2 && G.over && /룰렛/.test(G.over.reason) && document.querySelector('.over-net'), null, 15000))) throw new Error('roulette result missing');
      res.push('roulette ok');
      const nm = await Promise.all([me, ot].map(p => p.evaluate(() => ({ mine: NAMES.me, seen: rawName(opp(NET.me)), html: document.querySelector('.tally').innerHTML, row: Object.values(SCORE.rows).pop(), n: SCORE.done.length, win: G.over.winner === NET.me }))));
      if (!nm[0].mine || nm[0].mine === nm[1].mine || nm[0].seen !== nm[1].mine || nm[1].seen !== nm[0].mine) throw new Error('names not exchanged ' + JSON.stringify(nm));
      if (nm.some(x => /<i>\d/.test(x.html))) throw new Error('name not escaped');
      if (nm.some(x => x.row[x.win ? 0 : 1] < 1) || nm[0].row[0] !== nm[1].row[1] || nm[0].row[1] !== nm[1].row[0]) throw new Error('score mismatch ' + JSON.stringify(nm));
      res.push('names+score ok');
    } else if (name.startsWith('host A+B')) { // 회오리: 무작위로 날아간 자리까지 양쪽 판이 같아야 합니다
      for (let k = 0; k < 4; k++) { const aT = await A.evaluate(() => myTurn()), [me, ot] = aT ? [A, J] : [J, A];
        await ot.evaluate(() => { if (!window.GALE) { const o = galePlay; window.GALE = 1; window.galePlay = f => { window.GALE++; return o(f); }; } window.G0 = window.GALE; });
        const ply = await me.evaluate(k => { G.slot = null; if (!k) { const e = allSquares(s => CARDS.tornado.steps[0].ok(G, [], s))[0]; CARDS.tornado.apply(G, [e], G.turn); G.tornado.born = -1; } evaluate(); const p = G.ply; doMove(LEGAL[0]); return p; }, k);
        if (!(await wait(ot, p => G.ply > p && window.GALE > window.G0, ply, 8000))) throw new Error('gale not replayed');
        const [x, y] = await Promise.all([me, ot].map(w => w.evaluate(() => JSON.stringify([G.board, G.tornado])))); if (x !== y) throw new Error('gale boards differ'); }
      res.push('gale ok');
    } else { // 이름 없는 것: 한쪽이 세 조각을 모으면 상대 화면에도 연출과 패배가 뜹니다
      const aT = await A.evaluate(() => myTurn()), [me, ot] = aT ? [A, J] : [J, A];
      await ot.evaluate(() => { const o = sealCine; window.sealCine = b => { window.SAWSEAL = 1; return o(b); }; });
      await me.evaluate(() => { const c = NET.me; G.hands[c] = ['sealhorn', 'sealheart']; G.slot = { col: c, cards: ['sealclaw', 'dud', 'guard'], ply: G.ply, id: G.nid++ }; pickSlot(0); });
      if (!(await wait(ot, () => G.over && G.over.seal && G.over.winner !== NET.me && window.SAWSEAL && document.querySelector('.over-net'), null, 34000))) throw new Error('seal win not shown to opponent ' + await ot.evaluate(() => JSON.stringify([G.over, window.SAWSEAL])));
      res.push('seal win ok');
    }
    console.log('PASS', name.padEnd(36), res.join(', '));
  } catch (e) { fails++; console.log('FAIL', name.padEnd(36), res.join(', '), '→', e.message); }
  await br.close();
}
(async () => {
  const a = await B.live(19001), b = await B.live(19002), d = await B.dead(19003);
  const sa = await B.slow(19011, 19001, 2500), sb = await B.slow(19012, 19002, 2500);
  if (process.env.ONLY) { await scenario('host A only, join A+B', [19001], [19001, 19002]); process.exit(0); }
  if (!process.env.FIND) {
  await scenario('2 live + 1 dead', [19001, 19002, 19003], [19001, 19002, 19003]);
  await scenario('host fast A/slow B, join slow A/fast B', [19001, 19012], [19011, 19002]);
  await scenario('host A only, join A+B', [19001], [19001, 19002]);
  await scenario('host A+B, join B only', [19001, 19002], [19002]);
  await scenario('drop host connection mid-game', [19011, 19002], [19011, 19002], { midName: 'drop', mid: async () => { sa.drop(); await sleep(500); } });
  // 참가자가 방을 빠른 서버 A에서 먼저 찾고, 느린 서버 B에서는 늦게 찾은 뒤 A로 가는 길이 끊기는 경우:
  // B의 실시간 구독이 살아 있어야 합니다(예전에는 늦게 끝난 방 찾기가 B 구독을 지워 버렸음).
  const ja = await B.lag(19021, 19001, 0), jb = await B.lag(19022, 19002, 400);
  await scenario('join finds on A, A path dies, B must carry', [19001, 19002], [19021, 19022], { noReload: true, midName: 'cut A', mid: async (A, J) => { await sleep(2500); console.log('   J relays before cut', await J.evaluate(() => JSON.stringify(mqLive().map(m => [m.url.slice(-10), m.client.connected])))); ja.cut(); await sleep(300); } });
  }
  // 방 찾기: "방을 찾지 못했어요"가 잘못 뜨던 경우들
  const find = async (name, hostP, joinP, opt = {}) => {
    const br = await chromium.launch();
    try {
      const A = await page(br, hostP), J = await page(br, joinP);
      await A.evaluate(() => { showOnline(); netCreate(); }); if (!(await wait(A, () => NET && NET.code, null, 15000))) throw new Error('create failed');
      const code = await A.evaluate(() => NET.code); if (opt.after) await opt.after();
      const t0 = Date.now(); await J.evaluate(([c, two]) => { window.TOASTS = []; const o = toast; window.toast = m => { window.TOASTS.push(m); return o(m); }; showOnline(); netJoin(c); if (two) setTimeout(() => netJoin(c), 5); }, [code, opt.two]);
      if (!(await wait(J, () => NET && NET.code, null, 26000))) throw new Error('join failed: ' + await J.evaluate(() => ($('#netErr') || {}).textContent));
      const ms = Date.now() - t0; if (!(await wait(A, () => NET.started, null, 6000))) throw new Error('host never saw the joiner');
      if (opt.two) { await sleep(7500); if (await J.evaluate(() => TOASTS.some(t => /찾지 못/.test(t)))) throw new Error('false not-found after double tap'); }
      const r = await play(A, J, 4, 'find'); if (r !== 'ok') throw new Error(r); console.log('PASS', name.padEnd(36), 'join ' + ms + 'ms');
    } catch (e) { fails++; console.log('FAIL', name.padEnd(36), '→', e.message); } await br.close();
  };
  await B.forgetful(19031); await B.slow(19032, 19002, 6600);
  await Promise.all([
    find('relay forgets rooms', [19031], [19031]),
    find('room only on joiner\'s slow relay', [19002], [19001, 19032]),
    find('host relay recovers later', [19001, 19033], [19033], { after: async () => { await sleep(9000); await B.live(19033); } }),
    find('double tap on join', [19001, 19002], [19001, 19002], { two: true }),
  ]);
  console.log(fails ? fails + ' FAILED' : 'ALL PASS');
  process.exit(fails ? 1 : 0);
})();
