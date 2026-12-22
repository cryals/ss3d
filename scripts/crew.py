"""Wrap directional sprite fragments around articulated hard-edged parts."""
import bpy as b
from math import pi


def build(place, mats, source):
    def pivot(name,parent,position,rotation=(0,0,0)):
        o=b.data.objects.new(name,None)
        b.context.scene.collection.objects.link(o)
        o.empty_display_size=.05
        o.parent=parent
        o.location=position
        o.rotation_euler=rotation
        return o

    def block(parent,name,center,size,front,side=None,back=None,top=None):
        w,d,h=size
        vertices,faces,colors=[],[],[]
        def panel(src,origin,U,V,flip=False):
            key,x,y,X,Y=src
            pixels=source[key]
            valid={(i,j):pixels[j][i] for j in range(y,Y) for i in range(x,X) if pixels[j][i][3]>120}
            if not valid:
                raise ValueError(src)
            for i in range(x,X):
                for j in range(y,Y):
                    rgb=valid.get((i,j))
                    if not rgb:
                        rgb=valid[min(valid,key=lambda p:(p[0]-i)**2+(p[1]-j)**2)]
                    col=[(c/255/12.92 if c<=10 else ((c/255+.055)/1.055)**2.4) for c in rgb[:3]]+[1.]
                    a=X-1-i if flip else i-x
                    q=Y-1-j
                    p=len(vertices)
                    for u,v in [(a,q),(a+1,q),(a+1,q+1),(a,q+1)]:
                        vertices.append(tuple(origin[k]+U[k]*u/(X-x)+V[k]*v/(Y-y) for k in range(3)))
                        colors.extend(col)
                    faces.append((p,p+1,p+2,p+3))
        X,Y,Z=(w,0,0),(0,d,0),(0,0,h)
        panel(front,(-w/2,-d/2,-h/2),X,Z)
        panel(back or front,(w/2,d/2,-h/2),(-w,0,0),Z)
        panel(side or front,(w/2,-d/2,-h/2),Y,Z,True)
        panel(side or front,(-w/2,d/2,-h/2),(0,-d,0),Z)
        panel(top or back or front,(-w/2,-d/2,h/2),X,Y)
        panel(top or back or front,(-w/2,d/2,-h/2),X,(0,-d,0))
        mesh=b.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        attr=mesh.color_attributes.new(name='RSI',type='FLOAT_COLOR',domain='CORNER')
        attr.data.foreach_set('color',colors)
        mesh.materials.append(mats[0])
        mesh.update()
        obj=b.data.objects.new(name,mesh)
        b.context.scene.collection.objects.link(obj)
        obj.parent=parent
        obj.location=center
        return obj

    c=pivot('Clown',None,(-.78,-.13,0),(0,0,.32))
    head=pivot('Mask',c,(0,0,1.35),(0,.055,.13))
    block(head,'Face',(0,0,.222),(.455,.43,.45),('clownS',12,3,19,10),
          ('clownE',12,4,19,10),('clownN',12,3,19,10),('clownN',13,4,18,6))
    block(head,'Nose',(0,-.242,.16),(.071,.064,.071),('clownS',15,7,16,8))
    block(c,'Suspenders',(0,0,1.063),(.487,.34,.58),('clownS',11,10,20,20),
          ('clownE',15,11,20,20),('clownN',11,10,20,20))
    block(c,'Pants',(0,0,.674),(.554,.416,.253),('clownS',7,20,24,26),
          ('clownE',9,21,22,26),('clownN',7,20,24,26))
    for a in (-1,1):
        block(head,'Wig',(a*.338,.022,.318),(.224,.283,.247),('clownS',8,2,12,6))
        block(head,'Tuft',(a*.343,.019,.468),(.139,.192,.064),('clownS',9,1,12,3))
        arm=pivot('Shoulder',c,(a*.347,0,1.327),(-.12 if a<0 else -.42,-a*.065,0))
        block(arm,'Sleeve',(0,0,-.232),(.192,.253,.464),('clownS',7,12,11,18),
              ('clownE',11,12,15,19),('clownN',7,12,11,18))
        block(arm,'Palm',(0,0,-.548),(.178,.208,.169),('clownS',7,18,11,20))
        leg=pivot('Hip',c,(a*.131,0,.56))
        block(leg,'Trouser',(0,0,-.207),(.223,.265,.415),('clownS',11,25,15,29),
              ('clownE',13,25,18,29))
        block(leg,'Shoe',(a*.041,-.068,-.474),(.316,.474,.172),
              ('clownS',3,29,15,32) if a<0 else ('clownS',16,29,28,32),
              ('clownE',13,29,26,32),('clownN',10,29,15,32),('clownS',10,29,15,31))

    dog=pivot('Ian',None,(1.02,-.52,0),(0,0,-1.23))
    block(dog,'Body',(0,.07,.36),(.402,.81,.355),('ianS',1,12,12,20),
          ('ianE',2,11,22,19),('ianN',1,12,12,19),('ianW',10,12,22,16))
    muzzle=pivot('Look',dog,(0,-.299,.515),(0,-.04,.23))
    block(muzzle,'Head',(0,0,.13),(.36,.349,.329),('ianS',2,3,11,11),
          ('ianE',16,4,24,11),('ianN',2,4,11,11),('ianW',6,4,10,5))
    block(muzzle,'Snout',(0,-.226,.074),(.205,.125,.13),('ianS',4,7,9,10),
          ('ianE',23,6,27,9),top=('ianW',1,6,4,8))
    for a in [-1,1]:
        block(muzzle,'Ear',(a*.126,.047,.363),(.092,.12,.143),('ianS',3,0,6,4))
        for y in [-.213,.37]:
            block(dog,'Paw',(a*.128,y,.103),(.122,.144,.206),('ianS',1,19,5,24),('ianW',7,18,11,23))
