#!/usr/bin/env python3
"""판 너머에서 상반신만 내미는 웬디고(머리, 손, 어깨)를 도트로 그려 index.html의 WEN_ART에 넣습니다. 팔은 게임에서 그때그때 그립니다.
   pip install numpy pillow; python3 tools/wendigo_art.py [미리보기.png]"""
import base64, io, os, re
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw
K=(11,8,8); D1=(36,27,25); D2=(70,56,48); M=(118,102,84); L=(176,160,132); H=(226,214,184); W_=(250,244,222)
R0=(48,10,10); R1=(98,20,17); R2=(160,38,28); G0=(40,44,42); G1=(74,80,73); G2=(118,126,112)
A0=(33,22,17); A1=(74,50,34); A2=(124,88,56); A3=(178,138,92)
HW,HH=220,206
class Ink:
    def __init__(s,w,h,seed=0,T=None,j=.7): s.im=Image.new('RGBA',(w,h)); s.d=ImageDraw.Draw(s.im); s.r=random.Random(seed); s.T=T or (lambda x,y:(x,y)); s.j=j; s.w=w; s.h=h
    def q(s,p,jit=True):
        x,y=s.T(*p[:2]); a=s.j if jit else 0; return (round(x+s.r.uniform(-a,a)),round(y+s.r.uniform(-a,a)))
    def P(s,c,*pts): s.d.polygon([s.q(p) for p in pts],fill=c+(255,))
    def L(s,c,*pts,w=1): s.d.line([s.q(p) for p in pts],fill=c+(255,),width=w)
    def spike(s,c,x,y,dx,dy,w):   # 뿌리가 굵고 끝이 뾰족한 가닥
        l=math.hypot(dx,dy) or 1; nx,ny=-dy/l*w,dx/l*w; s.P(c,(x+nx,y+ny),(x+dx*.55+nx*.5+dy*.08,y+dy*.55+ny*.5),(x+dx,y+dy),(x+dx*.5-nx*.5,y+dy*.5-ny*.5),(x-nx,y-ny))
    def outline(s,c=K):
        a=np.array(s.im); m=a[...,3]>0; o=np.zeros_like(m); o[1:]|=m[:-1]; o[:-1]|=m[1:]; o[:,1:]|=m[:,:-1]; o[:,:-1]|=m[:,1:]; a[o&~m]=(*c,255); return Image.fromarray(a)
