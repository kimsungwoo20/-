// 슬롯 뜸 들이기와 잡기 연출: 화면에 멈춘 카드가 실제로 뽑힌 카드인지, 연출이 남거나 정체를 흘리지 않는지
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), bad = [];
  await Promise.all([['win', .3, 2], ['win', .7, 1], ['two', .3, 0], ['fake', .01, 0], ['plain', .5, 0], ['skip', .3, 0]].map(async ([n, rnd, li]) => {
    const p = await b.newPage({ viewport: { width: 390, height: 844 } }); p.on('pageerror', e => bad.push(n + ' ' + e.message));
    await p.goto('file://' + require('path').resolve(__dirname, '../index.html'));
    await p.evaluate(([n, li, rnd]) => {
      newGame(); enterGame(); ui.revealed = true; G.slot = { col: G.turn, cards: CARD_ORDER.filter(i => CARDS[i].tier < 3).slice(0, 3), ply: G.ply, id: G.nid++ };
      if (n !== 'fake' && n !== 'plain') G.slot.cards[li] = 'volcano'; if (n === 'two') G.slot.cards[2] = 'tornado';
      openSlot(); const R = Math.random; let first = true; Math.random = () => first ? (first = false, rnd) : R(); window.T0 = performance.now(); pullLever();
    }, [n, li, rnd]);
    if (n === 'skip') { await p.waitForTimeout(2200); await p.click('#slotReels .reel'); }
    await p.waitForFunction(() => ui.slotDone, null, { timeout: 15000 });
    const r = await p.evaluate(() => ({ ms: performance.now() - T0, tease: !!ui.tease, spin: !!ui.slotSpinning, ok: [...document.querySelectorAll('#slotReels .reel')].every((r, i) => { const w = r.getBoundingClientRect(), d = document.createElement('div'); d.innerHTML = slotIcon(G.slot.cards[i]); const c = [...r.querySelectorAll('.cell')].find(c => Math.abs(c.getBoundingClientRect().top - w.top) < 3); return c && c.innerHTML === d.innerHTML; }) }));
    if (!r.ok || r.tease || r.spin || (n === 'plain' && r.ms > 3200)) bad.push(n + ' ' + JSON.stringify(r));
  }));
  const p = await b.newPage(); p.on('pageerror', e => bad.push(e.message)); await p.goto('file://' + require('path').resolve(__dirname, '../index.html'));
  bad.push(...await p.evaluate(async () => {
    const bad = [], wait = ms => new Promise(r => setTimeout(r, ms)); for (const t in KILL_OF) if (!UNITS[t] && !['titanK', 'tyrantK'].includes(t)) bad.push('unknown unit ' + t);
    for (const t in UNITS) if (!FR_MOVE[FR_KIND[t]] && !['giant', 'gpart', 'snake', 'spart'].includes(t)) bad.push('no frames ' + t); for (const t in FR_KIND) if (!UNITS[t] && !['titanK', 'tyrantK'].includes(t)) bad.push('unknown frames ' + t); for (const k in KILL) if (!FR_KILL[k]) bad.push('no kill frames ' + k);
    newGame(); enterGame(); ui.revealed = true; G.slot = null;
    for (const [how, t] of [['bat', 'troll'], ['stomp', 'R'], ['stone', 'medusa'], ['slash', 'Q'], ['gulp', 'wolfp'], ['burn', 'drake'], ['holy', 'B'], ['kick', 'N'], ['topple', 'P']]) {
      const a = mk(G, W, t, { moved: true }); G.board[4][4] = mk(G, BL, 'P', { moved: true }); G.board[4][2] = a; G.fx = []; render(); await wait(60);
      G.board[4][4] = a; G.board[4][2] = null; G.fx = []; render(); const fr = !!FR_KIND[t], n = boardEl.querySelectorAll('.kx').length; if (n !== (fr ? 1 : { stone: 4 }[how] || 1)) bad.push(how + ' nodes ' + n);
      if (boardEl.querySelectorAll('.frm').length !== (fr ? 1 : 0) || boardEl.querySelectorAll('.fr.kx').length !== (fr ? 1 : 0)) bad.push(how + ' frames'); await wait(1900); // 모두 도트 프레임으로
      if (boardEl.querySelector('.kx, .frm')) bad.push(how + ' left behind');
    }
    return bad;
  }));
  console.log(JSON.stringify(bad)); console.log(bad.length ? 'feel FAILED' : 'feel ok'); await b.close(); process.exit(bad.length ? 1 : 0);
})();
