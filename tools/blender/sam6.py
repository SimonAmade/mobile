import bpy, math, sys
OUT, MODE, TIER = sys.argv[-3], sys.argv[-2], int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16 if MODE=="light" else 1; sc.cycles.use_denoising=False
sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=0.01
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
IDS=["skin","hair","tunic","obi","pants","sandal","wood","eye","tsuba","band","scarf","blade","handle","glow"]
M={}
for i,k in enumerate(IDS):
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    if MODE=="id":
        nt.nodes.remove(b); e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=((i+1)*17/255,0,0,1)
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    else: b.inputs["Base Color"].default_value=(0.8,0.8,0.8,1); b.inputs["Roughness"].default_value=1
    M[k]=m
def add(kind,loc,scale,m,parent,rot=(0,0,0),**kw):
    getattr(bpy.ops.mesh,"primitive_"+kind+"_add")(**kw)
    o=bpy.context.object; o.scale=scale; o.rotation_euler=rot; o.location=loc
    o.data.materials.append(M[m]); o.parent=parent
    if kind!="cube": bpy.ops.object.shade_smooth()
    return o
def piv(loc,parent):
    e=bpy.data.objects.new("p",None); e.location=loc; e.parent=parent; sc.collection.objects.link(e); return e
S=dict(segments=16,ring_count=8)
root=piv((0,0,0),None); body=piv((0,0,0),root)        # body: squash/stretch
hip=piv((0,0,0.30),body); torso=piv((0,0,0),hip)
add("cylinder",(0,0,0.17),(0.19,0.15,0.17),"tunic",torso,vertices=12)
add("cone",(0,0,-0.02),(0.25,0.2,0.14),"tunic",torso,vertices=12)
add("cylinder",(0,0,0.05),(0.2,0.16,0.04),"obi",torso,vertices=12)
add("cube",(0.12,-0.1,0.0),(0.03,0.02,0.08),"obi",torso,rot=(0,0.4,0))   # obi knot tail
# scarf around neck + flowing ends
add("torus",(0,0,0.31),(0.165,0.145,0.18),"scarf",torso,major_radius=1,minor_radius=0.35)
scarf=[]
prev=piv((0.06,0.13,0.31),torso)
for i in range(3):
    seg=piv((0,0.0,0) if i==0 else (0,0.12,0),prev); scarf.append(seg)
    add("cube",(0,0.06,0),(0.055-0.01*i,0.065,0.02),"scarf",seg)
    prev=seg
neck=piv((0,0,0.36),torso); head=piv((0,0,0),neck); head.scale=(1.22,1.22,1.22)
add("uv_sphere",(0,0,0.21),(0.25,0.23,0.23),"skin",head,**S)
add("uv_sphere",(0,0.05,0.27),(0.26,0.23,0.2),"hair",head,**S)
for x in(-0.13,0.0,0.12): add("cone",(x,-0.17,0.34),(0.07,0.05,0.12),"hair",head,rot=(math.pi-0.6,0,x*1.2),vertices=5)  # messy bangs
for x,a in((-0.16,-0.6),(0.17,0.7),(0.05,0.2)): add("cone",(x,0.12,0.42),(0.06,0.06,0.13),"hair",head,rot=(-0.6,a,0),vertices=5)
add("cylinder",(0,0.1,0.47),(0.05,0.1,0.045),"hair",head,rot=(1.2,0,0),vertices=8)   # topknot
add("torus",(0,0,0.315),(0.245,0.225,0.2),"band",head,major_radius=1,minor_radius=0.18) # headband
tails=[]
for sx in(-1,1):
    t=piv((0.05*sx,0.22,0.315),head); tails.append(t)
    add("cube",(0,0.09,0),(0.025,0.09,0.012),"band",t)
for sx in(-1,1):
    add("cube",(0.085*sx,-0.225,0.19),(0.024,0.01,0.04),"eye",head)
    add("cube",(0.09*sx,-0.225,0.255),(0.045,0.01,0.012),"eye",head,rot=(0,-0.35*sx,0))   # brows (determined)