def head(jaw=0,tilt=0,sx=1,sy=1,turn=0,seed=0,blood=1,brow=0):
    cx,cy=HW/2,104; c,n=math.cos(tilt),math.sin(tilt)
    def T(x,y): x=x*sx+turn*max(0,(y+20))*.22; y*=sy; return cx+x*c-y*n, cy+x*n+y*c
    I=Ink(HW,HH,seed,T); fix=random.Random(5)     # fix: 프레임이 바뀌어도 같은 모양, I.r: 떨리는 선
    # 뿔: 굵은 줄기에서 갈라짐, 좌우가 다르고 하나는 부러짐
    for sd,br in ((-1,[(9,-34),(17,-46),(31,-55),(43,-70),(47,-88),(42,-104)]),(1,[(9,-34),(19,-45),(35,-51),(50,-62),(58,-79),(54,-97)])):
        n_=len(br)
        for lay,(c1,dw) in enumerate(((K,2.2),(A1,0),(A2,-1.5))):
            for i in range(n_-1):
                (x0,y0),(x1,y1)=br[i],br[i+1]; w0,w1=6.4-i*1.05+dw,6.4-(i+1)*1.05+dw
                if w1<.4: continue
                off=-1.2 if lay==2 else 0; l=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/l,(x1-x0)/l
                I.P(c1,(sd*x0+sd*nx*w0+off,y0+ny*w0+off),(sd*x1+sd*nx*w1+off,y1+ny*w1+off),(sd*x1-sd*nx*w1+off,y1-ny*w1+off),(sd*x0-sd*nx*w0+off,y0-ny*w0+off))
            for i,dx,dy,w in ((1,-2,-24,3),(2,14,-20,3),(3,-12,-22,2.6),(3,17,-10,2.4),(4,-12,-16,2),(4,12,-14,2)) if sd<0 else ((1,2,-22,3),(2,-4,-27,3),(3,19,-14,2.8),(4,-13,-18,2.2)):
                if w+dw<.5: continue
                x,y=br[i]; I.spike(c1,sd*x,y,sd*dx*(1 if lay else 1.12),dy*(1 if lay else 1.1),w+dw*.8)
        for i in range(9): t=i/9*4.4; a=int(t); f=t-a; x=br[a][0]+(br[a+1][0]-br[a][0])*f; y=br[a][1]+(br[a+1][1]-br[a][1])*f; I.L(A0,(sd*x+2,y+2),(sd*x+4,y-3))
        # 뿔에 걸린 살가죽
        x,y=br[2]; I.spike(R1,sd*x,y,sd*2,17,1.6); I.spike(D1,sd*(x+7),y-6,sd*1,22,1.8)
    # 목덜미 갈기 (얼굴 뒤)
    for i in range(54):
        a=-.5+i/53*4.14; rr=fix.uniform(30,40); x=math.cos(a)*29; y=math.sin(a)*34-6; I.spike((K,(26,19,17),D1,(52,38,31))[i%4],x,y,math.cos(a)*rr*.55,abs(math.sin(a))*rr*.55+16,4.2)
    # 귀: 찢어짐
    for sd in (-1,1): I.P(K,(sd*20,-28),(sd*47,-33),(sd*41,-26),(sd*45,-20),(sd*33,-19),(sd*22,-14)); I.P(D1,(sd*24,-25),(sd*41,-31),(sd*36,-25),(sd*26,-19)); I.L(R1,(sd*27,-23),(sd*36,-27))
    J=jaw*32; W=1-jaw*.06
    # 벌어진 입 속
    I.P(K,(-25,12),(25,12),(21*W,30+J),(12,52+J),(-12,52+J),(-21*W,30+J))
    if jaw>.12:
        I.P(R0,(-17,22),(17,22),(15,32+J*.9),(8,44+J*.9),(-8,44+J*.9),(-15,32+J*.9)); I.P(R1,(-7,34+J*.55),(6,32+J*.55),(9,42+J*.9),(0,47+J),(-9,42+J*.9)); I.L(R2,(-2,36+J*.55),(-1,43+J*.9)); I.P(K,(-9,20),(9,20),(7,28+J*.5),(-7,28+J*.5))
    # 아래턱: 두 갈래 뼈와 이빨
    for sd in (-1,1):
        lit=sd<0; I.P(K,(sd*29,4),(sd*31*W,24+J*.5),(sd*25*W,44+J),(sd*10,60+J),(0,59+J),(0,50+J),(sd*11,46+J),(sd*19*W,30+J*.7),(sd*23,10))
        I.P(L if lit else D2,(sd*27,8),(sd*28*W,25+J*.5),(sd*22*W,42+J),(sd*9,57+J),(0,56+J),(0,52+J),(sd*10,49+J),(sd*19*W,36+J*.8),(sd*24*W,20+J*.4))
        I.P(H if lit else M,(sd*27,10),(sd*27*W,25+J*.5),(sd*22*W,38+J),(sd*24*W,22+J*.4)); I.P(D2 if lit else D1,(sd*15,49+J),(sd*9,57+J),(0,56+J),(0,54+J))
        I.L(D1,(sd*22*W,33+J*.8),(sd*19*W,42+J)); I.L(D1,(sd*8,51+J),(sd*7,56+J))
        for k,(x,l) in enumerate(((3,8),(7.5,13),(12,9),(15.5,11),(18.5,8),(21,7))): y=52+J-(x/21)**2*17-(J*.22 if x>14 else 0); I.spike(K,sd*x,y+2,sd*-.8,-l-1.5,2.4); I.spike(H if (lit or k<2) else L,sd*x,y+1,sd*-.8,-l,1.5); I.L(M,(sd*x+1,y),(sd*x+1,y-l*.35))
    # 찢어진 볼: 턱이 벌어지면 힘줄이 늘어남
    for sd in (-1,1):
        for k in range(4): x=26-k*2.4; I.L(R1 if k%2 else D2,(sd*x,6+k*3),(sd*(x-1.5+math.sin(k*2)*1.5),16+J*.35),(sd*(x-.5)*W,24+J*.62),w=2 if k<2 else 1)
    # 두개골: 큰 면부터. 왼쪽은 빛, 오른쪽은 어둠
    I.P(K,(-15,-43),(-5,-47),(7,-46),(17,-41),(26,-31),(31,-17),(32,-4),(29,7),(21,13),(17,26),(14,38),(6,43),(-7,43),(-15,37),(-18,25),(-22,13),(-30,7),(-33,-4),(-31,-18),(-25,-32))
    I.P(L,(-14,-41),(-4,-45),(6,-44),(15,-39),(24,-30),(29,-16),(29,-4),(26,5),(19,11),(15,25),(12,36),(5,41),(-6,41),(-13,36),(-16,24),(-20,12),(-28,5),(-31,-4),(-29,-18),(-23,-31))
    I.P(D2,(6,-44),(15,-39),(24,-30),(29,-16),(29,-4),(26,5),(19,11),(15,25),(12,36),(5,41),(3,26),(5,6),(3,-12),(7,-28))
    I.P(D1,(17,-36),(24,-30),(29,-16),(29,-4),(26,5),(19,11),(15,25),(12,36),(10,24),(13,10),(22,2),(24,-12),(20,-26))
    I.P(H,(-13,-40),(-4,-44),(1,-43),(0,-31),(-6,-24),(-19,-24),(-22,-30)); I.P(W_,(-11,-39),(-5,-42),(-4,-34),(-12,-29),(-18,-29))
    I.P(H,(-30,-4),(-27,-9),(-22,1),(-17,7),(-14,11),(-20,11),(-27,4)); I.P(W_,(-28,-3),(-26,-5),(-21,4),(-24,4))
    I.P(M,(3,-43),(7,-43),(5,-30),(8,-20),(2,-18),(0,-28))
    # 콧대와 주둥이
    I.P(H,(-5,-18),(0,-20),(1,4),(-1,20),(-9,22),(-10,6)); I.P(W_,(-4,-14),(-1,-15),(-2,8),(-5,16),(-7,6)); I.P(D2,(-14,8),(-10,8),(-9,22),(-12,33),(-15,24)); I.P(M,(-13,24),(-8,23),(-7,36),(-12,35))
    # 눈구멍: 찡그린 세모꼴, 크기가 다름
    b=brow*4
    I.P(K,(-27,-20+b*.2),(-19,-24),(-9,-17+b),(-5,-9+b),(-8,-1),(-14,3),(-22,0),(-28,-8)); I.P(K,(26,-23+b*.2),(17,-25),(8,-18+b),(4,-10+b),(7,1),(14,4),(22,-1),(28,-10))
    I.P(R0,(-24,-7),(-18,-3),(-11,-2),(-14,1),(-21,-1)); I.P(R0,(23,-9),(17,-3),(10,-1),(14,2),(21,-3))
    I.P(W_,(-30,-21),(-19,-28),(-7,-20+b),(-4,-12+b),(-9,-17+b),(-19,-23)); I.P(M,(28,-24),(17,-29),(6,-21+b),(3,-12+b),(8,-18+b),(17,-25))
    # 콧구멍
    I.P(K,(-1,20),(-8,25),(-8,33),(-3,35),(-1,29)); I.P(K,(1,20),(7,25),(8,33),(3,35),(1,29)); I.L(L,(0,19),(0,31))
    # 금과 패인 자국
    I.L(K,(-2,-45),(-4,-37),(1,-32),(-2,-25),(2,-19)); I.L(D2,(-4,-37),(-10,-34),(-12,-30)); I.L(K,(12,-39),(10,-33),(14,-28)); I.L(D1,(-26,-1),(-21,3),(-22,8)); I.L(D2,(-9,2),(-11,9),(-9,14)); I.L(D2,(-4,8),(-6,14)); I.L(K,(16,8),(13,16),(14,22))
    for i in range(16): x,y=fix.uniform(-14,-2),fix.uniform(-40,30); I.L(M,(x,y),(x+fix.uniform(-1,1),y+fix.uniform(1,3)))
    for i in range(9): x,y=fix.uniform(5,20),fix.uniform(-38,24); I.L(M,(x,y),(x-1,y+fix.uniform(2,4)))
    # 썩은 가죽 조각: 이마와 볼에 붙은 채 늘어짐
    I.P(G0,(11,-45),(20,-39),(28,-27),(31,-12),(27,-17),(24,-28),(18,-33),(14,-36)); I.P(G1,(14,-42),(20,-37),(25,-29),(20,-33)); [I.spike(G0,x,y,dx,dy,2) for x,y,dx,dy in ((29,-14,2,14),(25,-22,1,9),(27,4,3,17),(-28,4,-3,15),(22,9,2,15),(-21,11,-2,13))]
    # 윗니: 길이가 제멋대로인 긴 송곳니
    for k,(x,l) in enumerate(((-16.5,9),(-12.5,15),(-8,10),(-4,19),(0,9),(4.5,14),(9,18),(13,9),(16.5,13))):
        y=41-(abs(x)/17)**2*14; I.spike(K,x,y-3,x*.03,l+4,3.2); I.spike((W_ if x<0 else L) if k%3 else (H if x<0 else M),x,y-2,x*.03,l+1.5,2.1); I.L(D2,(x+1,y-1),(x+1,y+l*.3))
    # 피
    if blood:
        for x,y,l in ((-12,37,11),(-3,41,19),(13,33,15)): I.spike(R1,x,y,0,l*(1+jaw*.4),1.2); I.L(R2,(x,y),(x,y+l*.4))
        if jaw>.3: [I.L(L if k%2 else R2,(x,40),(x+.5,48+J*.5),(x*1.1,52+J*.85)) for k,x in enumerate((-9,2,11))]   # 늘어지는 침
    # 눈: 깊은 곳의 작은 점
    for x,y,r in ((-15,-9,1),(14,-9,0)):
        X,Y=map(round,I.T(x+turn*3,y)); I.d.rectangle([X-1-r,Y-1,X+1+r,Y+1],fill=(150,36,20,255)); I.d.rectangle([X-r,Y-1,X+r,Y],fill=(255,196,96,255)); I.d.point((X,Y),fill=(255,255,240,255))
    return I.outline()

