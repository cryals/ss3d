import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image, PngImagePlugin
from atlas import inspect


class AtlasTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.img = Image.new("RGBA",(4,3))
        for i in range(12):
            self.img.putpixel((i%4,i//4),(i,0,0,255))

    def test_dmi(self):
        meta = PngImagePlugin.PngInfo()
        meta.add_text('Description','''# BEGIN DMI
version = 4.0
width = 1
height = 1
state = "walk"
dirs = 1
frames = 1
state = "walk"
movement = 1
dirs = 4
frames = 2
delay = 1,3
# END DMI''',zip=True)
        path = self.root/'test.dmi'
        self.img.save(path,format='PNG',pnginfo=meta)
        dest = self.root/'frames'
        st = inspect(path,dest)['states'][1]
        self.assertEqual(st['original']['movement'],'1')
        self.assertEqual([f['cell'] for f in st['frames']],[1,5,2,6,3,7,4,8])
        f = st['frames'][-1]
        self.assertEqual((f['direction'],f['seconds']),('W',.3))
        with Image.open(dest/f['file']) as im:
            self.assertEqual(im.getpixel((0,0))[0],8)

    def test_rsi(self):
        self.img.save(self.root/'a.png')
        state = dict(name='a',directions=4,delays=[[.12,.2],[.4],[],[.05,.08,.2]])
        def save():
            (self.root/'meta.json').write_text(json.dumps(dict(version=1,size=dict(x=1,y=1),states=[state])))
        save()
        frames = inspect(self.root)['states'][0]['frames']
        self.assertEqual([f['direction'] for f in frames],['S','S','N','E','W','W','W'])
        self.assertEqual(frames[4]['xy'],[0,1])
        state['name']='../escape'
        save()
        with self.assertRaises(ValueError):
            inspect(self.root)


if __name__ == '__main__':
    unittest.main()
