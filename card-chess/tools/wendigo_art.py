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
HW,HH=184,172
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
S0=(30,28,26); S1=(66,68,60); S2=(116,120,104); S3=(168,170,148); S4=(212,212,188); C0=(20,15,13); C1=(58,48,42); C2=(120,106,88)
UW,UH=96,100
def curve(p,n=26):       # 점들을 지나는 부드러운 곡선
    p=[p[0]]+list(p)+[p[-1]]; o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in (0,1)))
    return o+[p[-1]]
def head(jaw=0,tilt=0,sx=1,sy=1,turn=0,seed=0,brow=0):
    sx*=.74; sy*=.74; cx,cy=HW/2,82; c,n=math.cos(tilt),math.sin(tilt)
    def T(x,y): x=x*sx+turn*max(0,(y+25))*.24; y*=sy; return cx+x*c-y*n, cy+x*n+y*c
    I=Ink(HW,HH,seed,T,.45); fix=random.Random(5)
    # 뿔: 바깥으로 크게 벌어졌다가 위로 휘고, 줄기 위쪽으로 가지가 섬
    beam=curve([(8,-38),(20,-50),(44,-55),(68,-63),(84,-80),(84,-99)],8); m=len(beam)
    for sd in (-1,1):
        tn=((.10,2,-20,2.6),(.34,-2,-34,3),(.54,1,-34,2.8),(.72,5,-27,2.4),(.86,13,-14,2)) if sd<0 else ((.10,2,-19,2.6),(.34,-1,-37,3),(.54,3,-22,2.8),(.72,6,-30,2.4))
        for c1,dw,o in ((K,1.6,0),(A1,0,0),(A2,-1.5,-1),(A3,-2.7,-1.4)):
            for i in range(m-1):
                (x0,y0),(x1,y1)=beam[i],beam[i+1]; w0,w1=5.4-4*i/m+dw,5.4-4*(i+1)/m+dw
                if w1<.35: continue
                l=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/l,(x1-x0)/l; I.P(c1,*[(sd*(x+q*nx*w)+o,y+q*ny*w+o) for x,y,w,q in ((x0,y0,w0,1),(x1,y1,w1,1),(x1,y1,w1,-1),(x0,y0,w0,-1))])
            for t,dx,dy,w in tn:
                if w+dw*.8>.4: x,y=beam[int(t*(m-1))]; I.spike(c1,sd*x+o,y+o,sd*dx,dy*(1.05 if c1==K else 1),w+dw*.8)
        I.P(K,(sd*3,-36),(sd*14,-38),(sd*15,-43),(sd*5,-44)); I.P(M if sd<0 else D2,(sd*4,-37),(sd*13,-39),(sd*13,-42),(sd*6,-43))
        x,y=beam[int(.45*m)]; I.spike(D1,sd*x,y+2,sd*1,20,1.8); I.spike(R1,sd*(x+5),y+1,0,12,1.2)
    # 목덜미 털 (목이 가늘게 이어짐)
    for i in range(44): x=-26+i*52/43; I.spike((K,(26,19,17),D1,(52,38,31))[i%4],x,-10+fix.uniform(-8,18),x*.35,fix.uniform(38,58)-abs(x)*.5,4)
    # 귀: 옆으로 처진 긴 사슴 귀
    for sd in (-1,1):
        I.P(K,(sd*20,-28),(sd*34,-35),(sd*54,-30),(sd*62,-20),(sd*48,-17),(sd*30,-18)); I.P(D2,(sd*24,-27),(sd*35,-32),(sd*52,-28),(sd*58,-21),(sd*46,-20),(sd*30,-21)); I.P(R0,(sd*30,-26),(sd*48,-26),(sd*53,-22),(sd*36,-21)); I.P(K,(sd*44,-31),(sd*47,-25),(sd*50,-30))
    J=jaw*30
    # 아래턱: 가늘고 긴 두 가닥이 끝에서 만남
    if jaw>.05: I.P(K,(-15,14),(15,14),(8,60+J),(-8,60+J)); I.P(R0,(-11,20),(11,20),(6,56+J),(-6,56+J)); I.P(R1,(-4,34+J*.4),(4,34+J*.4),(5,52+J),(0,57+J),(-5,52+J)); I.L(R2,(0,38+J*.4),(0,52+J))
    for sd in (-1,1):
        lit=sd<0; I.P(K,(sd*24,0),(sd*22,20+J*.4),(sd*12,58+J),(sd*6,70+J),(0,70+J),(0,62+J),(sd*6,52+J),(sd*14,18+J*.3)); I.P(L if lit else D2,(sd*22,4),(sd*20,20+J*.4),(sd*10,57+J),(sd*5,68+J),(0,68+J),(0,64+J),(sd*6,55+J),(sd*15,20+J*.3)); I.L(H if lit else M,(sd*20,10),(sd*18,22+J*.4),(sd*10,54+J))
        if jaw>.05: [I.spike(H if lit else L,sd*x,y+J*k,sd*-1.5,-l,1.5) for x,y,k,l in ((9,50,.95,7),(6.5,57,1,10),(12,40,.75,5),(2.5,62,1,6))]
    # 두개골: 눈두덩이 제일 넓고, 주둥이는 길고 좁게 내려감
    def both(c1,p): [I.P(c1,*[(sd*x,y) for x,y in p]) for sd in (-1,1)]
    O=[(0,-46),(12,-44),(19,-36),(25,-27),(33,-20),(33,-8),(26,1),(19,8),(14,22),(12,38),(13,50),(9,60),(3,58),(0,52)]
    both(K,[(0,-48),(13,-46),(21,-37),(27,-29),(35,-21),(35,-7),(28,3),(21,10),(16,23),(14,38),(15,51),(10,62),(2,60),(0,56)]); I.P(L,*[(-x,y) for x,y in O]); I.P(D2,*O)
    I.P(H,(0,-45),(-11,-42),(-17,-34),(-14,-22),(-7,-14),(-6,20),(-7,40),(0,40)); I.P(W_,(-3,-42),(-10,-39),(-13,-31),(-9,-22),(-4,-16),(-3,10),(-1,24),(0,-10)); I.P(M,(0,-45),(8,-43),(9,-30),(5,-16),(6,18),(5,38),(0,40)); I.P(L,(0,-44),(3,-40),(2,-18),(3,14),(1,26),(0,20))
    I.P(D1,(14,-40),(19,-36),(25,-27),(32,-20),(32,-8),(26,1),(19,8),(14,22),(12,38),(9,38),(10,18),(14,4),(20,-8),(17,-26))
    I.P(M,(-26,1),(-19,8),(-14,22),(-12,38),(-10,38),(-10,18),(-14,6)); I.P(H,(-32,-9),(-26,-1),(-18,6),(-15,2),(-24,-4)); I.L(D2,(-13,10),(-10,26),(-10,40)); I.L(K,(9,12),(8,30))
    # 눈구멍: 옆을 향한 크고 둥근 구멍, 뼈 테두리
    b=brow*3
    for sd in (-1,1):
        I.P(H if sd<0 else M,(sd*10,-15+b),(sd*19,-25+b),(sd*31,-29),(sd*35,-20),(sd*32,-7),(sd*24,-1),(sd*16,-4)); I.P(W_ if sd<0 else L,(sd*11,-16+b),(sd*19,-25+b),(sd*31,-29),(sd*32,-26),(sd*20,-21+b),(sd*13,-13+b)); I.P(K,(sd*12,-13+b),(sd*20,-20+b),(sd*31,-24),(sd*32,-17),(sd*29,-8),(sd*23,-4),(sd*17,-6)); I.P(R0,(sd*18,-8),(sd*23,-6),(sd*28,-9),(sd*24,-9)); I.L(K,(sd*30,-8),(sd*27,4))
    # 코: 길게 뚫린 물방울 구멍과 끝에서 갈라진 두 가닥
    I.P(K,(0,24),(-4,31),(-6,42),(-5,51),(-2,57),(0,62),(2,57),(5,51),(6,42),(4,31)); I.P(D1,(-1,34),(-4,42),(-3,50),(-1,50)); I.L(L,(0,27),(0,38))
    # 금, 이마 봉합선
    I.L(D2,(0,-45),(1,-38),(-1,-31),(1,-24),(0,-16)); I.L(K,(-5,-42),(-8,-34),(-5,-28),(-9,-23)); I.L(D1,(9,-40),(12,-33),(9,-27)); I.L(D2,(-6,-2),(-8,8),(-5,14)); I.L(K,(-17,8),(-13,14),(-15,20))
    for i in range(12): x,y=fix.uniform(-9,-2),fix.uniform(-36,20); I.L(M,(x,y),(x,y+fix.uniform(1,3)))
    # 어금니 줄은 옆면에 작게, 송곳니는 앞에 두 쌍만
    for sd in (-1,1):
        for k in range(4): y=16+k*6; x=16-k*.9; I.P(K,(sd*(x-3),y),(sd*(x+2),y),(sd*(x+2),y+5),(sd*(x-3),y+5)); I.P(H if sd<0 else M,(sd*(x-2),y+1),(sd*(x+1),y+1),(sd*x,y+4),(sd*(x-2),y+4))
        I.spike(K,sd*11,51,sd*-1,21,3); I.spike(W_ if sd<0 else L,sd*11,52,sd*-1,17,1.9); I.spike(K,sd*6.5,57,0,11,2.3); I.spike(H if sd<0 else M,sd*6.5,58,0,8,1.4)
    # 피눈물과 주둥이 피, 이마에 남은 가죽
    I.spike(R1,-20,-5,2,24,1.3); I.spike(R1,22,-5,-3,20,1.3); I.spike(R1,-10,60,0,16,1.2); I.spike(R1,4,60,0,12,1.1); I.L(R2,(-20,-5),(-19,4))
    I.P(G0,(13,-43),(20,-35),(26,-27),(24,-30),(17,-33),(12,-38)); I.spike(G0,31,-8,1,17,2.2); I.spike(G0,-30,-6,-1,13,2)
    for sd in (-1,1):
        X,Y=map(round,I.T(sd*22+turn*3,-12)); I.d.rectangle([X-1,Y-1,X+1,Y+1],fill=(150,36,20,255)); I.d.point([(X,Y),(X-1,Y),(X,Y-1)],fill=(255,196,96,255)); I.d.point((X,Y),fill=(255,255,240,255))
    return I.outline()