S0=(30,28,26); S1=(66,68,60); S2=(116,120,104); S3=(168,170,148); S4=(212,212,188); C0=(20,15,13); C1=(58,48,42); C2=(120,106,88)
UW,UH=96,100
# 손가락: 마디마다 굵기가 변하는 휜 가닥. (뿌리, 마디1, 마디2, 손톱 끝)
HANDS={
 'grip':dict(w=(48,2),palm=[(30,14),(40,6),(56,6),(66,14),(64,26),(48,29),(31,26)],f=[((32,20),(20,24),(14,42),(17,64)),((40,24),(34,34),(31,54),(35,79)),((51,25),(50,36),(50,58),(53,84)),((61,22),(66,32),(68,51),(69,74)),((65,14),(80,16),(86,28),(83,46))]),
 'open':dict(w=(48,2),palm=[(33,20),(42,10),(55,10),(64,20),(63,36),(48,42),(33,36)],f=[((35,24),(16,28),(5,44),(4,64)),((38,36),(26,48),(18,66),(20,88)),((47,40),(45,54),(43,74),(47,96)),((58,37),(66,50),(71,68),(70,90)),((63,22),(80,26),(90,40),(90,58))]),
 'half':dict(w=(48,2),palm=[(32,18),(42,8),(55,8),(65,18),(65,36),(48,42),(32,36)],f=[((35,24),(20,32),(18,48),(28,60)),((38,36),(28,50),(26,66),(36,78)),((47,40),(44,56),(44,72),(50,82)),((58,37),(66,50),(66,66),(58,78)),((63,22),(78,30),(80,46),(70,60))]),
 'fist':dict(w=(48,2),palm=[(30,18),(40,8),(56,8),(67,18),(69,38),(58,50),(38,50),(28,38)],f=[((62,34),(70,44),(62,54),(50,50)),((56,40),(60,54),(50,61),(42,52)),((46,42),(47,57),(38,60),(35,49)),((36,38),(34,53),(27,52),(30,41)),((64,22),(76,34),(66,48),(52,44))]),
 'flat':dict(w=(48,6),palm=[(30,26),(42,14),(54,14),(66,26),(66,42),(48,48),(30,42)],f=[((33,30),(16,30),(4,38),(0,50)),((36,42),(22,52),(10,66),(8,82)),((47,46),(44,60),(42,78),(44,95)),((59,43),(72,54),(82,68),(86,84)),((64,28),(80,28),(91,36),(95,48))]),
 'claw':dict(w=(40,4),palm=[(26,18),(38,10),(52,14),(60,26),(54,40),(38,42),(26,32)],f=[((30,34),(32,52),(46,68),(66,74)),((38,38),(44,54),(60,64),(82,66)),((46,37),(56,48),(72,54),(93,52)),((54,30),(66,37),(80,38),(95,32)),((52,18),(66,16),(78,14),(90,6))])}