legs=[]
for sx in(-1,1):
    p=piv((0.09*sx,0,0),hip); legs.append(p)
    add("cylinder",(0,0,-0.12),(0.08,0.08,0.12),"pants",p,vertices=8)
    add("cube",(0,-0.03,-0.26),(0.065,0.095,0.035),"sandal",p)
arms=[]
for sx in(-1,1):
    p=piv((0.22*sx,0,0.29),torso); arms.append(p)
    add("cylinder",(0,0,-0.09),(0.085,0.085,0.1),"tunic",p,vertices=8)
    add("uv_sphere",(0,0,-0.21),(0.058,0.058,0.058),"skin",p,**S)
sw=piv((0,0,-0.21),arms[1])
T=TIER
L=[0,0.62,0.7,0.76,0.82,0.9][T]; W=[0,0.04,0.045,0.05,0.055,0.06][T]
bm = "wood" if T==1 else "blade"
add("cube",(0,0,-0.01),(0.024,0.024,0.09),"wood" if T==1 else "handle",sw)
if T>=2:
    ts=[0,0,0.05,0.065,0.075,0.09][T]
    add("cylinder",(0,0,0.09),(ts,ts,0.014),"tsuba" if T==2 else "obi",sw,vertices=8)
if T>=5:
    for sx in(-1,1): add("cone",(0,0.09*sx,0.1),(0.03,0.05,0.07),"obi",sw,rot=(1.57*sx,0,0),vertices=4)
segs=3; seg=L/segs; prev=piv((0,0,0.1),sw)
for i in range(segs):
    add("cube",(0,0,seg/2),(0.03,W,seg/2+0.01),bm,prev)
    if T>=4: add("cube",(0,-W*0.6,seg/2),(0.02,W*0.35,seg/2+0.01),"glow",prev)
    nxt=piv((0,0,seg),prev); nxt.rotation_euler=(0.07 if T>=2 else 0,0,0); prev=nxt
add("cone",(0,0,0.04),(0.03,W,0.08),bm,prev,vertices=4)
if MODE=='light':
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.is_shadow_catcher=True
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(40),math.radians(-35),math.radians(-30)))
bpy.context.object.data.energy=2.4 if MODE=="light" else 0
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[1].default_value=0.6 if MODE=="light" else 0
el=math.radians(60)
bpy.ops.object.camera_add(rotation=(el,0,0)); cam=bpy.context.object
cam.data.type='ORTHO'; cam.data.ortho_scale=3.0; sc.camera=cam
cam.location=(0,-10*math.sin(el),0.6+10*math.cos(el))
sc.render.resolution_x=sc.render.resolution_y=64

def pose(p):
    g=lambda k,d=0: p.get(k,d)
    body.scale=(1/math.sqrt(g("sq",1)),1/math.sqrt(g("sq",1)),g("sq",1))
    root.location=(0,-g("fwd"),0)
    hip.location.z=0.30+g("bob"); hip.rotation_euler=(0,0,g("hipz"))
    torso.rotation_euler=(g("lean"),g("tilt"),g("twist"))
    head.rotation_euler=(g("nod"),g("htilt"),g("hturn"))
    legs[0].rotation_euler=(g("l0"),0,0); legs[1].rotation_euler=(g("l1"),0,0)
    arms[0].rotation_euler=(g("a0x",0.15),g("a0y"),0.1)
    arms[1].rotation_euler=(g("a1x",0.05),g("a1y",-0.3),g("a1z",-0.1))
    sw.rotation_euler=(g("swx",2.45),g("swy"),0)
    f=g("flow",0.3)     # secondary motion
    for i,s in enumerate(scarf): s.rotation_euler=(-0.9+f*0.6+0.25*i*math.sin(g("ph")+i),0,0.2*math.sin(g("ph")*1.3+i))
    for i,t in enumerate(tails): t.rotation_euler=(-1.0+f*0.8+0.2*math.sin(g("ph")+i*1.5),0,0.25*(i*2-1))