# 손: 손목 → 길쭉한 손등 → 마디 줄 → 네 손가락, 엄지는 손목 가까이 옆에서
KN=[(33,43),(42,47),(52,47),(61,42)]
def F(a,b,c,d): return (a,b,c,d)
HANDS={
 'open':dict(f=[(KN[0],(23,58),(17,72),(13,88)),(KN[1],(37,65),(33,81),(30,98)),(KN[2],(54,66),(54,83),(53,99)),(KN[3],(70,58),(75,72),(77,89))],th=((60,20),(74,28),(83,41),(84,57))),
 'grip':dict(f=[(KN[0],(27,54),(26,69),(28,83)),(KN[1],(39,60),(38,76),(39,92)),(KN[2],(54,60),(54,77),(53,94)),(KN[3],(66,54),(68,69),(66,84))],th=((60,20),(75,27),(82,39),(79,54))),
 'half':dict(f=[(KN[0],(24,57),(24,71),(34,80)),(KN[1],(37,64),(37,79),(44,89)),(KN[2],(55,65),(57,79),(51,90)),(KN[3],(70,57),(71,71),(62,81))],th=((60,20),(75,28),(80,43),(71,55))),
 'flat':dict(f=[(KN[0],(17,54),(7,65),(0,80)),(KN[1],(34,65),(27,81),(22,98)),(KN[2],(56,66),(58,83),(59,99)),(KN[3],(75,54),(84,66),(90,82))],th=((60,20),(77,24),(89,33),(95,47))),
 'claw':dict(f=[(KN[0],(36,60),(50,72),(70,76)),(KN[1],(50,58),(66,67),(86,67)),(KN[2],(63,53),(78,58),(95,54)),(KN[3],(72,43),(83,43),(95,36))],th=((60,20),(74,18),(84,13),(92,4))),
 'fist':dict(f=[],th=())}