def curve(p,n=26):       # 점들을 지나는 부드러운 곡선
    p=[p[0]]+list(p)+[p[-1]]; o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in (0,1)))
    return o+[p[-1]]
def hand(k,seed=0):
    I=Ink(UW,UH,seed,None,0); h=HANDS[k]; r=random.Random(seed*7+1); jit=lambda p:(p[0]+r.uniform(-.9,.9),p[1]+r.uniform(-.9,.9))
    def dot(c,x,y,rr):
        if rr>.3: I.d.ellipse([round(x-rr),round(y-rr),round(x+rr),round(y+rr)],fill=c+(255,))
    def finger(p,k0=0):
        q=curve([jit(a) for a in p]); n=len(q)
        def wd(t): return 1.1+3.1*(1-t)**.7+.9*math.exp(-((t-.33)/.07)**2)+.8*math.exp(-((t-.66)/.06)**2) if t<.72 else 2.9*(1-(t-.72)/.28)**.8+.2
        for lay in range(4):
            for i,(x,y) in enumerate(q):
                t=i/(n-1); w=wd(t); nail=t>.74
                if lay==0: dot(K,x,y,w+1.2)
                elif lay==1: dot(C1 if nail else S0 if t>.62 else S1,x,y,w)
                elif lay==2: dot(C2 if nail else S1 if t>.62 else S2,x-w*.35,y-w*.3,w*.55)
                elif not nail and i%9<6: dot(S3 if t<.5 else S2,x-w*.6,y-w*.4,.4)
        for t in (.31,.36,.65): x,y=q[int(t*(n-1))]; w=wd(t)*.7; I.d.line([(round(x-w),round(y)),(round(x+w),round(y+1))],fill=S0+(255,))
        x,y=q[int(.73*(n-1))]; dot(R1,x,y,1.2)
    p=h['palm']; cx=sum(q[0] for q in p)/len(p); cy=sum(q[1] for q in p)/len(p); w=h['w']
    if k!='fist': [finger(((cx,cy),)+h['f'][i]) for i in (4,0,3,1,2)]
    arm=curve([(w[0],-4),(w[0],6),(cx,cy)]); blob=curve([jit((cx+(a[0]-cx)*.82,cy+(a[1]-cy)*.9)) for a in p]+[(cx+(p[0][0]-cx)*.82,cy+(p[0][1]-cy)*.9)],6)
    for lay,(c,d,o) in enumerate(((K,1.3,0),(S1,0,0),(S2,-2.6,-1.6))):
        for x,y in arm: dot(c,x+o,y,6.5+d)
        I.d.polygon([(round(cx+(x-cx)*(1+d*.07)+o),round(cy+(y-cy)*(1+d*.07)+o*.6)) for x,y in blob],fill=c+(255,))
    I.d.ellipse([round(cx+4),round(cy-2),round(cx+11),round(cy+7)],fill=S1+(255,))
    for f in h['f'][:4]:     # 손등에 팽팽하게 선 힘줄
        q=curve([(cx+(w[0]-cx)*.7,cy-10),((cx+f[0][0])/2,(cy+f[0][1])/2-3),f[0]],8); I.d.line([(round(x+1),round(y+1)) for x,y in q],fill=S0+(255,)); I.d.line([(round(x),round(y)) for x,y in q],fill=S3+(255,))
    if k=='fist': [finger(((cx+(f[0][0]-cx)*.7,cy+(f[0][1]-cy)*.3),)+f) for f in (h['f'][i] for i in (3,2,1,0,4))]
    for x,y in ((cx-7,cy+3),(cx-5,cy+5),(cx+2,cy-6)): dot(R1,x,y,1)
    return I.outline()
