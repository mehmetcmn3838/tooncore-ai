"""Blender procedural 3D preview. Run with blender -b -t 4 -P render_3d.py."""
import bpy
import math
import os
import json
import sys
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 360
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = 36
scene.render.image_settings.file_format = "PNG"
out = os.path.abspath(os.environ.get("TOONCORE_FRAMES", "output/frames3d"))
os.makedirs(out, exist_ok=True)
scene.render.filepath = os.path.join(out, "frame_")
scene.world = bpy.data.worlds.new("Studio World")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.28,0.37,0.48,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

def material(name, color, metal=0, rough=0.4, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color,1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if glow:
        e = p.inputs.get("Emission Color") or p.inputs.get("Emission")
        if e is not None:
            e.default_value = (*color,1)
        p.inputs["Emission Strength"].default_value = glow
    return m

orange=material("Bolt orange",(0.95,0.25,0.035),0.25)
teal=material("Pixel teal",(0.035,0.56,0.48),0.25)
dark=material("Graphite",(0.025,0.045,0.075),0.4)
blue=material("Cyan light",(0.035,0.7,1),glow=2)
amber=material("Amber light",(1,0.48,0.025),glow=2)
floor=material("Workshop floor",(0.17,0.23,0.31),rough=0.75)
wall=material("Wall",(0.075,0.15,0.23),rough=0.8)
wood=material("Crate",(0.4,0.19,0.06),rough=0.7)
silver=material("Steel",(0.5,0.6,0.7),0.75)

def finish(obj,name,mat,parent=None):
    obj.name=name
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent=parent
    return obj

def cube(name,loc,size,mat,parent=None,bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=o.modifiers.new("Rounded edges","BEVEL")
        mod.width=bevel
        mod.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return finish(o,name,mat,parent)

def sphere(name,loc,scale,mat,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
    o=bpy.context.object
    o.scale=scale
    for p in o.data.polygons:
        p.use_smooth=True
    return finish(o,name,mat,parent)

def root(name):
    o=bpy.data.objects.new(name,None)
    scene.collection.objects.link(o)
    return o

def make_robot(name,mat,round_head):
    r=root(name)
    cube(name+" body",(0,0,0.85),(0.76,0.52,0.7),mat,r)
    cube(name+" chest",(0,-0.28,0.86),(0.30,0.06,0.22),dark,r,0.04)
    sphere(name+" indicator",(0,-0.32,0.86),(0.07,0.04,0.07),amber if round_head else blue,r)
    head=root(name+" head")
    head.parent=r
    head.location=(0,0,1.48)
    if round_head:
        sphere(name+" shell",(0,0,0),(0.49,0.39,0.43),mat,head)
        sphere(name+" visor",(0,-0.32,0),(0.27,0.11,0.23),dark,head)
        sphere(name+" eye",(0,-0.425,0),(0.12,0.05,0.12),amber,head)
    else:
        cube(name+" shell",(0,0,0),(0.96,0.70,0.66),mat,head,0.15)
        cube(name+" visor",(0,-0.36,0),(0.72,0.08,0.35),dark,head,0.08)
        for x in (-0.19,0.19):
            sphere(name+" eye",(x,-0.41,0.02),(0.09,0.04,0.10),blue,head)
        cube(name+" antenna",(0,0,0.43),(0.06,0.06,0.25),silver,head,0.02)
        sphere(name+" antenna tip",(0,0,0.58),(0.08,0.08,0.08),amber,head)
    arms=[]
    for x in (-1,1):
        arm=root(name+" arm "+str(x))
        arm.parent=r
        arm.location=(x*0.48,0,1.04)
        sphere(name+" shoulder",(0,0,0),(0.13,0.13,0.13),silver,arm)
        cube(name+" forearm",(0,0,-0.21),(0.19,0.22,0.40),mat,arm,0.06)
        sphere(name+" hand",(0,0,-0.45),(0.12,0.12,0.13),dark,arm)
        cube(name+" foot",(x*0.22,-0.09,0.18),(0.32,0.48,0.22),dark,r,0.07)
        cube(name+" leg",(x*0.22,0,0.40),(0.18,0.19,0.35),silver,r,0.04)
        arms.append(arm)
    return r,head,arms

bolt,bhead,barms=make_robot("Bolt",orange,False)
pixel,phead,parms=make_robot("Pixel",teal,True)
cube("Floor",(0,0,-0.09),(14,14,0.16),floor,bevel=0)
cube("Back wall",(0,3.2,2.1),(12,0.18,4.4),wall,bevel=0)
for x in (-3,-1.5,0,1.5,3):
    cube("Wall panel",(x,3.05,2.15),(1.35,0.12,3.6),floor,bevel=0.06)
for x in (-2.6,2.5):
    cube("Crate",(x,1.2,0.43),(0.85,0.8,0.85),wood)
    cube("Crate band",(x,0.78,0.43),(0.13,0.06,0.8),silver,bevel=0.02)

wheel=root("Runaway wheel")
bpy.ops.mesh.primitive_torus_add(major_radius=0.22,minor_radius=0.075,major_segments=32,minor_segments=12,location=(0,0,0),rotation=(math.pi/2,0,0))
t=bpy.context.object
finish(t,"Rubber tire",dark,wheel)
sphere("Hub",(0,0,0),(0.12,0.10,0.12),silver,wheel)
for i in range(3):
    a=i*math.tau/3
    o=cube("Spoke",(0.12*math.sin(a),0,0.12*math.cos(a)),(0.045,0.07,0.23),silver,wheel,0.01)
    o.rotation_euler.y=a

def key(obj,frame,loc=None,rot=None):
    if loc is not None:
        obj.location=loc
        obj.keyframe_insert(data_path="location",frame=frame)
    if rot is not None:
        obj.rotation_euler=rot
        obj.keyframe_insert(data_path="rotation_euler",frame=frame)

for f,bx,px,wx,wz,tilt in [(1,-1.1,1.0,-0.7,0.30,0),(12,-0.85,1.0,0.25,0.30,-0.16),(24,-0.65,0.85,1.25,0.30,0.16),(36,-0.65,0.80,0.80,0.62,0)]:
    key(bolt,f,(bx,0,0.03), (0,0,-0.15))
    key(pixel,f,(px,0.1,0.03), (0,0,0.15))
    key(bhead,f,rot=(0,tilt,0))
    key(phead,f,rot=(0,-tilt,0))
    key(barms[1],f,rot=(-0.3-f/55,0,0))
    key(parms[0],f,rot=(-0.15-f/36,0,0))
    key(wheel,f,(wx,-0.85,wz),(0,-f/4,0))

def point_at(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

def light(name,loc,power,color,size):
    d=bpy.data.lights.new(name,"AREA")
    d.energy=power
    d.color=color
    d.shape="DISK"
    d.size=size
    o=bpy.data.objects.new(name,d)
    scene.collection.objects.link(o)
    o.location=loc
    point_at(o,(0,0,1))
light("Key",(-3,-4,5),850,(1,0.78,0.58),4)
light("Fill",(3,-2,4),650,(0.48,0.75,1),3)
light("Rim",(0,2,4),1000,(0.28,0.65,1),3)
camdata=bpy.data.cameras.new("Camera")
cam=bpy.data.objects.new("Camera",camdata)
scene.collection.objects.link(cam)
scene.camera=cam
camdata.lens=43
for f,loc in [(1,(0,-8.5,3.0)),(36,(0.35,-8.0,2.8))]:
    cam.location=loc
    point_at(cam,(0,0,1.05))
    key(cam,f,tuple(cam.location),tuple(cam.rotation_euler))
# Optional executable storyboard overrides the fixed v0.4 animation.
storyboard = os.environ.get("TOONCORE_STORYBOARD")
if storyboard:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from scene_plan import timeline
    with open(storyboard, encoding="utf-8") as handle:
        shots = timeline(json.load(handle), scene.render.fps)
    scene.frame_end = shots[-1]["end"]
    robots = {"bolt": (bolt, bhead, barms, -1.05),
              "pixel": (pixel, phead, parms, 1.05)}
    for obj in (bolt,pixel,bhead,phead,*barms,*parms,wheel,cam):
        obj.animation_data_clear()
    views = {"wide": (0,-10.0,3.0), "medium": (0,-9.2,2.7),
             "side": (2.2,-9.6,3.0)}
    wheel_x, wheel_z, wheel_angle = -0.65, 0.30, 0.0
    for shot in shots:
        start, mid, end = (shot[k] for k in ("start","mid","end"))
        for name, (body, head, arms, x) in robots.items():
            action = shot["action"] if shot["actor"] == name else "idle"
            for frame, peak in ((start,False),(mid,True),(end,False)):
                height = 0.26 if peak and action == "hop" else 0.03
                tilt = 0.32 if peak and action == "look" else 0
                key(body,frame,(x,0,height),(0,0,0))
                key(head,frame,rot=(0,tilt,0))
                for idx,arm in enumerate(arms):
                    swing = -1.35 if peak and action in ("reach","wave") and idx==1 else 0
                    if peak and action=="hop":
                        swing = -0.55
                    key(arm,frame,rot=(swing,0,0))
        key(wheel,start,(wheel_x,-0.85,wheel_z),(0,wheel_angle,0))
        if shot["wheel"]=="roll":
            wheel_x = -wheel_x if abs(wheel_x)>0.1 else 0.9
            wheel_z = 0.30
            wheel_angle -= 4
        elif shot["wheel"]=="lift":
            wheel_z = 0.80
        key(wheel,end,(wheel_x,-0.85,wheel_z),(0,wheel_angle,0))
        # Hold each selected camera view over its shot.
        for frame in (start,end):
            cam.location=views[shot["camera"]]
            point_at(cam,(0,0,1.05))
            key(cam,frame,tuple(cam.location),tuple(cam.rotation_euler))
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(out,"..","preview.blend")))
bpy.ops.render.render(animation=True)
