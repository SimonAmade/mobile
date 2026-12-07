from PIL import Image, ImageDraw
import math, random, os, json, shutil
src=open("zscene.py").read().split("# ------------- tile map")[0]
exec(src)                      # conv, ramps, AS (tree/bush/rock), SLM, number helpers not yet
z=open("zscene.py").read()
exec(z[z.index("DIG={"):z.index("# FX (tier 4")])   # number, flash, poof
W,Hh,T=256,144,16
exec(z[z.index("G=[H(c) for c in"):z.index("for y in range(Hh):\n    for x in range(W):\n        tx,ty")])
OUT="unity/Assets/Samurai"; R=OUT+"/Resources/Samurai"

for d in("Map","FX","UI"): os.makedirs(f"{R}/{d}",exist_ok=True)
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def center_pad(im, ax, ay):
    """pad so that (ax,ay) becomes the image centre"""
    w,h=im.size; ax,ay=int(round(ax)),int(round(ay))
    hw=max(ax,w-ax); hh=max(ay,h-ay)
    out=Image.new("RGBA",(2*hw,2*hh)); out.alpha_composite(im,(hw-ax,hh-ay)); return out
# ---------- character, per tier
BLADE={1:None,2:("5e4a40","8a7060","a88a70"),3:("8a98a8","c8d4e0","f4f8ff"),4:("5ab8e0","a8ecff","ffffff"),5:("a04ad8","e08aff","fff0ff")}
HANDLE={1:None,2:("2a1e1a","3e2c24","54402e"),3:("1c2448","2c3a6e","44579a"),4:("9a1a2a","d8303c","ff6a5a"),5:("24142e","3e2250","5e3878")}
GLOW={4:("7ff0ff","c8fcff","ffffff"),5:("ffc840","ffe890","ffffff")}
FXT={1:["ffffff","f4ecd8","d8c8a4","a8946c","6e5e44"],2:["ffffff","e0e0e0","b0b0b8","80808e","4e4e5e"],
     3:["ffffff","d8f0ff","9cc8f0","5a8ed0","2f56a0"],4:["ffffff","a8f4ff","4fd2f5","2a8ee0","1f55b8"],
     5:["ffffff","ffe0ff","e08aff","a04ad8","5a2a9a"]}
AURA={4:H("6fe8ff"),5:H("e08aff")}
N=64
def arcT(T,head,trail,front,fade=1.0,rmax=25,cx=32,cy=35,sq=0.6,wmax=10):
    FXc=[H(c) for c in FXT[T]]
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
            p[x,y]=(*FXc[min(4,int((ro-rho)/w*5))],255)
    return im
DIRA={"down":90,"up":270,"left":180,"right":0}
def atkfx(T,d,f,front):
    if f not in(2,3,4): return None
    span={2:70,3:120,4:120}[f]; fade={2:1,3:1,4:0.5}[f]; c=DIRA[d]
    if d in("left","right"):
        if front: return None
        return arcT(T,c+50-span,span,None,fade,rmax=24,cy=33,sq=0.75)
    return arcT(T,c+50-span,span,front,fade,rmax=24,cy=33,sq=0.75)
def spinfx(T,f,front):
    if f<2: return None
    a=(f-1)/8*360 if f<9 else 360
    return arcT(T,-a,min(230,55*(f-1)+50) if f<9 else 230,front,0.45 if f==9 else 1)