BW,BH=250,112
def torso(seed=0):      # 판 너머로 보이는 굽은 어깨와 갈기
    I=Ink(BW,BH,seed,lambda x,y:(BW/2+x,y),.8); f=random.Random(9)
    I.P(K,(-112,112),(-108,70),(-88,46),(-58,32),(-28,22),(28,22),(58,32),(88,46),(108,70),(112,112))
    for sd in (-1,1): I.P(S0,(sd*106,112),(sd*103,72),(sd*86,50),(sd*60,38),(sd*48,52),(sd*60,80),(sd*70,112)); I.P(S1 if sd<0 else D1,(sd*103,90),(sd*98,70),(sd*84,53),(sd*66,45),(sd*74,58),(sd*90,76)); I.L(S3 if sd<0 else S1,(sd*100,76),(sd*84,55),(sd*64,46),w=2)
    I.P(D1,(-34,60),(34,60),(44,112),(-44,112))
    for i in range(5):      # 앙상한 갈비
        y=64+i*11
        for sd in (-1,1): I.L(K,(sd*3,y+3),(sd*22,y+1),(sd*44,y+12),w=5); I.L(S2 if sd<0 else S0,(sd*3,y),(sd*12,y-3),(sd*24,y-2),(sd*36,y+4),(sd*42,y+12),w=3); I.L(S3 if sd<0 else S1,(sd*4,y-1),(sd*12,y-4),(sd*24,y-3))
    [I.P(S2,(-3,58+q*8),(3,58+q*8),(2,64+q*8),(-2,64+q*8)) for q in range(7)]
    for sd in (-1,1): I.L(K,(sd*2,58),(sd*36,47),(sd*76,54),w=8); I.L(S3 if sd<0 else S1,(sd*2,57),(sd*36,46),(sd*76,53),w=4); I.L(S4 if sd<0 else S2,(sd*4,55),(sd*36,44))
    for lay in range(3):
        for i in range(46):
            x=-96+i*192/45+f.uniform(-3,3); y=24+abs(x)**1.35*.066+lay*8+f.uniform(-4,4)
            if lay==2 and abs(x)<46: continue
            l=f.uniform(16,34); I.spike((K,(24,18,16),D1,(56,41,33),K)[(i*3+lay)%5],x,y,x*.10+f.uniform(-4,4),l,4.6)
        for i in range(24):
            x=-90+i*180/23; y=25+abs(x)**1.35*.064; I.spike((K,D1,(56,41,33))[i%3],x,y+4,x*.22+f.uniform(-3,3),-f.uniform(8,20),4) if lay==0 else 0
    return I.outline()
