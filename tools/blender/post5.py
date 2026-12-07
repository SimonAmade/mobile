from PIL import Image
import math, random, os
H=lambda h: tuple(int(h[i:i+2],16) for i in (0,2,4))
def _s(v): return 255*(12.92*v if v<=0.0031308 else 1.055*v**(1/2.4)-0.055)
SR={i:_s(i*20/255) for i in range(1,12)}
RAMP={1:("d9946c","f7c79c","ffe2c2"),2:("1c1830","2e2a48","4a4670"),3:("2f56b8","4a80e0","78aaf5"),
      4:("b8863a","e8b84e","ffd97a"),5:("3a2e3a","5a4650","76606a"),6:("6a4426","8f5e32","8f5e32"),
      7:("9a5e2a","cf8a42","f0b062"),8:("15101e","15101e","15101e"),9:("3a3040","56485e","56485e"),
      10:("a01e2e","e0303c","ff6a5a"),11:("4a3a40","6e5858","8e7470")}
OUTL=H("1a1226"); N=64
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def outline(o):
    p=o.load(); q=o.copy(); qp=q.load(); W,Hh=o.size
    for y in range(Hh):
        for x in range(W):
            if not p[x,y][3] and any(0<=x+dx<W and 0<=y+dy<Hh and p[x+dx,y+dy][3] for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
                qp[x,y]=(*OUTL,255)
    return q
def frame(name):
    a=Image.open(f"t_id/{name}.png").convert("RGBA").load(); l=Image.open(f"t_li/{name}.png").convert("RGBA").load()
    o=Image.new("RGBA",(N,N)); p=o.load()
    for y in range(N):
        for x in range(N):
            r,_,_,al=a[x,y]
            if al<128: continue
            mid=min(range(1,12),key=lambda i: abs(SR[i]-r)); lum=sum(l[x,y][:3])/765
            rp=RAMP[mid]; p[x,y]=(*H(rp[0] if lum<0.42 else rp[2] if lum>0.78 else rp[1]),255)
    return outline(o)
FX=[H("ffffff"),H("a8f4ff"),H("4fd2f5"),H("2a8ee0"),H("1f55b8")]
def arc_fx(head, trail, front, fade=1.0, rmax=22, cx=32, cy=34, sq=0.6, wmax=9):
    im=Image.new("RGBA",(N,N)); p=im.load()
    for y in range(N):
        for x in range(N):
            if front is not None and front != (y>=cy): continue
            dx,dy=x-cx,(y-cy)/sq; rho=math.hypot(dx,dy); th=math.degrees(math.atan2(dy,dx))
            d=(th-head)%360
            if d>trail: continue
            k=d/trail; rout=rmax-1.5*k; w=wmax*(1-k)**0.8+2
            if not (rout-w<rho<=rout): continue
            if k>0.55 and ((1-k)/0.45)*fade*16 < BAY[y%4][x%4]: continue
            if fade<1 and fade*16 < BAY[y%4][x%4]: continue
            p[x,y]=(*FX[min(4,int((rout-rho)/w*5))],255)
    return im
def spin_fx(f,front):
    if f<2: return Image.new("RGBA",(N,N))
    a=(f-1)/8*360 if f<9 else 360
    return arc_fx(-a, min(230,55*(f-1)+50) if f<9 else 230, front, 0.45 if f==9 else 1.0)
DIRA={"down":90,"up":270,"left":180,"right":0}
def atk_fx(d,f,front):
    if f not in (2,3,4): return Image.new("RGBA",(N,N))
    c=DIRA[d]; span={2:70,3:120,4:120}[f]; fade={2:1,3:1,4:0.5}[f]
    fr = None if d in("left","right") else front
    if fr is None and front: return Image.new("RGBA",(N,N))
    return arc_fx(c+50-span, span, fr, fade, rmax=21, cy=32, sq=0.75)
A={"idle":6,"walk":8,"attack":7}; D=["down","left","right","up"]
def full(a,d,f):
    ch=frame(f"{a}_{d}_{f}" if a!="spin" else f"spin_{f}")
    t=Image.new("RGBA",(N,N))
    if a=="attack": t.alpha_composite(atk_fx(d,f,False)); t.alpha_composite(ch); t.alpha_composite(atk_fx(d,f,True))
    elif a=="spin": t.alpha_composite(spin_fx(f,False)); t.alpha_composite(ch); t.alpha_composite(spin_fx(f,True))
    else: t=ch
    return t
os.makedirs("px5",exist_ok=True)
F={(a,d,f):full(a,d,f) for a,n in A.items() for d in D for f in range(n)}
for f in range(10): F[("spin","down",f)]=full("spin","down",f)
sheet=Image.new("RGBA",(N*10,N*13),(60,60,72,255)); r=0
for a,n in A.items():
    for d in D:
        for f in range(n): sheet.alpha_composite(F[(a,d,f)],(f*N,r*N))
        r+=1
for f in range(10): sheet.alpha_composite(F[("spin","down",f)],(f*N,r*N))
up=lambda im,k: im.resize((im.width*k,im.height*k),Image.NEAREST)
up(sheet,2).save("px5/sheet_x2.png")
# scene
def tree(h):
    im=Image.new("RGBA",(22,h+8)); p=im.load(); G=[H("1f5a3a"),H("2e7d47"),H("45a356")]
    for y in range(h):
        layer=(y%7)/7; half=int(2+(y/h)*9*(0.6+0.4*layer))
        for x in range(11-half,11+half+1):
            p[x,y]=(*(G[2] if x<11-half/3 and layer<0.5 else G[1] if x<11+half/2 else G[0]),255)
    for y in range(h,h+6):
        for x in(10,11): p[x,y]=(*H("6a4426"),255)
    return outline(im)
random.seed(4); W,Hh=180,120
bg=Image.new("RGBA",(W,Hh)); bp=bg.load()
GR=[H("74c25a"),H("66b04e"),H("86d466")]; PA=[H("e6d39a"),H("d8c286"),H("efe0aa")]
for y in range(Hh):
    for x in range(W):
        bp[x,y]=(*random.choices(PA if abs(x-(40+y*0.35))<14 else GR,[6,2,1])[0],255)
for _ in range(45):
    x,y=random.randrange(W),random.randrange(Hh); bp[x,y]=(*random.choice([H("ffffff"),H("ffe066"),H("ff9ab0")]),255)
for (x,y,h) in [(128,-6,26),(150,10,30),(158,46,26),(-4,50,28),(8,78,30),(136,80,28),(108,94,24)]:
    bg.alpha_composite(tree(h),(x,y))
seq=[]
def add(a,d,n,dur,rep=1,pos=(58,28),move=(0,0)):
    for _ in range(rep):
        for f in range(n):
            c=bg.copy(); c.alpha_composite(F[(a,d,f)],pos); seq.append((c,dur))
            pos=(pos[0]+move[0],pos[1]+move[1])
    return pos
add("idle","down",6,140,2)
p=add("walk","right",8,90,2,(30,28),(2,0))
add("attack","right",7,80,1,p); add("attack","right",7,80,1,p)
p=add("walk","down",8,90,1,p,(0,1))
add("spin","down",10,60,1,p)
add("idle","down",6,140,1,p)
fr=[up(c.convert("RGB"),4) for c,_ in seq]
fr[0].save("px5/samurai_v3.gif",save_all=True,append_images=fr[1:],duration=[d for _,d in seq],loop=0)
