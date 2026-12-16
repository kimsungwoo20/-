const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://' + require('path').resolve(__dirname, '../index.html'));
const r=await p.evaluate(()=>{const out={games:0,err:[]};
 for(let g=0;g<6;g++){ try{ newGame(); enterGame(); out.games++;
  for(let i=0;i<50&&!G.over;i++){
   if(i===10){ G.hands[G.turn].push('dragonfall'); useCard(G.hands[G.turn].length-1,[]); }
   evaluate(); if(G.over||!LEGAL.length) break; doMove(LEGAL[Math.floor(Math.random()*LEGAL.length)]); if(i%5===0) render();
  }}catch(e){out.err.push(e.stack.split('\n').slice(0,2).join(' | '));} }
 return out;});
console.log(JSON.stringify(r), errs.slice(0,3)); await b.close(); process.exit(r.err.length || errs.length ? 1 : 0);})();