OUT=(20,14,12)
def door():     # 봉인의 문: 돌 문틀과 한쪽 문짝(다른 쪽은 뒤집어 씀)
    import random; from PIL import ImageDraw; r = random.Random(4); L = Image.new('RGBA', (30, 128), (0, 0, 0, 255)); d = ImageDraw.Draw(L)
    for k in range(5):
        c = [(88, 62, 42), (100, 72, 48), (78, 55, 38)][k % 3]; d.rectangle((k * 6, 0, k * 6 + 5, 128), fill=c); d.line((k * 6, 0, k * 6, 128), fill=(36, 25, 18)); d.line((k * 6 + 1, 0, k * 6 + 1, 128), fill=tuple(q + 22 for q in c))
        for _ in range(9): y = r.randrange(118); x = k * 6 + r.randrange(2, 6); d.line((x, y, x, y + r.randrange(3, 9)), fill=tuple(q - 18 for q in c))
    for y in (10, 58, 108):
        d.rectangle((0, y, 29, y + 6), fill=(92, 88, 84)); d.line((0, y, 29, y), fill=(146, 138, 126)); d.line((0, y + 6, 29, y + 6), fill=(38, 34, 32)); [d.rectangle((x, y + 2, x + 1, y + 3), fill=(186, 176, 156)) for x in range(3, 30, 8)]
    F = Image.new('RGBA', (84, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(F); C = [(118, 104, 84), (106, 93, 75), (130, 115, 93)]
    def stone(x0, y0, x1, y1): c = r.choice(C); d.rectangle((x0, y0, x1, y1), fill=OUT); d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=c); d.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=tuple(q + 26 for q in c)); d.line((x0 + 1, y1 - 1, x1 - 1, y1 - 1), fill=tuple(q - 26 for q in c))
    for y in range(12, 140, 16): stone(0, y, 12, min(139, y + 16)); stone(71, y, 83, min(139, y + 16))
    for x in range(0, 84, 14): stone(x, 0, min(83, x + 14), 12)
    return F, L