def shot(p,ang):
    root.rotation_euler=(0,0,ang); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
dirs={"down":0,"left":-math.pi/2,"right":math.pi/2,"up":math.pi}
IDLE=[dict(bob=-0.01*math.sin(i/6*2*math.pi)-0.01,sq=1+0.03*math.sin(i/6*2*math.pi),nod=0.05*math.sin(i/6*2*math.pi),
      htilt=0.08,tilt=0.04,hipz=0.15,a0x=0.1+0.05*math.sin(i/6*2*math.pi),ph=i,flow=0.15) for i in range(6)]
WALK=[]
for i in range(8):
    t=i/8*2*math.pi; s=math.sin(t)
    WALK.append(dict(l0=0.8*s,l1=-0.8*s,bob=0.04*abs(math.cos(t))-0.01,sq=1+0.04*abs(math.cos(t))-0.02,lean=0.18,
        twist=0.12*s,nod=0.05,a0x=-0.9*s,a1x=0.15+0.25*s,htilt=0.05*s,ph=i*0.9,flow=0.7))
ATK=[dict(bob=-0.06,sq=0.9,lean=-0.1,twist=0.6,hturn=-0.3,a1x=-2.7,a1y=-0.2,swx=2.9,l0=-0.3,l1=0.3,a0x=0.4,flow=0.3),  # anticip
     dict(bob=-0.08,sq=0.86,lean=-0.15,twist=0.8,hturn=-0.4,a1x=-2.9,a1y=-0.2,swx=2.8,l0=-0.4,l1=0.4,a0x=0.6,flow=0.2),
     dict(fwd=0.15,bob=-0.02,sq=1.08,lean=0.4,twist=-0.3,a1x=-1.7,a1y=0,swx=3.0,l0=-0.9,l1=0.6,a0x=0.9,flow=1.0,ph=1),       # strike
     dict(fwd=0.22,bob=-0.06,sq=0.95,lean=0.5,twist=-0.7,a1x=-0.9,a1y=0,swx=3.3,l0=-1.0,l1=0.7,a0x=1.0,nod=0.15,flow=1.2,ph=2),
     dict(fwd=0.22,bob=-0.07,sq=0.94,lean=0.45,twist=-0.8,a1x=-0.8,a1y=0,swx=3.4,l0=-1.0,l1=0.7,a0x=0.9,nod=0.12,flow=1.0,ph=3),
     dict(fwd=0.12,bob=-0.03,lean=0.2,twist=-0.3,a1x=-0.9,a1y=-0.3,swx=1.5,l0=-0.4,l1=0.3,flow=0.6,ph=4),
     dict(fwd=0.0,flow=0.3,ph=5)]
for d,ang in [("down",0),("right",math.pi/2)]:
    for i,p in enumerate(IDLE): pose(p); shot(f"{OUT}/idle_{d}_{i}.png",ang)
    for i,p in enumerate(WALK): pose(p); shot(f"{OUT}/walk_{d}_{i}.png",ang)
    for i,p in enumerate(ATK): pose(p); shot(f"{OUT}/attack_{d}_{i}.png",ang)
for f in range(10):
    a=-0.7 if f==0 else (f-1)/8*2*math.pi if f<9 else 2*math.pi
    p=dict(bob=-0.07,sq=0.92,lean=0.25,tilt=0.15,l0=-0.5,l1=0.5,a1x=0,a1y=-1.5,swx=math.pi,a0x=0.6,a0y=0.6,flow=1.3,ph=f,htilt=-0.1)
    if f==0: p.update(bob=-0.1,sq=0.86,twist=0.6)
    if f==9: p.update(bob=-0.04,sq=0.96,lean=0.15)
    pose(p); shot(f"{OUT}/spin_{f}.png",a)
