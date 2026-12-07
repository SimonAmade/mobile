import bpy, math, sys
OUT, MODE = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16 if MODE=="light" else 1; sc.cycles.use_denoising=False
sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=0.01
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
M={}
for i,k in enumerate(["body","eye","shine","mouth"]):
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    if MODE=="id":
        nt.nodes.remove(b); e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=((i+1)*17/255,0,0,1)
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    else: b.inputs["Base Color"].default_value=(0.8,0.8,0.8,1); b.inputs["Roughness"].default_value=1
    M[k]=m
root=bpy.data.objects.new("r",None); sc.collection.objects.link(root)
def add(kind,loc,scale,m,**kw):
    getattr(bpy.ops.mesh,"primitive_"+kind+"_add")(**kw); o=bpy.context.object
    o.scale=scale; o.location=loc; o.data.materials.append(M[m]); o.parent=root; bpy.ops.object.shade_smooth(); return o
add("uv_sphere",(0,0,0.28),(0.42,0.38,0.3),"body",segments=24,ring_count=12)
add("cone",(0,0.02,0.6),(0.12,0.12,0.12),"body",vertices=12)
for sx in(-1,1):
    add("uv_sphere",(0.13*sx,-0.33,0.33),(0.06,0.03,0.09),"eye",segments=12,ring_count=6)
add("uv_sphere",(-0.18,-0.22,0.45),(0.07,0.04,0.05),"shine",segments=12,ring_count=6)
add("uv_sphere",(0,-0.36,0.2),(0.07,0.02,0.025),"mouth",segments=12,ring_count=6)
if MODE=="light":
    bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.is_shadow_catcher=True
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(40),math.radians(-35),math.radians(-30)))
bpy.context.object.data.energy=2.4 if MODE=="light" else 0
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[1].default_value=0.6 if MODE=="light" else 0
el=math.radians(60)
bpy.ops.object.camera_add(rotation=(el,0,0)); cam=bpy.context.object
cam.data.type='ORTHO'; cam.data.ortho_scale=1.5; sc.camera=cam
cam.location=(0,-10*math.sin(el),0.3+10*math.cos(el))
sc.render.resolution_x=sc.render.resolution_y=32
for f in range(4):
    t=f/4*2*math.pi; s=1+0.12*math.sin(t)
    root.scale=(1/math.sqrt(s),1/math.sqrt(s),s); root.location.z=max(0,0.08*math.sin(t))
    sc.render.filepath=f"{OUT}/slime_{f}.png"; bpy.ops.render.render(write_still=True)