# 머리: (기울기, 턱 벌림)마다 떨리는 선으로 두 장씩. 마지막 칸은 콱 다문 순간
TILT=(-.5,-.33,-.16,0,.16,.33,.5)
HEADS=[(t,j) for j in (0,.4) for t in TILT]+[(0,.2),(0,.6),(0,.8),(0,1)]
def heads(): return [f for t,j in HEADS for f in (head(j,t,turn=t*.7,brow=j,seed=3),head(j,t,turn=t*.7,brow=j,seed=8))]+[head(0,0,1.08,.9,brow=1,seed=q) for q in (3,8)]
def statue():   # 카드 설명에 나오는 석상과, 모은 조각만 색이 돌아온 겹
    W,H=260,232; mk=lambda: Image.new('RGBA',(W,H)); a,h,c=mk(),mk(),mk(); hd=head(0,.05,seed=3); a.alpha_composite(torso(),(5,120)); a.alpha_composite(hd,(20,0))
    n=np.array(hd); m=np.zeros((HH,HW),bool)
    for col in (A0,A1,A2,A3): m|=(n[...,:3]==col).all(-1)&(n[...,3]>0)
    yy=np.arange(HH)[:,None]; n[~(m&(yy<78))]=0; h.alpha_composite(Image.fromarray(n),(20,0))
    for x,f in ((8,False),(156,True)): q=hand('grip'); q=q.transpose(Image.FLIP_LEFT_RIGHT) if f else q; a.alpha_composite(q,(x,132)); c.alpha_composite(q,(x,132))
    st=np.array(a); g=st[...,:3].astype(int)@np.array([3,6,1])/10; ramp=np.array([OUT,(52,47,44),(80,74,69),(110,103,95),(138,130,120)]); al=st[...,3].copy(); st[...,:3]=ramp[np.clip((g/46).astype(int),0,4)]; st[...,3]=al
    core=mk(); d=ImageDraw.Draw(core)
    for r,col in ((13,(74,18,18)),(10,(150,40,34)),(7,(216,67,58)),(4,(255,143,46)),(2,(255,236,170))): d.polygon([(130-r,196-r*.5),(130-r*.5,196-r),(130,196-r*.6),(130+r*.5,196-r),(130+r,196-r*.4),(130+r*.7,196+r*.5),(130,196+r*1.2),(130-r*.7,196+r*.5)],fill=col+(255,))
    return Image.fromarray(st),h,c,core
