"""Generate the original product illustrations with Blender 4.3 (background mode)."""
import bpy as b, os, math as m
from mathutils import Vector
from pathlib import Path
C = b.context
b.ops.wm.read_factory_settings(use_empty=True)
S = C.scene
S.render.engine="CYCLES"
S.cycles.samples=24
S.cycles.max_bounces=4
S.cycles.use_denoising=False
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new("Sky")
S.world.color=(.55,.59,.65)
def mat(name,c,metal=0.0,rough=.37):
    a=b.data.materials.new(name)
    a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return a
orange=mat("Signal",(.95,.147,.009),.34,.3)
iron=mat("Steel",(.046,.060,.071),.63)
dark=mat("Powder",(.012,.019,.023),.28)
alloy=mat("Zinc",(.45,.5,.5),.8)
rubber=mat('Black',(.003,.005,.006))
ivory=mat("White",(.95,.93,.84),.13)
base=mat("Background",(.64,.645,.61),0,.74)
def finish(o,g,w=.024):
    o.data.materials.append(g)
    if w:
        mod=o.modifiers.new('Edges','BEVEL')
        mod.width=w; mod.segments=3
        mod.harden_normals=True
    return o
def cube(pos,d,g=iron,w=.024,rot=(0,0,0)):
    b.ops.mesh.primitive_cube_add(size=1,location=pos,rotation=rot)
    o=C.object
    for v in o.data.vertices:
        for i in range(3): v.co[i]*=d[i]
    return finish(o,g,w)
def cyl(pos,r,h,g=iron,ax='z',verts=32):
    b.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=pos,rotation=(m.pi/2 if ax=='y' else 0,m.pi/2 if ax=='x' else 0,0))
    return finish(C.object,g,min(.018,r*.16))
def line(points,rad,g):
    cu=b.data.curves.new('Line','CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=rad;cu.bevel_resolution=3
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*co,1)
    o=b.data.objects.new('Line',cu);C.collection.objects.link(o);o.data.materials.append(g)
def label(t,pos,size,g=ivory):
    b.ops.object.text_add(location=pos,rotation=(m.pi/2,0,0))
    ob=C.object;ob.data.body=t;ob.data.size=size;ob.data.extrude=.004;ob.data.materials.append(g)
    ob.data.align_x="CENTER";ob.data.align_y="CENTER"
def lamp(pos,power,size,aim=(0,0,3)):
    b.ops.object.light_add(type="AREA",location=pos)
    o=C.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
cube((0,0,-.16),(200,200,.28),base,0)
for y in (-1.24,1.24):
    cube((0,y,5.08),(13.8,.59,1.08),orange,.055)
    for z in [4.53,5.63]:cube((0,y,z),(14,.74,.075),orange)
    cube((0,y,5.72),(13.9,.12,.12),alloy)
    for x in [-6.6,-6.24,-5.84,-3.3,1.2,3.8,5.84,6.24,6.6]:
        cube((x,y,5.07),(.045,.69,1.02),orange,.008)
    for x in [-5.92,5.92]:
        for z in [4.72,5.43]:cyl((x,y-.316,z),.045,.07,alloy,'y',6)
for x in [-6.8,6.8]:
    cube((x,0,4.76),(.91,5.24,.65),iron,.065)
    for y in [-2.2,2.2]:
        cube((x,y,4.72),(.98,.70,.70),dark)
        cyl((x,y,4.62),.323,1.06,iron,'x')
        for side in (-1,1):
            cyl((x+.53*side,y,4.62),.196,.08,alloy,'x')
            cyl((x+.57*side,y,4.62),.123,.06,dark,'x',8)
        cyl((x,y*1.215,4.74),.19,.25,rubber,'y')
    for y in [-1.57,1.57]:
        cube((x,y,5.14),(.67,.14,1.18),iron)
        for z in (4.72,5.18,5.54):
            for i in (-.22,.22):cyl((x+i,y-.08,z),.052,.07,alloy,'y',6)
