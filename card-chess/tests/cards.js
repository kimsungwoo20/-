// 이번 조정 확인: 구미호 숨김·움직임, 운명의 사슬 제약, 거신병, 아마겟돈
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../index.html'));
  const r = await p.evaluate(() => {
    const out = {}, clear = () => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) G.board[i][j] = null; G.board[7][4] = mk(G, 'w', 'K', { moved: true }); G.board[0][4] = mk(G, 'b', 'K', { moved: true }); };
    // 구미호: 비숍 가죽 → 비숍 움직임, 기록에 정체 안 나옴
    newGame(); clear(); G.board[5][2] = mk(G, 'w', 'B'); CARDS.fox.apply(G, [[5, 2]], 'w'); evaluate();
    const fm = legalMoves(G, 'w').filter(m => sqEq(m.from, [5, 2]) && !m.skill).map(m => sqName(m.to)).sort();
    const bm = (() => { const s = clone(G.board); G.board[5][2] = mk(G, 'w', 'B'); const x = legalMoves(G, 'w').filter(m => sqEq(m.from, [5, 2])).map(m => sqName(m.to)).sort(); G.board = s; return x; })();
    out.foxMovesLikeBishop = JSON.stringify(fm) === JSON.stringify(bm);
    G.board[2][5] = mk(G, 'b', 'Q'); evaluate(); LOG.length = 0;
    const cap = LEGAL.find(m => sqEq(m.from, [5, 2]) && sqEq(m.to, [2, 5])); doMove(cap);
    out.logHidesFox = !LOG.some(l => !l.ev && /구미호|🦊/.test(l.text)); out.log = JSON.stringify(LOG).slice(0, 160);
    const f = pieceAt(G, [2, 5]); out.foxKeepsSkinOnQueen = f && f.type === 'fox' && f.as === 'B';
    // 허물 벗기: 잡히면 잡힌 것처럼 보이고, 2칸 안의 내 말로 몰래 도망
    newGame(); clear(); G.board[5][2] = mk(G, 'w', 'B'); CARDS.fox.apply(G, [[5, 2]], 'w'); G.board[6][3] = mk(G, 'w', 'P', { moved: true }); G.board[1][2] = mk(G, 'b', 'R'); G.turn = 'b'; evaluate(); LOG.length = 0;
    doMove(LEGAL.find(m => sqEq(m.from, [1, 2]) && sqEq(m.to, [5, 2])));
    const atk = pieceAt(G, [5, 2]), host = pieceAt(G, [6, 3]);
    out.shedLog = JSON.stringify(LOG); out.shed = { attackerLanded: !!atk && atk.color === 'b', hostIsFox: !!host && host.type === 'fox' && host.as === 'P', tails: host && host.tails, silent: !LOG.some(l => !l.ev && /구미호|🦊/.test(l.text)) };
    // ✦ 둔갑: 내 말로도 옮겨 탐
    newGame(); CARDS.fox.apply(G, [[7, 1]], 'w'); pieceAt(G, [7, 1]).cd = 0; evaluate(); out.possessOwn = LEGAL.some(m => m.kind === 'possess' && pieceAt(G, m.click).color === 'w');
    // 구미호 폰: 처음엔 두 칸 전진 가능(진짜 폰과 똑같이)
    newGame(); CARDS.fox.apply(G, [[6, 3]], 'w'); evaluate(); out.foxPawnDouble = LEGAL.some(m => sqEq(m.from, [6, 3]) && sqEq(m.to, [4, 3]));
    // 운명의 사슬: 떨어진 두 말 안 됨, 붙은 두 말 됨, 퀸 안 됨, 에픽
    newGame(); clear(); G.board[2][2] = mk(G, 'b', 'R'); G.board[2][3] = mk(G, 'b', 'N'); G.board[5][5] = mk(G, 'b', 'B'); G.board[3][3] = mk(G, 'b', 'Q');
    const st = CARDS.chain.steps; out.chainTier = CARDS.chain.tier;
    out.chainFarFirstOk = st[0].ok(G, [], [5, 5], 'w'); out.chainAdjOk = st[0].ok(G, [], [2, 2], 'w') && st[1].ok(G, [[2, 2]], [2, 3], 'w');
    out.chainQueen = st[1].ok(G, [[2, 3]], [3, 3], 'w'); out.chainSecondFar = st[1].ok(G, [[2, 2]], [5, 5], 'w');
    CARDS.chain.apply(G, [[2, 2], [2, 3]], 'w'); G.ply += 8; damage(G, 2, 2, 'w'); out.chainExpired = !!pieceAt(G, [2, 3]);
    // 거신병: 폰 2개로, 체력 5, 옆으로도
    newGame(); const okG = CARDS.giant.canUse(G, 'w'); CARDS.giant.apply(G, [[6, 3], [6, 4]], 'w'); const g = pieceAt(G, [5, 3]); evaluate();
    out.giant = { okG, hp: g && g.hp, side: LEGAL.filter(m => m.kind === 'big').map(m => sqName(m.click)), pawnsLeft: allSquares(s => isOwn(G, s, 'w', ['P'])).length };
    // 아마겟돈: 한 번에 6개, 모두 5번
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
    return out;
  });
  console.log(JSON.stringify(r, null, 1)); console.log(errs.slice(0, 3));
  const ok = r.rewindOk && r.slotBtn && r.slotOpensOnPiece && r.snipeOwnHit && r.snipeKingSafe && r.snipeAim && r.teamTint && r.foxMovesLikeBishop && r.logHidesFox && r.foxKeepsSkinOnQueen && r.shed.attackerLanded && r.shed.hostIsFox && r.shed.tails === 0 && r.shed.silent && r.possessOwn && r.foxPawnDouble && r.chainTier === 3 && !r.chainFarFirstOk && r.chainAdjOk && !r.chainQueen && !r.chainSecondFar && r.chainExpired && r.giant.hp === 5 && r.giant.pawnsLeft === 6 && r.armFirst === 6 && r.armLeft === 4 && !errs.length;
  console.log(ok ? '카드 조정 확인 통과' : '카드 조정 확인 실패'); await b.close(); process.exit(ok ? 0 : 1);
})();
