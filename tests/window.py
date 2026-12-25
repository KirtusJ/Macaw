# window.py IMAGE [NAME...]: somebody with a mouse and keys, and nothing else, in the emulator. IMAGE has Macaw in it and tests/console/models of Tailorbird OS as
# its models (tools/to_system.sh, then the README there). Needs tests/vm.py of Tailorbird OS beside this repository, or its folder in SYSTEM.
# Each test begins with a new picture of 1280 x 800 and looks at points of the screen. Pictures of all of them go to OUT
import os, shutil, sys, time
SYSTEM = os.environ.get('SYSTEM', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tailorbird-os')); OUT = os.environ.setdefault('OUT', '/tmp/macaw-window')
sys.path.insert(0, SYSTEM + '/tests'); import vm
from PIL import ImageChops
IMG = '/tmp/macaw-window.img'; shutil.copy(sys.argv[1], IMG); bad = []; n = 0
def up():
    v = vm.VM(vm.disk(IMG, keep=True), memory=3072); assert v.until('ready after', 120), 'the system does not start'; time.sleep(8); settled(v); v.open('Macaw'); settled(v); return v
def settled(v, t=40):
    """waits until nothing on the screen changes any more, and gives the picture"""
    a = v.picture().convert('RGB'); end = time.time() + t; same = 0
    while time.time() < end:
        time.sleep(.35); b = v.picture().convert('RGB'); d = ImageChops.difference(a.crop((0, 34, 1280, 800)), b.crop((0, 34, 1280, 800))).getbbox(); a = b; same = 0 if d else same + 1
        if same == 3: break
    return a
V = (58, 144, 990, 770)     # where the picture is seen
def near(a, b, d=12): return all(abs(x - y) <= d for x, y in zip(a, b))
class T:
    def __init__(s, v): s.v = v; s.c = 0
    def see(s, name=None): settled(s.v); s.v.move(640, 790); s.im = settled(s.v); s.im.save(f'{OUT}/{s.name}{s.c}.png'); s.c += 1; return s.im
    def at(s, x, y, want, what, d=14):
        global n; n += 1; g = s.im.getpixel((x, y))
        if not near(g, want, d): bad.append((s.name, what, (x, y), g, want)); print('WRONG', s.name, what, (x, y), g, 'and not', want, flush=True)
    def any(s, box, want, what, d=60):
        global n; n += 1
        if not any(near(p, want, d) for p in list(s.im.crop(box).convert("RGB").get_flattened_data() if hasattr(s.im, "get_flattened_data") else s.im.crop(box).getdata())): bad.append((s.name, what)); print('WRONG', s.name, what, box, flush=True)
    def same(s, a, b, what, no=False):
        global n; n += 1; d = ImageChops.difference(a.crop(V), b.crop(V)).getbbox()
        if bool(d) != no: bad.append((s.name, what)); print('WRONG', s.name, what, d, flush=True)
    def menu(s, i, k):
        """line k of menu i, both counted from 0, lines between count as well"""
        x = [73, 117, 172, 232, 288, 344, 405, 464, 514][i]; s.v.click(x, 85); settled(s.v); s.v.click(x + 30, 109 + k); settled(s.v)
W, R, K = (255, 255, 255), (0xd7, 0x26, 0x3d), (0x1b, 0x1b, 0x1e)
def brush(t):
    v = t.v; v.drag(200, 250, 500, 400); a = t.see(); t.at(350, 325, R, 'the stroke'); t.at(350, 250, W, 'beside it')
    v.key('ctrl-z'); b = t.see(); t.at(350, 325, W, 'undo'); v.key('ctrl-shift-z'); c = t.see(); t.same(a, c, 'again the same')
    v.key('e'); v.drag(300, 200, 300, 400); t.see(); t.at(300, 300, W, 'erased', 60)
def shapes(t):
    v = t.v; v.key('x'); v.drag(150, 250, 350, 450); t.see(); t.at(250, 350, R, 'a box')
    v.click(1015, 369); v.click(185, 122); v.click(262, 122); v.drag(450, 250, 650, 450); t.see(); t.at(550, 350, (0xff, 0x8a, 0x2b), 'an oval in orange'); t.at(455, 255, W, 'its corner is empty')
    v.click(355, 122); v.drag(720, 250, 920, 450); t.see(); t.at(820, 350, W, 'only an edge')
    v.key('y'); v.drag(200, 600, 800, 600); t.see(); t.at(500, 600, (0xff, 0x8a, 0x2b), 'a line', 60)
def text(t):
    v = t.v; v.key('t'); v.click(300, 520); settled(v); v.type('Rodrick'); a = t.see(); v.key('ret'); b = t.see(); t.any((1042, 456, 1056, 474), (0xf2, 0xb0, 0x1c), 'a layer with T')
    v.click(340, 505); settled(v); v.type('!'); settled(v); v.key('ret'); c = t.see(); t.same(b, c, 'the words can be changed', no=True); v.key('ctrl-z'); d = t.see(); t.same(b, d, 'and back')
def select(t):
    v = t.v; v.key('m'); v.drag(200, 250, 500, 450); v.key('shift-delete'); settled(v); v.key('ctrl-d'); t.see(); t.at(350, 350, R, 'filled'); t.at(150, 350, W, 'not outside')
    v.key('m'); v.drag(300, 300, 400, 400); settled(v); v.key('v'); v.drag(350, 350, 750, 350); settled(v); v.key('ctrl-d'); t.see(); t.at(350, 350, (238, 238, 238), 'a hole where it was', 60); t.at(750, 350, R, 'moved')
    v.key('w'); v.click(220, 280); settled(v); v.key('delete'); settled(v); v.key('ctrl-d'); t.see(); t.at(220, 430, (200, 200, 200), 'what is alike is gone', 60); t.at(750, 350, R, 'but not the other')
def layers(t):
    v = t.v; v.click(1019, 752); settled(v); v.key('x'); v.drag(200, 250, 500, 450); t.see(); t.at(350, 350, R, 'on a new layer')
    v.click(1025, 464); settled(v); t.see(); t.at(350, 350, W, 'hidden'); v.click(1025, 464); settled(v)
    v.drag(1110, 430, 1060, 430); t.see(); t.at(350, 350, (0xeb, 0x93, 0x9e), 'half there', 30)
    v.click(1176, 430); settled(v); v.click(1000, 208 + 24); t.see()
def adjust(t):
    v = t.v; v.key('x'); v.drag(200, 250, 500, 450); settled(v); t.menu(6, 178 + 30); a = t.see(); v.key('ctrl-z'); settled(v)
def filters(t):
    v = t.v; v.key('x'); v.drag(200, 250, 500, 450); a = t.see(); t.menu(5, 9 + 28); b = t.see(); t.same(a, b, 'blur is seen before it is chosen', no=True)
    v.click(866, 278 - 30); c = t.see(); v.key('esc'); d = t.see(); t.same(a, d, 'and goes away again')
def bucket(t):
    v = t.v; v.key('g'); v.click(500, 400); t.see(); t.at(700, 700, R, 'the bucket'); v.key('u'); v.click(1192, 346); v.drag(74, 400, 970, 400); t.see(); t.at(85, 400, (0xb8, 0x4a, 0x7c), 'a gradient begins', 25); t.at(960, 400, W, 'and ends', 25)
def crop(t):
    v = t.v; v.key('x'); v.drag(200, 250, 500, 450); v.key('c'); v.drag(150, 200, 550, 500); settled(v); v.key('ret'); t.see(); t.at(523, 455, R, 'only what was in the frame, and large')
def paste(t):
    v = t.v; v.key('x'); v.drag(200, 250, 500, 450); v.key('m'); v.drag(180, 230, 350, 470); v.key('ctrl-c'); settled(v); v.key('ctrl-d'); v.key('ctrl-v'); t.see(); t.at(560, 460, R, 'pasted in the middle, as a layer')
def zoom(t):
    v = t.v; v.key('x'); v.drag(200, 250, 500, 450); a = t.see(); v.key('ctrl-1'); b = t.see(); t.same(a, b, 'larger', no=True); v.key('ctrl-0'); c = t.see(); t.same(a, c, 'and back')
def files(t):
    v = t.v; v.key('x'); v.drag(200, 250, 500, 450); v.click(1019, 752); settled(v); v.key('g'); v.click(1015, 369); v.click(700, 600); a = t.see(); t.at(800, 700, (0xff, 0x8a, 0x2b), 'two layers')
    v.key('ctrl-s'); settled(v); v.key('ctrl-a'); v.type('Two'); settled(v); v.key('ret'); settled(v); v.key('ret'); t.see(); t.at(800, 700, (0xff, 0x8a, 0x2b), 'still there')
    v.key('ctrl-n'); settled(v); v.key('ret'); t.see(); t.at(800, 700, W, 'saved, so a new one comes without a question')
    v.key('ctrl-o'); settled(v); v.click(430, 294); settled(v); v.click(905, 628); b = t.see(); t.same(a, b, 'the file gives the same picture'); t.any((1040, 485, 1130, 510), (0xec, 0xea, 0xe3), 'with both layers')
def taylor(t):
    # with a stand-in for a model: tests/model_server.py of the system. Some lines of its answer are wrong, and some want files
    v = t.v; v.key('ctrl-t'); settled(v); v.type('a lighthouse at night'); v.key('ret'); 
    for _ in range(100):
        if os.path.exists(OUT + '/asked/asked-2.json'): break
        time.sleep(.5)
    time.sleep(8); settled(v); t.see(); v.key('esc'); a = t.see()
    t.at(380, 480, (0xf3, 0xea, 0xd8), 'the tower', 30); t.at(200, 330, (0x18, 0x26, 0x50), 'the sky', 40); t.any((1060, 440, 1200, 480), (0xec, 0xea, 0xe3), 'its layer on top')
    global n; n += 1; q = sorted(os.listdir(OUT + '/asked')) if os.path.isdir(OUT + '/asked') else []; import json
    last = json.load(open(f'{OUT}/asked/{q[-1]}'))['body']['messages'][-1]['content'] if q else ''
    for w in ('circel', 'save /pictures/stolen.png', 'files are for the person only', 'no command `circel`'):
        if w not in last: bad.append((t.name, w)); print('WRONG', t.name, 'she is not told:', w, flush=True)
    v.key('ctrl-t'); settled(v); v.type('one more window'); v.key('ret'); time.sleep(4); settled(v); v.click(476, 730); settled(v); v.key('esc'); b = t.see(); t.same(a, b, 'the second wish taken back, and only that')
ALL = [brush, shapes, text, select, layers, filters, bucket, crop, paste, zoom, files, taylor]
if __name__ == '__main__':
    os.makedirs(OUT + '/asked', exist_ok=True); [os.remove(f'{OUT}/asked/{f}') for f in os.listdir(OUT + '/asked')]; here = os.path.dirname(os.path.abspath(__file__)) + '/answers/'
    import subprocess, atexit; m = subprocess.Popen([sys.executable, SYSTEM + '/tests/model_server.py', '8080', here + 'lighthouse.txt', here + 'window.txt'], env={**os.environ, 'OUT': OUT + '/asked'}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); atexit.register(m.kill)
    v = up(); t = T(v); names = sys.argv[2:]
    for f in ALL:
        if names and f.__name__ not in names: continue
        t.name = f.__name__; t.c = 0
        v.key('ctrl-n'); settled(v); v.key('ret'); im = settled(v)
        # if something was not saved, "Throw away" is the left button
        if near(im.getpixel((600, 385)), (0x23, 0x27, 0x31), 4): v.click(394, 410); settled(v)
        v.click(1015, 346); v.key('x'); settled(v); v.click(122, 122); v.click(300, 122); v.key('b'); settled(v); f(t); print('done', f.__name__, flush=True)
    print(f'{n} looks, {len(bad)} wrong'); print(v.log()[-300:] if 'stopped' in v.log() else ''); v.end(); sys.exit(bool(bad))
