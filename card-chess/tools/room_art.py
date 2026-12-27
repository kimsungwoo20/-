#!/usr/bin/env python3
"""메인 화면 배경: 비 오는 밤의 체스 방. 한 칸씩 칠한 도트이고, 탁자 위 말은 index.html의 UNIT_ART를 그대로 씁니다.
python3 tools/room_art.py            index.html의 ROOM_ART를 다시 만듦 (8초 반복 96장, 세로/가로 + 번개 한 장씩)
python3 tools/room_art.py --preview 파일.png [초]"""
import base64, functools, io, math, os, re, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
hx=lambda s:tuple(int(s[i:i+2],16) for i in (0,2,4))
ramp=lambda s:[hx(c) for c in s.split()]
WALL=ramp('120e15 1a141b 261b20 372526 4e332b 6b4530 8a5c37 a97842')
STONE=ramp('16151f 23222e 353441 4d4a56 6a6469 8d837c b3a48e')
WOOD=ramp('170d10 28161a 40221c 5e3420 7f4a27 a3662f c4873f e2ab5a')
RED=ramp('1c0a14 320f1b 501522 73202a 98302f b94a35 d6703f')
SKY=ramp('0a0e1f 0f1630 162143 1f2f59 2b4170 3c5987 5a7ca3')
GOLD=ramp('3b2015 6b3f1a a26c22 d49b30 f4cc5c fff0a8')
WAX=ramp('6a4632 a07850 cfae78 f0dca6 fff6d6')
GREEN=ramp('0c1619 122421 1b382d 28503a 3d6b48 5d8856'); CREAM=ramp('2b211f 48372d 6d5540 947857 b99b70 d8bf90')
INK=(12,9,14)
PAGE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html')
@functools.lru_cache(None)
def page(): return open(PAGE,encoding='utf-8').read()
@functools.lru_cache(None)
def unit(n):
    m=re.search(r'"'+n.replace('_',':')+r'":"data:image/png;base64,([^"]+)"',page()[page().index('const UNIT_ART = '):])
    return np.array(Image.open(io.BytesIO(base64.b64decode(m[1]))).convert('RGBA'))
def noise(*a):
    r=math.sin(sum(v*k for v,k in zip(a,(127.1,311.7,74.7,19.3))))*43758.5453; return r-math.floor(r)
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16

