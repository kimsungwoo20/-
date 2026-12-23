"""'정교' 말 전용 렌더러: 정면에서 보고, 면마다 단색 두세 개와 또렷한 외곽선만 남긴 평면 도트(32x48)로 찍습니다."""
import numpy as np
from PIL import Image
import card_art
from card_art import v, ln, ry, GLOW, hx
INK=np.array(hx('14121f'))
# 재질마다 납작한 네 색: 깊은 그늘, 그늘, 본색, 밝음
F={k:[c[1],c[2],c[3],c[4]] for k,c in card_art.RAMPS.items()}
F['A']=[hx(c) for c in ('7d89a3','a3aec3','dbe2ec','ffffff')]; F['Z']=[hx(c) for c in ('22253a','33364a','4b4f68','7a80a0')]
F['1']=[hx('7d89a3')]*4; F['2']=[hx('22253a')]*4   # 편 색의 홈
for k in 'FYCG':
    if k in card_art.RAMPS: c=card_art.RAMPS[k]; F[k]=[c[1],c[2],c[3],c[4]]
def flat(parts,W,H,sc,at,yaw=0,q=5,line=True):
    w,h=W*q,H*q; s=sc*q; ys,xs=np.mgrid[0:h,0:w].astype(np.float32); o=np.stack([(xs-(w-1)/2)/s+at[0],-(ys-(h-1)/2)/s+at[1],np.full_like(xs,3)],-1).reshape(-1,3)
    inv=lambda p: ry(p,yaw); f=lambda p: np.min([g(inv(p)) for _,g in parts],0); d3=v(0,0,-1)
    t=np.zeros(len(o),np.float32); al=np.arange(len(o))
    for _ in range(80):
        d=f(o[al]+d3*t[al,None]); t[al]+=np.clip(d,-.05,.5)*.75; al=al[(np.abs(d)>.003)&(t[al]<6)]
        if not len(al): break
    hit=t<5.9; hit[hit]&=f(o[hit]+d3*t[hit,None])<.03; p=o[hit]+d3*t[hit,None]; e=.012
    n=np.stack([f(p+v(*[e*(k==a) for k in range(3)]))-f(p-v(*[e*(k==a) for k in range(3)])) for a in range(3)],-1); n/=ln(n)[:,None]+1e-6
    ids=np.argmin([g(inv(p)) for _,g in parts],0); keys=[c for c,_ in parts]
    # 음영은 방향만 보고 뚝 끊음: 왼쪽 위 밝음 / 본색 / 오른쪽 그늘 / 맨 끝 깊은 그늘
    a=n[:,0]*.86-n[:,1]*np.where(n[:,1]<0,.8,.5); fold=f(p+n*.1)<.052; lv=np.where((a>.86)|(fold&(a>.3)),0,np.where((a>.42)|fold,1,np.where(a<-.72,3,2))); g=np.isin(ids,[i for i,c in enumerate(keys) if c in GLOW]); lv[g]=np.where(n[g,2]>.8,3,np.where(n[g,2]>.45,2,1))
    I=np.full(h*w,-1); I[hit]=ids*4+lv; Z=np.full(h*w,9.); Z[hit]=t[hit]; blk=lambda a: a.reshape(H,q,W,q).transpose(0,2,1,3).reshape(H,W,-1); I,Z=blk(I),blk(Z)
    K=np.full((H,W),-1); L=np.zeros((H,W),int); D=np.full((H,W),9.)
    for y,x in zip(*np.nonzero((I>=0).sum(-1)>=q*q*.5)):
        c=I[y,x]; c=c[c>=0]; wt=np.array([3. if keys[z//4] in 'xF' else 1. for z in c]); k=np.bincount(c//4,wt).argmax(); K[y,x]=k; L[y,x]=np.bincount(c[c//4==k]%4).argmax(); D[y,x]=Z[y,x][I[y,x]//4==k].mean()
    S=K>=0
    for _ in range(2):
        P=np.pad(L,1); Q=np.pad(K,1,constant_values=-2); nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]]); sm=(np.stack([Q[:-2,1:-1],Q[2:,1:-1],Q[1:-1,:-2],Q[1:-1,2:]])==K)
        for z in range(4): L=np.where(S&(L!=z)&((nb==z)&sm).sum(0).__ge__(3),z,L)
    seen=np.zeros((H,W),bool)   # 여덟 점보다 작은 그늘 조각은 잡티라 본색으로
    for y,x in zip(*np.nonzero(S&(L<2))):
        if seen[y,x]: continue
        g=[(y,x)]; seen[y,x]=True
        for a,b in g:
            for j,i in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if 0<=j<H and 0<=i<W and not seen[j,i] and S[j,i] and L[j,i]<2 and K[j,i]==K[y,x]: seen[j,i]=True; g.append((j,i))
        if len(g)<8 and (K==K[y,x]).sum()>40:
            for a,b in g: L[a,b]=2
    im=np.zeros((H,W,4),np.uint8); mat=np.array([ord(c) for c in keys])
    for y,x in zip(*np.nonzero(S)): im[y,x]=(*F[keys[K[y,x]]][L[y,x]],255)
    if line:   # 다른 재질이 앞뒤로 겹치면 뒤쪽 점에 선을 그음
        for y,x in zip(*np.nonzero(S)):
            for a,b in ((0,1),(0,-1),(1,0),(-1,0)):
                j,i=y+a,x+b
                if 0<=j<H and 0<=i<W and S[j,i] and D[y,x]-D[j,i]>(.13 if K[j,i]!=K[y,x] else .24) and keys[K[y,x]] not in 'xF': im[y,x]=(*(np.array(F[keys[K[y,x]]][0])*.45+INK*.55).astype(int),255)
    e=np.pad(S,1); im[(e[:-2,1:-1]|e[2:,1:-1]|e[1:-1,:-2]|e[1:-1,2:])&~S]=(*INK,255); return Image.fromarray(im)
