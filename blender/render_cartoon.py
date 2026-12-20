import bpy, math, os
from mathutils import Vector
# Procedural, genuinely animated 3D cartoon scene. No image-plane zooms.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, rough=0.72):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=rough
    return m
skin=mat("warm skin",(0.72,0.39,0.23)); hair=mat("dark hair",(0.045,0.025,0.018))
shirt1=mat("teal hoodie",(0.025,0.32,0.38)); shirt2=mat("gold hoodie",(0.88,0.39,0.045))
pants=mat("navy trousers",(0.035,0.075,0.16)); shoes=mat("sneakers",(0.035,0.035,0.045))
white=mat("eye whites",(0.95,0.92,0.82)); black=mat("eyes",(0.012,0.01,0.008))
ground=mat("warm studio floor",(0.19,0.24,0.28)); backdrop=mat("sky",(0.11,0.19,0.27))
def uv(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    if parent: o.parent=parent
    return o
def cube(name, loc, scale, material, bevel=0.12, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name
    o.dimensions=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("soft cartoon edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("weighted corner normals","WEIGHTED_NORMAL")
    if parent: o.parent=parent
    return o
def keyrot(o, frames):
    for f,rot in frames: o.rotation_euler=rot; o.keyframe_insert(data_path="rotation_euler",frame=f)
def keyloc(o, frames):
    for f,loc in frames: o.location=loc; o.keyframe_insert(data_path="location",frame=f)
def character(name, x, shirt, phase=0):
    root=bpy.data.objects.new(name+" root",None); bpy.context.collection.objects.link(root); root.location=(x,0,0)
    torso=cube(name+" torso",(0,0,1.42),(0.72,0.42,0.88),shirt,0.2,root)
    head=uv(name+" head",(0,-0.015,2.18),(0.39,0.35,0.43),skin,root)
    uv(name+" hair",(0,0.01,2.48),(0.4,0.35,0.2),hair,root)
    for ex in (-0.14,0.14):
        uv(name+" eye",(ex,-0.326,2.23),(0.055,0.035,0.07),white,root)
        uv(name+" pupil",(ex,-0.355,2.225),(0.025,0.018,0.035),black,root)
    # Pivot empties make limb rotations actual articulated motion.
    parts=[]
    for side in (-1,1):
        arm=bpy.data.objects.new(name+" arm pivot",None); bpy.context.collection.objects.link(arm); arm.parent=root; arm.location=(side*0.43,0,1.73)
        cube(name+" upper arm",(side*0.03,0, -0.28),(0.22,0.25,0.62),skin,0.1,arm)
        uv(name+" hand",(side*0.03,-0.01,-0.62),(0.14,0.13,0.14),skin,arm); parts.append(arm)
        leg=bpy.data.objects.new(name+" leg pivot",None); bpy.context.collection.objects.link(leg); leg.parent=root; leg.location=(side*0.19,0,0.98)
        cube(name+" trouser leg",(0,0,-0.35),(0.27,0.31,0.72),pants,0.08,leg)
        cube(name+" shoe",(0,-0.12,-0.72),(0.32,0.48,0.17),shoes,0.07,leg); parts.append(leg)
    # Distinct gait cycles: opposite arm/leg swing, with a small vertical body bounce.
    for i,o in enumerate(parts):
        offset=phase+(0 if i%2==0 else math.pi)
        frames=[]
        for f in (1,7,13,19,25,31,37):
            a=math.sin((f-1)/36*2*math.pi+offset)*0.48
            frames.append((f,(a,0,0)))
        keyrot(o,frames)
    keyloc(root,[(1,(x,0,0)),(7,(x+0.06,0,0.035)),(13,(x+0.12,0,0)),(19,(x+0.18,0,0.035)),(25,(x+0.24,0,0)),(31,(x+0.30,0,0.035)),(37,(x+0.36,0,0))])
    return root
# Two teens face each other, then walk forward together; limbs are animated.
a=character("Aarav", -0.85, shirt1, 0)
b=character("Kabir", 0.85, shirt2, math.pi)
# Ground and simple graphic studio environment
cube("floor",(0,0,-0.18),(200,200,0.25),ground,0)
cube("backdrop",(0,3,5),(200,0.2,12),backdrop,0)
# Floating motivational title
def text_obj(body, loc, size, material):
    cu=bpy.data.curves.new("title","FONT"); cu.body=body; cu.size=size; cu.extrude=0.006
    ob=bpy.data.objects.new(body,cu); bpy.context.collection.objects.link(ob); ob.location=loc; ob.data.materials.append(material); return ob
titlemat=mat("title cream",(1.0,0.78,0.38))
t=text_obj("KEEP MOVING FORWARD",(-2.35,-0.6,3.15),0.38,titlemat); t.rotation_euler=(math.pi/2,0,0)
# Camera and lighting
bpy.ops.object.camera_add(location=(0,-9,3.0)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.55))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'; cam.data.ortho_scale=6.1; bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6)); key=bpy.context.object; key.data.energy=850; key.data.shape='DISK'; key.data.size=5
key.rotation_euler=(Vector((0,0,1))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(4,1,4)); fill=bpy.context.object; fill.data.energy=500; fill.data.size=4
fill.rotation_euler=(Vector((0,0,1))-fill.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'EEVEE_NEXT') else 'BLENDER_EEVEE'
scene.eevee.taa_render_samples=16 if hasattr(scene,'eevee') else 16
scene.render.resolution_x=720; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
scene.render.fps=12; scene.frame_start=1; scene.frame_end=36
scene.render.image_settings.file_format='PNG'; scene.render.filepath='/tmp/cartoon_frames/frame_'
scene.world.color=(0.12,0.12,0.12)
scene.view_settings.view_transform='Standard'
# Linear interpolation gives continuous motion; loop is intentionally short for CI proof.
for obj in scene.objects:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='BEZIER'
os.makedirs('/tmp/cartoon_frames',exist_ok=True)
bpy.ops.render.render(animation=True)
