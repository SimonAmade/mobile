from PIL import Image, ImageDraw
import math, random
exec(open("scene.py").read().split("# ---------------- ground")[0].split("A={n:convert")[0])
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
EB={1:"6a3e1e 8a5428 a86c34 c88a48",2:"237a2a 38a238 5ccc44 9ef06a",3:"1e6e30 309a3a 4ebe46 86e060",
    4:"1e6e3a 2e9446 46b852 7ad86a",11:"6a6a80 8a8aa0 aeaec4 d4d4e6",14:"2e8a2e 46b83a 6ed84a a8f070",
    7:"4a2c18 6a4024 8a5630 a86c3c",8:"6a4024 8a5630 b0743e d0925a",10:"6a6a80 8a8aa0 aeaec4 d4d4e6"}
EB={k:[H(c) for c in v.split()] for k,v in EB.items()}
ENV2=dict(ENV); ENV2.update(EB)
CB=dict(CH); CB.update({3:[H(c) for c in("3466e0","5a90ff","9cc4ff")],1:[H(c) for c in("e8a07a","ffd0a8","ffe8d0")],
    10:[H(c) for c in("c81e34","ff3a46","ff8a7a")],4:[H(c) for c in("d09a30","ffc840","ffe48a")],
    12:[H(c) for c in("5ab8e0","a8ecff","ffffff")],13:[H(c) for c in("9a1a2a","d8303c","ff6a5a")],14:[H(c) for c in("7ff0ff","c8fcff","ffffff")],
    11:[H(c) for c in("7a5a8a","a07ab0","c8a0d4")],2:[H(c) for c in("2a2250","40387a","6a60b0")]})
