"""Run in a fresh background Blender process. All dimensions in metres."""
import bpy as b
from math import pi
from mathutils import Vector
from pathlib import Path
import sys

if not b.app.background:
    raise RuntimeError("Run with blender -b --factory-startup")
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out = Path(args[0] if args else 'build').resolve()
out.mkdir(parents=True, exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = int(args[1]) if len(args)>1 else 12
s.cycles.use_denoising = True
s.cycles.max_bounces = 5
s.render.resolution_x, s.render.resolution_y = 1400, 1000
s.render.resolution_percentage = 100
s.world = b.data.worlds.new('Orbit')
s.world.color = (.016,.026,.057)
s.view_settings.look = 'AgX - Medium High Contrast'

def mat(name, rgb, metal=.3, glow=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF').inputs
    c = (*rgb,1)
    m.diffuse_color = p['Base Color'].default_value = c
    p['Metallic'].default_value = metal
    p['Roughness'].default_value = .31
    p['Emission Color'].default_value = c
    p['Emission Strength'].default_value = glow
    return m

ink = mat('Gasket',(.014,.023,.042))
gun = mat('Steel',(.062,.103,.155),.65)
deck = mat('Deck',(.155,.222,.29))
ice = mat('Ceramic',(.64,.77,.82))
orange = mat('Rescue',(1,.155,.018))
gold = mat('Brass',(1,.43,.042),.58)
glass = mat('Visor',(.016,.09,.15),.76)
blue = mat('Display',(.005,.15,.25),.15,.85)
cyan = mat('Ice light',(.18,.83,1),0,4)
white = mat('Tube',(.88,.96,1),0,6)
amber = mat('Beacon',(1,.23,.016),0,5)
mint = mat('Ready',(.025,1,.41),0,4)

def group(name):
    global col
    col = b.data.collections.new(name)
    s.collection.children.link(col)

meshes = {}
def box(x,y,z,w,d,h,m,r=.025,tilt=0):
    key = w,d,h,m
    if key not in meshes:
        mesh = b.data.meshes.new(m.name)
        mesh.from_pydata([(i*w/2,j*d/2,k*h/2) for k in (-1,1) for i,j in
                           [(-1,-1),(1,-1),(1,1),(-1,1)]],[],
                         [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
        mesh.materials.append(m)
        meshes[key] = mesh
    o = b.data.objects.new(m.name, meshes[key])
    col.objects.link(o)
    o.location = x,y,z
    o.rotation_euler.y = tilt
    if r:
        mod = o.modifiers.new('Edge','BEVEL')
        mod.width,mod.segments = min(r,min(w,d,h)*.47),3
        mod.harden_normals = True
    return o

def sign(x,y,z,text,size,m):
    f = b.data.curves.new(text,'FONT')
    f.body,f.size,f.align_x,f.align_y = text,size,'CENTER','CENTER'
    f.materials.append(m)
    o = b.data.objects.new(text,f)
    col.objects.link(o)
    o.location,o.rotation_euler.x = (x,y,z),pi/2

group('01 Deck')
box(0,0,-.31,8.16,6.16,.5,ink,.12)
box(0,0,-.27,8.19,6.19,.06,deck)
for i in range(8):
    for j in range(6):
        x,y = i-3.5,j-2.5
        box(x,y,-.066,.987,.987,.13,gun)
        box(x,y,0,.922,.922,.036,deck if i not in (3,4) else gun)
        for a in [-1,1]:
            box(x+.33*a,y+.38*a,.018,.12,.028,.004,ink)
        if i in (3,4):
            box(x+.42*x*2,y,.02,.055,.92,.006,gold)
for y in [-2,-1,.0,1,2]:
    for a in [-1,1]:
        o = box(a*.135,y,.023,.32,.067,.007,ice)
        o.rotation_euler.z = -a*.52

group('02 Hull')
for a in (-1,1):
    for i in range(3):
        x = a*(1.5+i)
        box(x,2.88,1.56,1,.46,3.16,ink)
        box(x,2.62,1.6,.935,.21,2.95,deck,.07)
        box(x,2.49,1.74,.87,.15,1.88,ice,.07)
        box(x,2.4,2.24,.87,.04,.15,orange)
        box(x,2.45,.46,.88,.18,.52,gun)
        for k in range(4):
            box(x,2.34,.32+k*.08,.66,.05,.038,ink)
        box(x,2.51,2.91,.89,.24,.31,gun)
        box(x,2.37,2.91,.63,.04,.065,white)
        box(x,2.84,3.16,.96,.62,.12,gun)
        for j in range(2):
            y = 1.94-i-3*j
            z = 2.4 if j==0 and a<0 else .52
            box(4*a,y,z/2,.27,.99,z,gun)
            box(3.84*a,y,z/2,.12,.9,z*.78,deck)
            box(4*a,y,z,.38,.96,.12,ink)
            box(4*a,y,z+.065,.07,.63,.022,cyan)
sign(-2.5,2.395,1.81,'03',.68,gun)
sign(2.5,2.395,1.8,'CARGO',.215,gun)
group('03 Portal')
group('Transit')
box(0,5,-.09,2.22,4,.18,gun)
box(0,5,2.76,2.22,4,.24,gun)
box(0,7,1.32,2.22,.14,2.64,deck)
sign(0,6.91,1.55,'04',.81,cyan)
for a in (-1,1):
    for j in range(4):
        box(a*1.1,3.55+j,1.3,.16,.98,2.6,deck)
        box(a,3.55+j,1.6,.06,.91,.08,cyan)
        box(a*.78,3.55+j,.013,.043,.9,.025,gold)
    box(a*1.53,3.61,1.34,1,.12,2.68,gun)
group('Lintel')
box(0,2.56,2.88,2.54,.8,.58,gun,.08)
box(0,2.13,2.87,2.16,.08,.37,ink)
sign(0,2.075,2.88,'D O C K    /    0 3',.212,white)
for a in (-1,1):
    box(1.09*a,2.57,1.34,.38,.72,2.68,gun,.06)
    box(1.09*a,2.18,1.32,.24,.12,2.38,ice)
    box(1.09*a,2.1,1.84,.12,.065,.72,ink)
    box(1.09*a,2.05,1.84,.06,.035,.58,mint)
    group('Leaf '+str(a))
    parts = [box(.46*a,2.62,1.31,.91,.29,2.58,ink)]
    for z,h in [(1.94,1.2),(.66,1.22)]:
        parts.append(box(.46*a,2.45,z,.83,.15,h,orange,.065))
    parts += [box(.46*a,2.35,1.89,.59,.12,.49,gun,.05),
              box(.46*a,2.28,1.89,.47,.045,.36,glass),
              box(.46*a,2.25,2,.35,.02,.027,cyan),
              box(.46*a,2.35,.34,.69,.08,.29,gun)]
    for o in parts:
        o.location.y += .64
        for frame,offset in [(1,0),(30,.91),(70,.91),(99,0)]:
            o.location.x += a*offset
            o.keyframe_insert(data_path='location',frame=frame)
            o.location.x -= a*offset
    group('Jamb '+str(a))
s.frame_end=99
s.frame_set(1)

group('04 Freight')
def crate(x,y,z,m):
    box(x,y,z+.43,1.1,.86,.8,gun,.055)
    box(x,y,z+.43,1.13,.91,.53,m)
    box(x,y,z+.83,1.16,.94,.13,m)
    for a in (-1,1):
        box(x+.39*a,y,z+.45,.115,.99,.91,ink)
        box(x+.39*a,y-.51,z+.58,.14,.065,.19,deck)
    box(x,y-.473,z+.43,.47,.035,.23,ink)
    sign(x,y-.496,z+.43,'FRG',.15,ice)
crate(2.94,1.62,0,gold)
crate(2.94,1.62,.91,deck)
crate(2.92,.52,0,orange)
crate(-2.94,-1.62,0,deck)
group('05 Dispatch')
for x in [-3,-1.94]:
    box(x,1.8,.56,1.04,.92,1.08,gun,.07)
    box(x,1.8,1.1,1.04,1,.14,ice)
    box(x,1.99,1.59,1,.18,.84,ink,.055)
    box(x,1.88,1.59,.88,.05,.7,blue)
    for i,w in enumerate([.64,.34,.52,.27,.39]):
        box(x-.33+w/2,1.846,1.8-i*.101,w,.02,.032,cyan if i!=2 else mint)
    for i in range(7):
        box(x-.3+i*.1,1.5,1.19,.072,.16,.054,gun if i<6 else amber)

def crew(x,y,m):
    group('Suit '+m.name)
    for a in [-1,1]:
        box(x+a*.167,y,.36,.28,.37,.57,ink,.08)
        box(x+a*.167,y-.065,.166,.31,.52,.26,gun,.075)
        box(x+a*.167,y-.19,.43,.23,.085,.19,m)
        box(x+a*.39,y,.95,.23,.42,.48,m,.09)
        box(x+a*.39,y-.044,.695,.22,.35,.23,ink,.07)
        box(x+a*.39,y-.027,.828,.235,.395,.073,ice)
    box(x,y+.28,1,.72,.34,.81,gun,.11)
    box(x,y,.91,.66,.51,.73,m,.13)
    box(x,y-.27,.99,.43,.08,.33,ink)
    box(x,y-.319,1.056,.29,.03,.075,cyan)
    for i in range(3):
        box(x-.1+i*.1,y-.32,.93,.055,.027,.059,amber if i==0 else deck)
    box(x,y,1.29,.68,.59,.13,gun)
    box(x,y,1.59,.77,.69,.68,m,.21)
    box(x,y-.223,1.59,.72,.38,.45,ink,.15)
    box(x,y-.28,1.59,.66,.32,.373,glass,.145)
    box(x-.099,y-.441,1.674,.273,.018,.027,cyan)
    for a in [-1,1]:
        box(x+a*.38,y,1.58,.1,.29,.31,gun,.05)
crew(-1.41,.2,orange)
crew(.86,-1.24,ice)
group('06 Studio')
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(loc,target,power,color,size):
    l=b.data.lights.new('Softbox','AREA')
    l.energy,l.color,l.shape,l.size=power,color,'DISK',size
    o=b.data.objects.new('Softbox',l)
    col.objects.link(o)
    o.location=loc
    aim(o,target)
light((-3,-4,7),(0,0,0),880,(.67,.85,1),5)
light((4,-1,5),(0,0,0),640,(1,.56,.27),3)
light((0,2.1,4),(0,0,0),790,(.27,.68,1),3)
light((-2.5,1.65,1.85),(-2,0,1),48,(.06,.78,1),1)
def camera(name,loc,target,scale):
    c=b.data.cameras.new(name)
    o=b.data.objects.new(name,c)
    col.objects.link(o)
    o.location=loc
    aim(o,target)
    if scale:
        c.type,c.ortho_scale='ORTHO',scale
    else:
        c.lens=34
    return o
shots=[camera('dock',(6,-11,9),(0,0,1),13.1),
       camera('crew',(1.95,-4.65,1.82),(-.34,.52,1.19),0),
       camera('portal',(0,-8,1.62),(0,2,1.62),4.94),
       camera('transit',(0,-2.25,1.55),(0,2,1.46),0)]
for o in b.data.collections['Transit'].objects:
    o.hide_render=True
    o.keyframe_insert(data_path='hide_render',frame=1)
    o.hide_render=False
    o.keyframe_insert(data_path='hide_render',frame=2)
s.frame_set(1)
s.camera=shots[0]
b.ops.wm.save_as_mainfile(filepath=str(out/'dock.blend'))
for cam in shots:
    s.frame_set(44 if cam.name=='transit' else 1)
    s.camera=cam
    s.render.filepath=str(out/(cam.name+'.png'))
    b.ops.render.render(write_still=True)
