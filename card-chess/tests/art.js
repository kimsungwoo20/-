// 모든 말·카드 그림이 오류 없이 그려지는지 확인
const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://' + (process.argv[2] || require('path').resolve(__dirname, '../index.html')));
const r=await p.evaluate(()=>{const bad=[]; { const seen = new Set(), v = () => ['l1', 'l2', 'd1', 'd2'].map(k => boardEl.style.getPropertyValue('--tile-' + k)).join(); for (let i = 0; i < 4; i++) { seen.add(v()); if ((document.documentElement.dataset.board || 'classic') !== BOARD || localStorage.getItem('check-and-card-board') !== BOARD && i) bad.push('board ' + BOARD); nextBoard(); } if (seen.size !== 4 || BOARD !== 'classic' || document.documentElement.dataset.board) bad.push('board themes ' + seen.size); } for (const k of Object.keys(UNITS)) if (!['gpart','spart','fox'].includes(k) && !Object.keys(UNIT_ART).some(x => x.startsWith(k + ':'))) bad.push('no fine art: ' + k); for (const fine of [true, false]) { setArt(fine); if (FINE !== fine) bad.push('art toggle');
 for (const t of Object.keys(UNITS)) for (const o of ['w','b','n']) { try { if (!SPRITES[t] && !ICONS[t] && t!=='giant' && t!=='gpart') bad.push('no sprite: '+t); spriteSpan(t,o); } catch(e){ bad.push('unit '+t+': '+e.message); } }
 for (const id of Object.keys(CARDS)) { try { cardArt(id); } catch(e){ bad.push('card '+id+': '+e.message); } }
 }
 return {units:Object.keys(UNITS).length,cards:Object.keys(CARDS).length,bad};});
console.log(JSON.stringify(r), errs.slice(0,3)); await b.close(); process.exit(r.bad.length||errs.length?1:0);})();