SL={1:[H(c) for c in("2a8ad8","4ab8ff","a8e4ff")],2:[H(c) for c in("101830",)*3],3:[H(c) for c in("ffffff",)*3],4:[H(c) for c in("2a3a7a",)*3]}
def conv(idp,lip,ramps,soft=True):
    ida=Image.open(idp).convert("RGBA"); W_,H_=ida.size; a=ida.load(); l=Image.open(lip).convert("RGBA").load()
    o=Image.new("RGBA",(W_,H_)); p=o.load(); sh=Image.new("L",(W_,H_)); sp=sh.load(); dk={}
    for y in range(H_):
        for x in range(W_):
            r,_,_,al=a[x,y]
            if al<128:
                if l[x,y][3]>60: sp[x,y]=255
                continue
            mid=min(ramps.keys(),key=lambda i: abs(SR[i]-r)); lum=sum(l[x,y][:3])/765; rp=ramps[mid]
            if len(rp)==4: c=rp[0] if lum<0.22 else rp[1] if lum<0.45 else rp[2] if lum<0.78 else rp[3]
            else: c=rp[0] if lum<0.38 else rp[2] if lum>0.74 else rp[1]
            p[x,y]=(*c,255); dk[(x,y)]=rp[0]
    q=o.copy(); qp=q.load()
    for y in range(H_):
        for x in range(W_):
            if p[x,y][3]: continue
            nb=[(x+dx,y+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+dx<W_ and 0<=y+dy<H_ and p[x+dx,y+dy][3]]
            if nb: c=dk[nb[0]]; qp[x,y]=(int(c[0]*0.4),int(c[1]*0.35),int(c[2]*0.5),255); sp[x,y]=0
    return q,sh
AS={n:conv(f"env/id/{n}.png",f"env/li/{n}.png",ENV2)+(anchor(*ASSET[n]),) for n in("tree","bush","rock")}
CA=anchor(64,3.0,0.6); SA=anchor(32,1.5,0.3)
cc={}
def ch(nm):
    if nm not in cc: cc[nm]=conv(f"z/id/{nm}.png",f"z/li/{nm}.png",CB)
    return cc[nm]
SLM=[conv(f"z/id/slime_{f}.png",f"z/li/slime_{f}.png",SL) for f in range(4)]
# ------------- tile map 16x9
W,Hh=256,144; T=16
G=[H(c) for c in "4fb83a 66cc44 82e052 a8f070".split()]
D=[H(c) for c in "c99a52 e0b868 f0d088 fff0b8".split()]
CL=[H(c) for c in "6a3e2a 8e5636 b07448 d0945e".split()]
WA=[H(c) for c in "1e78d0 2e98ec 5cc0ff c8f4ff".split()]
PL=[H(c) for c in "6a3a1c 9a5a2c c4803e e0a05a".split()]
random.seed(3)
CLIFF_ROW=3      # rows 0..2 plateau, row 3 = cliff face
STAIR=(2,3)      # cols with stairs
RIVER=(11,12)
def is_path(tx,ty):
    return (tx in STAIR and ty>=3 and ty<=6) or (ty==6 and 2<=tx<=15) or (ty in(1,) and 0<=tx<=6) or (tx in STAIR and ty in(1,2))
img0=Image.new("RGBA",(W,Hh)); P=img0.load()
def grass_px(x,y):
    v=BAY[y%4][x%4]; h=(x*7+y*13+(x//16)*5+(y//16)*11)%23
    c=G[1]
    if h<3: c=G[0]
    elif h>20: c=G[2]
    if (x+2*y)%11==0 and (x//3+y)%3==0: c=G[2]
    return c
for y in range(Hh):
    for x in range(W):
        tx,ty=x//T,y//T
        P[x,y]=(*grass_px(x,y),255)
# grass blade strokes
for _ in range(220):
    x,y=random.randrange(W),random.randrange(Hh)
    for k in range(3):
        if 0<=y-k<Hh: P[x,y-k]=(*(G[0] if k==0 else G[2] if k==1 else G[3]),255)
# path (rounded)
def pathmask(x,y):
    best=99
    for ty in range(9):
        for tx in range(16):
            if is_path(tx,ty):
                cx,cy=tx*T+8,ty*T+8
                d=max(abs(x-cx),abs(y-cy))-9.5
                best=min(best,d)
    return best
for y in range(Hh):
    for x in range(W):
        d=pathmask(x,y)
        if d< -0.5 or (d<1 and BAY[y%4][x%4]<6):
            h=(x*31+y*17)%29
            c=D[0] if d>-1.5 else D[1] if h<4 else D[3] if h>26 else D[2]
            P[x,y]=(*c,255)
# river (with bank)
def riverd(x,y):
    cx=RIVER[0]*T+16+4*math.sin(y/14); return abs(x-cx)-12
def water(t):
    im=img0.copy(); p=im.load()
    for y in range(CLIFF_ROW*T+T,Hh):
        for x in range(W):
            d=riverd(x,y)
            if d<0:
                if 6*T-2<=y<7*T+2: continue  # bridge area
                c=WA[1]
                if d>-2.5: c=WA[3] if d>-1 else WA[2]
                elif d<-9: c=WA[0] if (x+y)%2==0 else WA[1]
                w=math.sin(x*0.5+y*0.3+t*0.8)+math.sin(y*0.9-t*0.6)
                if w>1.6: c=WA[3]
                elif w>1.25: c=WA[2]
                p[x,y]=(*c,255)
            elif d<1.5: p[x,y]=(*D[1],255)
    # bridge
    x0=RIVER[0]*T+16-20; x1=RIVER[0]*T+16+20
    for y in range(6*T-3,7*T+3):
        for x in range(x0,x1):
            k=(x-x0)%5
            c=PL[0] if k==0 else PL[2] if k<3 else PL[1]
            if y in(6*T-3,7*T+2): c=PL[0]
            if y in(6*T-2,): c=PL[3]
            p[x,y]=(*c,255)
    # cliff face
    for ty in (CLIFF_ROW,):
        for x in range(W):
            if x//T in STAIR: continue
            for yy in range(T+2):
                y=ty*T+yy
                if yy<2: p[x,y]=(*G[0],255); continue
                band=(yy-2)//5; off=(band*7)%10
                c=CL[2]
                if (yy-2)%5==0: c=CL[0]
                elif (x+off)%10==0: c=CL[1]
                elif (yy-2)%5==1: c=CL[3]
                if yy>=T: c=CL[0]
                p[x,y]=(*c,255)
            if x%T==0 and (x//T)-1 in STAIR or x//T==STAIR[-1]+1 and x%T==0: pass
        # stairs
        for x in range(STAIR[0]*T,(STAIR[-1]+1)*T):
            for yy in range(T+2):
                y=ty*T+yy; st=yy//4
                c=D[3] if yy%4==0 else D[1] if yy%4==3 else D[2]
                if x in(STAIR[0]*T,(STAIR[-1]+1)*T-1): c=CL[0]
                p[x,y]=(*c,255)
    # plateau edge grass lip shadow
    for x in range(W):
        if x//T in STAIR: continue
        y=CLIFF_ROW*T+T+2
        if y<Hh: r,g,b,_=p[x,y]; p[x,y]=(int(r*0.7),int(g*0.75),int(b*0.85),255)
    return im
# flowers
FL=[]
for _ in range(30):
    x,y=random.randrange(W),random.randrange(Hh)
    if pathmask(x,y)>2 and riverd(x,y)>3 and not (CLIFF_ROW*T<=y<CLIFF_ROW*T+T+3): FL.append((x,y,random.choice(["ff5a7a","ffe040","ffffff","b080ff"])))
OBJ=[("tree",14,40),("tree",230,30),("tree",208,140),("tree",30,140),("bush",120,28),("bush",250,96),("rock",88,40),("bush",60,128),("rock",160,132),("tree",246,58)]
DIG={'0':["111","101","101","101","111"],'1':["010","110","010","010","111"],'2':["111","001","111","100","111"],
     '3':["111","001","111","001","111"],'4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
     '6':["111","100","111","101","111"],'7':["111","001","010","010","010"],'8':["111","101","111","101","111"],'9':["111","101","111","001","111"]}
def number(txt,col):
    s=2; w=len(txt)*4*s+2; im=Image.new("RGBA",(w+2,5*s+4)); p=im.load()
    for i,ch_ in enumerate(txt):
        for r,row in enumerate(DIG[ch_]):
            for c,v in enumerate(row):
                if v=="1":
                    for a in range(s):
                        for b in range(s): p[2+i*4*s+c*s+a,2+r*s+b]=(*col,255)
    q=im.copy(); qp=q.load()
    for y in range(im.height):
        for x in range(im.width):
            if not p[x,y][3] and any(0<=x+dx<im.width and 0<=y+dy<im.height and p[x+dx,y+dy][3] for dx in(-1,0,1) for dy in(-1,0,1)):
                qp[x,y]=(40,16,30,255)
    return q
def flash(spr):
    s=spr.copy(); p=s.load()
    for y in range(s.height):
        for x in range(s.width):
            if p[x,y][3]: p[x,y]=(255,255,255,255)
    return s
def poof(k):
    im=Image.new("RGBA",(32,32)); d=ImageDraw.Draw(im)
    r=4+k*4
    for a in range(6):
        ang=a/6*6.28; x=16+math.cos(ang)*r; y=18+math.sin(ang)*r*0.6; rr=5-k
        if rr>0: d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=(255,255,255,255),outline=(180,200,230,255))
    return im
# FX (tier 4 colors, scaled)
FX=[H(c) for c in ["ffffff","a8f4ff","4fd2f5","2a8ee0","1f55b8"]]
N=64
def arc(head,trail,front,fade=1.0,rmax=25,cx=32,cy=35,sq=0.6,wmax=10):
    im=Image.new("RGBA",(N,N)); p=im.load()
    for y in range(N):
        for x in range(N):
            if front is not None and front!=(y>=cy): continue
            dx,dy=x-cx,(y-cy)/sq; rho=math.hypot(dx,dy); d=(math.degrees(math.atan2(dy,dx))-head)%360
            if d>trail: continue
            k=d/trail; ro=rmax-1.5*k; w=wmax*(1-k)**0.8+2
            if not(ro-w<rho<=ro): continue
            if k>0.55 and ((1-k)/0.45)*fade*16<BAY[y%4][x%4]: continue
            if fade<1 and fade*16<BAY[y%4][x%4]: continue
            p[x,y]=(*FX[min(4,int((ro-rho)/w*5))],255)
    return im
def spinfx(f,front):
    if f<2: return Image.new("RGBA",(N,N))
    a=(f-1)/8*360 if f<9 else 360
    return arc(-a,min(230,55*(f-1)+50) if f<9 else 230,front,0.45 if f==9 else 1)
def atkfx(f):
    if f not in(2,3,4): return Image.new("RGBA",(N,N))
    span={2:70,3:120,4:120}[f]; return arc(0+50-span,span,None,{2:1,3:1,4:0.5}[f],rmax=24,cy=33,sq=0.75)
# ------------- composer
def render(t, cname, cpos, slimes, fxb=None, fxf=None, nums=(), poofs=()):
    im=water(t); p=im.load()
    for x,y,c in FL: p[x,y]=(*H(c),255); 
    items=[(n,bx,by) for n,bx,by in OBJ]
    for s in slimes: items.append(("SL",)+s)
    items.append(("CH",)+cpos)
    def spr(it):
        if it[0]=="CH": a,sh=ch(cname); return a,sh,CA
        if it[0]=="SL":
            a,sh=SLM[it[3]%4]; 
            if it[4]: a=flash(a)
            return a,sh,SA
        a,sh,anc=AS[it[0]]; return a,sh,anc
    for it in items:
        a,sh,anc=spr(it); ox,oy=int(it[1]-anc[0]),int(it[2]-anc[1]); s=sh.load()
        for y in range(sh.height):
            for x in range(sh.width):
                if s[x,y] and 0<=ox+x<W and 0<=oy+y<Hh:
                    r,g,b,_=p[ox+x,oy+y]; p[ox+x,oy+y]=(int(r*0.72),int(g*0.78),int(b*0.9),255)
    for it in sorted(items,key=lambda i:i[2]):
        a,sh,anc=spr(it); ox,oy=int(it[1]-anc[0]),int(it[2]-anc[1])
        if it[0]=="CH" and fxb: im.alpha_composite(fxb,(ox,oy))
        im.alpha_composite(a,(ox,oy))
        if it[0]=="CH" and fxf: im.alpha_composite(fxf,(ox,oy))
    for (x,y,k) in poofs: im.alpha_composite(poof(k),(x-16,y-24))
    for (txt,col,x,y) in nums:
        n=number(txt,col); im.alpha_composite(n,(int(x-n.width/2),int(y)))
    return im
frames=[];durs=[]
def push(im,d): frames.append(im.convert("RGB").resize((W*4,Hh*4),Image.NEAREST)); durs.append(d)
t=0; cx,cy=56,104
SLs=[[150,105,0,0,1],[124,124,1,0,1],[172,36,2,0,1]]   # x,y,phase,flash,alive
def sl(): return [(s[0],s[1],s[2]+t,s[3]) for s in SLs if s[4]]
def tick():
    global t; t+=1
for f in range(6): push(render(t,f"idle_down_{f}",(cx,cy),sl()),120); tick()
for r in range(2):
    for f in range(8): push(render(t,f"walk_right_{f}",(cx,cy),sl()),80); cx+=3; tick()
# attack slime A
nums=[]
for f in range(7):
    if f==3: SLs[0][3]=1; nums=[["12",(255,255,255),150,82]]
    else: SLs[0][3]=0
    if f>3: SLs[0][0]+=1
    push(render(t,f"attack_right_{f}",(cx,cy),sl(),fxb=atkfx(f),nums=[(a,b,c,d-(f-3)) for a,b,c,d in nums]),80 if f!=3 else 140); tick()
# spin hits A and B (crit)
nums=[]
for f in range(10):
    hit = f in(4,6)
    SLs[0][3]=1 if f==4 else 0; SLs[1][3]=1 if f==6 else 0
    if f==4: nums.append(["38",(255,224,64),SLs[0][0],80,f])
    if f==6: nums.append(["41",(255,224,64),SLs[1][0],100,f])
    push(render(t,f"spin_{f}",(cx,cy),sl(),fxb=spinfx(f,False),fxf=spinfx(f,True),nums=[(a,b,c,d-(f-k)) for a,b,c,d,k in nums]),55 if f not in(4,6) else 110); tick()
dead=[(SLs[0][0],SLs[0][1]),(SLs[1][0],SLs[1][1])]; SLs[0][4]=0; SLs[1][4]=0
for k in range(4):
    push(render(t,f"idle_down_{k}",(cx,cy),sl(),poofs=[(x,y,k) for x,y in dead],nums=[(a,b,c,d-(10-kk)-k) for a,b,c,d,kk in nums]),90); tick()
for f in range(6): push(render(t,f"idle_down_{f}",(cx,cy),sl()),120); tick()
frames[0].save("px7/zenonia_style.gif",save_all=True,append_images=frames[1:],duration=durs,loop=0)
frames[39].save("px7/z_still1.png"); frames[2].save("px7/z_still0.png")
