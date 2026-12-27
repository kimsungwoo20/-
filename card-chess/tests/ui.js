// 화면 정리 확인: 설정 창, 두 줄 상태(휴대폰에서 안 잘림), 카드 도감, 숨긴 봉인 조각, 그림에 안 가리는 카드 이름
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), bad = [], ok = (n, v, x) => { if (!v) bad.push(n + (x == null ? '' : ' ' + JSON.stringify(x))); };
  for (const [w, h] of [[360, 640], [390, 844], [1280, 800], [1180, 820], [820, 1180]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } }), t = w + ' '; p.on('pageerror', e => bad.push(t + e.message)); await p.goto('file://' + path.join(__dirname, '..', 'index.html')); await p.waitForTimeout(300);
    ok(t + '배경', await p.evaluate(async () => { const k = innerWidth > innerHeight ? 'w' : 'p', im = new Image(), z = new Image(); im.src = ROOM_ART[k]; z.src = ROOM_ART[k + 'z']; await im.decode(); await z.decode(); return document.querySelector('#room').dataset.k === k && im.width === (k === 'w' ? 480 : 270) && z.width === im.width && getComputedStyle(document.querySelector('#room')).backgroundImage.length > 9e4; }));
    await p.click('[data-menu=settings]'); const val = k => p.evaluate(k => document.querySelector('.setlist [data-v=' + k + '] b').textContent, k);
    for (const k of ['board', 'desk', 'art', 'sound', 'music']) { const a = await val(k); await p.click('.setlist [data-v=' + k + ']'); ok(t + k + ' 바뀜', a !== await val(k)); }
    ok(t + '메인에는 뒤집기 없음', !await p.$('.setlist [data-v=flip]')); await p.click('.setlist [data-v=names]'); await p.click('[data-act=closeNames]'); ok(t + '이름 뒤 설정', !!await p.$('.setlist')); await p.click('[data-act=closeModal]');
    await p.click('[data-menu=cards]'); const book = await p.evaluate(() => { const o = { hid: document.querySelectorAll('.bk .k-hidden').length, leak: /이름 없는|봉인/.test(document.querySelector('.book').textContent), n: 0, fit: true }; for (const k of [4, 3, 2, 1]) { showBook(k); o.n += document.querySelectorAll('.bk').length; const s = document.querySelector('.book'), r = s.getBoundingClientRect(); o.fit = o.fit && r.bottom <= innerHeight && s.scrollHeight <= s.clientHeight + 1 && document.querySelector('.bkgrid').clientHeight > 100; } o.all = CARD_ORDER.length; return o; });
    ok(t + '도감', book.hid === 3 && !book.leak && book.n === book.all && book.fit, book); await p.click('.bk:nth-child(3)'); ok(t + '도감 누르기', await p.evaluate(() => document.querySelector('#bkInfo h3').textContent.startsWith(CARDS[ui.book.id].name))); await p.click('[data-act=closeModal]');
    const st = await p.evaluate(async () => {
      newGame(); enterGame(); ui.revealed = true; G.slot = null; G.turns.w = G.turns.b = 5; G.hands.w = ['volcano', 'sealhorn', 'golem']; NAMES.me = '가나다라마바사아'; NAMES.pal = '자차카타파하거너'; render(); await new Promise(f => setTimeout(f, 200)); const out = { cut: [], over: [] };
      for (const c of document.querySelectorAll('#hand .card')) if (c.querySelector('.nm').getBoundingClientRect().top < c.querySelector('.art').getBoundingClientRect().bottom - 1) out.over.push(c.textContent);
      const look = n => { renderStatus(); const c = document.querySelector('#claimWin'); if (c) c.hidden = false; document.querySelectorAll('.st1,.st2').forEach(e => { if (e.scrollWidth > e.clientWidth + 1 && innerWidth <= 900) out.cut.push(n + ':' + e.textContent); }); };
      look('기본'); G.ply = 61; look('61수'); ui.stuck = true; look('막힘'); ui.stuck = false; G.cardUsed = true; look('카드 뒤'); G.cardUsed = false;
      NET = { me: 'w', code: 'AB12', link: true, started: true, t: MqT, seats: { w: 'a', b: 'b' }, names: { a: '가나다라마바사아', b: '자차카타파하거너' } }; look('온라인 나'); NET.me = 'b'; look('온라인 상대'); G.timeLimit = 30; look('시간 승리'); NET = null; G.timeLimit = 0;
      showBook(4); out.seen = document.querySelectorAll('.bk .k-hidden').length; ui.modal = false; showSettings(); out.flip = !!document.querySelector('.setlist [data-v=flip]'); return out;
    });
    ok(t + '상태줄', !st.cut.length, st.cut); ok(t + '카드 이름', !st.over.length, st.over); ok(t + '얻은 조각만 공개', st.seen === 2, st.seen); ok(t + '뒤집기', st.flip); // 탁자: 초와 물건이 판과 손패에 안 겹침, 초가 줄어듦, 끄기 / 기록: 고르고 쓰고 이긴 만큼
    const dk = await p.evaluate(() => {
      ui.modal = false; DESK.on = true; const o = { bad: [] }; G.ply = 2; render(); const Z = innerWidth >= 1100 ? 3 : 2, B = ['#board', '.side'].map(q => $(q).getBoundingClientRect());
      for (const s of DESK.spots) { const x = (s.X + 26) * Z; for (const b of B) if (x + 9 * Z > b.left && x - 9 * Z < b.right && (s.Y + 26) * Z > b.top && (s.Y + 26) * Z < b.bottom) o.bad.push(Math.round(x)); }
      o.n = DESK.spots.length; const y0 = o.n && DESK.spots[0].Y; G.ply = 62; render(); o.burn = !o.n || DESK.spots[0].Y > y0; DESK.on = false; render(); o.off = $('#desk').hidden; DESK.on = true;
      newGame(); STATS = { g: 0, c: {}, cur: null, done: [] }; const c = G.slot.cards.slice(); pickSlot(0); G.turns.w = 5; G.cardUsed = false; G.hands.w = ['sacrifice', 'dud'].filter(x => CARDS[x]).slice(0, 1).concat('volcano'); statUse('volcano', 'w'); G.over = { winner: 'w', reason: '' }; render(); render();
      o.st = STATS.g === 1 && STATS.c[c[0]][1] === 1 && c.every(id => STATS.c[id][0] >= 1) && STATS.c.volcano[2] === 1 && STATS.c.volcano[3] === 1 && STATS.c.volcano[4] === 0; showStats('win'); showStats('pass'); showStats('use'); o.rows = document.querySelectorAll('.stat .row').length; const s = document.querySelector('.stats').getBoundingClientRect(); o.fit = s.bottom <= innerHeight && s.right <= innerWidth; return o; });
    ok(t + '탁자', !dk.bad.length && dk.burn && dk.off && (w < 500 ? !dk.n : dk.n > 0), dk); ok(t + '카드 기록', dk.st && dk.rows === 1 && dk.fit, dk); await p.close();
  }
  await b.close(); console.log(bad.join('\n')); console.log(bad.length ? 'ui FAIL' : 'ui ok'); process.exit(bad.length ? 1 : 0);
})();