def charframe(T,name,ph):
    ramps=dict(CB)
    if BLADE[T]: ramps[12]=[H(c) for c in BLADE[T]]; ramps[13]=[H(c) for c in HANDLE[T]]
    else: ramps[12]=ramps[7] if 7 in ramps else CB[7]; ramps[13]=CB[7]
    ramps[14]=[H(c) for c in GLOW.get(T,("ffffff","ffffff","ffffff"))]
    spr,sh=conv(f"zt{T}/id/{name}.png",f"zt{T}/li/{name}.png",ramps)
    if T>=4:   # aura around blade
        ida=Image.open(f"zt{T}/id/{name}.png").convert("RGBA").load(); q=spr.load()
        bl=[(x,y) for y in range(N) for x in range(N) if ida[x,y][3]>=128 and min((12,14),key=lambda i:abs(SR[i]-ida[x,y][0]))==min(range(1,15),key=lambda i:abs(SR[i]-ida[x,y][0]))]
        for x,y in bl:
            for dx in range(-2,3):
                for dy in range(-2,3):
                    X,Y=x+dx,y+dy
                    if 0<=X<N and 0<=Y<N and q[X,Y][3]==0 and (max(abs(dx),abs(dy))<=1 or ((X+Y+ph)%2==0 and abs(dx)+abs(dy)<=3)):
                        q[X,Y]=(*AURA[T],255)
    if T==5:
        q=spr.load(); random.seed(ph//2+7)
        for i in range(5):
            x=random.randrange(16,48); y=(random.randrange(8,52)-ph*2)%52+6
            if q[x,y][3]==0: q[x,y]=(*H("fff0a0"),255)
    return spr
CAX,CAY=CA
ANIMS={"idle":6,"walk":8,"attack":7}
for T in (range(1,6) if not os.path.exists(R+'/T5/spin_down_9.png') else []):
    os.makedirs(f"{R}/T{T}",exist_ok=True)
    for d in("down","left","right","up"):
        for a,n in ANIMS.items():
            for f in range(n):
                nm=f"{a}_{d}_{f}"; c=charframe(T,nm,f)
                t=Image.new("RGBA",(N,N))
                if a=="attack":
                    b=atkfx(T,d,f,False); fr=atkfx(T,d,f,True)
                    if b: t.alpha_composite(b)
                    t.alpha_composite(c)
                    if fr: t.alpha_composite(fr)
                else: t=c
                center_pad(t,CAX,CAY).save(f"{R}/T{T}/{nm}.png")
    for f in range(10):
        c=charframe(T,f"spin_{f}",f); t=Image.new("RGBA",(N,N))
        b=spinfx(T,f,False); fr=spinfx(T,f,True)
        if b: t.alpha_composite(b)
        t.alpha_composite(c)
        if fr: t.alpha_composite(fr)
        center_pad(t,CAX,CAY).save(f"{R}/T{T}/spin_down_{f}.png")
    print("tier",T,"ok")
# ---------- slime, fx, digits, shadow
SAX,SAY=SA
for f,(spr,sh) in enumerate(SLM):
    center_pad(spr,SAX,SAY).save(f"{R}/FX/slime_{f}.png"); center_pad(flash(spr),SAX,SAY).save(f"{R}/FX/slimeflash_{f}.png")
for k in range(4): poof(k).save(f"{R}/FX/poof_{k}.png")
for dg in "0123456789":
    number(dg,(255,255,255)).save(f"{R}/FX/digit_w_{dg}.png"); number(dg,(255,224,64)).save(f"{R}/FX/digit_y_{dg}.png")
sh=Image.new("RGBA",(16,8)); ImageDraw.Draw(sh).ellipse([0,1,15,6],fill=(20,40,30,90)); sh.save(f"{R}/FX/shadow.png")
# ---------- map (48x30 tiles)
TS=16; MW,MH=48,30; W,Hh=MW*TS,MH*TS
CLIFF=7; STAIRS=[(8,9),(36,37)]; RIVC=30
def stair_col(tx): return any(tx in s for s in STAIRS)
def is_path(tx,ty):
    if stair_col(tx) and 3<=ty<=16: return True
    if ty==16 and 3<=tx<MW: return True
    if ty==3 and 2<=tx<=44: return True
    if tx==20 and 16<=ty<=26: return True
    if ty==26 and 12<=tx<=20: return True
    return False
PT=[(tx,ty) for ty in range(MH) for tx in range(MW) if is_path(tx,ty)]
img=Image.new("RGBA",(W,Hh)); P=img.load()
for y in range(Hh):
    for x in range(W): P[x,y]=(*grass_px(x,y),255)
random.seed(3)
for _ in range(1400):
    x,y=random.randrange(W),random.randrange(3,Hh)
    for k in range(3): P[x,y-k]=(*(G[0] if k==0 else G[2] if k==1 else G[3]),255)
pmask=[[99]*W for _ in range(Hh)]
for tx,ty in PT:
    cx,cy=tx*TS+8,ty*TS+8
    for y in range(max(0,cy-11),min(Hh,cy+11)):
        for x in range(max(0,cx-11),min(W,cx+11)):
            d=max(abs(x-cx),abs(y-cy))-9.5
            if d<pmask[y][x]: pmask[y][x]=d
for y in range(Hh):
    for x in range(W):
        d=pmask[y][x]
        if d<-0.5 or (d<1 and BAY[y%4][x%4]<6):
            h=(x*31+y*17)%29; c=D[0] if d>-1.5 else D[1] if h<4 else D[3] if h>26 else D[2]
            P[x,y]=(*c,255)
def riverd(x,y): return abs(x-(RIVC*TS+16+5*math.sin(y/17)))-13
BR=(16*TS-3,17*TS+3)
river_cols=[]
for y in range((CLIFF+1)*TS+2,Hh):
    for x in range(W):
        d=riverd(x,y)
        if d<0:
            if BR[0]<=y<BR[1]: continue
            c=WA[1]
            if d>-2.5: c=WA[3] if d>-1 else WA[2]
            elif d<-10: c=WA[0] if (x+y)%2==0 else WA[1]
            w=math.sin(x*0.5+y*0.3)+math.sin(y*0.9)
            if w>1.6: c=WA[3]
            elif w>1.25: c=WA[2]
            P[x,y]=(*c,255)
        elif d<1.5: P[x,y]=(*D[1],255)
x0=RIVC*TS+16-22; x1=RIVC*TS+16+22
for y in range(*BR):
    for x in range(x0,x1):
        k=(x-x0)%5; c=PL[0] if k==0 else PL[2] if k<3 else PL[1]
        if y in(BR[0],BR[1]-1): c=PL[0]
        if y==BR[0]+1: c=PL[3]
        P[x,y]=(*c,255)
for x in range(W):
    if stair_col(x//TS):
        for yy in range(TS+2):
            y=CLIFF*TS+yy; c=D[3] if yy%4==0 else D[1] if yy%4==3 else D[2]
            if x%TS==0 and stair_col(x//TS-1)==False or (x%TS==TS-1 and not stair_col(x//TS+1)): c=CL[0]
            P[x,y]=(*c,255)
        continue
    for yy in range(TS+2):
        y=CLIFF*TS+yy
        if yy<2: P[x,y]=(*G[0],255); continue
        band=(yy-2)//5; off=(band*7)%10; c=CL[2]
        if (yy-2)%5==0: c=CL[0]
        elif (x+off)%10==0: c=CL[1]
        elif (yy-2)%5==1: c=CL[3]
        if yy>=TS: c=CL[0]
        P[x,y]=(*c,255)
    y=CLIFF*TS+TS+2; r,g,b,_=P[x,y]; P[x,y]=(int(r*0.7),int(g*0.75),int(b*0.85),255)
random.seed(8)
for _ in range(160):
    x,y=random.randrange(W),random.randrange(Hh)
    if pmask[y][x]>2 and riverd(x,y)>3 and not (CLIFF*TS-2<=y<CLIFF*TS+TS+4): P[x,y]=(*H(random.choice(["ff5a7a","ffe040","ffffff","b080ff"])),255)
# objects placement
def px2w(x,y): return ((x-W/2)/TS, (Hh/2-y)/TS)
def free(x,y,r):
    for yy in range(int(y-r),int(y+3)):
        for xx in range(int(x-r),int(x+r)):
            if not(0<=xx<W and 0<=yy<Hh): return False
            if pmask[yy][xx]<3 or riverd(xx,yy)<4: return False
            if CLIFF*TS-6<=yy<CLIFF*TS+TS+8: return False
    return True
objs=[]; placed=[]
random.seed(21)
SPEC={"tree":(14,0.45,0.35),"bush":(8,0.8,0.45),"rock":(6,0.7,0.4)}
targets=[("tree",70),("bush",40),("rock",22)]
PSTART=(10*TS+8,18*TS+8)
for name,cnt in targets:
    tries=0; k=0
    while k<cnt and tries<5000:
        tries+=1; x,y=random.randrange(8,W-8),random.randrange(20,Hh-2)
        if name=="tree" and random.random()<0.55:   # cluster at borders
            if random.random()<0.5: x=random.choice([random.randrange(8,60),random.randrange(W-60,W-8)])
            else: y=random.choice([random.randrange(20,70),random.randrange(Hh-50,Hh-2)])
        r=SPEC[name][0]
        if not free(x,y,r): continue
        if any(math.hypot(x-px,y-py)<(r+pr)*0.9 for px,py,pr in placed): continue
        if math.hypot(x-PSTART[0],y-PSTART[1])<40: continue
        placed.append((x,y,r)); objs.append((name,x,y)); k+=1
# bake object shadows into ground
for name,bx,by in objs:
    spr,sh,anc=AS[name]; ox,oy=int(bx-anc[0]),int(by-anc[1]); s=sh.load()
    for y in range(sh.height):
        for x in range(sh.width):
            if s[x,y] and 0<=ox+x<W and 0<=oy+y<Hh:
                r,g,b,_=P[ox+x,oy+y]; P[ox+x,oy+y]=(int(r*0.72),int(g*0.78),int(b*0.9),255)
img.save(f"{R}/Map/ground.png")
for name in AS:
    spr,sh,anc=AS[name]; center_pad(spr,*anc).save(f"{R}/Map/{name}.png")
# colliders (world units)
cols=[]
def rect_px(x0,y0,x1,y1):
    (wx0,wy0),(wx1,wy1)=px2w(x0,y0),px2w(x1,y1)
    cols.append(dict(x=(wx0+wx1)/2,y=(wy0+wy1)/2,w=abs(wx1-wx0),h=abs(wy1-wy0)))
# cliff segments
seg=None
for tx in range(MW+1):
    solid = tx<MW and not stair_col(tx)
    if solid and seg is None: seg=tx
    if not solid and seg is not None: rect_px(seg*TS,CLIFF*TS+2,tx*TS,CLIFF*TS+TS+2); seg=None
# stair side walls (thin)
for s in STAIRS:
    rect_px(s[0]*TS-2,CLIFF*TS,s[0]*TS+1,CLIFF*TS+TS+2); rect_px((s[-1]+1)*TS-1,CLIFF*TS,(s[-1]+1)*TS+2,CLIFF*TS+TS+2)
# river in 8px rows, skip bridge
for y in range((CLIFF+1)*TS+2,Hh,8):
    if BR[0]-2<=y+4<BR[1]+2: continue
    xs=[x for x in range(W) if riverd(x,y+4)<-2]
    if xs: rect_px(xs[0],y,xs[-1]+1,y+8)
# bridge rails
rect_px(x0,BR[0]-3,x1,BR[0]); rect_px(x0,BR[1],x1,BR[1]+3)
# map bounds
rect_px(-16,0,0,Hh); rect_px(W,0,W+16,Hh); rect_px(0,-16,W,0); rect_px(0,Hh,W,Hh+16)
objout=[]
for name,bx,by in objs:
    wx,wy=px2w(bx,by); s=SPEC[name]
    objout.append(dict(name=name,x=wx,y=wy,cw=s[1],ch=s[2]))
slimes=[]; random.seed(33)
while len(slimes)<10:
    x,y=random.randrange(40,W-40),random.randrange(140,Hh-30)
    if free(x,y,10) and math.hypot(x-PSTART[0],y-PSTART[1])>90 and all(math.hypot(x-a,y-b)>40 for a,b in slimes): slimes.append((x,y))
for _ in range(3):
    while True:
        x,y=random.randrange(60,W-60),random.randrange(24,CLIFF*TS-24)
        if free(x,y,8): slimes.append((x,y)); break
data=dict(width=MW,height=MH,objects=objout,colliders=cols,
          slimes=[dict(x=px2w(x,y)[0],y=px2w(x,y)[1]) for x,y in slimes],
          player=dict(x=px2w(*PSTART)[0],y=px2w(*PSTART)[1]))
open(f"{R}/Map/map.json","w").write(json.dumps(data,indent=1))
prev=img.copy()
for name,bx,by in sorted(objs,key=lambda o:o[2]):
    spr,sh,anc=AS[name]; prev.alpha_composite(spr,(int(bx-anc[0]),int(by-anc[1])))
for x,y in slimes:
    spr,_=SLM[0]; prev.alpha_composite(spr,(int(x-SAX),int(y-SAY)))
c,_=conv("zt1/id/idle_down_0.png","zt1/li/idle_down_0.png",{**CB,12:CB[7],13:CB[7],14:CB[7]}); prev.alpha_composite(c,(int(PSTART[0]-CAX),int(PSTART[1]-CAY)))
prev.resize((W*2,Hh*2),Image.NEAREST).save("px7/map_preview.png")
print("objects",len(objs),"colliders",len(cols),"slimes",len(slimes))