label("R I G E L",(-1.06,-1.546,5.08),.67,dark)
label("12.5 t",(4.78,-1.55,5.07),.51,dark)
for x in [-5.5,-5.24,-4.98,-4.72,-4.46,-4.2,-3.94]:
    cube((x,-1.546,5.08),(.122,.015,.69),dark,.003,(0,.42,0))
# Maintenance walkway and safety rails
cube((0,1.86,5.4),(13.8,.72,.088),iron)
for x in range(-6,7):
    cube((x,1.92,5.27),(.089,.66,.29),iron)
    cyl((x,2.14,5.88),.027,.94,orange)
for z in (5.89,6.34):
    cyl((0,2.14,z),.029,12.42,orange,'x')
for x in (-5.85,-5.68,5.68,5.85):
    cube((x,0,5.11),(.116,2.2,.59),iron)
# Trolley and winch
h=2.05
for x in (h-1.10,h+1.10):
    cube((x,0,6.04),(.43,3.28,.39),iron)
    for y in (-1.28,1.28):
        cyl((x,y,5.98),.253,.62,dark,'y')
        cyl((x,y-.33,5.98),.164,.045,alloy,'y')
        cyl((x,y-.365,5.98),.08,.04,dark,'y',6)
cube((h,0,6.18),(2.63,2.28,.135),iron)
cyl((h,-.34,6.57),.379,2.19,alloy,'x')
for i in range(38):cyl((h-.94+.05*i,-.34,6.57),.39,.029,iron,'x')
for i in (-1,1):
    cube((h+i*1.03,-.33,6.59),(.17,.95,.94),orange,.11)
    cyl((h+i*1.16,-.33,6.58),.262,.19,dark,'x')
cyl((h+.29,.57,6.63),.36,1.36,iron,'x')
for i in range(18):cyl((h-.22+i*.056,.57,6.63),.39,.024,dark,'x')
cube((h-.69,.58,6.6),(.72,.79,.69),orange,.07)
for k in range(5):cube((h-.7,.98,6.5+.06*k),(.49,.04,.027),iron)
# Suspended block
for i in (-1,1):
    for j in (-1,1):
        line([(h+i*.713,j*.255,6.21),(h+i*.388,j*.109,2.46)],.024,iron)
for j in (-1,1):
    cyl((h,.12*j,2.48),.43,.17,iron,'y')
    cube((h,j*.244,2.42),(1.04,.119,.69),orange,.108)
    for x in (-.36,.36):
        for z in [2.26,2.59]:cyl((h+x,.317*j,z),.045,.064,iron,'y',6)
cyl((h,0,2.04),.19,.31,dark)
cyl((h,0,1.85),.146,.21,alloy)
line([(h,0,1.78),(h-.15,0,1.63)]+[(h+.32*m.cos(i*.1),0,1.34+.32*m.sin(i*.1)) for i in range(22,69)],.109,iron)
line([(h,0,1.76),(h+.26,0,1.48)],.027,alloy)
lamp((-6,-6,15),2300,8)
lamp((4,7,12),2350,7)
lamp((7,-10,8),900,6)
b.ops.object.camera_add()
cam=C.object;S.camera=cam;cam.data.type="ORTHO"
out=Path(os.environ.get('RENDERS','renders'))
out.mkdir(exist_ok=True,parents=True)
S.render.image_settings.file_format='JPEG'
S.render.image_settings.quality=96
for n,focus,delta,scale in [
    ('bridge',(0,0,4.2),(9,-19,8.65),17.45),
    ('drive',(2.07,0,6.55),(-5,-10,7),5.87),
    ('block',(2.05,0,2.08),(6,-13,2),3.24),
    ('bogie',(-6.06,-1.30,5.0),(-8,-11,5),4.8)]:
    cam.location=Vector(focus)+Vector(delta)
    cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    S.render.resolution_x=2048 if n=='bridge' else 1344
    S.render.resolution_y=round(S.render.resolution_x*.625)
    S.render.resolution_percentage=int(os.environ.get('PERCENT','100'))
    S.render.filepath=str(out.resolve()/(n+'.jpg'))
    b.ops.render.render(write_still=True)