class Scene:
    def __init__(s,k):
        s.wide=k=='w'; s.W,s.H=(480,270) if s.wide else (270,480); s.CX=s.W//2; s.im=np.zeros((s.H,s.W,3),np.uint8)
        s.WR=70 if s.wide else 74; s.WT=12 if s.wide else 16; s.WB=164 if s.wide else 206; s.TY=206 if s.wide else 398
        W,CX=s.W,s.CX
        # 촛불: x, 받침 y, 초 길이, 빛 반지름
        s.C=[(64,116,20,104),(416,116,22,104),(30,s.TY+12,30,92),(450,s.TY+12,26,92)] if s.wide else [(CX-98,250,20,96),(CX+98,250,23,96),(CX-104,s.TY+16,28,100),(CX+104,s.TY+16,24,100)]
    def px(s,x,y,c):
        x,y=int(x),int(y)
        if 0<=x<s.W and 0<=y<s.H: s.im[y,x]=c
    def rect(s,x,y,w,h,c):
        x,y,w,h=map(int,(x,y,w,h)); s.im[max(0,y):max(0,y+h),max(0,x):max(0,x+w)]=c
    def L(s,x,y):  # 이 자리의 촛불 밝기 0..1.2
        v=0
        for cx,cy,h,r in s.C:
            d=math.hypot(x-cx,(y-(cy-h-4))*1.05)/r
            if d<1: v+=(1-d)**1.35
        return min(1.15,v)
    def spr(s,n,x,foot,fr=0,flip=False,tint=None,sil=None):  # 게임 속 말 그림. x는 가운데, foot은 발밑
        a=unit(n); w=a.shape[1]//2; a=a[:,w*(fr%2):w*(fr%2)+w]
        if flip: a=a[:,::-1]
        ys=np.where(a[:,:,3].any(1))[0]; h=a.shape[0]; bot=h
        x0=int(x-w//2); y0=int(foot-bot)
        for yy in range(h):
            for xx in range(w):
                if a[yy,xx,3]>99:
                    c=a[yy,xx,:3].astype(float)
                    if sil: c=sil
                    elif tint is not None:
                        l=tint; k=np.array([.42,.40,.52])*(1-l)+np.array([1.06,.93,.74])*l; c=np.clip(c*k,0,255)
                    s.px(x0+xx,y0+yy,c)
    # ---------- 벽: 벽돌 한 장마다 한 톤. 어두운 데서는 줄눈만 가끔 남김
    def wall(s):
        W=s.W; H=s.TY; y=-3; row=0
        s.rect(0,0,W,H,WALL[0])
        while y<H:
            h=11 if noise(row,3)<.7 else 13; x=-int(noise(row,1)*24)-(13 if row%2 else 0)
            while x<W:
                w=20+int(noise(row,x,5)*13); cx,cy=x+w/2,y+h/2; l=s.L(cx,cy)*6.1+.8+(noise(row,x,9)-.5)*1.0; t=max(0,min(6,int(l)))
                m=max(0,t-2); s.rect(x,y,w,h,WALL[m]); s.rect(x,y,w-1,h-1,WALL[t])
                if t>=2:
                    s.rect(x+1,y,w-3,1,WALL[t+1]); s.rect(x,y+1,1,h-4,WALL[t+1]) if t>3 else None; s.rect(x+1,y+h-2,w-2,1,WALL[t-1]); s.rect(x+w-2,y+1,1,h-2,WALL[t-1])
                    if noise(row,x,2)<.4: a=x+4+int(noise(x,row)*max(1,w-13)); s.rect(a,y+4,4,1,WALL[t-1]); s.rect(a+1,y+5,2,1,WALL[t-1])
                    if noise(row,x,7)<.16: s.rect(x+w-5,y,4,2,WALL[m]); s.rect(x+w-3,y+2,2,1,WALL[m])
                elif noise(row,x,4)<.55: s.rect(x,y+h-1,w-1,1,WALL[0]); s.rect(x+w-1,y,1,h,WALL[0]); s.rect(x+2,y,w//2,1,WALL[t+1])
                else: s.rect(x+w-1,y,1,h,WALL[t]); s.rect(x,y+h-1,w,1,WALL[t])
                x+=w
            y+=h; row+=1
    def inwin(s,x,y,g=0):
        dx=x+.5-s.CX; sp=s.WT+s.WR; return y<s.WB+(g>0 and 0) and abs(dx)<s.WR+g and (y>=sp or dx*dx+(y+.5-sp)**2<(s.WR+g)**2)
    def sky(s,t,flash=0):
        W=s.W; mx,my=(s.CX-19,s.WT+21) if s.wide else (s.CX-26,s.WT+42); s.moon=(mx,my); sk=[SKY[min(6,i+flash)] for i in range(7)]
        o=np.zeros((s.WB+2,s.WR*2+2,3),np.uint8); X0=s.CX-s.WR-1
        def dot(x,y,c):
            x-=X0
            if 0<=x<o.shape[1] and 0<=y<o.shape[0]: o[int(y),int(x)]=c
        for y in range(o.shape[0]):
            for x in range(X0,X0+o.shape[1]):
                d=math.hypot(x-mx,(y-my)*1.1); v=max(4.6-d/24,1.2+2.1*max(0,(y-s.WB*.45)/(s.WB*.55)))+(B4[y%4,x%4]-.5)*.55 if d>17 else 5; dot(x,y,sk[max(1,min(5,int(v)))])
        for i in range(26):
            x=X0+int(noise(i,1)*150); y=s.WT+int(noise(i,2)*90)
            if math.hypot(x-mx,y-my)>40: dot(x,y,sk[5] if noise(i,int(t*2)%4)>.25 else sk[3])
        for y in range(-13,14):
            for x in range(-13,14):
                d=x*x+y*y
                if d<=170: dot(mx+x,my+y,hx('fdf6d8') if (x+3)**2+(y+3)**2<120 else hx('e3d9b8') if (x+1)**2+(y+1)**2<150 else hx('b9b49f'))
        for cx,cy,r in ((-4,-2,3),(4,4,2),(3,-6,1),(-6,6,1)):
            for y in range(-r,r+1):
                for x in range(-r,r+1):
                    if x*x+y*y<=r*r: dot(mx+cx+x,my+cy+y,hx('d2c8a6') if x+y<r*.5 else hx('eee5c6'))
        # 구름: 동그라미를 뭉쳐서, 달 쪽 가장자리만 밝게
        T=8.0
        for j,(cy,sc,sp_,lo) in enumerate(((my+15,1.0,1,2),(my-24,.8,1,2),(my+48,1.25,1,1))):
            sx=int(t/T*150*sp_)
            balls=[]
            for i in range(9):
                if noise(i,j,3)<.28: continue
                bx=(i*17+int(noise(i,j)*9)+sx)%150; balls.append((X0-6+bx,cy+int(noise(j,i)*5),int((6+noise(i,j,8)*5)*sc)))
            for bx,by,r in balls:
                for y in range(-r,3):
                    for x in range(-r-3,r+4):
                        if (x/1.35)**2+y*y<=r*r and noise(j)>=0:
                            e=(x/1.35)**2+(y-2)**2>r*r; near=abs(bx+x-mx)<34 and abs(by-my)<30
                            dot(bx+x,by+y,sk[4 if near else lo+1] if e else sk[lo])
        # 용이 달 앞을 지나감 (게임의 드래곤을 그림자로)
        k=t/T
        if .12<k<.62:
            u=(k-.12)/.5; x=X0-24+u*(o.shape[1]+48); y=my+(6 if not s.wide else 9)-math.sin(u*math.pi)*(5 if s.wide else 16)
            im=Image.new('L',(56,44)); d=ImageDraw.Draw(im); f=[0,1,2,1][int(t*6)%4]
            d.line([(4,25),(9,22),(15,22),(21,24)],fill=255,width=2); d.polygon([(1,28),(5,24),(6,28)],fill=255)
            d.polygon([(19,22),(27,20),(36,20),(38,23),(32,27),(23,26)],fill=255); d.line([(36,21),(41,17),(45,16)],fill=255,width=3)
            d.polygon([(44,13),(48,14),(53,17),(52,18),(47,19),(44,18)],fill=255); d.line([(45,14),(42,11)],fill=255); d.line([(47,14),(45,10)],fill=255); d.line([(27,26),(24,30)],fill=255,width=2); d.line([(33,26),(31,30)],fill=255,width=2)
            for w in ([[(35,21),(31,6),(20,1),(22,8),(15,7),(19,13),(14,15),(24,22)],[(37,20),(40,7),(34,2),(33,12)]],[[(35,21),(27,12),(12,9),(16,15),(9,18),(17,20),(15,24),(25,24)],[(37,20),(44,10),(41,5),(35,14)]],[[(35,22),(29,28),(16,37),(18,30),(10,33),(16,26),(12,24),(25,21)],[(37,22),(40,30),(37,35),(33,27)]])[f]: d.polygon(w,fill=255)
            for yy,xx in zip(*np.where(np.array(im)>120)): dot(int(x)+xx-28,int(y)+yy-24-(f==2),(9,10,22))
        # 먼 언덕, 숲, 성
        far,mid,nr=sk[2],(14,19,40),(8,11,24)
        for x in range(X0,X0+o.shape[1]):
            h=int(36+9*math.sin(x*.045+1)+4*math.sin(x*.12)); 
            for y in range(s.WB-h,s.WB+2): dot(x,y,far if y>s.WB-h else sk[3])
        def tower(x,w,h,roof=0):
            for y in range(s.WB-h,s.WB+2):
                for i in range(w): dot(x+i,y,mid if i>1 else hx('2a3c66'))
            if roof:
                for i in range(roof):
                    n=(w+4)*(i+1)//roof//2
                    for q in range(-n,n+1): dot(x+w//2+q,s.WB-h-roof+i,mid if q>-n else hx('2a3c66'))
            else:
                for i in range(0,w,3): dot(x+i,s.WB-h-1,mid); dot(x+i+1,s.WB-h-1,mid); dot(x+i,s.WB-h-2,mid)
        kx=s.CX+(6 if s.wide else 4); tower(kx-8,46,32); tower(kx-4,9,50,13); tower(kx+12,13,66,20); tower(kx+30,8,44,12); tower(kx+38,13,26)
        for i,(x,y) in enumerate(((kx+17,60),(kx+19,46),(kx-1,42),(kx+33,38),(kx+6,20),(kx+26,18),(kx+43,16))):
            if noise(i,int(t*1.5)%5)>.08:
                for q in ((0,0),(0,1),(1,0),(1,1)): dot(x+q[0],s.WB-y+q[1],GOLD[4 if q[1] else 3])
        for i in range(20):
            x=X0-2+i*8+int(noise(i,6)*5); h=(8 if x>s.CX+30 else 12)+int(noise(i,7)*(5 if x>s.CX+30 else 13))
            for y in range(h):
                n=(y%5+1)*(1+y//7)//2
                for q in range(-n,n+1): dot(x+q,s.WB-h+y+3,nr)
        if flash>=2:  # 번개 줄기
            x,y=s.CX+44,s.WT+30
            while y<s.WB-40:
                n=x+(int(noise(y,1)*7)-3)
                for q in range(4): dot(int(x+(n-x)*q/4),y+q,(236,244,255)); dot(int(x+(n-x)*q/4)+1,y+q,SKY[6])
                x=n; y+=4
        # 비
        T8=8
        for i in range(90):
            nrain=i%3==0; sp=[200,150][not nrain]; Lp=s.WB+20; cyc=round(sp*T8/Lp); y=(noise(i,11)*Lp+cyc*Lp*t/T8)%Lp-10; x=X0+noise(i,12)*160-(y*.18)
            n=7 if nrain else 4
            for q in range(n): dot(int(x-q*.18+20)-10,int(y+q),SKY[6] if nrain and q>2 else sk[4])
        m=np.zeros(o.shape[:2],bool)
        for y in range(o.shape[0]):
            for x in range(o.shape[1]): m[y,x]=s.inwin(X0+x,y)
        v=s.im[0:o.shape[0],X0:X0+o.shape[1]]; keep=s.mullion[0:o.shape[0],X0:X0+o.shape[1]]; v[m&~keep]=o[m&~keep]
    def window(s):
        CX,R,WT,WB=s.CX,s.WR,s.WT,s.WB; sp=WT+R; s.mullion=np.zeros((s.H,s.W),bool)
        for y in range(WT-13,WB):  # 돌테
            for x in range(CX-R-12,CX+R+12):
                if s.inwin(x,y,11) and not s.inwin(x,y):
                    dx,dy=x+.5-CX,y+.5-sp; d=math.hypot(dx,dy) if dy<0 else abs(dx); a=math.atan2(-dy,dx) if dy<0 else 0
                    seg=int(a/math.pi*13) if dy<0 else 20+int((y-sp)/15)+(9 if dx<0 else 0); edge=(a/math.pi*13)%1<.06 if dy<0 else (y-sp)%15==0
                    l=s.L(x,y); tn=1+int(l*3.4+noise(seg,4)*1.1)
                    if edge: tn=0
                    elif d-R<2: tn+=1
                    elif d-R>9: tn-=1
                    s.px(x,y,STONE[max(0,min(6,tn))])
        def bar(x,y,w,h,v):
            for yy in range(int(y),int(y+h)):
                for xx in range(int(x),int(x+w)):
                    if s.inwin(xx,yy): s.mullion[yy,xx]=True; e=(xx-int(x)) if v else (yy-int(y)); s.px(xx,yy,WOOD[2 if e==0 else 1 if e<(w if v else h)-1 else 0])
        bar(CX-2,WT,4,WB-WT,1); bar(CX-R,sp-1,2*R,4,0); bar(CX-R,(sp+WB)//2,2*R,3,0); bar(CX-R//2-1,sp-62,2,WB,1); bar(CX+R//2,sp-62,2,WB,1)
        y=WB  # 창턱
        for x in range(CX-R-16,CX+R+16):
            l=s.L(x,y); b=1 if (x-CX)%29==0 else 0; m=1 if abs(x-CX)<R-6 else 0
            for q,c in enumerate((4,3,3,2,2,1,1,0)): s.px(x,y+q,(STONE[max(0,min(6,c-1+int(l*2.6)-b))] if q or not m else SKY[5]))
    def curtain(s):
        CX,R=s.CX,s.WR; bot=s.WB+(26 if s.wide else 30); tie=112 if s.wide else 142
        for sd in (-1,1):
            for y in range(6,bot):
                k=y/tie
                if y<tie: a=R-30+34*k**2.1; b=R+25-9*k
                else: q=(y-tie)/(bot-tie); a=R+4-13*q**.7; b=R+16+13*q**.7
                hem=bot-1-int(2+2*math.sin((b-a)*.3+y)); n=6
                for x in range(int(a),int(b)+1):
                    u=(x-a)/max(1,b-a); f=(u*n+ (.35*math.sin(y*.045) if y<tie else 0))%1; fi=int(u*n)
                    tone=[3,3,2,2,1,1,0,1,2,2][min(9,int(f*10))]; X=CX+sd*x-(1 if sd<0 else 0); l=s.L(X,y)
                    t=tone+int(l*3.3+B4[y%4,x%4]*.0+.15)
                    if x==int(a): t=max(t,2)+(1 if l>.2 else 0)
                    if y>bot-5: c=GOLD[max(0,min(4,1+int(l*2.5)+(tone>1)))] if y!=bot-5 else RED[0]
                    else: c=RED[max(0,min(6,t))]
                    s.px(X,y,c); s.mullion[y,X]=True
                X=CX+sd*int(a)-(1 if sd<0 else 0)-sd; s.px(X,y,INK) if s.inwin(X,y) else None; s.mullion[y,X]=True
            x0=CX+sd*(R+10)
            for q in range(-9,10):  # 끈과 술
                l=s.L(x0,tie); s.rect(x0+q,tie-2+abs(q)//5*-1,1,4,GOLD[2+int(l*2)-(q%3==0)])
            s.rect(x0+sd*5-2,tie+2,4,4,GOLD[3]); 
            for q in range(4): s.rect(x0+sd*5-2+q,tie+6,1,7-(q%2),GOLD[1+(q%2)])
        y=3
        for x in range(CX-R-34,CX+R+34): 
            l=s.L(x,y)
            for q,c in enumerate((2,3,1,0)): s.px(x,y+q,GOLD[min(5,max(0,c-1+int(l*4)))])
        for sd in (-1,1):
            for q,(w,c) in enumerate(((2,2),(4,3),(4,2),(4,1),(2,0))): s.rect(CX+sd*(R+35)-w//2,y-1+q,w,1,GOLD[c])
        for x in range(CX-R-26,CX+R+27,8):
            if abs(x-CX)>R-32: s.rect(x,y+2,2,4,GOLD[1])
    def shelf(s,x,y,w):
        for i in range(w):
            l=s.L(x+i,y); t=2+int(l*3.4); st=noise(int((x+i)/7),y)<.3
            for q,c in enumerate((2,1,0,-1)): s.px(x+i,y+q,WOOD[max(0,min(7,t+c-(st and q==1)))])
            s.px(x+i,y+4,INK)
        for bx in (x+4,x+w-8):
            for q in range(7): s.rect(bx+(q//2),y+5+q,4-q//2,1,WOOD[1 if q else 0])
    def book(s,x,y,w,h,R_,lean=0):
        l=s.L(x+w/2,y-h/2); t=1+int(l*3.6)
        for i in range(w):
            c=t+(1 if i==1 else -1 if i==w-1 else 0); s.rect(x+i,y-h,1,h,R_[max(0,min(len(R_)-1,c))])
        s.rect(x,y-h,w,1,R_[min(len(R_)-1,t+1)])
        for q in (3,5,h-5): s.rect(x+1,y-h+q,w-2,1,GOLD[min(4,1+int(l*3))])
        s.rect(x+w,y-h,1,h,INK)
    def candle(s,i,t,base=True):
        x,y,h,_=s.C[i]
        if base:  # 접시와 초, 흘러내린 촛농
            for q,(w,c) in enumerate(((19,3),(21,2),(15,1))): s.rect(x-w//2,y-3+q,w,1,GOLD[c])
            s.rect(x-8,y-3,5,1,GOLD[4])
            for q in range(h):
                for k,c in enumerate((2,3,3,2,2,1,0)): s.px(x-3+k,y-3-h+q,WAX[min(4,c+(1 if q<h*.45 else 0)+(1 if q<4 else 0))])
            for dx,a,b in ((-4,2,9),(3,1,13),(1,4,8),(-2,h-7,h-1)): s.rect(x+dx,y-3-h+a,1,b-a,WAX[3 if dx<2 else 1]); s.px(x+dx,y-3-h+b,WAX[2])
            s.rect(x-5,y-5,3,2,WAX[2]); s.rect(x+3,y-4,2,1,WAX[1])
        # 불꽃: 손으로 정한 네 장
        F=["...a....|...b....|..ab....|..bba...|.abcb...|.bccb...|.bcdcb..|abcddb..|abcddcb.|.bcddb..|.abccb..|...bb...",
           "........|....a...|....b...|...bb...|..abba..|..bccb..|.bccdb..|.bcddcb.|.bcddcb.|.bcddb..|..bccba.|...bb...",
           "....a...|........|...ab...|...bb...|..abcb..|..bccb..|..bcdcb.|.abcddb.|.bcdddb.|..bcddb.|..bccb..|...bb...",
           "........|...a....|...b....|..abb...|..bcb...|..bccb..|.abdcb..|.bcddb..|.bcddcb.|.bcddcb.|..bccb..|...bb..."]
        f=F[(int(t*8)+i*3)%4].split('|'); top=y-3-h-len(f); P={'a':hx('d8541f'),'b':hx('f28a2a'),'c':hx('ffc94d'),'d':hx('fff6cf')}
        s.px(x,y-4-h,INK)
        for q,row in enumerate(f):
            for k,c in enumerate(row):
                if c!='.': s.px(x-4+k,top+q,P[c])
    def halo(s,i,t):  # 불꽃 둘레의 빛: 두 겹, 8분의 1초씩 숨쉼
        x,y,h,_=s.C[i]; cy=y-h-9; br=[0,1,0,-1][(int(t*4)+i)%4]
        for yy in range(-26,27):
            for xx in range(-26,27):
                d=math.hypot(xx,yy); X,Y=x+xx,cy+yy
                if not(0<=X<s.W and 0<=Y<s.H): continue
                k=.20 if d<12+br else .10 if d<21+br else 0
                if k: s.im[Y,X]=np.clip(s.im[Y,X]*(1+k*.6)+np.array([255,150,60])*k*.42,0,255)
    def table(s):
        W,H,TY,CX=s.W,s.H,s.TY,s.CX
        rows=[0,3,8,15,25,38,56,80,100]
        for r in range(len(rows)-1):
            y0,y1=TY+rows[r],min(H,TY+rows[r+1]); seams=[int(noise(r,k)*W) for k in range(2)]
            for y in range(y0,y1):
                for x in range(W):
                    seg=sum(x>q for q in seams); l=s.L(x//6*6,y); t=2+int(l*3.6+noise(r,seg,2)*.9)
                    if y==y0: t+=1
                    if y==y1-1: t-=2
                    if x in seams: t=0
                    elif noise(x//11,y,r)<.13: t-=1
                    s.im[y,x]=WOOD[max(0,min(7,t))]
        s.rect(0,TY-1,W,1,INK)
        # 체스판
        ft,fb=(236,344) if s.wide else (152,226); y0,y1=TY+10,H-(6 if s.wide else 8); N,M=(12,4) if s.wide else (8,5); s.board=(ft,fb,y0,y1)
        ed=[0]; 
        for j in range(M): ed.append(ed[-1]+1+j*.34)
        ed=[y0+(y1-y0)*e/ed[-1] for e in ed]
        for y in range(int(y0)-4,int(y1)+7):
            k=(y-y0)/(y1-y0); hw=(ft+(fb-ft)*k)/2; hb=hw+6
            for x in range(int(CX-hb),int(CX+hb)+1):
                if not 0<=x<W or not y<H: continue
                l=s.L(x//5*5,y)
                if y>y1+1: s.im[y,x]=WOOD[1 if y<y1+5 else 0]; continue
                if abs(x-CX)>hw or y<y0 or y>=y1: s.im[y,x]=WOOD[min(7,3+int(l*3.6)+(y==int(y0)-4))]; continue
                u=int((x-CX+hw)/(2*hw)*N); j=max(q for q in range(M) if y>=ed[q]); dk=(u+j)%2; Rr=GREEN if dk else CREAM
                xl=CX-hw+2*hw*u/N; cl=s.L(CX-hw+2*hw*(u+.5)/N,(ed[j]+ed[j+1])/2); t=(2 if not dk else 2)+int(cl*3+noise(u,j)*.5)
                if y-ed[j]<1: t+=1
                if x-xl<1: t+=0
                if noise(x//3,y,u)<.04: t-=1
                s.im[y,x]=Rr[max(0,min(len(Rr)-1,t))]
        for q in (-1,1): s.rect(CX+q*(ft//2+3)-2,y0-3,4,2,GOLD[3])
    def shadow(s,x,y,w):
        for yy in range(-2,3):
            n=int(w*math.sqrt(1-(yy/2.6)**2)); 
            for xx in range(-n,n+1):
                X,Y=int(x+xx),int(y+yy)
                if 0<=X<s.W and 0<=Y<s.H: s.im[Y,X]=(s.im[Y,X]*np.array([.42,.40,.5])).astype(np.uint8)
    def card(s,cx,cy,ang,kind):  # 탁자에 놓인 카드
        c,sn=math.cos(ang),math.sin(ang)
        for y in range(-17,18):
            for x in range(-17,18):
                u=(x*c+y*1.45*sn); v=(-x*sn+y*1.45*c)
                if abs(u)<=9 and abs(v)<=13:
                    e=max(abs(u)-7,abs(v)-11); 
                    if abs(u)>8.2 or abs(v)>12.2: col=INK
                    elif e>-.4: col=GOLD[4 if u+v<0 else 3]
                    else:
                        d=abs(u)+abs(v)*.72; col=[RED,GREEN,SKY][kind][3]
                        if 3<d<4.4: col=GOLD[3]
                        elif d<1.6: col=GOLD[5]
                        elif abs(u)+abs(v)*.72>9.5: col=[RED,GREEN,SKY][kind][4]
                    s.px(cx+x,cy+y,col)
    def army(s):
        W,TY,CX=s.W,s.TY,s.CX
        if s.wide: s.U=[(76,238,'R_w'),(104,236,'N_w'),(133,238,'shield_w'),(162,236,'archer_w'),(318,236,'spider_b'),(347,238,'zombie_b'),(376,236,'golem_b'),(405,238,'R_b'),
            (62,264,'elephant_w'),(92,266,'K_w'),(121,264,'wizard_w'),(150,266,'P_w'),(180,263,'sword_w'),(300,263,'wolfp_b'),(330,266,'P_b'),(359,264,'medusa_b'),(388,266,'K_b'),(418,264,'troll_b')]
        else: s.U=[(62,440,'R_w'),(89,438,'N_w'),(115,440,'shield_w'),(157,440,'zombie_b'),(183,438,'golem_b'),(209,440,'R_b'),
            (43,470,'elephant_w'),(70,472,'K_w'),(97,470,'wizard_w'),(174,470,'medusa_b'),(201,472,'K_b'),(228,470,'troll_b')]
    def static(s):
        s.wall(); s.window(); s.curtain(); s.army()
        if s.wide:
            s.shelf(28,116,66); s.shelf(388,116,66); s.shelf(28,172,54); s.shelf(400,172,54)
            for x,w,h,R_ in ((32,6,24,RED),(39,5,20,GREEN),(45,6,26,SKY)): s.book(x,116,w,h,R_)
            for x,w,h,R_ in ((434,6,25,GREEN),(441,5,21,RED),(447,5,26,WOOD)): s.book(x,116,w,h,R_)
            for x,w,h,R_ in ((62,6,26,WOOD),(69,5,22,RED),(75,5,25,GREEN)): s.book(x,172,w,h,R_)
        else: s.shelf(s.CX-111,250,26); s.shelf(s.CX+85,250,26); s.shelf(s.CX-111,326,26); s.shelf(s.CX+85,326,26)
        s.table()
        s.base=s.im.copy()
    def frame(s,t,flash=0):
        s.im=s.base.copy()
        s.sky(t,flash)
        # 창턱의 고양이: 꼬리만 까딱
        cx,cy=(83,116) if s.wide else (s.CX+46,s.WB); rim=(WALL[5],WALL[4]) if s.wide else (SKY[6],SKY[4]); CAT=["..#....#....","..##..##....","..######....",".########...",".########...","..######....","...#####....","..#######...",".#########..",".##########.",".###########",".###########",".###########"]
        n=len(CAT); g=lambda k,q:0<=q<n and 0<=k<12 and CAT[q][k]=='#'
        for q in range(n):
            for k in range(12):
                if g(k,q): s.px(cx+k-6,cy-n+q,rim[0] if not g(k,q-1) else rim[1] if not g(k-1,q) else (13,11,18))
        bl=2.9<t<3.05 or 6.4<t<6.55
        if not bl: s.px(cx-3,cy-9,GOLD[4]); s.px(cx+0,cy-9,GOLD[4])
        tw=[0,1,2,1,0,-1][int(t*3)%6] if t%4<2 else 0
        for q in range(9): s.px(cx+5+q//2,cy+q,(13,11,18)); s.px(cx+6+q//2,cy+q,(13,11,18)); s.px(cx+4+q//2,cy+q,rim[1])
        for q in range(4): s.px(cx+9+q//2+(tw if q>1 else tw//2),cy+9+q,(10,8,14)); s.px(cx+10+q//2+(tw if q>1 else tw//2),cy+9+q,(10,8,14))
        fr=lambda i:int(t*2+i*.37)%2
        S=[(42,172,'mimic_b'),(414,172,'egg_w'),(440,172,'chicken_n')] if s.wide else [(s.CX-98,326,'mimic_b'),(s.CX+98,326,'chicken_n')]
        for i,(x,y,n) in enumerate(S): s.spr(n,x,y,fr(i),tint=min(1,.25+s.L(x,y-14)))
        order=[('c',i,s.C[i][1]) for i in range(4)]+[('u',i,u[1]) for i,u in enumerate(s.U)]
        cards=((s.CX-13,s.H-30,-.32,0),(s.CX+13,s.H-30,.32,2),(s.CX,s.H-32,0,1)) if s.wide else ((s.CX-9,s.H-24,-.32,0),(s.CX+9,s.H-24,.32,2),(s.CX,s.H-26,0,1))
        for x,y,_ in s.U: s.shadow(x+2,y-1,12)
        for c in cards: s.shadow(c[0]+1,c[1]+9,9)
        for c in cards: s.card(*c)
        for k,i,_ in sorted(order,key=lambda o:o[2]):
            if k=='c': s.candle(i,t); 
            else:
                x,y,n=s.U[i]; s.spr(n,x,y,fr(i),flip=False,tint=min(1,.42+s.L(x,y-16)*.75))
        for i in range(4): s.halo(i,t)
        if flash:
            y=s.WB; s.im[y:y+2,s.CX-s.WR:s.CX+s.WR]=SKY[6]
        return Image.fromarray(s.im)
def build(k): s=Scene(k); s.static(); return s
def part(a):
    s=build(a[0]); return [np.array(s.frame(i/12)) for i in range(*a[1])]
def b64(im,fmt,**k): b=io.BytesIO(); im.save(b,fmt,**k); return 'data:image/%s;base64,'%fmt.lower()+base64.b64encode(b.getvalue()).decode()
def main():
    if '--preview' in sys.argv:
        a=sys.argv[sys.argv.index('--preview')+1:]; t=float(a[1]) if len(a)>1 else 2.4; p,w=(build(k).frame(t) for k in 'pw')
        o=Image.new('RGB',(1510,960)); o.paste(p.resize((540,960),0),(0,0)); o.paste(w.resize((960,540),0),(550,0)); o.save(a[0]); return
    out={}
    with Pool(4) as P: R=P.map(part,[(k,(a,a+48)) for k in 'pw' for a in (0,48)])
    for i,k in enumerate('pw'):
        F=[Image.fromarray(f) for f in R[i*2]+R[i*2+1]]; out[k]=b64(F[0],'WEBP',lossless=True,save_all=True,append_images=F[1:],duration=83,loop=0,method=4,quality=90)
        s=build(k); a=np.array(s.frame(5.0)).astype(int); z=np.array(s.frame(5.0,3)); m=np.abs(a-z).sum(2)>0  # 번개 칠 때 달라지는 자리만
        out[k+'z']=b64(Image.fromarray(np.dstack([z,(m*255).astype(np.uint8)])),'PNG',optimize=True)
    h=page(); js='const ROOM_ART = {'+','.join('%s:"%s"'%q for q in out.items())+'};'
    h=re.sub(r'^const ROOM_ART = .*$',lambda _:js,h,count=1,flags=re.M); open(PAGE,'w',encoding='utf-8').write(h); print('ROOM_ART',{k:len(v)//1024 for k,v in out.items()},'KB')
if __name__=='__main__': main()
