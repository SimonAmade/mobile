from PIL import Image
import math, random, os
H=lambda h: tuple(int(h[i:i+2],16) for i in (0,2,4))
def _s(v): return 255*(12.92*v if v<=0.0031308 else 1.055*v**(1/2.4)-0.055)
SR={i:_s(i*17/255) for i in range(1,15)}
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
EL=math.radians(60)
ENV={1:"3a2418 5a3a24 7a5232 9a6a40",2:"1e4a2e 2e6a3a 4a8e44 74b450",3:"1a4030 285e3c 3e7a44 5e9e4a",
     4:"15382a 1f5236 2e6e40 4a8a48",5:"6a4a30 8e6a44 b08a58 c8a470",6:"6a4a1e 94702e bc9640 dcba60",
     7:"2e1e16 46301e 5e4028 74502e",8:"4a3020 6a4428 8a5c34 a8743e",9:"e89a30 ffc850 ffe08a fff0c0",
     10:"4a4650 666270 86828e a29eaa",11:"46424e 605c6a 7e7a88 9c98a6",12:"2a2830 3e3a46 56525e 6e6a78",
     13:"ffb040 ffd070 fff0b0 ffffff",14:"3a5a2e 4e7a36 6a9a44 86b456"}
ENV={k:[H(c) for c in v.split()] for k,v in ENV.items()}
CH={1:("d9946c","f7c79c","ffe2c2"),2:("1c1830","2e2a48","4a4670"),3:("2f56b8","4a80e0","78aaf5"),
    4:("b8863a","e8b84e","ffd97a"),5:("3a2e3a","5a4650","76606a"),6:("6a4426","8f5e32","8f5e32"),
    7:("9a5e2a","cf8a42","f0b062"),8:("15101e","15101e","15101e"),9:("3a3040","56485e","56485e"),
    10:("a01e2e","e0303c","ff6a5a"),11:("4a3a40","6e5858","8e7470"),12:("8a98a8","c8d4e0","f4f8ff"),
    13:("1c2448","2c3a6e","44579a"),14:("8a98a8","c8d4e0","f4f8ff")}