def hand(k,seed=0):
    I=Ink(UW,UH,seed,None,0); h=HANDS[k]; r=random.Random(seed*7+1); jit=lambda p:(p[0]+r.uniform(-.6,.6),p[1]+r.uniform(-.6,.6))
    def dot(c,x,y,w):
        if w>.3: I.d.ellipse([round(x-w),round(y-w),round(x+w),round(y+w)],fill=c+(255,))
    poly=lambda c,p: I.d.polygon([(round(x),round(y)) for x,y in p],fill=c+(255,)); line=lambda c,p,w=1: I.d.line([(round(x),round(y)) for x,y in p],fill=c+(255,),width=w)
    def seg(a,b,w0,w1,c,o=0): 
        n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])*1.5)); [dot(c,a[0]+(b[0]-a[0])*i/n+o,a[1]+(b[1]-a[1])*i/n+o*.6,w0+(w1-w0)*i/n) for i in range(n+1)]
    def finger(p,big=0):
        a,b,c,t=map(jit,p); W=[(a,b,3.5+big,2.7+big),(b,c,3+big,2.3)]
        for q in W: seg(*q,K) if 0 else seg(q[0],q[1],q[2]+1.3,q[3]+1.3,K)
        l=math.hypot(t[0]-c[0],t[1]-c[1]); I.spike(K,c[0],c[1],(t[0]-c[0])*1.05,(t[1]-c[1])*1.05,3.6); 
        for q in W: seg(q[0],q[1],q[2],q[3],S1)
        for q in W: seg(q[0],q[1],q[2]*.55,q[3]*.5,S2,-1)
        dot(S1,*b,3.3+big*.6); dot(S2,b[0]-.8,b[1]-.8,2); line(S0,[(b[0]-2,b[1]+1),(b[0]+2,b[1]+1)])    # 굵어진 마디와 주름
        I.spike(C1,c[0],c[1],t[0]-c[0],t[1]-c[1],2.5); I.spike(C2,c[0]-.8,c[1],(t[0]-c[0])*.8,(t[1]-c[1])*.8,.9); line(R0,[(c[0]-2,c[1]),(c[0]+2,c[1])])
    back=[(42,-4),(42,8),(36,20),(30,34),(29,43),(36,48),(47,51),(58,48),(65,42),(64,32),(60,18),(54,8),(54,-4)]; jb=[jit(p) for p in back]; mid=48
    if h['th']: finger(h['th'],.6)
    for i in (0,3,1,2):
        if h['f']: finger(h['f'][i])
    g=lambda z: [(mid+(x-mid)*z,y+(1.5 if y>40 else 0)*(z>1)) for x,y in jb]
    poly(K,g(1.10)); poly(S1,g(1)); poly(S2,[(x if x<50 else 50+(x-50)*.45,y-2 if y>40 else y) for x,y in g(.92)]); poly(S0,[(58,16),(63,32),(64,41),(60,44),(59,30)])
    for i,(x,y) in enumerate(KN): line(S0,[(47+i*1.4,12),(x+1,y-3)],2); line(S3 if i<3 else S2,[(46+i*1.4,12),(x,y-3)])
    if k!='fist':
        for i,(x,y) in enumerate(KN): dot(K,x,y+1,4); dot(S1,x,y,3.6); dot(S2,x-.6,y-.8,2.6); dot(S3,x-1,y-1.6,1)
    else:       # 주먹: 마디 줄 아래로 접힌 네 손가락, 엄지가 가로지름
        for i,x in ((0,32),(3,62),(1,42),(2,52)):
            top=44-(i in (0,3))*2; bot=66-(i in (0,3))*4; seg((x,top+2),(x+(47-x)*.12,bot),6.2,5.2,K); seg((x,top+2),(x+(47-x)*.12,bot),5,4.2,S1); seg((x-1,top+1),(x-1+(47-x)*.12,bot-3),2.8,2,S2); dot(S3,x-1,top-1,1.4); line(S0,[(x-3,top+11),(x+3,top+11)])
            I.spike(K,x+(47-x)*.12,bot+2,(47-x)*.05,-11,3); I.spike(C1,x+(47-x)*.12,bot+2,(47-x)*.05,-9.5,2)
        seg((66,30),(70,46),4.8,4.6,K); seg((70,46),(56,57),4.6,4,K); seg((66,30),(70,46),3.6,3.4,S1); seg((70,46),(57,56),3.4,2.8,S1); seg((65,31),(68,45),1.6,1.4,S2); I.spike(K,58,56,-15,4,3.6); I.spike(C1,58,56,-13,3.4,2.4)
    line(R1,[(41,30),(44,37)]); line(R1,[(46,26),(47,30)])
    return I.outline()
