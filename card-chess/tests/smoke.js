const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://' + require('path').resolve(__dirname, '../index.html'));
const r=await p.evaluate(()=>{const out={games:0,err:[]};
 const TRY=['pact','grim','volcano','tornado','icetag','iceage','dragonfall','fox','deathnote','giant','chain','armageddon','hydra','collapse','apocalypse','leviathan','kraken'];
 for(let g=0;g<TRY.length*2;g++){ try{ newGame(); enterGame(); out.games++;
  for(let i=0;i<70&&!G.over;i++){
   if(i===16||i===36){ const id=TRY[g%TRY.length], c=CARDS[id], me=G.turn, picks=[]; let ok=!c.canUse||c.canUse(G,me)===true;
    for(const stp of (c.steps||[])){ if(!ok) break; const cs=allSquares(s=>stp.ok(G,picks,s,me)); if(!cs.length){ok=false;break;} picks.push(cs[Math.floor(Math.random()*cs.length)]); }
    if(ok){ G.hands[me].push(id); useCard(G.hands[me].length-1,picks); out.used=(out.used||0)+1; } }
   if(G.ice){ iceAuto(); if(ui.icePlay)ui.icePlay(); continue; }
   evaluate(); if(G.over||!LEGAL.length) break; doMove(LEGAL[Math.floor(Math.random()*LEGAL.length)]); if(i%5===0) render();
  }}catch(e){out.err.push(e.stack.split('\n').slice(0,2).join(' | '));} }
 return out;});
console.log(JSON.stringify(r), errs.slice(0,3)); await b.close(); process.exit(r.err.length || errs.length ? 1 : 0);})();
