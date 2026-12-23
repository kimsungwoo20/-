// 카드 밸런스 재기: node tools/balance.js <index.html 절대경로> <초> '[{"n":"이름","card":"tyrant","T":{"hp":2}}]' (card 를 빼면 기준값)
const { chromium } = require('playwright');
(async()=>{const [f,secs]=process.argv.slice(2);const V=JSON.parse(process.argv[4]);const b=await chromium.launch();
const res=await Promise.all(V.map(async v=>{const c=await b.newContext();const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+f);
return [v.n,await p.evaluate(async([v,secs])=>{
 window.save=()=>{};window.render=()=>{};const VAL={P:1,N:3,B:3,R:5,Q:9,drake:11};
 const mat=(st,me)=>{if(st.over)return st.over.winner===me?5000:st.over.winner?-5000:0;let s=0;for(let r=0;r<8;r++)for(let c=0;c<8;c++){const q=st.board[r][c];if(!q||q.color==='n')continue;let x=q.type==='K'?(q.mech?6+3*q.hp:q.tyrant?8+5*q.hp:0):q.type==='gpart'?0:(VAL[q.type]||2);if(q.type==='P')x+=.04*(q.color==='w'?6-r:r-1)**1.5;else if(q.type!=='K')x+=.03*(3.5-Math.abs(3.5-c));s+=q.color===me?x:-x;}return s;};
 const capsOf=(s,o)=>{const L=[];for(let r=0;r<8;r++)for(let c=0;c<8;c++){const q=s.board[r][c];if(q&&q.color===o&&q.type!=='gpart'&&q.type!=='spart')for(const x of genRaw(s,r,c,false))if(x.caps.length&&!x.skill&&!x.devour)L.push(x);}return L;};
 const best=me=>{const o=me==='w'?'b':'w',C=[];for(const m of LEGAL){if(m.skill)continue;const s=clone(G);applyMove(s,m);C.push([mat(s,me)+Math.random()*.25,m,s]);}C.sort((a,b)=>b[0]-a[0]);let bs=-1e9,bm=null;
  for(let [sc,m,s] of C){if(s.over){if(sc>bs){bs=sc;bm=m;}continue;}const kp=kingPos(s,o),k=kp&&pieceAt(s,kp);
   if(k&&!k.tyrant&&!k.mech&&inCheck(s,o)&&!legalMoves(s,o,true).length)return m;if(sc<=bs)continue;
   for(const x of capsOf(s,o)){const t=clone(s);t.turn=o;applyMove(t,x);const y=mat(t,me);if(y<sc){sc=y;if(sc<=bs)break;}}
   if(sc>bs){bs=sc;bm=m;}}return bm;};
 const play=n=>{for(let i=0;i<n&&!G.over;i++){evaluate();if(G.over||!LEGAL.length)break;const m=best(G.turn);if(!m)break;doMove(m);}};
 Object.assign(TYRANT,v.T||{});Object.assign(GIANT,v.G||{});Object.assign(DRAKE,v.D||{});let W=0,D=0,L=0,skip=0,len=0;const end=performance.now()+secs*1000;
 while(performance.now()<end){newGame();G.slot=null;for(let i=0;i<4;i++){evaluate();doMove(LEGAL[Math.floor(Math.random()*LEGAL.length)]);}
  play(14+Math.floor(Math.random()*12));if(G.over)continue;evaluate();if(G.over)continue;const me=G.turn;
  if(v.lose){const own=()=>allSquares(s=>{const q=pieceAt(G,s);return q&&q.color===me&&q.type!=='K';});const n=Math.min(v.lose,men(G,opp(me))-(v.gap||3));let o=own();while(o.length>n){const s=o[Math.floor(Math.random()*o.length)];G.board[s[0]][s[1]]=null;o=own();}evaluate();if(G.over||!own().some(s=>pieceAt(G,s).type==='P'))continue;}
  if(v.card){const c=CARDS[v.card],picks=[];let ok=c.canUse(G,me)===true;for(const stp of (v.two?c.steps.slice(0,2):c.steps)){if(!ok)break;const cs=allSquares(s=>stp.ok(G,picks,s,me));if(!cs.length){ok=false;break;}picks.push(cs[Math.floor(Math.random()*cs.length)]);}
   if(!ok){skip++;continue;}c.apply(G,picks,me);evaluate();}
  const p0=G.ply;play(70);len+=G.ply-p0;const s=G.over?(G.over.winner===me?1:G.over.winner?-1:0):(x=>x>3?1:x<-3?-1:0)(mat(G,me));if(s>0)W++;else if(s<0)L++;else D++;await new Promise(r=>setTimeout(r));}
 const n=W+D+L;return {n,win:+(W/n*100).toFixed(0),draw:+(D/n*100).toFixed(0),lose:+(L/n*100).toFixed(0),len:+(len/n).toFixed(0),skip};},[v,+secs])];}));
for(const r of res)console.log(r[0],JSON.stringify(r[1]));await b.close();})();