TW,TH=230,150
def torso(seed=0):   # y=0은 목 뿌리 위, 어깨 관절은 (±64, 44)
    I=Ink(TW,TH,seed,lambda x,y:(TW/2+x,y),.4); f=random.Random(4); P,Ln=I.P,I.L
    both=lambda c1,p:[P(c1,*[(sd*x,y) for x,y in p]) for sd in (-1,1)]
    def two(p,l,r): P(l,*[(-x,y) for x,y in p]); P(r,*p)
    # 뒤로 솟은 굽은 등과 등갈기
    both(K,[(0,2),(20,6),(44,18),(66,28),(78,42),(74,62),(56,80),(48,110),(46,150),(0,150)]); both((26,20,18),[(0,6),(20,10),(44,22),(66,33),(73,44),(68,58),(52,76),(44,110),(42,150),(0,150)])
    for i in range(30): x=-62+i*124/29; I.spike((K,D1,(56,41,33))[i%3],x,12+abs(x)**1.4*.055,x*.12+f.uniform(-3,3),-f.uniform(7,17),3.4)
    # 몸통 가죽: 어깨에서 허리로 급히 좁아짐
    two([(0,34),(30,34),(58,38),(62,52),(50,66),(45,90),(36,118),(30,150),(0,150)],S1,S0)
    P(S2,(-6,36),(-32,37),(-54,42),(-56,50),(-44,60),(-38,84),(-31,108),(-22,112),(-10,60))
    # 홀쭉하게 꺼진 배
    both(K,[(0,104),(12,108),(24,120),(26,150),(0,150)]); both(S0,[(0,112),(9,114),(18,124),(19,150),(0,150)])
    # 갈비뼈: 사이가 깊게 패임
    for i in range(6):
        y=54+i*10.5; a=(40,44,44,41,37,31)[i]
        for sd in (-1,1):
            c=[(sd*5,y+4),(sd*a*.45,y-1),(sd*a*.85,y+2),(sd*a,y+10)]
            I.d.line([I.q((x,yy+4)) for x,yy in curve(c,5)],fill=K+(255,),width=4); I.d.line([I.q((x,yy),False) for x,yy in curve(c,5)],fill=(S2 if sd<0 else S1)+(255,),width=4); I.d.line([I.q((x,yy-1),False) for x,yy in curve(c[:3],5)],fill=(S4 if sd<0 else S2)+(255,),width=1)
    # 가슴뼈
    P(K,(-5,44),(5,44),(4,100),(0,112),(-4,100)); P(S3,(-4,45),(3,45),(2,99),(0,108),(-3,99)); [Ln(S0,(-3,y),(2,y)) for y in range(54,104,10)]
    # 쇄골과 어깨뼈
    for sd in (-1,1):
        for w,c1,o in ((8,K,1),(5,S2 if sd<0 else S1,0),(1,S4 if sd<0 else S3,-2)): I.d.line([I.q((x,y+o),False) for x,y in curve([(sd*4,46),(sd*24,38),(sd*44,40),(sd*64,37)],6)],fill=c1+(255,),width=w)
        P(K,(sd*54,34),(sd*66,31),(sd*76,38),(sd*77,50),(sd*68,57),(sd*56,52)); P(S2 if sd<0 else S1,(sd*56,36),(sd*66,33),(sd*74,40),(sd*75,49),(sd*67,55),(sd*57,50)); P(S3 if sd<0 else S2,(-sd*0+sd*58,37),(sd*66,35),(sd*(72 if sd<0 else 66),41),(sd*62,44))
    # 앞으로 숙인 목: 머리 뒤에 가려지고, 굽은 등의 갈기만 솟음
    P(S0,(-16,22),(16,22),(20,44),(0,52),(-20,44)); [Ln(S2,(x*.8,24),(x,46),w=2) for x in (-12,-4,8)]
    for i in range(34): x=-40+(i*17%34)*80/33; I.spike((K,D1,(56,41,33),(26,20,18))[i%4],x,26,x*.25+f.uniform(-3,3),-(20-abs(x)*.28)-f.uniform(8,18),4.5)
    for i in range(26): x=-30+(i*11%26)*60/25; I.spike((K,(36,27,25),(56,41,33),(26,19,17))[i%4],x,22,x*.2+f.uniform(-3,3),f.uniform(14,26),4.5)
    # 어깨를 덮은 해진 털가죽
    for sd in (-1,1):
        for lay in range(2):
            for i in range(17): t=i/16; x=16+t*62; y=22+t*13+lay*5+f.uniform(-2,2); I.spike((K,(36,27,25),(56,41,33),(26,19,17))[(i+lay)%4],sd*x,y,sd*f.uniform(1,7),f.uniform(12,20)+(9 if i%4==0 else 0),3.6)
    for x,y in ((-34,70),(-28,92),(22,82)): I.spike(R1,x,y,0,10,1.2)
    return I.outline()
