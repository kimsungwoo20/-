// 이번 조정 확인: 구미호 숨김·움직임, 운명의 사슬 제약, 거신병, 아마겟돈
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../index.html'));
  const r = await p.evaluate(() => {
    const out = {}, clear = () => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][4] = mk(G, 'w', 'K', { moved: true }); G.board[0][4] = mk(G, 'b', 'K', { moved: true }); };
    { const F = {}, put = (r, c, col, ty) => (G.board[r][c] = mk(G, col, ty, { moved: true })), mv = (a, b) => LEGAL.find(m => sqEq(m.from, a) && sqEq(m.click, b)), ready = () => { G.slot = null; G.turns.w = G.turns.b = 5; G.cardUsed = false; ui.screen = 'game'; ui.revealed = true; NET = null; G.fx = []; G.events = []; };
      const setup = () => { newGame(); clear(); put(7, 0, 'w', 'R'); put(6, 0, 'w', 'P'); put(2, 2, 'b', 'N'); put(2, 6, 'b', 'P'); put(1, 7, 'b', 'P'); put(0, 7, 'b', 'R'); put(2, 3, 'b', 'Q'); put(5, 7, 'b', 'B'); ready(); evaluate(); G.hands.w = ['fox']; };
      const pick = [[2, 2], [2, 6], [1, 7], [0, 7]];
      // 숨기: 상대 화면과 기록에 진짜가 어디인지 안 샘
      setup(); const okUse = useCard(0, pick); F.used = okUse && G.fox.left === 2 && G.fox.ids.length === 4 && !/2,2/.test(JSON.stringify(G.fx)); NET = { me: 'b' }; const eyes = pick.map(s => pieceHTML(pieceAt(G, s))); NET = null; F.eyes = eyes.every(h => /foxeye/.test(h) && !/🦊/.test(h)); F.mine = /🦊/.test(pieceHTML(pieceAt(G, [2, 2]))) && !/🦊/.test(pieceHTML(pieceAt(G, [2, 6]))); F.log = !LOG.some(l => /c6|g6/.test(l.text) && /구미호/.test(l.text));
      // 가짜를 움직이면 눈빛이 꺼지고, 진짜를 움직이면 쫓겨남(말은 그대로 감)
      doMove(mv([6, 0], [5, 0])); doMove(mv([2, 6], [3, 6])); F.decoy = !!G.fox && G.fox.ids.length === 3 && G.fox.left === 1; doMove(mv([5, 0], [4, 0])); doMove(mv([2, 2], [4, 1])); F.found = !G.fox && pieceAt(G, [4, 1]).type === 'N';
      // 못 찾으면 사냥: 2칸 안의 퀸을 잡고 숨었던 말은 그대로. 킹과 먼 말은 안 됨
      setup(); useCard(0, pick); doMove(mv([6, 0], [5, 0])); doMove(mv([5, 7], [4, 6])); doMove(mv([5, 0], [4, 0])); doMove(mv([4, 6], [5, 7])); G.slot = null; ui.revealed = true; ui.cine = null; F.prey = foxReady(G, 'w') && PREY.some(s => sqEq(s, [2, 3])) && !PREY.some(s => pieceAt(G, s).type === 'K' || cheb(s, [2, 2]) > 2); onSquare(2, 3); F.hunt = !pieceAt(G, [2, 3]) && pieceAt(G, [2, 2]).color === 'b' && !G.fox && G.turn === 'w';
      // 근처에 먹이가 없으면 그냥 떠남 / 숨은 말이 잡히면 달아남
      setup(); G.board[2][3] = null; G.board[2][2] = null; put(4, 1, 'b', 'N'); evaluate(); useCard(0, [[4, 1], [2, 6], [1, 7], [0, 7]]); doMove(mv([6, 0], [5, 0])); doMove(mv([5, 7], [4, 6])); doMove(mv([5, 0], [4, 1])); F.eaten = !G.fox;
      setup(); G.board[2][3] = null; evaluate(); useCard(0, [[0, 7], [2, 6], [2, 2], [5, 7]]); G.board[1][7] = null; G.board[2][6] = null; F.few = CARDS.fox.canUse(G, 'w') !== true; out.fox = F; out.foxOk = Object.values(F).every(Boolean);
      // 죽음의 공책
      const N = {}, nset = () => { newGame(); ready(); G.turn = 'w'; evaluate(); G.hands.w = ['deathnote']; useCard(0, []); }, cnt = (c, ty) => noteOf(G, c, ty).length, any = () => { ui.cine = null; evaluate(); const m = LEGAL.find(m => pieceAt(G, m.from).type === 'P' && !m.caps.length); if (!m) throw new Error('no move ' + G.turn + G.ply + JSON.stringify(G.over)); doMove(m); };
      nset(); N.task = noteTask(G) === 'write' && noteKinds(G).length === 4; noteDo(['R']); N.secret = G.note.w === 'R' && !LOG.some(l => /룩/.test(l.text)); any(); G.slot = null; ui.revealed = true; N.guard = noteTask(G) === 'guard' && noteGuards(G.note) === 2 && G.turn === 'b'; NET = { me: 'b' }; ui.noteOpen = noteKey(); NET = null; noteSheet(); N.sheet = !/룩을 적|적음/.test($('#overlay').textContent); $('#overlay').hidden = true;
      noteDo(['Q', 'B']); N.kill = cnt('b', 'R') === 1 && cnt('w', 'R') === 2 && G.note.left === 2; ui.cine = null; any(); G.slot = null; ui.revealed = true; noteDo(['Q']); any(); G.slot = null; ui.revealed = true; noteDo(['Q', 'R']); N.back = cnt('w', 'Q') === 0 && cnt('b', 'Q') === 1; ui.cine = null; any(); ui.revealed = true; G.slot = null; N.three = noteKinds(G).length === 3 && noteTask(G) === 'write'; noteDo(['N']); any(); ui.revealed = true; N.one = noteGuards(G.note) === 1; noteDo(['B']); N.end = !G.note && cnt('b', 'N') === 1; ui.cine = null;
      nset(); any(); N.auto = !!G.note.w; any(); N.auto2 = G.note.left === 2 && G.note.log.length === 1; G.board[7][1] = G.board[7][6] = G.board[7][3] = null; any(); any(); N.burn = true; for (let k = 0; k < 4 && G.note; k++) any(); N.burn = !G.note; ui.cine = null; NET = null;
      out.note = N; out.noteOk = Object.values(N).every(Boolean); }
    // 운명의 사슬: 떨어진 두 말 안 됨, 붙은 두 말 됨, 퀸 안 됨, 에픽
    newGame(); clear(); G.board[2][2] = mk(G, 'b', 'R'); G.board[2][3] = mk(G, 'b', 'N'); G.board[5][5] = mk(G, 'b', 'B'); G.board[3][3] = mk(G, 'b', 'Q');
    // 거신병: 폰 2개로, 체력 5, 옆으로도
    // 거신병: 지고 있을 때만, 폰을 다 바치고 킹이 탐. 한 턴에 1씩 다치고, 무너지면 킹은 살아남음
    newGame(); const okG = CARDS.giant.canUse(G, 'w'); clear();
    const gPut = (s, o, t) => G.board[s[0]][s[1]] = mk(G, o, t); gPut([7, 4], 'w', 'K'); gPut([6, 4], 'w', 'P'); gPut([6, 0], 'w', 'P'); gPut([0, 4], 'b', 'K'); gPut([5, 2], 'b', 'N'); gPut([3, 4], 'b', 'R'); gPut([3, 0], 'b', 'Q');
    const okL = CARDS.giant.canUse(G, 'w'), spots = allSquares(s => CARDS.giant.steps[0].ok(G, [], s, 'w')).map(sqName).join(); G.turn = 'w'; G.slot = null; CARDS.giant.apply(G, [[6, 3]], 'w'); evaluate();
    const gMech = pieceAt(G, [6, 3]), g0 = { okG: okG === true, okL, spots, hp: gMech.hp, check: inCheck(G, 'w'), pawns: allSquares(s => isOwn(G, s, 'w', ['P'])).length, again: CARDS.giant.canUse(G, 'w') === true, moves: LEGAL.filter(m => m.kind === 'big').length, stomp: LEGAL.some(m => m.caps.some(c => sqEq(c, [5, 2]))) };
    damage(G, 7, 4, 'b'); damage(G, 6, 4, 'b'); g0.oneHit = gMech.hp; G.ply++; const sR = clone(G); damage(G, 6, 3, 'b'); const k9 = kingPos(G, 'w');
    out.giant = Object.assign(g0, { fell: !gMech.mech && !!k9 && !G.over, parts: allSquares(s => (pieceAt(G, s) || {}).type === 'gpart').length, crushed: !pieceAt(G, [5, 2]), safe: !inCheck(G, 'w') });
    G = sR; moveTo(G, [6, 3], [0, 0]); fixBig(G); out.giant.regrow = pieceAt(G, [0, 0]).mech === true && allSquares(s => (pieceAt(G, s) || {}).type === 'gpart').length === 3;
    const g9 = out.giant; out.giantOk = !g9.okG && g9.okL === true && g9.spots === 'd2,f2' && g9.hp === 2 && !g9.check && g9.pawns === 0 && !g9.again && g9.moves > 0 && g9.stomp && g9.oneHit === 1 && g9.fell && g9.parts === 0 && g9.crushed && g9.safe && g9.regrow;
    // 얼음땡: 원래 옆에 있던 말로는 안 풀리고, 새로 옆에 온 말이 있어야 땡. 아무도 안 오면 3턴 뒤 녹음
    { const d = {}, go = (a, b) => { const m = LEGAL.find(m => sqEq(m.from, a) && sqEq(m.to, b)); if (!m) return false; doMove(m); G.slot = null; evaluate(); return true; };
      const set = () => { newGame(); G.slot = null; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][4] = mk(G, 'w', 'K', { moved: true }); G.board[0][7] = mk(G, 'b', 'K', { moved: true }); G.board[3][3] = mk(G, 'b', 'Q'); G.board[3][4] = mk(G, 'b', 'P'); G.board[1][1] = mk(G, 'b', 'R'); G.board[6][0] = mk(G, 'w', 'P'); G.turns = { w: 5, b: 5 }; CARDS.icetag.apply(G, [[3, 3]], 'w'); evaluate(); };
      set(); d.w = go([6, 0], [5, 0]); d.stuck = !LEGAL.some(m => sqEq(m.from, [3, 3])); go([1, 1], [1, 7]); d.far = !!pieceAt(G, [3, 3]).tag; go([5, 0], [4, 0]); d.r = go([1, 7], [1, 3]) && !!pieceAt(G, [3, 3]).tag; go([4, 0], [3, 0]); go([1, 3], [2, 3]); d.freed = !pieceAt(G, [3, 3]).tag && !pieceAt(G, [3, 3]).frozen; go([7, 4], [7, 5]); d.moves = LEGAL.some(m => sqEq(m.from, [3, 3]));
      set(); let k = 0; for (const [a, b] of [[[7, 4], [7, 5]], [[7, 5], [7, 4]], [[7, 4], [7, 5]]]) { go(a, b); if (!LEGAL.some(m => sqEq(m.from, [3, 3]))) k++; go(k % 2 ? [0, 7] : [0, 6], k % 2 ? [0, 6] : [0, 7]); } go([7, 5], [7, 4]); d.melts = k === 3 && LEGAL.some(m => sqEq(m.from, [3, 3])); out.tag = d; }
    // 회오리: 예고한 길로만 가고, 말 수가 그대로이고, 킹은 안 날아가고, 새로 체크를 만들지 않음
    { const d = { count: true, path: true, king: true, check: true, tossed: 0 }; for (let g = 0; g < 25; g++) { newGame(); G.slot = null; for (let i = 0; i < 14; i++) { evaluate(); if (!LEGAL.length || G.over) break; doMove(LEGAL[rand(LEGAL.length)]); } if (G.over) continue; const e = allSquares(s => CARDS.tornado.steps[0].ok(G, [], s))[0]; if (!e) continue; CARDS.tornado.apply(G, [e], G.turn); const n0 = allSquares(s => pieceAt(G, s)).length;
        galeStep(G); if (G.tornado.left !== 4) d.path = false; G.tornado.born = -1; let k = 0; while (G.tornado && k++ < 9) { const nx = G.tornado.next, ks = JSON.stringify([kingPos(G, 'w'), kingPos(G, 'b')]), c0 = [inCheck(G, 'w'), inCheck(G, 'b')]; G.fx = []; galeStep(G); const f = G.fx.find(z => z.t === 'gale'); d.tossed += f.tossed.length; if (JSON.stringify(f.path) !== JSON.stringify(nx) || f.tossed.some(t => !nx.some(x => cheb(x, t.from) <= 1))) d.path = false; if (JSON.stringify([kingPos(G, 'w'), kingPos(G, 'b')]) !== ks) d.king = false; if ((!c0[0] && inCheck(G, 'w')) || (!c0[1] && inCheck(G, 'b'))) d.check = false; }
        if (k !== 4 || allSquares(s => pieceAt(G, s)).length !== n0) d.count = false; } d.avg = +(d.tossed / 25).toFixed(1); out.gale = d; }
    // 화산: 예고한 칸만 녹이고, 킹은 안 죽고, 용암은 막혀 있고, 굳으면 칸이 전부 돌아옴
    { const d = { plan: true, king: true, wall: true, back: true, check: true }; let n = 0; for (let g = 0; g < 25; g++) { newGame(); G.slot = null; for (let i = 0; i < 16; i++) { evaluate(); if (!LEGAL.length || G.over) break; doMove(LEGAL[rand(LEGAL.length)]); G.slot = null; } if (G.over || CARDS.volcano.canUse(G) !== true) continue; n++; CARDS.volcano.apply(G, [], G.turn); let k = 0;
        while (G.volcano && k++ < 60) { const nx = G.volcano.next.map(String), K = String([kingPos(G, 'w'), kingPos(G, 'b')]), c0 = [inCheck(G, 'w'), inCheck(G, 'b')]; G.fx = []; lavaStep(G); const f = G.fx.find(z => z.t === 'lava'); if (f && f.cells.some(s => !nx.includes(String(s)))) d.plan = false; if (String([kingPos(G, 'w'), kingPos(G, 'b')]) !== K) d.king = false; if ((!c0[0] && inCheck(G, 'w')) || (!c0[1] && inCheck(G, 'b'))) d.check = false;
          for (const m of legalMoves(G, G.turn)) if (G.tiles[m.to[0]][m.to[1]].lava) d.wall = false; if (G.volcano && G.volcano.step === 3 && k > 20) { for (const s of allSquares(x => pieceAt(G, x) && pieceAt(G, x).type !== 'K')) G.board[s[0]][s[1]] = null; } G.ply++; }
        if (G.volcano || allSquares(s => G.tiles[s[0]][s[1]].void || G.tiles[s[0]][s[1]].lava).length) d.back = false; } d.n = n > 5; out.volc = d; }
    // 대청소: 상대 반격 카드·바나나·설치물은 치우고, 내 바나나와 아마겟돈 운석은 남김
    { newGame();
      out.gone = { all: 'duel copycat chain ghost sweep refine tether hasten expose recastle anchor rest snail zugzwang allin reaper checker nbswap conveyor blackhole mirrorworld rotate recharge flashlight'.split(' ').every(id => !CARD_ORDER.includes(id) && (/^(recharge|flashlight)$/.test(id) || (!CARDS[id] && !CFX[id]))) };
      G.board[4][4] = mk(G, 'w', 'ghost', {}); G.hands.w = ['anchor', 'guard']; G.slot = { col: 'w', cards: ['rotate', 'guard', 'wall'], ply: G.ply, id: 1 }; evaluate();
      out.gone.save = G.board[4][4].type === 'P' && G.hands.w.length === 1 && G.slot.cards.length === 3 && G.slot.cards.every(id => CARDS[id]); G.slot = null; }
    { const d = {}, q = x => [8 - x[1], 'abcdefgh'.indexOf(x[0])], bd = (o, turn) => { newGame(); G.slot = null; G.board = G.board.map(r => r.map(() => null)); for (const k in o) { const s = q(k); G.board[s[0]][s[1]] = mk(G, o[k][0], o[k][1], { moved: true }); } G.ply = 20; G.turns = { w: 9, b: 9 }; G.turn = turn || 'w'; evaluate(); }; // 악마의 계약, 저승사자
      const go = (a, z) => { const m = LEGAL.find(m => sqEq(m.from, q(a)) && sqEq(m.click, q(z))); if (m) { doMove(m); G.slot = null; } return !!m; };
      bd({ e1: 'wK', a1: 'wR', b2: 'wR', h8: 'bK', g2: 'bP' }); CARDS.pact.apply(G, [], 'w'); evaluate(); go('b2', 'b7'); d.two = G.turn === 'w' && G.secondMove; go('a1', 'a8'); d.mate = !!G.over && G.over.winner === 'w';
      bd({ e1: 'wK', a1: 'wR', h8: 'bK', g3: 'bP' }); CARDS.pact.apply(G, [], 'w'); evaluate(); go('a1', 'a8'); d.chk = G.turn === 'b';
      bd({ e1: 'wK', a2: 'wP', e8: 'bK', h7: 'bP' }); CARDS.pact.apply(G, [], 'w'); G.pact.left = 1; evaluate(); go('a2', 'a3'); go('a3', 'a4'); d.grace = !G.over && G.turn === 'b' && G.pact.left === 0; go('h7', 'h6'); d.due = !!G.over && G.over.winner === 'b' && /악마/.test(G.over.reason);
      bd({ e1: 'wK', b2: 'wP', e8: 'bK', a4: 'bP', h7: 'bP' }); CARDS.grim.apply(G, [], 'w'); evaluate(); const r0 = grimLeft(G); go('b2', 'b3'); d.wait = grimLeft(G) === r0; go('h7', 'h6'); d.near = grimLeft(G) === r0 - 1 && G.grim.target === 'b'; go('b3', 'b4'); go('h6', 'h5'); go('e1', 'd1');
      bd({ e1: 'wK', b3: 'wP', e8: 'bK', a4: 'bP' }, 'b'); G.grim = { r: 3, c: 3, target: 'b', left: 9 }; go('a4', 'b3'); d.pass = G.grim.target === 'w' && G.grim.r === 3;
      bd({ e1: 'wK', b2: 'wP', e8: 'bK', h7: 'bP' }, 'b'); G.grim = { r: 1, c: 4, target: 'b', left: 9 }; go('h7', 'h6'); d.reap = !!G.over && G.over.winner === 'w' && /저승/.test(G.over.reason);
      bd({ e1: 'wK', b2: 'wP', e8: 'bK', h7: 'bP' }, 'b'); G.grim = { r: 4, c: 4, target: 'w', left: 1 }; go('h7', 'h6'); d.dawn = !G.grim && !G.over; out.grim = d; }
    out.new30 = [out.tag, out.gale, out.gone, out.volc, out.grim].every(o => Object.values(o).every(Boolean));
    // 턴 중간(카드)에 생긴 체크: 양쪽 킹 모두 그 순간 알림·빨간 칸·글자가 나와야 하고, 이미 체크면 다시 울리지 않음
    { const d = {}, L = [], o = window.checkFx; window.checkFx = c => L.push(c); const S = ui.screen; ui.screen = 'game'; ui.revealed = true;
      const set = () => { newGame(); G.slot = null; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][6] = mk(G, 'w', 'K', { moved: true }); G.board[0][4] = mk(G, 'b', 'K', { moved: true }); G.board[5][0] = mk(G, 'w', 'R'); G.board[2][6] = mk(G, 'b', 'P'); G.turns = { w: 9, b: 9 }; G.ply = 20; evaluate(); render(); L.length = 0; };
      const red = s => { const e = document.querySelector('.sq[data-r="' + s[0] + '"][data-c="' + s[1] + '"]'); return e.classList.contains('check'); };
      set(); G.hands.w = ['blink']; const st = CARDS.blink.steps, to = allSquares(s => st[1].ok(G, [[5, 0]], s, 'w')); d.none = !red([0, 4]); moveTo(G, [5, 0], [5, 4]); evaluate(); render(); d.foe = L.join() === 'b' && red([0, 4]) && $('#status').textContent.includes('상대 킹 체크!'); render(); d.once = L.length === 1; moveTo(G, [5, 4], [5, 0]); render(); d.off = !red([0, 4]);
      set(); G.board[3][6] = mk(G, 'b', 'R'); evaluate(); render(); d.own = L.join() === 'w' && red([7, 6]);
      set(); G.hands.w = ['cavalry', 'blink']; const f = { t: 'cast', id: 'blink', picks: [[5, 0], to[0]], by: 'w' }; const pl = castPlan(f); d.sync = pl.hit >= 100 && pl.hit <= 1000; d.plans = CARD_ORDER.filter(id => { const q = castPlan({ t: 'cast', id, by: 'w', picks: [[4, 4], [3, 3]] }); return !(q.hit >= 0 && q.hit <= 1000 && q.span > 0) && !CARDS[id].seal; }).filter(id => id !== 'snipe').join() || true;
      window.checkFx = o; ui.screen = S; out.chk = d; }
    out.chkOk = Object.values(out.chk).every(v => v === true);
    // 빙하기: 물리(무게·킹 튕김·결정적), 5번 뒤 녹음, 카드·체크 없음, 폰은 끝 줄에 안 섬
    { const d = {}, sp = iceSpeed(4), one = iceSim([[1, 1.5, 4.5, 1, .3, 0]], 0, sp, 0, 0); d.range = Math.abs(one.b[0].x - 5.5) < .05;
      const hit = (m1, m2) => iceSim([[1, 1.5, 4.5, m1, .34, 0], [2, 3.5, 4.5, m2, .34, 0]], 0, iceSpeed(5), 0, 0).b; const lh = hit(1, 5), hl = hit(5, 1); d.light = lh[0].x < 2.8 && lh[1].x < 4.2; d.heavy = hl[1].x > lh[1].x + 1 && hl[0].x > lh[0].x + 1;
      const kg = iceSim([[1, 6.5, 4.5, 4.6, .37, 2]], 0, iceSpeed(11), 0, 0); d.king = !kg.falls.length && kg.b[0].x < 8; d.fall = iceSim([[1, 6.5, 4.5, 1, .3, 0]], 0, iceSpeed(5), 0, 0).falls.length === 1;
      const wl = iceSim([[1, 1.5, 4.5, 4, .37, 0], [2, 3.5, 4.5, 1, .37, 1]], 0, iceSpeed(11), 0, 0); d.wall = wl.b[1].x === 3.5 && wl.b[0].x < 2.8;
      newGame(); G.turns = { w: 5, b: 5 }; G.slot = null; G.hands.w = ['guard']; CARDS.iceage.apply(G, [], 'w'); evaluate(); d.noCard = /얼음/.test(cardBlock(G, 'guard', 'w')); d.turns = ''; let ok = true;
      const B = iceBodies(G), k = B.findIndex(a => a[2] === 6.5 && a[1] === 4.5), h = () => JSON.stringify(iceSim(B, k, 1.3, -9.7, 0).b); d.same = h() === h();
      for (let i = 0; i < 5; i++) { d.turns += G.turn; const n0 = allSquares(s => pieceAt(G, s)).length; G.fx = []; const m = allSquares(s => iceCan(G, s))[(i * 5) % 9], D = iceDirs(pieceAt(G, m)); iceShoot(m, D[i % D.length], 4 + i); if (ui.icePlay) ui.icePlay();
        const ids = new Set(); eachPiece(G, (q, r) => { if (ids.has(q.id) || (PAWNLIKE.has(q.type) && (r === 0 || r === 7))) ok = false; ids.add(q.id); }); if (ids.size > n0 || !kingPos(G, 'w') || !kingPos(G, 'b')) ok = false; }
      d.order = d.turns === 'wbwbw'; d.board = ok; d.thaw = !G.ice && G.turn === 'b' && (LEGAL.length > 0 || !!G.over); out.ice = d; out.iceOk = Object.values(d).every(Boolean); }
    // 드래곤 강림: 첫 턴엔 안 먹고, 세 번 충성(상대 말만) → 폭주 → 마지막 일격에 길들여짐
    newGame(); clear(); G.board[7][0] = mk(G, 'w', 'K', { moved: true }); G.board[0][7] = mk(G, 'b', 'K', { moved: true }); G.board[5][3] = mk(G, 'w', 'Q'); for (const s of [[1, 2], [1, 3], [1, 4], [1, 5]]) G.board[s[0]][s[1]] = mk(G, 'b', 'N');
    { const dq = () => { let a = null; eachPiece(G, (q, r, c) => { if (q.type === 'drake') a = [r, c]; }); return a; }, nk = o => { let n = 0; eachPiece(G, q => { if (q.color === o && q.type !== 'K') n++; }); return n; };
      CARDS.dragonfall.apply(G, [[3, 3]], 'w'); worldEvents(G); const d = { first: nk('b') === 4, safe: invulnerable(G, 3, 3) }; G.ply = 2; worldEvents(G); G.turn = 'b'; G.ply++; worldEvents(G); d.foeTurn = nk('b') === 3; G.turn = 'w';
      for (let i = 0; i < 2; i++) { G.ply += 2; worldEvents(G); } const at = dq(), D = pieceAt(G, at); d.loyal = nk('b') === 1 && nk('w') === 1; d.wild = !D.loyal && !invulnerable(G, at[0], at[1]);
      for (let i = 0; i < 3; i++) damage(G, at[0], at[1], 'b'); d.tamed = pieceAt(G, at) === D && D.color === 'b' && genRaw(G, at[0], at[1], false).length > 5; const n0 = G.drakeLife; worldEvents(G); d.calm = nk('w') === 1 && n0 === undefined;
      out.drake = d; out.drakeOk = Object.values(d).every(Boolean); }
    // 아마겟돈: 10 → 14 → 18 → 22개
    newGame(); G.ply = 40; CARDS.armageddon.apply(G, [], 'w'); out.armFirst = G.meteors.length; out.armLeft = G.armageddon.left;
    // 저격: 조준형, 내 말도 맞고, 킹은 튕겨 냄, 빈칸은 빗나감
    newGame(); clear(); G.board[4][4] = mk(G, 'w', 'P'); CARDS.snipe.apply(G, [[4, 4]], 'w'); out.snipeOwnHit = !pieceAt(G, [4, 4]);
    CARDS.snipe.apply(G, [[0, 4]], 'w'); out.snipeKingSafe = !!pieceAt(G, [0, 4]); CARDS.snipe.apply(G, [[3, 3]], 'w'); out.snipeAim = !!CARDS.snipe.aim;
    // 좀비 아포칼립스 → 해가 뜬 뒤 시간 되감기: 좀비와 좀비 상태가 함께 돌아와야 함(좀비만 남으면 안 됨)
    newGame(); G.turns.w = 5; G.turns.b = 5; CARDS.apocalypse.apply(G, [], 'w'); G.zombies.left = 1; evaluate();
    doMove(LEGAL.find(m => !m.skill && pieceAt(G, m.from).type === 'N'));
    const zedAfterDawn = allSquares(s => { const q = pieceAt(G, s); return q && q.type === 'zed'; }).length;
    CARDS.rewind.apply(G, [], 'b');
    const zedBack = allSquares(s => { const q = pieceAt(G, s); return q && q.type === 'zed'; }).length;
    out.rewindZombies = { zedAfterDawn, zedBack, state: !!G.zombies };
    out.rewindOk = zedAfterDawn === 0 && (zedBack === 0 || !!G.zombies);
    // 슬롯: 바로 뜨지 않고 버튼, 말을 누르면 슬롯이 열림
    newGame(); enterGame(); ui.revealed = true; render();
    out.slotBtn = !!document.querySelector('#slotCall') && !document.querySelector('#overlay .slotm');
    onSquare(6, 4); out.slotOpensOnPiece = !!document.querySelector('#overlay .slotm');
    // 팀 색: 흑 슬라임은 백 슬라임과 다른 색
    out.teamTint = spriteOf('slime', 'w').url !== spriteOf('slime', 'b').url;
    // 피날레: 왕 둘만 남으면 룰렛/기간토마키아가 나오고, 룰렛은 6턴 안에 한 왕이 쓰러지며, 거인 왕은 부딪히면 밀려남
    const kOnly = () => { newGame(); enterGame(); G.slot = null; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][4] = mk(G, 'w', 'K', { moved: true }); G.board[0][4] = mk(G, 'b', 'K', { moved: true }); G.turns.w = 10; G.turns.b = 10; G.legendSeen = { w: [], b: [] }; evaluate(); };
    kOnly(); let fin = 0; for (let i = 0; i < 40; i++) { G.legendSeen = { w: [], b: [] }; if (CARDS[randomCard(G, 'w', true)].finale) fin++; }
    newGame(); out.finaleHidden = cardPlayable(G, 'roulette', 'w') === false && cardPlayable(G, 'giganto', 'w') === false;
    out.finaleShows = fin >= 15;
    let rlEnd = 0; for (let t = 0; t < 30; t++) { kOnly(); G.hands.w = ['roulette']; useCard(0, []); let n = 0; let good = true; while (!G.over && n < 12) { ui.revealed = true; ui.cine = null; if (G.slot || LEGAL.length) good = false; render(); const b = document.querySelector('#slotCall.gun'); if (!b) { good = false; break; } b.click(); document.querySelectorAll('#sealcine').forEach(x => x.remove()); n++; } ui.cine = null; ui.rlQ = null; if (good && n <= 6 && G.over && G.over.winner) rlEnd++; }
    out.rouletteAlwaysKills = rlEnd === 30;
    kOnly(); G.hands.w = ['giganto']; useCard(0, []); const tw = pieceAt(G, [7, 4]), tb = pieceAt(G, [0, 4]); G.board[7][4] = null; G.board[0][4] = null; G.board[4][4] = tw; G.board[3][4] = tb; evaluate();
    doMove(LEGAL.find(m => m.to[0] === 3 && m.to[1] === 4)); const bp = kingPos(G, 'b');
    out.titan = { hp: [tw.hp, tb.hp], bPos: bp }; out.titanOk = tw.hp === 4 && tb.hp === 2 && bp && bp[0] === 2 && bp[1] === 4;
    // 잔상은 슬롯에 없음, 트로이 목마는 내 턴 2번 뒤 폰을 쏟아냄, 인간 대포는 착지하며 옆 상대 말을 밀어냄
    out.noAfterimage = !CARD_ORDER.includes('afterimage') && CARD_ORDER.includes('trojan') && CARD_ORDER.includes('hcannon');
    newGame(); enterGame(); G.slot = null; G.turns.w = 5; G.turns.b = 5; G.hands.w = ['trojan']; useCard(0, [[3, 3]]); const tro = pieceAt(G, [3, 3]);
    for (let k = 0; k < 2; k++) { endTurn(); startTurn(); evaluate(); doMove(LEGAL.find(m => pieceAt(G, m.from).type === 'P') || LEGAL[0]); endTurn(); startTurn(); evaluate(); if (k === 0) doMove(LEGAL.find(m => pieceAt(G, m.from).type === 'P' && m.from[1] === 7) || LEGAL[0]); }
    const pawnsNear = [-1, 0, 1].flatMap(i => [-1, 0, 1].map(j => pieceAt(G, [3 + i, 3 + j]))).filter(q => q && q.color === 'w' && q.type === 'P').length;
    out.trojan = { placed: !!tro && tro.type === 'trojan', gone: !pieceAt(G, [3, 3]) || pieceAt(G, [3, 3]).type !== 'trojan', pawnsNear };
    out.trojanOk = out.trojan.placed && out.trojan.gone && pawnsNear >= 2;
    newGame(); enterGame(); G.slot = null; G.board[3][4] = mk(G, 'b', 'N', { moved: true }); G.turns.w = 5; G.turns.b = 5; G.hands.w = ['hcannon']; useCard(0, [[7, 1], [3, 3]]);
    out.hcannon = { landed: (pieceAt(G, [3, 3]) || {}).type, pushed: (pieceAt(G, [3, 5]) || {}).type, origin: !!pieceAt(G, [7, 1]) };
    out.hcannonOk = out.hcannon.landed === 'N' && out.hcannon.pushed === 'N' && !out.hcannon.origin;
    // 제식 행진: e2 폰을 한 칸 올리면 다른 폰들도 한 칸씩
    newGame(); enterGame(); G.slot = null; G.turns.w = 5; G.turns.b = 5; G.hands.w = ['lockstep']; useCard(0, []); evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [6, 4]) && sqEq(m.to, [5, 4])));
    out.lockstepPawns = [0, 1, 2, 3, 4, 5, 6, 7].filter(c => { const q = pieceAt(G, [5, c]); return q && q.type === 'P' && q.color === 'w'; }).length;
    // 매수는 빠짐. 연쇄 번개: 폰 1개만 쓰러지고 옆의 말 2개는 다음 턴에만 못 움직임, 폰만 고를 수 있음
    newGame(); enterGame(); G.slot = null; G.turns.w = 5; G.turns.b = 5; G.hands.w = ['chainbolt']; out.boltPawnOnly = !CARDS.chainbolt.steps[0].ok(G, [], [0, 3], 'w') && CARDS.chainbolt.steps[0].ok(G, [], [1, 3], 'w'); useCard(0, [[1, 3]]);
    out.chainHit = 16 - allSquares(s => { const q = pieceAt(G, s); return !!q && q.color === 'b'; }).length;
    const shocked = allSquares(s => { const q = pieceAt(G, s); return !!q && q.frozen >= G.ply + 1; }); out.shocked = shocked.map(s => pieceAt(G, s).type).join('');
    evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [6, 0]))); evaluate(); out.shockHeld = G.turn === 'b' && !LEGAL.some(m => shocked.some(s => sqEq(s, m.from)));
    doMove(LEGAL.find(m => sqEq(m.from, [1, 7]))); out.shockEnds = shocked.every(s => !(pieceAt(G, s).frozen >= G.ply + 1));
    // 수비 태세: 그 턴엔 못 움직이고, 상대 턴엔 안 잡히고, 다음 내 턴엔 다시 움직임
    newGame(); enterGame(); G.slot = null; G.turns.w = 5; G.turns.b = 5; G.board[4][3] = mk(G, 'w', 'N', { moved: true }); G.board[3][4] = mk(G, 'b', 'P', { moved: true }); G.hands.w = ['guard']; useCard(0, [[4, 3]]); evaluate();
    const gm = () => LEGAL.some(m => sqEq(m.from, [4, 3])); const g1 = !gm() && LEGAL.length > 0; doMove(LEGAL.find(m => sqEq(m.from, [6, 0]))); evaluate();
    const g2 = !LEGAL.some(m => m.caps.some(s => sqEq(s, [4, 3]))); doMove(LEGAL.find(m => sqEq(m.from, [1, 0]))); evaluate(); out.guard = [g1, g2, gm()]; out.guardOk = g1 && g2 && gm();
    // 이름 없는 것: 못 쓰고, 2개면 경고, 3개째를 고르는 순간 승리. 손패가 찬 상태·서로 다른 조각이 아닐 때·슬롯 확률도 확인
    const sealSet = (h, pick, col) => { newGame(); enterGame(); G.turns.w = 8; G.turns.b = 8; G.hands.w = h; G.slot = { col: 'w', cards: [pick, 'dud', 'guard'], ply: G.ply, id: 9999 }; pickSlot(0); return G.over && G.over.winner; };
    out.seal = { two: sealSet(['sealhorn'], 'sealheart'), warned: !!(G.sealWarn && G.sealWarn.w), unusable: !!cardBlock(G, 'sealhorn', 'w'), noDraw: !Array.from({ length: 400 }, () => randomCard(G, 'w', true, 4)).some(id => CARDS[id].seal),
      dup: sealSet(['sealhorn', 'sealhorn'], 'sealheart'), three: sealSet(['sealhorn', 'sealheart'], 'sealclaw'), full: sealSet(['sealhorn', 'sealheart', 'guard'], 'sealclaw') };
    newGame(); G.turns.w = 5; out.seal.early = Array.from({ length: 300 }, () => makeSlot(G, 'w')).some(x => x.cards.some(id => CARDS[id].seal));
    // 조각만 보이면 무조건 집는 사람이 n턴까지 완성할 비율
    const reach = n => { let w = 0; for (let g = 0; g < 1500; g++) { const h = new Set(); for (let k = 6; k <= n; k++) if (Math.random() < SEAL_ODDS[h.size]) { h.add(h.size); if (h.size === 3) { w++; break; } } } return Math.round(w / 15); }; out.seal.pct = { t20: reach(20), t30: reach(30), t40: reach(40) };
    const q = out.seal; out.sealOk = !q.two && q.warned && q.unusable && q.noDraw && !q.dup && q.three === 'w' && q.full === 'w' && !q.early;
    // 피리: 내 턴이 시작되면 상대 폰이 다가옴
    newGame(); enterGame(); G.slot = null; G.turns.w = 5; G.turns.b = 5; G.hands.w = ['piper']; useCard(0, [[5, 3]]); evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [6, 0])));
    startTurn(); evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [0, 1]))); startTurn();
    out.piperPulled = [2, 3].reduce((n, r) => n + [0, 1, 2, 3, 4, 5, 6, 7].filter(c => { const q = pieceAt(G, [r, c]); return q && q.type === 'P' && q.color === 'b'; }).length, 0);
    out.newOk = out.lockstepPawns >= 6 && !CARD_ORDER.includes('bribe') && out.boltPawnOnly && out.chainHit === 1 && shocked.length === 2 && out.shockHeld && out.shockEnds && out.piperPulled >= 6;
    // 폭군은 상대 카드에 맞고, 보통 킹은 안 맞음 (12.18-62)
    const tset = (ty, hp, card) => { newGame(); enterGame(); ui.revealed = true; G.slot = null; G.turns.w = G.turns.b = 5; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null;
      G.board[7][4] = mk(G, 'w', 'K', { moved: true }); G.board[6][3] = mk(G, 'w', 'P', { moved: true }); G.board[3][3] = mk(G, 'b', 'K', ty ? { moved: true, tyrant: true, hp } : { moved: true }); G.hands.w = [card]; evaluate(); return G.board[3][3]; };
    const ok1 = (c, s) => !!CARDS[c].steps[0].ok(G, [], s, 'w'); out.tyr = {};
    for (const [c, s] of [['icetag', [3, 3]], ['dizzy', [3, 3]], ['deflect', [3, 3]], ['missile', [6, 3]]]) { tset(false, 0, c); const n = ok1(c, s); tset(true, 2, c); out.tyr[c] = !n && ok1(c, s); }
    for (const [c, p] of [['snipe', [[3, 3]]], ['missile', [[6, 3]]], ['thunder', [[3, 3]]]]) { let k = tset(true, 2, c); useCard(0, p); const hurt = k.hp === 1 && !G.over; k = tset(true, 1, c); useCard(0, p); out.tyr[c + 'Hit'] = hurt && !!G.over && G.over.winner === 'w'; }
    { const k = tset(true, 2, 'dud'); G.meteors.push({ r: 3, c: 3, fall: G.ply }); doMove(LEGAL.find(m => sqEq(m.from, [7, 4]))); out.tyr.meteor = k.hp === 1 && !G.over; }
    { const k = tset(true, 2, 'fire'); useCard(0, [[4, 3]]); evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [7, 4]))); startTurn(); evaluate(); doMove(LEGAL.find(m => sqEq(m.to, [4, 3]))); out.tyr.fire = k.hp === 1 && !G.over; }
    { const k = tset(true, 2, 'icetag'); useCard(0, [[3, 3]]); evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [7, 4]))); startTurn(); evaluate(); out.tyr.noDraw = !G.over && LEGAL.length > 0; }
    // 계승자: 상대 눈에는 안 보이고, 체크메이트 때 새 킹이 됨 / 골렘: 체력 3, 8방향
    newGame(); enterGame(); ui.revealed = true; G.slot = null; G.turns.w = G.turns.b = 5; G.hands.w = ['heir']; evaluate(); useCard(0, [[7, 0]]); const he = G.board[7][0];
    const seen = pieceHTML(he).includes('👑'); const cast = G.fx.find(f => f.t === 'cast'); const noLeak = !LOG.some(l => /a1/.test(l.text)) && (!cast || !cast.picks.length); doMove(LEGAL.find(m => sqEq(m.from, [6, 4]))); startTurn(); ui.revealed = true; const hidden = G.turn === 'b' && !pieceHTML(he).includes('👑');
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.turn = 'w'; G.board[7][7] = mk(G, 'w', 'K', { moved: true }); G.board[3][0] = he; he.frozen = G.ply + 5; G.board[0][0] = mk(G, 'b', 'K', { moved: true }); G.board[7][1] = mk(G, 'b', 'R', { moved: true }); G.board[6][2] = mk(G, 'b', 'R', { moved: true }); evaluate();
    out.heir = [seen, noLeak, hidden, he.type === 'K' && !G.over];
    newGame(); enterGame(); G.slot = null; G.turns.w = 5; G.hands.w = ['golem']; useCard(0, [[6, 2], [6, 3], [6, 4]]); const gs = allSquares(s => { const q = pieceAt(G, s); return q && q.type === 'golem'; })[0]; evaluate(); out.golem = [pieceAt(G, gs).hp, LEGAL.filter(m => sqEq(m.from, gs)).length];
    out.new62 = Object.values(out.tyr).every(Boolean) && out.heir.every(Boolean) && out.golem[0] === 3 && out.golem[1] === 4 && !CARDS.kingswap && !CARD_ORDER.includes('kingswap');
    return out;
  });
  // 앞 단계에서 시작된 컷신이 뒤에서 돌면 시간을 재는 점검이 밀리므로, 끝난 뒤에 진행
  await p.waitForFunction(() => !ui.cine, null, { timeout: 120000 });
  // 초읽기: 상대 차례가 열리면 10초 뒤 저절로 둬지고, 그 다음 턴에는 걸리지 않음
  await p.evaluate(() => { newGame(); enterGame(); ui.revealed = true; G.slot = null; G.turns.w = 5; G.turns.b = 5; G.hands.w = ['countdown']; useCard(0, []); evaluate(); doMove(LEGAL.find(m => sqEq(m.from, [6, 0]))); });
  await p.waitForTimeout(1200);
  const hid = await p.evaluate(() => !document.querySelector('#blitz')); // 기기를 넘기기 전에는 안 감
  await p.evaluate(() => { ui.revealed = true; render(); }); await p.waitForTimeout(3000);
  const mid = await p.evaluate(() => ({ t: G.turn, shown: !!document.querySelector('#blitz') })); await p.waitForTimeout(8000);
  const end = await p.evaluate(() => ({ t: G.turn, shown: !!document.querySelector('#blitz') }));
  r.blitz = { hid, mid, end }; r.blitzOk = hid && mid.t === 'b' && mid.shown && end.t === 'w' && !end.shown;
  console.log(JSON.stringify(r, null, 1)); console.log(errs.slice(0, 3));
  const ok = r.new62 && r.chkOk && r.new30 && r.iceOk && r.drakeOk && r.sealOk && r.guardOk && r.blitzOk && r.newOk && r.noAfterimage && r.trojanOk && r.hcannonOk && r.finaleHidden && r.finaleShows && r.rouletteAlwaysKills && r.titanOk && r.rewindOk && r.slotBtn && r.slotOpensOnPiece && r.snipeOwnHit && r.snipeKingSafe && r.snipeAim && r.teamTint && r.foxOk && r.noteOk && r.giantOk && r.armFirst === 10 && r.armLeft === 3 && !errs.length;
  console.log(ok ? '카드 조정 확인 통과' : '카드 조정 확인 실패'); await b.close(); process.exit(ok ? 0 : 1);
})();
