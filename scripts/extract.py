"""Extract original pixel layers from a user-supplied SS14 checkout."""
import sys, json
from pathlib import Path
from PIL import Image, ImageChops
from atlas import inspect

root = Path(sys.argv[1])/'Resources/Textures'
out = Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
credits, images, cache = {}, {}, {}


def get(path,state=None,direction='S',phase=0):
    if state is None:
        file = root/(path+'.png')
        credits[path] = dict(attribution=(file.parent/'attributions.yml').read_text(encoding='utf8').split('\n- files:')[0])
        return Image.open(file).convert('RGBA').crop((0,0,32,32))
    folder = root/(path+'.rsi')
    if path not in cache:
        cache[path] = inspect(folder)
    data = cache[path]
    credits[path] = data['metadata']
    info = next(s for s in data['states'] if s['original']['name']==state)
    frame = next(f for f in info['frames'] if f['direction'] in (direction,'ALL') and f['phase']==phase)
    x,y = frame['xy']
    w,h = data['size']
    return Image.open(folder/(state+'.png')).convert('RGBA').crop((x,y,x+w,y+h))


def stack(*layers):
    a=layers[0].copy()
    for b in layers[1:]:
        a.alpha_composite(b)
    return a


def add(name,img,trim=True):
    if trim:
        img=img.crop(img.getbbox())
    images[name]=img
    img.save(out/(name+'.png'))


for key in ('gray','dark'):
    add(key,get('Tiles/Basic/'+key.title()+'/'+key))
wall='Structures/Walls/solid-reinforced'
joined=stack(*(get(wall,'wall'+n,d) for n,d in zip('2211','SNEW')))
def square(img,bands):
    face=img.crop((0,16,32,32))
    result=Image.new('RGBA',(32,32))
    offset=0
    for y in range(16):
        copies=9 if y in bands else 1
        result.paste(face.crop((0,y,32,y+1)).resize((32,copies),0),(0,offset))
        offset+=copies
    assert offset==32
    return result

add('wall',square(joined,(8,9)),False)
door='Structures/Doors/Airlocks/Standard/centcomm-base'
add('door',square(get(door,'closed','N'),(6,10)),False)
for i in range(9):
    add('phase'+str(i),square(get(door,'opening','N',i),(6,10)),False)
machines='Structures/Machines/'
for key in ('snack','soda'):
    path=machines+'VendingMachines/'+key
    add(key,stack(get(path,'off'),get(path,'normal-unshaded')))
for key,state in [('invaders','screen_invaders'),('blocks','screen_blockgame'),('villain','screen_spacevillain')]:
    add(key,stack(get(machines+'arcade','arcade'),get(machines+'arcade',state)))
for key,path,state in [
    ('sign','Structures/Wallmounts/barsign','thesingulo'),
    ('flag','Structures/Wallmounts/flags','NT_flag'),
    ('badge','Structures/Wallmounts/signs','arcade'),
    ('plant','Structures/Furniture/potted_plants','plant-01'),
    ('fern','Structures/Furniture/potted_plants','plant-05'),
    ('horn','Objects/Fun/bikehorn','icon')]:
    add(key,get(path,state))
tube='Structures/Wallmounts/Lighting/light_tube'
add('light',stack(get(tube,'base'),get(tube,'glow')))
add('wrench',get('Objects/Tools/wrench','icon'))
add('evac',get('Structures/Wallmounts/signs','direction_evac'))
def tint(img,rgb):
    return ImageChops.multiply(img,Image.new('RGBA',img.size,(*rgb,255)))
for d in 'SNEW':
    body=tint(stack(*(get('Mobs/Species/Human/parts',k,d) for k in
             'torso_m l_leg r_leg l_foot r_foot l_arm r_arm l_hand r_hand head_m'.split())),(255,184,137))
    add('clown'+d,stack(body,get('Clothing/Uniforms/Jumpsuit/clown','equipped-INNERCLOTHING',d),
                        get('Clothing/Shoes/Specific/clown','equipped-FEET',d),
                        get('Clothing/Mask/clown','equipped-MASK',d)),False)
    add('ian'+d,get('Mobs/Pets/corgi','ian',d))
(out/'sources.json').write_text(json.dumps(credits,indent=2,ensure_ascii=False),encoding='utf8')
(out/'crew.json').write_text(json.dumps({k:[[a.getpixel((x,y)) for x in range(a.width)]
    for y in range(a.height)] for k,a in images.items() if k.startswith(('ian','clown'))}))
sheet=Image.new('RGB',(800,((len(images)+7)//8)*100),'#515778')
for i,(k,a) in enumerate(images.items()):
    print(i,k,a.size)
    b=a.resize(tuple(int(v*94/max(a.size)) for v in a.size),0)
    sheet.paste(b,(i%8*100,i//8*100),b)
sheet.save(out/'sheet.png')
