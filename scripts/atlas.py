"""Inspect RSI v1 or DMI v4. Python 3.10+ and Pillow."""
import argparse
import json
import math
from pathlib import Path
from PIL import Image

DIRS = ('S','N','E','W','SE','SW','NE','NW')


def dmi(text):
    if '# BEGIN DMI' not in text or '# END DMI' not in text:
        raise ValueError("Missing DMI Description markers")
    header, states = {}, []
    current = header
    for line in text.splitlines():
        key, sep, value = line.strip().partition('=')
        if not sep:
            continue
        key, value = key.strip(), value.strip()
        if key == 'state':
            current = {'name': json.loads(value)}
            states.append(current)
        else:
            current[key] = value
    if float(header['version']) != 4:
        raise ValueError("Expected DMI 4")
    return (int(header['width']), int(header['height'])), states, header


def inspect(src, out=None):
    src = Path(src).resolve()
    rsi = src.is_dir()
    if rsi:
        header = json.loads((src/'meta.json').read_text(encoding='utf-8-sig'))
        if header['version'] != 1:
            raise ValueError("Expected RSI 1")
        states = header.pop('states')
        w,h = (header['size'][axis] for axis in 'xy')
    else:
        with Image.open(src) as im:
            (w,h), states, header = dmi(im.info.get('Description',''))
            sheet = im.convert('RGBA')
    if min(w,h) <= 0 or not states:
        raise ValueError("Empty atlas")
    result = dict(source=src.name, size=[w,h], metadata=header, states=[])
    if out:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=False)
    base = 0
    for i,st in enumerate(states):
        name = st['name']
        n = int(st.get('directions' if rsi else 'dirs',1))
        if n not in (1,4,8):
            raise ValueError(f"{name}: unsupported direction count")
        if rsi:
            path = (src/(name+'.png')).resolve()
            if path.parent != src:
                raise ValueError("Expected a direct child of the RSI directory")
            with Image.open(path) as im:
                sheet = im.convert('RGBA')
            base = 0
            times = [row or [1.] for row in st.get('delays',[[]]*n)]
            if len(times) != n:
                raise ValueError(f"{name}: delays/directions mismatch")
        else:
            count = int(st.get('frames',1))
            if count <= 0 or count*n > sheet.width//w * (sheet.height//h) - base:
                raise ValueError(f"{name}: invalid frame count")
            row = [float(t)/10 for t in st['delay'].split(',')] if 'delay' in st else [.1]*count
            if len(row) != count:
                raise ValueError(f"{name}: incomplete delay list")
            times = [row]*n
        cols = sheet.width//w
        if sheet.width%w or sheet.height%h or base+sum(map(len,times)) > cols*(sheet.height//h):
            raise ValueError(f"{name}: atlas dimensions or cell count mismatch")
        frames = []
        for d,row in enumerate(times):
            for f,seconds in enumerate(row):
                if not math.isfinite(seconds) or seconds < 0:
                    raise ValueError(f"{name}: invalid delay")
                idx = base + (sum(map(len,times[:d]))+f if rsi else f*n+d)
                x,y = idx%cols*w, idx//cols*h
                direction = DIRS[d] if n>1 else 'ALL'
                entry = dict(direction=direction, phase=f, seconds=seconds, cell=idx, xy=[x,y])
                if out:
                    entry['file'] = f'{i:04}-{direction}-{f:03}.png'
                    sheet.crop((x,y,x+w,y+h)).save(out/entry['file'])
                frames.append(entry)
        result['states'].append(dict(index=i, original=st, frames=frames))
        base += len(frames)
    if out:
        (out/'atlas.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--out',type=Path,help='New directory for RGBA cells and manifest')
    args = parser.parse_args()
    data = inspect(args.source,args.out)
    print(data['source'], data['size'])
    for state in data['states']:
        print(state['index'],repr(state['original']['name']),len(state['frames']),'cells')
