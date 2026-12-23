"""'정교' 말 전용 렌더러: 세 배로 조각한 뒤 도트마다 재질과 명암 단계를 하나로 정리해 48x72로 찍습니다(디더링 없음)."""
import numpy as np
from PIL import Image
import card_art
from card_art import v, ln, rx, ry, rz, GLOW, hx
R=card_art.RAMPS
SHINY='sykcbrAZg'
def ramp(c,n=9):
    a=np.array(R[c],float); x=np.linspace(0,5,n); i=np.minimum(x.astype(int),4); f=(x-i)[:,None]; return (a[i]*(1-f)+a[i+1]*f).round().astype(int)
def hq(parts,view,W=48,H=72,sc=29.25,at=(0,.2),dark=1,q=3):
    w,h=W*q,H*q; s=sc*q; ys,xs=np.mgrid[0:h,0:w].astype(np.float32); o=np.stack([(xs-(w-1)/2)/s+at[0],-(ys-(h-1)/2)/s+at[1],np.full_like(xs,3)],-1).reshape(-1,3); yaw,pit,rol=view
    inv=lambda p: rx(ry(rz(p,rol),yaw),pit); f=lambda p: np.min([g(inv(p)) for _,g in parts],0); d3=v(0,0,-1)
    t=np.zeros(len(o),np.float32); al=np.arange(len(o))
    for _ in range(80):
        d=f(o[al]+d3*t[al,None]); t[al]+=np.clip(d,-.05,.5)*.75; al=al[(np.abs(d)>.002)&(t[al]<6)]
        if not len(al): break
    hit=(t<5.9); hit[hit]&=f(o[hit]+d3*t[hit,None])<.02; p=o[hit]+d3*t[hit,None]; e=.01
    n=np.stack([f(p+v(*[e*(k==a) for k in range(3)]))-f(p-v(*[e*(k==a) for k in range(3)])) for a in range(3)],-1); n/=ln(n)[:,None]+1e-6
    Li=v(-.55,.72,.6); Li/=ln(Li); ao=np.ones(len(p)); sh=np.ones(len(p)); tt=.06
    for z in (.06,.14,.28): ao-=np.clip(z-f(p+n*z),0,z)/z*.26
    for _ in range(12): sh=np.minimum(sh,np.clip(f(p+n*.03+Li*tt)*9/tt,0,1)); tt+=.08
    dif=np.clip(n@Li,0,1)*(.3+.7*sh); hv=Li+v(0,0,1); hv/=ln(hv); sp=np.clip(n@hv,0,1); rim=np.clip(1-n[:,2],0,1)**2.2*np.clip(n[:,0]*.8+n[:,1]*.5,0,1); front=np.clip(n[:,2],0,1)
    ids=np.argmin([g(inv(p)) for _,g in parts],0); keys=[c for c,_ in parts]; L=np.zeros(len(p))
    for i,c in enumerate(keys):
        k=ids==i
        if not k.any(): continue
        if c in GLOW: L[k]=front[k]**1.3
        else: L[k]=((.13+dif[k]*.72+np.clip(n[k,1]*.5+.5,0,1)*.13)*np.clip(ao[k],.15,1)+(sp[k]**(40 if c in SHINY else 14)*sh[k]*(.5 if c in SHINY else .1))+rim[k]*.3)*(1 if c in 'AZx' else dark)
    I=np.full(h*w,-1); I[hit]=ids; LL=np.zeros(h*w); LL[hit]=L; Z=np.full(h*w,9.); Z[hit]=t[hit]
    blk=lambda a: a.reshape(H,q,W,q).transpose(0,2,1,3).reshape(H,W,-1); I,LL,Z=blk(I),blk(LL),blk(Z)
    kid=np.full((H,W),-1); lum=np.zeros((H,W)); dep=np.full((H,W),9.)
    for y,x in zip(*np.nonzero((I>=0).sum(-1)>=q*q*.45)):
        a=I[y,x]; g=a[a>=0]; b=np.bincount(g).argmax(); kid[y,x]=b; m=a==b; lum[y,x]=LL[y,x][m].mean(); dep[y,x]=Z[y,x][m].mean()
    solid=kid>=0; N=9; lv=np.clip(np.floor(lum*N*.95+.1),0,N-1).astype(int)
    # 뒤쪽 조각이 앞 조각과 만나는 곳은 한 단계씩 어둡게: 겹친 모양이 또렷해짐
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        a=np.roll(dep,(dy,dx),(0,1)); s2=np.roll(solid,(dy,dx),(0,1)); lv=np.where(solid&s2&(dep-a>.09),np.maximum(lv-3,0),lv)
    for _ in range(2):   # 외톨이 점 정리
        P=np.pad(lv,1,mode='edge'); K=np.pad(kid,1,constant_values=-2); nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]]); nk=np.stack([K[:-2,1:-1],K[2:,1:-1],K[1:-1,:-2],K[1:-1,2:]])==kid
        up=(nk&(nb>lv)).sum(0); dn=(nk&(nb<lv)).sum(0); lv=np.where(up>=3,lv+1,np.where(dn>=3,lv-1,lv)); lv=np.clip(lv,0,N-1)
    im=np.zeros((H,W,4),np.uint8); rp=[ramp(c,N) for c in keys]
    for y,x in zip(*np.nonzero(solid)): im[y,x]=(*rp[kid[y,x]][lv[y,x]],255)
    # 테두리: 안쪽 재질의 가장 어두운 색. 빛 받는 왼쪽 위는 조금 밝게
    P=np.pad(kid,1,constant_values=-1); out=np.array(hx('120d14'))
    for y,x in zip(*np.nonzero(~solid)):
        c=[P[y+1+a,x+1+b] for a,b in ((1,0),(0,1),(0,-1),(-1,0))]; c=[z for z in c if z>=0]
        if c: im[y,x]=(*(rp[c[0]][0]*.55+out*.45).astype(int),255)
    return Image.fromarray(im)