CH={k:[H(c) for c in v] for k,v in CH.items()}
def convert(idp, lip, ramps):
    ida=Image.open(idp).convert("RGBA"); W,Hh=ida.size; a=ida.load(); l=Image.open(lip).convert("RGBA").load()
    o=Image.new("RGBA",(W,Hh)); p=o.load(); sh=Image.new("L",(W,Hh)); sp=sh.load(); mids={}
    for y in range(Hh):
        for x in range(W):
            r,_,_,al=a[x,y]
            if al<128:
                if l[x,y][3]>60: sp[x,y]=255
                continue
            mid=min(range(1,15),key=lambda i: abs(SR[i]-r)); lum=sum(l[x,y][:3])/765; rp=ramps[mid]
            if len(rp)==4: c=rp[0] if lum<0.28 else rp[1] if lum<0.5 else rp[2] if lum<0.8 else rp[3]
            else: c=rp[0] if lum<0.42 else rp[2] if lum>0.78 else rp[1]
            p[x,y]=(*c,255); mids[(x,y)]=rp[0]
    q=o.copy(); qp=q.load()
    for y in range(Hh):
        for x in range(W):
            if p[x,y][3]: continue
            nb=[(x+dx,y+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+dx<W and 0<=y+dy<Hh and p[x+dx,y+dy][3]]
            if nb:
                c=mids[nb[0]]; qp[x,y]=(int(c[0]*0.55),int(c[1]*0.5),int(c[2]*0.6),255); sp[x,y]=0
    return q, sh
def anchor(R,O,zc,xoff=0): return (R/2 - xoff*R/O, R/2+math.sin(EL)*zc*R/O)
ASSET={"tree":(128,6.8,1.25,0),"pine":(128,6.8,1.25,0),"house":(160,8.5,1.4,0.25),"lamp":(64,3.4,0.75,0),
       "rock":(32,1.7,0.15,0),"fence":(64,3.4,0.3,0),"bush":(48,2.55,0.25,0)}
A={n:convert(f"env/id/{n}.png",f"env/li/{n}.png",ENV)+(anchor(*ASSET[n]),) for n in ASSET}
CA=anchor(64,3.4,0.6)
cache={}
def char(name):
    if name not in cache: cache[name]=convert(f"c3/id/{name}.png",f"c3/li/{name}.png",CH)
    return cache[name]
# ---------------- ground
W,Hh=256,144; random.seed(11)
def vnoise(cell,seed):
    random.seed(seed); g={}
    def v(ix,iy):
        if (ix,iy) not in g: g[(ix,iy)]=random.random()
        return g[(ix,iy)]
    def f(x,y):
        X,Y=x/cell,y/cell; ix,iy=int(X),int(Y); fx,fy=X-ix,Y-iy
        fx,fy=fx*fx*(3-2*fx),fy*fy*(3-2*fy)
        a=v(ix,iy)+(v(ix+1,iy)-v(ix,iy))*fx; b=v(ix,iy+1)+(v(ix+1,iy+1)-v(ix,iy+1))*fx
        return a+(b-a)*fy
    return f
n1,n2,n3=vnoise(28,1),vnoise(9,2),vnoise(5,3)
GR=[H(c) for c in "3e7a3a 4e8e40 62a24a 7ab656".split()]
DI=[H(c) for c in "8a6a44 a2845a b89a6c cab080".split()]
def pathd(x,y):
    cx=66+22*math.sin(y/38)
    d1=abs(x-cx)-11
    d2=abs(y-(92+0.04*(x-66)))-8 if x>cx else 99   # branch towards house door
    d2= d2 if x<172 else 99
    return min(d1,d2)
ground=Image.new("RGBA",(W,Hh)); gp=ground.load()
for y in range(Hh):
    for x in range(W):
        v=0.6*n1(x,y)+0.3*n2(x,y)+0.1*n3(x,y)+ (BAY[y%4][x%4]/16-0.5)*0.12
        d=pathd(x,y)+(n2(x+50,y)-0.5)*5
        if d<0 or (d<1.5 and BAY[y%4][x%4]>8):
            t=0.5*n3(x+9,y)+0.5*n2(x,y)+(BAY[y%4][x%4]/16-0.5)*0.15
            c=DI[0] if d>-1.5 else DI[1] if t<0.42 else DI[2] if t<0.62 else DI[3]
        else:
            c=GR[0] if v<0.33 else GR[1] if v<0.5 else GR[2] if v<0.68 else GR[3]
        gp[x,y]=(*c,255)
random.seed(5)
for _ in range(120):   # grass tufts
    x,y=random.randrange(2,W-2),random.randrange(3,Hh)
    if pathd(x,y)<2: continue
    for dx,h in((-1,2),(0,3),(1,2)):
        for k in range(h): gp[x+dx,y-k]=(*(GR[3] if k==h-1 else GR[2]),255)
    gp[x,y]=(*GR[0],255)
for _ in range(40):   # pebbles on path & flowers
    x,y=random.randrange(W),random.randrange(Hh)
    if pathd(x,y)<-2: gp[x,y]=(*DI[0],255); gp[x+1 if x<W-1 else x,y]=(*DI[3],255)
for _ in range(50):
    x,y=random.randrange(W),random.randrange(Hh)
    if pathd(x,y)>2: gp[x,y]=(*random.choice([H("ffffff"),H("ffe066"),H("ff8aa8"),H("a8c8ff")]),255)
# ---------------- placement (name, base x, base y)
OBJ=[("pine",14,40),("pine",236,34),("pine",248,70),("house",176,78),("lamp",126,98),("tree",98,118),
     ("tree",8,138),("tree",214,140),("bush",130,124),("bush",34,70),("rock",150,136),("rock",112,60),
     ("fence",24,104),("fence",232,108),("bush",246,128),("pine",160,24)]
LIGHTS=[]
def place(spr,anc,bx,by): return (int(bx-anc[0]),int(by-anc[1]))
def frame_img(cname,cx,cy,night):
    img=ground.copy(); gpx=img.load()
    items=[(n,bx,by) for n,bx,by in OBJ]+[("CHAR",cx,cy)]
    # shadows first
    for n,bx,by in items:
        spr,sh,anc=(char(cname)+(CA,)) if n=="CHAR" else A[n]
        ox,oy=place(spr,anc,bx,by); s=sh.load()
        for y in range(sh.height):
            for x in range(sh.width):
                if s[x,y] and 0<=ox+x<W and 0<=oy+y<Hh:
                    r,g,b,_=gpx[ox+x,oy+y]; gpx[ox+x,oy+y]=(int(r*0.6),int(g*0.64),int(b*0.78),255)
    for n,bx,by in sorted(items,key=lambda t:t[2]):
        spr,sh,anc=(char(cname)+(CA,)) if n=="CHAR" else A[n]
        img.alpha_composite(spr,place(spr,anc,bx,by))
    if night: img=light(img)
    return img
LS=[((132,76),44,None),((164,70),26,None)]
def light(img):
    p=img.load()
    for y in range(Hh):
        for x in range(W):
            r,g,b,_=p[x,y]
            lt=0
            for (lx,ly),rad,col in LS:
                d=math.hypot(x-lx,(y-ly)*1.25)/rad
                lt=max(lt, 1-d)
            band=0 if lt<=0 else 1 if lt<0.33 else 2 if lt<0.6 else 3
            if band and lt%0.33<0.06 and BAY[y%4][x%4]<8: band-=1
            vig=math.hypot((x-W/2)/(W/2),(y-Hh/2)/(Hh/2))
            dk=0.55 - (0.12 if vig>1.0 else 0.06 if vig>0.85 else 0)
            m=[dk,dk*1.02,dk*1.35]
            add=[0,0.22,0.4,0.6][band]
            r=min(255,int(r*(m[0]+add*1.25)+add*40)); g=min(255,int(g*(m[1]+add*0.7)+add*18)); b=min(255,int(b*(m[2]+add*0.05)))
            p[x,y]=(r,g,b,255)
    return img
seq=[]
def run(anim,d,n,dur,pos,move=(0,0),rep=1,night=False):
    x,y=pos
    for _ in range(rep):
        for f in range(n):
            nm=f"spin_{f}" if anim=="spin" else f"{anim}_{d}_{f}"
            seq.append((frame_img(nm,x,y,night),dur)); x+=move[0]; y+=move[1]
    return (x,y)
os.makedirs("px7",exist_ok=True)
for night in (False,True):
    p=run("idle","down",6,130,(40,100),night=night)
    p=run("walk","right",8,85,p,(3,0),rep=3,night=night)
    p=run("attack","right",7,75,p,night=night)
    p=run("walk","down",8,85,p,(0,1),rep=1,night=night)
    p=run("spin","down",10,55,p,night=night)
    p=run("idle","down",6,130,p,night=night)
K=4
fr=[s.convert("RGB").resize((W*K,Hh*K),Image.NEAREST) for s,_ in seq]
fr[0].save("px7/scene.gif",save_all=True,append_images=fr[1:],duration=[d for _,d in seq],loop=0)
fr[12].save("px7/day.png"); fr[len(fr)//2+12].save("px7/night.png")
