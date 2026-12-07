import bpy, math, sys, random
OUT, MODE, NAME = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=24 if MODE=="light" else 1; sc.cycles.use_denoising=False
sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=0.01
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
IDS=["trunk","leaf","leaf2","pine","wall","roof","beam","wood","window","stone","rock","metal","lamp","moss"]
M={}
for i,k in enumerate(IDS):
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    if MODE=="id":
        nt.nodes.remove(b); e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=((i+1)*17/255,0,0,1)
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    else: b.inputs["Base Color"].default_value=(0.8,0.8,0.8,1); b.inputs["Roughness"].default_value=1
    M[k]=m
def add(kind,loc,scale,m,rot=(0,0,0),smooth=True,**kw):
    getattr(bpy.ops.mesh,"primitive_"+kind+"_add")(**kw)
    o=bpy.context.object; o.scale=scale; o.rotation_euler=rot; o.location=loc; o.data.materials.append(M[m])
    if smooth and kind not in("cube",): bpy.ops.object.shade_smooth()
    return o
random.seed(7)
if NAME=="tree":
    add("cylinder",(0,0,0.6),(0.13,0.13,0.6),"trunk",vertices=8)
    for i in range(3): add("cylinder",(0,0,0.9),(0.05,0.05,0.4),"trunk",rot=(0.7,0,i*2.1),vertices=6)
    for i in range(11):
        a=random.uniform(0,6.28); r=random.uniform(0.2,0.75); z=random.uniform(1.4,2.4)
        s=random.uniform(0.45,0.65)
        add("ico_sphere",(math.cos(a)*r,math.sin(a)*r,z),(s,s,s*0.85),"leaf" if i%3 else "leaf2",smooth=False,subdivisions=1)
    R,O=128,6.8
elif NAME=="pine":
    add("cylinder",(0,0,0.4),(0.12,0.12,0.4),"trunk",vertices=8)
    for i,(z,r) in enumerate([(0.9,0.9),(1.5,0.72),(2.05,0.55),(2.55,0.36)]):
        add("cone",(0,0,z),(r,r,0.55),"pine",rot=(0,0,i*0.5),smooth=False,vertices=9)
    R,O=128,6.8
elif NAME=="house":
    add("cube",(0,0,0.25),(1.25,0.95,0.25),"stone")
    add("cube",(0,0,1.0),(1.15,0.85,0.5),"wall")
    for x in(-1.15,1.15):
        for y in(-0.85,0.85): add("cube",(x,y,1.0),(0.07,0.07,0.52),"beam")
    add("cube",(0,-0.86,1.48),(1.18,0.05,0.05),"beam")
    r=add("cube",(0,0,1.9),(1.0,1.0,1.0),"beam"); r.scale=(1.4,0.74,0.74); r.location=(0,0,1.85); r.rotation_euler=(math.pi/4,0,0)
    for side in(-1,1):
        for i in range(7):
            t=i/6; y=side*(1.08*(1-t)); z=1.42+1.18*t
            add("cylinder",(0,y,z),(0.15,0.15,1.52-0.02*i),"roof",rot=(0,math.pi/2,0),vertices=8)
    add("cylinder",(0,0,2.66),(0.1,0.1,1.56),"beam",rot=(0,math.pi/2,0),vertices=8)
    add("cube",(0.25,-0.86,0.75),(0.28,0.04,0.5),"wood")
    add("cube",(-0.65,-0.86,1.05),(0.22,0.04,0.2),"window")
    add("cube",(-0.65,-0.88,1.05),(0.26,0.02,0.03),"beam"); add("cube",(-0.65,-0.88,1.05),(0.03,0.02,0.22),"beam")
    add("cube",(0.75,0.4,2.6),(0.18,0.18,0.45),"stone")
    for i in range(4): add("cube",(0.25,-1.05-0.12*i,0.08*(4-i)-0.04),(0.32,0.07,0.04*(4-i)),"wood")
    R,O=160,8.5
elif NAME=="lamp":
    add("cylinder",(0,0,0.8),(0.05,0.05,0.8),"beam",vertices=8)
    add("cube",(0.18,0,1.55),(0.22,0.03,0.03),"beam")
    add("cube",(0.34,0,1.38),(0.09,0.09,0.12),"lamp"); add("cone",(0.34,0,1.55),(0.13,0.13,0.07),"metal",vertices=4,smooth=False)
    R,O=64,3.4
elif NAME=="rock":
    o=add("ico_sphere",(0,0,0.15),(0.45,0.35,0.3),"rock",smooth=False,subdivisions=1)
    add("ico_sphere",(0.3,0.15,0.1),(0.22,0.2,0.16),"rock",smooth=False,subdivisions=1)
    add("ico_sphere",(-0.05,0,0.36),(0.3,0.22,0.08),"moss",smooth=False,subdivisions=1)
    R,O=32,1.7
elif NAME=="fence":
    for x in(-0.9,-0.3,0.3,0.9): add("cube",(x,0,0.35),(0.06,0.06,0.37),"wood")
    for z in(0.25,0.55): add("cube",(0,0,z),(1.0,0.035,0.05),"beam")
    R,O=64,3.4
elif NAME=="bush":
    for i in range(6):
        a=random.uniform(0,6.28); r=random.uniform(0,0.3); s=random.uniform(0.25,0.38)
        add("ico_sphere",(math.cos(a)*r,math.sin(a)*r*0.6,0.25+random.uniform(0,0.15)),(s,s,s*0.8),"leaf" if i%2 else "leaf2",smooth=False,subdivisions=1)
    R,O=48,2.55
if MODE=="light":
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.is_shadow_catcher=True
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(40),math.radians(-35),math.radians(-30)))
bpy.context.object.data.energy=3.0 if MODE=="light" else 0; bpy.context.object.data.angle=0.03
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[1].default_value=0.35 if MODE=="light" else 0
el=math.radians(60)
bpy.ops.object.camera_add(rotation=(el,0,0)); cam=bpy.context.object
cam.data.type='ORTHO'; cam.data.ortho_scale=O; sc.camera=cam
zc={"tree":1.25,"pine":1.25,"house":1.4,"lamp":0.75,"rock":0.15,"fence":0.3,"bush":0.25}[NAME]
cam.location=(0.25 if NAME=="house" else 0,-10*math.sin(el),zc+10*math.cos(el))
sc.render.resolution_x=sc.render.resolution_y=R
sc.render.filepath=f"{OUT}/{NAME}.png"; bpy.ops.render.render(write_still=True)
