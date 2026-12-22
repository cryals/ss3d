"""Blender 5.2, background only. Input from extract.py."""
import bpy as b
from math import pi
from mathutils import Vector
from pathlib import Path
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import crew

if not b.app.background:
    raise RuntimeError('Start a new background process')
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
out=Path(args[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=int(args[2]) if len(args)>2 else 8
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.render.resolution_x,s.render.resolution_y=1600,900
s.render.resolution_percentage=100
s.render.fps=100
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Deep space')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.009,.014,.038,1)

def material(name,energy):
    m=b.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    p=tree.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.67
    node=tree.nodes.new('ShaderNodeVertexColor')
    node.layer_name='RSI'
    for k in ('Base Color','Emission Color'):
        tree.links.new(node.outputs['Color'],p.inputs[k])
    p.inputs['Emission Strength'].default_value=energy
    return m

mats=[material('Pigment',.14),material('Screen',.55),material('Tube',4)]
cache={}
def model(key,w,h,depth):
    spec=key,w,h,depth
    if spec in cache:
        return cache[spec]
    im=b.data.images.load(str(root/(key+'.png')))
    W,H=im.size
    rgba=im.pixels[:]
    b.data.images.remove(im)
    if key=='door' or key.startswith('phase'):
        assert W==H==32 and w==h, 'Rebuild square facades with extract.py'
    if key=='wall':
        assert W==H==32
        # Partial panels use a crop of the same square grid.
        width=max(w,h,1.425)
        cols,rows=round(32*w/width),round(32*h/width)
        rgba=[v for j in range(rows) for v in rgba[j*W*4:(j*W+cols)*4]]
        W,H=cols,rows
    dx,dz=w/W,h/H
    verts,faces,colors,indices=[],[],[],[]
    def face(points,shade=1,lit=0):
        i=len(verts)
        verts.extend(points)
        faces.append((i,i+1,i+2,i+3))
        colors.extend([r*shade,g*shade,bl*shade,1]*4)
        indices.append(lit)
    pixels={}
    for y in range(H):
        for x in range(W):
            idx=4*(y*W+x)
            r,g,bl,a=rgba[idx:idx+4]
            r,g,bl=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in (r,g,bl)]
            if a<.45:
                continue
            relief=0
            lit=0
            if key in ['wall','door'] or key.startswith('phase'):
                relief=.038 if max(r,g,bl)>.16 else 0
            if key in ['snack','soda','blocks','invaders','villain']:
                if y>=H-6 or y<4:
                    relief=.065
                if max(r,g,bl)>.38 and y>6:
                    lit=1
            if key in ['sign','evac']:
                lit=1
            if key=='light' and r>.4:
                lit=2
            pixels[x,y]=(r,g,bl,-relief,lit)
    for (x,y),(r,g,bl,f,lit) in pixels.items():
        l=x*dx-w/2
        u=l+dx
        z=y*dz
        t=z+dz
        face([(l,f,z),(u,f,z),(u,f,t),(l,f,t)],1,lit)
        face([(l,depth,z),(l,depth,t),(u,depth,t),(u,depth,z)],.65)
        for ax,ay in [(1,0),(-1,0),(0,1),(0,-1)]:
            v=pixels.get((x+ax,y+ay))
            end=v[3] if v else depth
            if end<=f:
                continue
            if ax:
                X=u if ax>0 else l
                pts=[(X,f,z),(X,end,z),(X,end,t),(X,f,t)]
            else:
                Z=t if ay>0 else z
                pts=[(l,f,Z),(u,f,Z),(u,end,Z),(l,end,Z)]
            face(pts if ax+ay>0 else pts[::-1],.72 if ax else .88)
    mesh=b.data.meshes.new(key)
    mesh.from_pydata(verts,[],faces)
    attr=mesh.color_attributes.new(name='RSI',type='FLOAT_COLOR',domain='CORNER')
    attr.data.foreach_set('color',colors)
    for m in mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',indices)
    mesh.update()
    cache[spec]=mesh
    return mesh

def place(key,x,y,z,w,h,d,angle=0,floor=False):
    o=b.data.objects.new(key,model(key,w,h,d))
    s.collection.objects.link(o)
    o.location=x,y,z
    o.rotation_euler=(-pi/2 if floor else 0,0,angle)
    return o

for j in range(6):
    for i in range(-4,5):
        place('dark' if abs(i)==4 or j in (0,5) or i==0 else 'gray',i,j-2,0,1,1,.21,floor=True)
def panels(x,y,width,depth,angle=0,z=0):
    return [place('wall',x,y,start,width,end-start,depth,angle)
            for start,end in ((z,1.425),(1.425,2.85))]

for a in [-1,1]:
    for i in range(2):
        panels(a*(1.8725+1.425*i),3,1.425,.35)
    panels(a*4.255,3,.49,.35)
    for j in range(3):
        if j==0 and a<0:
            panels(4.49*a,2,2,.26,-a*pi/2)
        else:
            place('wall',4.49*a,2-2*j,0,2,.34,.26,-a*pi/2)
    for j in range(2):
        panels(a*1.16,4+2*j,2,.28,-a*pi/2)
    for j in range(4):
        place('gray',a*.58,4+j,0,1.16,1,.2,floor=True)
panels(0,7,2.32,.28)
place('flag',0,6.91,1,1.16,.77,.055)
place('light',0,6.8,2.5,.9,.15,.13)
place('wall',0,3,2.32,2.32,.53,.35)
doorframes=[('door',1)]
clock=70
for i,delay in enumerate([10,5,5,3,3,3,5,5,10]):
    doorframes.append(('phase'+str(i),clock))
    clock+=delay
s.frame_end=165
for j,(key,start) in enumerate(doorframes):
    obj=place(key,0,3.08,0,2.32,2.32,.19)
    for attr in ['hide_render','hide_viewport']:
        for frame,value in [(start-1,True),(start,False)] + ([(doorframes[j+1][1],True)] if j+1<len(doorframes) else []):
            setattr(obj,attr,value)
            obj.keyframe_insert(data_path=attr,frame=frame)
for x,k in [(-3.85,'invaders'),(-2.78,'blocks'),(-1.71,'villain'),(1.71,'snack'),(2.81,'soda')]:
    place(k,x,2.04,0,1.01,1.72,.81)
place('sign',2.26,2.85,1.91,1.77,.8,.09)
place('badge',-2.78,2.87,1.93,.62,.76,.08)
for x in [-3.64,-1.6,0,3.65]:
    place('light',x,2.79,2.57,.82,.135,.18)
for x,y,k in [(-3.94,1.1,'plant'),(3.89,2.18,'fern'),(3.9,-1.65,'plant'),(-3.54,-1.62,'fern')]:
    place(k,x,y,0,.79,1.2,.35)
crew.build(place,mats,json.loads((root/'crew.json').read_text()))
place('horn',.1,-.86,.073,.42,.42,.07,.45,True)
interior=[]
for i in range(-4,5):
    # Complete the foreground up to the ends of the six-metre side walls.
    place('dark',i,-3,0,1,1,.21,floor=True)
    for j in range(6):
        interior.append(place('dark' if i==0 else 'gray',i,j-2,3.04,1,1,.18,floor=True))
for a in (-1,1):
    for j in range(3):
        if j==0 and a<0:
            continue
        interior.extend(panels(4.49*a,2-2*j,2,.26,-a*pi/2,.34))
    interior.append(place('evac',4.4*a,.54,1.84,.93,.28,.05,-a*pi/2))
    interior.append(place('light',4.37*a,-.6,2.43,.88,.15,.11,-a*pi/2))
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(loc,target,power,color,size):
    data=b.data.lights.new('Area','AREA')
    data.energy,data.color,data.size=power,color,size
    o=b.data.objects.new('Area',data)
    s.collection.objects.link(o)
    o.location=loc
    aim(o,target)
lamp((0,-1.8,2.72),(0,0,0),86,(.83,.9,1),3)
lamp((-3,1.71,2.72),(-2,.4,.7),88,(.13,.53,1),2)
lamp((2.8,1.8,2.72),(1,0,.46),98,(1,.11,.32),2)
lamp((0,5.3,2.65),(0,4,.3),105,(.17,.69,1),1)
lamp((0,-2.5,2.35),(0,0,1),32,(1,.78,.62),2)
def camera(name,loc,target,scale):
    c=b.data.cameras.new(name)
    o=b.data.objects.new(name,c)
    s.collection.objects.link(o)
    o.location=loc
    aim(o,target)
    if scale:
        c.type,c.ortho_scale='ORTHO',scale
    else:
        c.lens=36
    return o
shots=[camera('facade',(0,1.45,1.16),(0,3,1.16),4.8),
       camera('player',(.1,-2.89,1.54),(0,.27,1.04),0),
       camera('arcade',(3.6,-12,6.4),(0,.54,1.22),11.65),
       camera('hall',(2.34,-2.89,1.51),(-.38,1.2,.89),0),
       camera('tool',(-1.95,-2.81,1.57),(.13,1.22,1.13),0)]
shots[1].data.lens=18
shots[3].data.lens=21
shots[4].data.lens=21
tool=place('wrench',.34,-.295,-.55,.27,.25,.036)
tool.parent=shots[4]
tool.rotation_euler=(-1.42,.12,0)
for obj in interior+[tool]:
    for attr in ['hide_render','hide_viewport']:
        for frame,value in [(1,obj==tool),(2,True),(3,obj==tool),(150,False)]:
            setattr(obj,attr,value)
            obj.keyframe_insert(data_path=attr,frame=frame)
s.frame_set(1)
s.camera=shots[1]
b.ops.wm.save_as_mainfile(filepath=str(out/'arcade.blend'))
for cam in shots:
    if len(args)>3 and cam.name not in args[3:]:
        continue
    s.camera=cam
    s.render.resolution_x,s.render.resolution_y=(960,960) if cam.name=="facade" else (1600,900)
    if cam.name=="facade":
        cam.data.ortho_scale=2.84
    s.frame_set({'facade':1,'hall':140,'player':1,'arcade':2,'tool':150}[cam.name])
    s.render.filepath=str(out/(cam.name+'.png'))
    b.ops.render.render(write_still=True)