def icon(kind):   # 조각 카드 40×40: 부러진 뿔 한 짝, 잘린 손
    if kind=='iHorn':
        I=Ink(40,40,2,None,0); br=[(6,37),(14,28),(22,22),(29,14),(31,3)]
        for c,dw,o in ((K,1.4,0),(A1,0,0),(A2,-1.6,-1)):
            for i in range(4): (x0,y0),(x1,y1)=br[i:i+2]; w0,w1=5-i*.9+dw,4.1-i*.9+dw; l=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/l,(x1-x0)/l; I.P(c,(x0+nx*w0+o,y0+ny*w0+o),(x1+nx*w1+o,y1+ny*w1+o),(x1-nx*w1+o,y1-ny*w1+o),(x0-nx*w0+o,y0-ny*w0+o))
            for x,y,dx,dy,w in ((14,28,-3,-14,2.4),(21,22,-3,-15,2.4),(27,17,11,-6,2.2),(30,10,-8,-7,2)): I.spike(c,x+o,y+o,dx,dy,max(.6,w+dw*.7))
        return I.im
    return hand('open').crop((0,0,96,98)).resize((40,40),0)
def pack(fs,cols):
    w,h=fs[0].size; o=Image.new('RGBA',(w*cols,h*((len(fs)+cols-1)//cols))); [o.paste(f,(i%cols*w,i//cols*h)) for i,f in enumerate(fs)]; return o
def uri(im):
    b=io.BytesIO(); im.quantize(56,method=2,dither=0).convert('RGBA').save(b,'WEBP',lossless=True,quality=100,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def main():
    import sys, json; fs=heads(); hs=[hand(k,q) for k in HANDS for q in (0,1)]
    if len(sys.argv)>1:
        st=statue(); o=Image.new('RGBA',(1100,460),(22,16,14,255)); [o.alpha_composite(f,(i*220,0)) for i,f in enumerate(fs[1::8])]; [o.alpha_composite(q,(x,220)) for x in (0,280) for q in ((st[0],) if x==0 else st)]; [o.alpha_composite(icon(k).resize((120,120),0),(560+i*130,220)) for i,k in enumerate(('iHorn','iClaw'))]; o.save(sys.argv[1]); return
    C=8; js="const WEN_ART = '"+uri(pack(fs,C))+"', WEN_HANDS = '"+uri(pack(hs,4))+"', WEN_BODY = '"+uri(pack([torso(0),torso(1)],1))+"', WEN_W = %d, WEN_H = %d, WEN_COL = %d, WEN_HEAD = %s, WEN_POSE = %s;"%(HW,HH,C,json.dumps(HEADS),json.dumps(list(HANDS)))
    P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html'); s=open(P,encoding='utf-8').read(); s,n=re.subn(r'^const WEN_ART = .*;$',lambda m: js,s,flags=re.M); assert n==1
    L=[HEADS.index(q)*2+i%2 for i,q in enumerate(((0,0),(0,.2),(0,.6),(0,1),(0,1),(0,1),(0,1),(0,.8),(0,.2),(0,0)))]   # 결과 창에서 포효
    s,n=re.subn(r'(?<=@keyframes wenroar \{).*?(?= \} /\*wen\*/)',lambda m: ' '+' '.join('%.1f%% { background-position: -%dpx -%dpx; }'%(i*100/len(L),q%C*HW,q//C*HH) for i,q in enumerate(L)),s); assert n==1; open(P,'w',encoding='utf-8').write(s); print(len(fs),'heads','WEN_ART',len(js)//1024,'KB')
if __name__=='__main__': main()