# 거미처럼 세운 손: 손등은 짧게 접혀 보이고, 손가락이 위로 꺾였다가 발톱이 판에 박힘
SP=[(35,34),(43,38),(53,38),(61,33)]
SPIDER={
 'dig':dict(k=SP,f=[(SP[0],(17,24),(8,44),(4,66)),(SP[1],(30,36),(25,60),(23,82)),(SP[2],(59,38),(59,62),(56,84)),(SP[3],(77,25),(83,46),(82,68))],th=((60,18),(78,10),(91,22),(95,42))),
 'dig2':dict(k=SP,f=[(SP[0],(14,30),(2,46),(0,64)),(SP[1],(31,42),(20,64),(14,84)),(SP[2],(61,42),(66,66),(66,88)),(SP[3],(80,28),(91,48),(93,68))],th=((60,18),(76,8),(90,14),(96,32)))}
SPIDER['reach']=SPIDER['dig2']
def spider(k,seed=0):
    I=Ink(UW,UH,seed,None,0); h=SPIDER[k]; r=random.Random(seed*7+1); jit=lambda p:(p[0]+r.uniform(-.6,.6),p[1]+r.uniform(-.6,.6))
    def dot(c,x,y,w): I.d.ellipse([round(x-w),round(y-w),round(x+w),round(y+w)],fill=c+(255,))
    poly=lambda c,p: I.d.polygon([(round(x),round(y)) for x,y in p],fill=c+(255,)); line=lambda c,p,w=1: I.d.line([(round(x),round(y)) for x,y in p],fill=c+(255,),width=w)
    def seg(a,b,w0,w1,c,o=0):
        n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])*1.5)); [dot(c,a[0]+(b[0]-a[0])*i/n+o,a[1]+(b[1]-a[1])*i/n+o*.6,w0+(w1-w0)*i/n) for i in range(n+1)]
    # 손등이 먼저(뒤), 손가락이 앞으로 넘어옴
    B=[(42,-6),(41,6),(34,20),(31,33),(38,40),(48,42),(58,40),(65,32),(63,18),(55,6),(54,-6)]
    poly(K,[(48+(x-48)*1.12,y+1) for x,y in B]); poly(S0,B); poly(S1,[(48+(x-49)*.8,y-2) for x,y in B])
    for i,(x,y) in enumerate(h['k']): line(K,[(46+i*1.5,4),(x+1,y-2)],2); line(S3 if i<2 else S2,[(45+i*1.5,4),(x,y-2)])
    def finger(p,far=0):
        a,b,c,t=map(jit,p); seg(a,b,4.6,4.6,K); seg(b,c,4.6,3.6,K); I.spike(K,c[0],c[1],(t[0]-c[0])*1.05,(t[1]-c[1])*1.05,3.7)
        seg(a,b,3.4,3.3,S1); seg(a,b,1.8,1.8,S3 if not far else S2,-1)            # 위를 보는 첫 마디는 밝게
        seg(b,c,3.3,2.4,S0 if far else S1); seg(b,c,1.3,1,S2,-1.2); m=((b[0]+c[0])/2,(b[1]+c[1])/2); line(S0,[(m[0]-2,m[1]),(m[0]+2,m[1])])
        dot(S1,*b,3.7); dot(S2,b[0]-.5,b[1]-1,2.6); line(S3,[(b[0]-2,b[1]-2),(b[0]+1,b[1]-3)]); line(S0,[(b[0]-2,b[1]+2),(b[0]+2,b[1]+1)])   # 솟은 마디
        I.spike(C1,c[0],c[1],t[0]-c[0],t[1]-c[1],2.6); I.spike(C2,c[0]-.8,c[1],(t[0]-c[0])*.8,(t[1]-c[1])*.8,.9); line(R0,[(c[0]-2,c[1]),(c[0]+2,c[1])])
    finger(h['th'],1)
    for i in (0,3,1,2): finger(h['f'][i],i==3)
    # 박힌 자리
    for q in (h['f']+[h['th']] if k!='reach' else []):
        x,y=q[3]; I.d.ellipse([x-3,y-2,x+3,y+1],fill=K+(255,))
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
def heads(): return [f for t,j in HEADS for f in (head(j,t,turn=t*.6,brow=j,seed=3),head(j,t,turn=t*.6,brow=j,seed=8))]+[head(0,0,1.08,.9,brow=1,seed=q) for q in (3,8)]
def statue():   # 카드 설명에 나오는 석상과, 모은 조각만 색이 돌아온 겹
    W,H=260,232; mk=lambda: Image.new('RGBA',(W,H)); a,h,c=mk(),mk(),mk(); hd=head(0,.05,seed=3); a.alpha_composite(torso(),(15,92)); a.alpha_composite(hd,(38,4))
    n=np.array(hd); m=np.zeros((HH,HW),bool)
    for col in (A0,A1,A2,A3): m|=(n[...,:3]==col).all(-1)&(n[...,3]>0)
    yy=np.arange(HH)[:,None]; n[~(m&(yy<62))]=0; h.alpha_composite(Image.fromarray(n),(38,4))
    for x,f in ((2,True),(162,False)): q=spider('dig'); q=q.transpose(Image.FLIP_LEFT_RIGHT) if f else q; a.alpha_composite(q,(x,132)); c.alpha_composite(q,(x,132))
    st=np.array(a); g=st[...,:3].astype(int)@np.array([3,6,1])/10; ramp=np.array([OUT,(52,47,44),(80,74,69),(110,103,95),(138,130,120)]); al=st[...,3].copy(); st[...,:3]=ramp[np.clip((g/46).astype(int),0,4)]; st[...,3]=al
    core=mk(); d=ImageDraw.Draw(core)
    for r,col in ((13,(74,18,18)),(10,(150,40,34)),(7,(216,67,58)),(4,(255,143,46)),(2,(255,236,170))): d.polygon([(130-r,190-r*.5),(130-r*.5,190-r),(130,190-r*.6),(130+r*.5,190-r),(130+r,190-r*.4),(130+r*.7,190+r*.5),(130,190+r*1.2),(130-r*.7,190+r*.5)],fill=col+(255,))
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
    import sys, json; fs=heads(); ps=[*HANDS,*SPIDER]; hs=[(spider if k in SPIDER else hand)(k,q) for k in ps for q in (0,1)]
    if len(sys.argv)>1:
        st=statue(); o=Image.new('RGBA',(1100,460),(22,16,14,255)); [o.alpha_composite(f,(i*HW,0)) for i,f in enumerate(fs[1::8])]; [o.alpha_composite(q,(x,220)) for x in (0,280) for q in ((st[0],) if x==0 else st)]; [o.alpha_composite(icon(k).resize((120,120),0),(560+i*130,220)) for i,k in enumerate(('iHorn','iClaw'))]; o.save(sys.argv[1]); return
    C=8; js="const WEN_ART = '"+uri(pack(fs,C))+"', WEN_HANDS = '"+uri(pack(hs,4))+"', WEN_BODY = '"+uri(pack([torso(0),torso(1)],1))+"', WEN_W = %d, WEN_H = %d, WEN_COL = %d, WEN_HEAD = %s, WEN_POSE = %s;"%(HW,HH,C,json.dumps(HEADS),json.dumps(ps))
    P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html'); s=open(P,encoding='utf-8').read(); s,n=re.subn(r'^const WEN_ART = .*;$',lambda m: js,s,flags=re.M); assert n==1
    L=[HEADS.index(q)*2+i%2 for i,q in enumerate(((0,0),(0,.2),(0,.6),(0,1),(0,1),(0,1),(0,1),(0,.8),(0,.2),(0,0)))]   # 결과 창에서 포효
    s,n=re.subn(r'(?<=@keyframes wenroar \{).*?(?= \} /\*wen\*/)',lambda m: ' '+' '.join('%.1f%% { background-position: -%dpx -%dpx; }'%(i*100/len(L),q%C*HW,q//C*HH) for i,q in enumerate(L)),s); assert n==1; open(P,'w',encoding='utf-8').write(s); print(len(fs),'heads','WEN_ART',len(js)//1024,'KB')
if __name__=='__main__': main()
