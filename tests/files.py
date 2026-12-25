#!/usr/bin/env python3
"""M3 and M4: are files right, and does a damaged one do no harm? usage: files.py COMMAND [--suite FOLDER] [--fuzz N] [--quick] [PART...]
COMMAND: a humboldt with the functions of kernels/ (tools/make.sh). FOLDER: PngSuite, for example a clone of github.com/lunapaint/pngsuite.
PART: suite png lines jpeg others lost pack zip fuzz speed. Without one: all.
Judges: Pillow, numpy, zlib, zipfile, unzip, and for PNG a small reader and writer in this file, which knows only the standard (Pillow cuts 16 bits instead of rounding them)."""
import argparse, glob, heapq, io, os, random, shutil, struct, subprocess, sys, tempfile, time, zipfile, zlib
import numpy as np
from PIL import Image
A = argparse.ArgumentParser(); A.add_argument('command'); A.add_argument('--suite'); A.add_argument('--fuzz', type=int, default=4000); A.add_argument('--quick', action='store_true'); A.add_argument('--core'); A.add_argument('parts', nargs='*'); A = A.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.abspath(A.command); D = tempfile.mkdtemp(); R = random.Random(11); N = np.random.default_rng(11); Image.MAX_IMAGE_PIXELS = None; bad = 0
for f in glob.glob((A.core or HERE + '/../core') + '/*.txt') + [HERE + '/files_.txt']: shutil.copy(f, D)
subprocess.run([H, 'make', D + '/files_.txt'], check=True, capture_output=True)
def once(work, limit=600):
    """answers, or None if the program stopped, and how long it took"""
    open(D + '/in', 'wb').write(b''.join(struct.pack('<BIII', ord(w), x, y, len(d)) + d for w, x, y, d in work)); t = time.time()
    try: r = subprocess.run([H, 'run', D + '/files_.hb', D + '/in', '--allow', 'functions', '--steps', '1000000000000', '--memory', '2000000000', '--output', D + '/out'], capture_output=True, timeout=limit)
    except subprocess.TimeoutExpired: return None, 'too long', limit
    t = time.time() - t
    if r.returncode: return None, r.stderr.decode(errors='replace').strip()[-300:], t
    o = open(D + '/out', 'rb').read(); a = []; at = 0
    while at < len(o): n, = struct.unpack_from('<I', o, at); a.append(o[at + 4:at + 4 + n]); at += 4 + n
    return a, '', t
def run(work):
    """each answer as bytes. What stops the program becomes `!` and the reason"""
    o = []; part = []; size = 0
    def flush():
        nonlocal part, size
        if not part: return
        a, why, _ = once(part)
        if a is None: a = [b'!' + why.encode()] if len(part) == 1 else run(part[:len(part) // 2]) + run(part[len(part) // 2:])
        o.extend(a); part = []; size = 0
    for w in work:
        part.append(w); size += len(w[3]) + 4 * (w[1] & 0xffff) * (w[1] >> 16) * (w[0] in 'pjb')
        if size > 6e7 or len(part) >= 400: flush()
    flush(); return o
def tell(name, wrong, n, note=''): global bad; bad += len(wrong); print(f'{name:58} {n:6}, {len(wrong)} wrong {str(wrong[:3])[:400] if wrong else ""} {note}', flush=True)
def points(a):
    """an answer of mc_read as rows of red, green, blue, opacity, or its reason"""
    if a[:1] != b'+': return a.decode(errors='replace')
    w, h = struct.unpack_from('<II', a, 1); return np.frombuffer(a, np.uint8, offset=9).reshape(h, w, 4)[:, :, [2, 1, 0, 3]]
def same(a, b):
    """all points alike, where the colour of what is clear does not matter"""
    if isinstance(a, str) or a.shape != b.shape: return False
    return bool((a[:, :, 3] == b[:, :, 3]).all() and ((a == b).all(2) | (a[:, :, 3] == 0)).all())
def ours(a): a = np.asarray(a); return a[:, :, [2, 1, 0, 3]].tobytes()
def rgba(im): return np.array(im.convert('RGBA'))
def psnr(a, b): e = ((a[:, :, :3].astype(float) - b[:, :, :3]) ** 2).mean(); return 99.0 if e == 0 else 10 * np.log10(65025 / e)
# ---- PNG after the standard (ISO 15948), slow and simple
ADAM = (0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)
def paeth(a, b, c): p = a + b - c; x, y, z = abs(p - a), abs(p - b), abs(p - c); return a if x <= y and x <= z else b if y <= z else c
def reads(d):
    """points of a PNG that is well"""
    at = 8; z = b''; plte = trns = None
    while at < len(d):
        n, = struct.unpack_from('>I', d, at); k = d[at + 4:at + 8]; p = d[at + 8:at + 8 + n]; at += 12 + n
        if k == b'IHDR': w, h, depth, t, _, _, lace = struct.unpack('>IIBBBBB', p)
        if k == b'IDAT': z += p
        if k == b'PLTE': plte = np.frombuffer(p, np.uint8).reshape(-1, 3)
        if k == b'tRNS': trns = p
    z = zlib.decompress(z); ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[t]; o = np.zeros((h, w, ch), np.int64); at = 0; b = max(1, ch * depth // 8)
    for x0, y0, dx, dy in ADAM if lace else ((0, 0, 1, 1),):
        pw, ph = (w - x0 + dx - 1) // dx, (h - y0 + dy - 1) // dy
        if pw < 1 or ph < 1: continue
        n = (pw * ch * depth + 7) // 8; last = bytearray(n)
        for y in range(ph):
            f = z[at]; r = bytearray(z[at + 1:at + 1 + n]); at += 1 + n
            for i in range(n if f else 0): a = r[i - b] if i >= b else 0; c = last[i - b] if i >= b else 0; r[i] = (r[i] + (0, a, last[i], (a + last[i]) // 2, paeth(a, last[i], c))[f]) & 255
            last = r; v = np.frombuffer(bytes(r), np.uint8)
            if depth == 16: v = v.reshape(-1, 2).astype(np.int64) @ (256, 1)
            elif depth < 8: v = np.packbits(np.unpackbits(v).reshape(-1, depth), axis=1, bitorder='big')[:, 0] >> 8 - depth
            o[y0 + y * dy, x0::dx] = v[:pw * ch].reshape(pw, ch)
    q = np.full((h, w, 4), 255); most = (1 << depth) - 1; to8 = lambda v: (v * 510 + most) // (2 * most)
    if t == 3:
        q[:, :, :3] = np.concatenate([plte, np.zeros((256 - len(plte), 3), np.uint8)])[o[:, :, 0]]
        if trns: q[:, :, 3] = np.frombuffer(trns.ljust(256, b'\xff'), np.uint8)[o[:, :, 0]]
    else:
        q[:, :, :3] = to8(o[:, :, :3] if t & 2 else o[:, :, :1])
        if t & 4: q[:, :, 3] = to8(o[:, :, -1])
        elif trns: q[:, :, 3] = 255 * (o != np.array(struct.unpack('>%dH' % ch, trns))).any(2)
    return q.astype(np.uint8)
def part(k, p): return struct.pack('>I', len(p)) + k + p + struct.pack('>I', zlib.crc32(k + p))
def writes(w, h, depth, t, lace, pieces=1, level=6, clear=False):
    """any picture of this kind, each row with another filter"""
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[t]; b = max(1, ch * depth // 8); raw = b''; colours = R.randrange(1, (1 << min(depth, 8)) + 1)
    for x0, y0, dx, dy in ADAM if lace else ((0, 0, 1, 1),):
        pw, ph = (w - x0 + dx - 1) // dx, (h - y0 + dy - 1) // dy
        if pw < 1 or ph < 1: continue
        n = (pw * ch * depth + 7) // 8; last = bytes(n)
        for y in range(ph):
            v = N.integers(0, colours if t == 3 else 1 << depth, pw * ch) if R.random() < .7 else np.full(pw * ch, 0)
            r = v.astype('>u2').tobytes() if depth == 16 else np.packbits((v[:, None] >> np.arange(depth)[::-1] & 1).astype(np.uint8)).tobytes(); f = R.randrange(5); o = bytearray(n)
            for i in range(n): a = r[i - b] if i >= b else 0; c = last[i - b] if i >= b else 0; o[i] = (r[i] - (0, a, last[i], (a + last[i]) // 2, paeth(a, last[i], c))[f]) & 255
            raw += bytes([f]) + o; last = r
    z = zlib.compress(raw, level); cut = sorted(R.randrange(len(z) + 1) for _ in range(pieces - 1)); d = b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, depth, t, 0, 0, lace))
    if t == 3: d += part(b'PLTE', N.bytes(3 * colours))
    if clear and t == 3: d += part(b'tRNS', N.bytes(R.randrange(1, colours + 1)))
    if clear and t in (0, 2): d += part(b'tRNS', bytes(2 * ch))
    for i, j in zip([0] + cut, cut + [len(z)]): d += part(b'IDAT', z[i:j])
    return d + part(b'IEND', b'')
# ---- Pictures to try
def picture(w, h, kind, opacity=False):
    y, x = np.mgrid[0:h, 0:w]
    if kind == 0: a = N.integers(0, 256, (h, w, 3))
    elif kind == 1: a = np.stack([128 + 100 * np.sin(x / 9 + y / 17), 128 + 100 * np.cos(x / 23), 128 + 90 * np.sin(y / 5)], 2) + N.normal(0, 5, (h, w, 3))
    elif kind == 2: a = np.full((h, w, 3), 255); a[(x - w / 2) ** 2 + (y - h / 2) ** 2 < (min(w, h) / 3) ** 2] = (200, 30, 20); a[:, : w // 5] = (20, 60, 180)
    else: a = np.stack([x * 255 // max(1, w - 1), y * 255 // max(1, h - 1), (x + y) % 256], 2)
    a = np.dstack([np.clip(a, 0, 255), np.full((h, w), 255)]).astype(np.uint8)
    if opacity: a[:, :, 3] = N.choice([0, 1, 127, 255, 255], (h, w)) if kind < 2 else np.where((x // 7 + y // 5) % 3 == 0, 0, 255)
    return a
SIZES = [(1, 1), (1, 9), (9, 1), (2, 3), (7, 7), (8, 8), (9, 9), (15, 16), (16, 15), (16, 16), (17, 17), (8, 9), (24, 16), (16, 24), (31, 33), (33, 31), (64, 64), (65, 63), (100, 75), (257, 3), (3, 257), (130, 129)]
def photos():
    try: import skimage; S = os.path.dirname(skimage.__file__) + '/data/'
    except ImportError: return []
    return [(f, Image.open(S + f)) for f in ('coffee.png', 'astronaut.png', 'chelsea.png', 'motorcycle_left.png', 'ihc.png', 'retina.jpg', 'hubble_deep_field.jpg', 'logo.png', 'page.png', 'horse.png') if os.path.exists(S + f)]
def sample(): b = [io.BytesIO() for _ in range(9)]; return b
def saved(a, kind, **k): b = io.BytesIO(); (a if isinstance(a, Image.Image) else Image.fromarray(a)).save(b, kind, **k); return b.getvalue()

def suite():
    if not A.suite: print('PngSuite: no folder was given, so this was not tried'); return
    F = sorted(glob.glob(A.suite + '/**/*.png', recursive=True)); F = [f for f in F if os.path.basename(f) != 'PngSuite.png']; good = [f for f in F if os.path.basename(f)[0] != 'x']; broken = [f for f in F if os.path.basename(f)[0] == 'x']; B = lambda l: [open(f, 'rb').read() for f in l]
    o = run([('r', 0, 0, d) for d in B(good)]); tell('PngSuite, the good ones', [(os.path.basename(f), a if isinstance(a, str) else '') for f, d, x in zip(good, B(good), o) if (a := points(x), not same(a, reads(d)))[1]], len(good))
    o = run([('r', 0, 0, d) for d in B(broken)]); tell('PngSuite, the broken ones are refused', [os.path.basename(f) for f, x in zip(broken, o) if x[:1] != b'-'], len(broken), '')
    F = sorted(glob.glob(A.suite + '/**/*.bmp', recursive=True)); o = run([('r', 0, 0, d) for d in B(F)]); tell('the same pictures as BMP', [os.path.basename(f) for f, x in zip(F, o) if not same(points(x), rgba(Image.open(f)))], len(F))
def png():
    K = [(0, d) for d in (1, 2, 4, 8, 16)] + [(2, 8), (2, 16)] + [(3, d) for d in (1, 2, 4, 8)] + [(4, 8), (4, 16), (6, 8), (6, 16)]
    W = [writes(R.randrange(1, 40), R.randrange(1, 40), d, t, l, R.choice((1, 1, 2, 9)), R.randrange(10), c) for t, d in K for l in (0, 1) for c in (0, 1) for _ in range(3 if A.quick else 12)] + [writes(w, h, 8, 6, l) for w in range(1, 10) for h in range(1, 10) for l in (0, 1)]
    o = run([('r', 0, 0, d) for d in W]); tell('PNG of all kinds, written here', [(i, points(x) if x[:1] != b'+' else '') for i, (d, x) in enumerate(zip(W, o)) if not same(points(x), reads(d))], len(W))
    P = [(picture(w, h, k, c), c) for w, h in SIZES for k in range(4) for c in (0, 1)]; o = run([('p', a.shape[1] | a.shape[0] << 16, c, ours(a)) for a, c in P]); wrong = []
    for (a, c), x in zip(P, o):
        try: im = Image.open(io.BytesIO(x[1:])); im.load(); g = np.array(im); e = a.copy(); e[a[:, :, 3] == 0] = 0; ok = (g == (e if c else a[:, :, :3])).all() and im.mode == ('RGBA' if c else 'RGB')
        except Exception as q: ok = False
        if not ok: wrong.append((a.shape, c, x[:60]))
    tell('PNG that Macaw writes, read by Pillow. What is clear is 0', wrong, len(P))
    o2 = run([('r', 0, 0, x[1:]) for x in o]); tell('and by itself', [a.shape for (a, c), x in zip(P, o2) if not same(points(x), a)], len(P))
    a = picture(50, 40, 1, 1); x, y = run([('p', 50 | 40 << 16, 0, ours(a)), ('p', 50 | 40 << 16, 1 | 11811 << 8, ours(a))]); g = np.array(Image.open(io.BytesIO(x[1:]))); i = Image.open(io.BytesIO(y[1:])); e = np.array(Image.alpha_composite(Image.new('RGBA', (50, 40), 'white'), Image.fromarray(a)).convert('RGB')).astype(int)
    tell('PNG without opacity stands on white; points on a metre', [0] * int(abs(g - e).max() > 1) + [1] * (round(i.info['dpi'][0]) != 300), 2); L = []
    for name, im in photos():
        c = int('A' in im.getbands()); im = im.convert('RGBA' if c else 'RGB'); a = rgba(im); x, = run([('p', im.width | im.height << 16, c, ours(a))]); e = a.copy(); e[a[:, :, 3] == 0] = 0; L.append((name, len(x) / len(saved(im, 'PNG')), same(rgba(Image.open(io.BytesIO(x[1:]))), a)))
    if L: tell('photographs and drawings as PNG, not larger than 1.15 of Pillow', [l for l in L if l[1] > 1.15 or not l[2]], len(L), 'size, times that of Pillow: ' + ' '.join('%.3f' % l[1] for l in L))
def jpeg():
    W = []
    for w, h in SIZES:
        for k in range(4):
            for s in (0, 1, 2, 'L'):
                for p in (False, True): im = Image.fromarray(picture(w, h, k)).convert('L' if s == 'L' else 'RGB'); W.append(saved(im, 'JPEG', quality=R.randrange(1, 101), progressive=p, **({} if s == 'L' else {'subsampling': s}), **({'restart_marker_blocks': r} if (r := R.choice((0, 0, 1, 3))) else {}), **({'optimize': True} if R.random() < .3 else {})))
    try:
        import cv2
        for w, h in SIZES:
            for s in (0x411111, 0x121111, 0x211111, 0x221111, 0x111111):
                for p in (0, 1): ok, b = cv2.imencode('.jpg', picture(w, h, 1)[:, :, :3], [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, s, cv2.IMWRITE_JPEG_PROGRESSIVE, p]); W.append(b.tobytes())
    except ImportError: print('no cv2: colours with a quarter of the points across, or half of them down, were not tried')
    o = run([('r', 0, 0, d) for d in W]); tell('JPEG, the same points as Pillow (libjpeg-turbo)', [(i, points(x) if x[:1] != b'+' else 'points') for i, (d, x) in enumerate(zip(W, o)) if not (lambda a, b: not isinstance(a, str) and a.shape == b.shape and (a == b).all())(points(x), rgba(Image.open(io.BytesIO(d))))], len(W))
    from PIL import ImageOps
    T = []
    for t in range(1, 9): e = Image.Exif(); e[0x112] = t; T.append(saved(Image.fromarray(picture(40, 25, 3)).convert('RGB'), 'JPEG', exif=e))
    o = run([('r', 0, 0, d) for d in T]); tell('JPEG, turned as the camera was', [i + 1 for i, (d, x) in enumerate(zip(T, o)) if not same(points(x), rgba(ImageOps.exif_transpose(Image.open(io.BytesIO(d)))))], 8)
    Q = [(picture(w, h, k), q) for w, h in SIZES for k in range(4) for q in (1, 30, 50, 75, 89, 90, 95, 100)] + [(rgba(im.convert('RGB')), q) for _, im in photos() for q in (30, 75, 85, 92)]
    o = run([('j', a.shape[1] | a.shape[0] << 16, q, ours(a)) for a, q in Q]); least = 0; most = 0; alike = 0; wrong = []
    for (a, q), x in zip(Q, o):
        d = saved(Image.fromarray(a).convert('RGB'), 'JPEG', quality=q, subsampling=0 if q > 89 else 2); alike += d == x[1:]
        try: g = rgba(Image.open(io.BytesIO(x[1:]))); e = psnr(g, a) - psnr(rgba(Image.open(io.BytesIO(d))), a); least = min(least, e); most = max(most, (len(x) - 1) / len(d)); assert e > -.5 and len(x) < 1.1 * len(d) and g.shape == a.shape
        except Exception as z: wrong.append((a.shape, q, repr(z)[:80]))
    tell('JPEG that Macaw writes, against Pillow', wrong, len(Q), f'{alike} of them the same bytes; at worst {least:.2f} dB, size {most:.3f}')
    a = picture(40, 30, 1, 1); x, = run([('j', 40 | 30 << 16, 100, ours(a))]); e = rgba(Image.alpha_composite(Image.new('RGBA', (40, 30), 'white'), Image.fromarray(a))); p = psnr(rgba(Image.open(io.BytesIO(x[1:]))), e); tell('JPEG with opacity stands on white', [p] * int(p < 35), 1, f'{p:.1f} dB')
def bmp(w, h, bits, k=0, masks=None, head=40, top=False):
    row = (w * bits + 31) // 32 * 4; m = struct.pack('<%dI' % len(masks), *masks) if masks else b''; m = m if head == 40 else m.ljust(head - 40, b'\0'); at = 14 + 40 + len(m) + (4 << bits if bits < 9 else 0); d = N.bytes(row * h)
    return b'BM' + struct.pack('<IIIIiiHHIIiiII', at + len(d), 0, at, head, w, -h if top else h, 1, bits, k, len(d), 0, 0, 0, 0) + m + (N.bytes(4 << bits) if bits < 9 else b'') + d
def others():
    W = [saved(Image.fromarray(picture(w, h, k)).convert(m), 'BMP') for w, h in SIZES for k in (0, 2) for m in ('RGB', 'L', '1')] + [saved(Image.fromarray(picture(w, h, 2)).convert('RGB').quantize(9), 'BMP') for w, h in SIZES] + [bmp(w, h, b, top=t) for w, h in SIZES for b in (1, 4, 8, 16, 24, 32) for t in (0, 1)]
    W += [bmp(w, h, 16, 3, (0xf800, 0x7e0, 0x1f)) for w, h in SIZES] + [bmp(w, h, 32, 3, (0xff0000, 0xff00, 0xff, 0xff000000), 108) for w, h in SIZES]
    o = run([('r', 0, 0, d) for d in W]); tell('BMP with 1 to 32 bits', [(i, points(x) if x[:1] != b'+' else '') for i, (d, x) in enumerate(zip(W, o)) if not (lambda a, b: not isinstance(a, str) and a.shape == b.shape and abs(a.astype(int) - b)[a[:, :, 3] > 0].max(initial=0) <= (d[28] == 16))(points(x), rgba(Image.open(io.BytesIO(d))))], len(W), '(with 16 bits, one off is allowed: Pillow rounds down)')
    P = [picture(w, h, k, c) for w, h in SIZES for k in range(4) for c in (0, 1)]; o = run([('b', a.shape[1] | a.shape[0] << 16, 0, ours(a)) for a in P]); tell('BMP that Macaw writes, read by Pillow', [a.shape for a, x in zip(P, o) if not same(rgba(Image.open(io.BytesIO(x[1:]))), a)], len(P))
    W = []
    for w, h in SIZES:
        for c in (1, 3):
            for m in (1, 7, 100, 255, 256, 1000, 65535):
                v = N.integers(0, m + 1, (h, w, c)); W.append((b'P%d\n# a remark\n%d %d\n%d\n' % (4 + c // 3 + 1, w, h, m) + v.astype('>u2' if m > 255 else 'u1').tobytes(), np.dstack([np.broadcast_to((v * 510 + m) // (2 * m), (h, w, 3)), np.full((h, w), 255)])))
    o = run([('r', 0, 0, d) for d, _ in W]); tell('PPM and PGM', [(e.shape, d[:30], x[:50]) for (d, e), x in zip(W, o) if not same(points(x), e.astype(np.uint8))], len(W)); W = []
    for w, h in SIZES + [(300, 200)]:
        for k in range(4):
            for n in (2, 5, 16, 200, 256): im = Image.fromarray(picture(w, h, k)).convert('RGB').quantize(n); W.append(saved(im, 'GIF', interlace=R.randrange(2), **({'transparency': 0} if R.random() < .5 else {})))
    o = run([('r', 0, 0, d) for d in W]); tell('GIF', [(i, x[:50]) for i, (d, x) in enumerate(zip(W, o)) if not same(points(x), rgba(Image.open(io.BytesIO(d))))], len(W))
def lost():
    from PIL import ImageCms
    p = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(); other = ImageCms.ImageCmsProfile(ImageCms.createProfile('LAB')).tobytes().replace(b's\0R\0G\0B', b'x\0R\0G\0B'); im = Image.fromarray(picture(9, 9, 1)).convert('RGB'); plain = saved(im, 'PNG'); g = lambda v: plain[:33] + part(b'gAMA', struct.pack('>I', v)) + plain[33:]; deep = writes(5, 5, 16, 2, 0)
    T = [(plain, ''), (g(45455), ''), (g(100000), 'gamma'), (deep, '16 bits'), (saved(im, 'PNG', icc_profile=p), ''), (saved(im, 'PNG', icc_profile=other), 'profile'), (saved(im, 'JPEG'), ''), (saved(im, 'JPEG', icc_profile=p), ''), (saved(im, 'JPEG', icc_profile=other), 'profile'), (saved(im, 'GIF', save_all=True, append_images=[im.rotate(90)]), 'first'), (saved(im, 'GIF'), ''), (b'P6 1 1 65535 ' + bytes(6), '16 bits'), (b'P6 1 1 255 ' + bytes(3), ''), (b'', '')]
    o = [x[1:].decode() for x in run([('l', 0, 0, d) for d, _ in T])]; tell('what is lost is told', [(i, w, x) for i, ((d, w), x) in enumerate(zip(T, o)) if bool(w) != bool(x) or w not in x], len(T))
def best(f):
    """how many bits a code without a limit takes, and its longest one (Huffman)"""
    h = [(x, i, 0) for i, x in enumerate(f) if x]; heapq.heapify(h); k = len(f); bits = 0
    while len(h) > 1: a = heapq.heappop(h); b = heapq.heappop(h); k += 1; bits += a[0] + b[0]; heapq.heappush(h, (a[0] + b[0], k, max(a[2], b[2]) + 1))
    return bits, h[0][2]
def limited(f, most):
    """how many bits the best code takes in which no letter has more than `most` (package-merge, Larmore and Hirschberg)"""
    l = sorted(x for x in f if x); p = l
    for _ in range(most - 1): p = sorted(l + [a + b for a, b in zip(p[::2], p[1::2])])
    return sum(p[:2 * len(l) - 2])
def pack():
    fib = [1, 1]; [fib.append(fib[-1] + fib[-2]) for _ in range(28)]; C = [(R.sample(fib[:n], n), 15) for n in range(2, 31)] + [(R.sample(fib[:n], n), 7) for n in range(2, 20)] + [([R.choice((0, 0, 1, R.randrange(1, 9), R.randrange(1, 30000))) for _ in range(n)] + [1, 1], m) for n, m in [(284, 15), (28, 15), (17, 7)] * 60]; o = run([('h', m, 0, struct.pack('<%dI' % len(f), *f)) for f, m in C]); wrong = []; cut = 0; worst = 1
    for (f, m), x in zip(C, o):
        l = x[1:]; bits, deep = best(f); cut += deep > m; mine = sum(a * b for a, b in zip(f, l))
        if len(l) != len(f) or max(l) > m or any((a > 0) != (b > 0) for a, b in zip(f, l)) or sum(2 ** (m - b) for b in l if b) != 2 ** m or (deep <= m and mine != bits): wrong.append((len(f), m, deep, x[:30]))
        else: worst = max(worst, mine / limited(f, m))
    # how good the shortened ones are is told and not judged: they are right, but not always the best
    tell('lengths of codes: complete, and the best where they fit', wrong, len(C), f'{cut} of them had to be made shorter, and then take up to {worst:.3f} of the best there is')
    text = b''.join(open(f, 'rb').read() for f in sorted(glob.glob(HERE + '/../kernels/*.txt'))); g = lambda n, f: bytes(f() for _ in range(n)); T = [b'', b'a', b'ab', b'aaaa', text, bytes(3000000), R.randbytes(100000), b'abcde' * 30000, g(90000, lambda: R.randrange(3)), g(90000, lambda: min(255, int(R.expovariate(.7)))), b''.join(bytes([i % 256]) * (1 << min(i // 8, 13)) for i in range(256))] + [R.randbytes(R.randrange(40)) * R.randrange(1, 400) for _ in range(60)] + [text[i:i + 70000] for i in range(0, 60000, 7001)]
    # repetitions from just as far as they may come and one byte further; and uneven letters: with some of them the list of codes would need more than 7 bits
    T += [(q := R.randbytes(k)) + q + q[:999] for k in (32766, 32767, 32768, 32769, 32770)]
    for _ in range(150): c = R.choice((3, 10, 30)); m = R.randrange(1, 4); T.append(bytes(min(255, int(R.expovariate(1) ** m * c)) for _ in range(R.randrange(50, 3000))))
    o = run([('d', 0, 0, d) for d in T]); wrong = []
    for d, x in zip(T, o):
        z = zlib.decompressobj(-15)
        try: ok = z.decompress(x[1:]) == d and z.eof and not z.unused_data
        except zlib.error: ok = False
        if not ok: wrong.append(len(d))
    tell('packed by Macaw, unpacked by zlib', wrong, len(T), 'text: %.3f of zlib' % (len(o[4]) / len(zlib.compress(text)))); W = []
    for d in T:
        for l, s in ((0, 0), (1, 0), (6, 0), (9, 0), (6, 2), (6, 3), (6, 4)): c = zlib.compressobj(l, 8, -15, R.randrange(1, 10), s); W.append((c.compress(d) + c.flush(), d))
    o = run([('i', len(d), 0, z) for z, d in W]); tell('packed by zlib, unpacked by Macaw', [len(d) for (z, d), x in zip(W, o) if x != b'+' + d], len(W)); o = run([('i', len(d) + k, 0, z) for z, d in W for k in (-1, 1) if d]); tell('one byte more or less than was promised is refused', [x[:20] for x in o if x != b'-'], len(o))
def zip_():
    E = [('mimetype', b'image/openraster', 0), ('stack.xml', b'<image/>' * 500, 1), ('data/\u00e4 b.png', R.randbytes(70000), 1), ('empty', b'', 1), ('big', bytes(2000000) + b'x', 1)]; pack_ = lambda E: b''.join(struct.pack('<BII', p, len(n.encode()), len(d)) + n.encode() + d for n, d, p in E); x, many, none = run([('w', len(E), 0, pack_(E)), ('w', 3000, 0, pack_([('f%d' % i, b'%d' % i, 1) for i in range(3000)])), ('w', 0, 0, b'')]); x = x[1:]; wrong = []
    z = zipfile.ZipFile(io.BytesIO(x)); wrong += ['testzip'] * bool(z.testzip()); wrong += [n for n, d, p in E if z.read(n) != d]; i = z.infolist()[0]; wrong += ['the first entry'] * (i.compress_type != 0 or i.extra != b'' or x[30:38] != b'mimetype' or x[38:54] != E[0][1]); wrong += ['names'] * (z.namelist() != [n for n, _, _ in E]); wrong += ['3000'] * (len(zipfile.ZipFile(io.BytesIO(many[1:])).namelist()) != 3000); wrong += ['none'] * bool(zipfile.ZipFile(io.BytesIO(none[1:])).namelist())
    open(D + '/a.zip', 'wb').write(x); r = subprocess.run(['unzip', '-t', D + '/a.zip'], capture_output=True, text=True); wrong += [r.stdout] * r.returncode; tell('zip that Macaw writes: zipfile and unzip -t', wrong, len(E) + 5); W = []
    for c in (0, 8):
        for note in (b'', b'a remark'): b = io.BytesIO(); z = zipfile.ZipFile(b, 'w', c); z.comment = note; [z.writestr(n, d) for n, d, _ in E]; z.close(); W.append(b.getvalue())
    W.append(x); want = b'+' + b''.join(struct.pack('<II', len(n.encode()), len(d)) + n.encode() + d for n, d, _ in E); o = run([('z', 0, 0, d) for d in W]); tell('zip that Python writes, and its own', [i for i, a in enumerate(o) if a != want], len(W))
    b = io.BytesIO(); z = zipfile.ZipFile(b, 'w', 8); z.writestr('a', b'hello' * 99); z.close(); d = b.getvalue(); i = d.index(b'PK\1\2'); other = lambda at, v: d[:at] + v + d[at + len(v):]; bomb = other(i + 24, struct.pack('<I', 900000000)); W = [bomb, other(i + 24, struct.pack('<I', 494)), other(i + 16, b'1234'), other(i + 10, b'\x0c'), other(i + 8, b'\1'), other(i + 42, b'\xff\xff\xff')]
    o = run([('z', 0, 0, d) for d in W]); tell('zip with a false size, sum, kind, lock, place', [(i, a[:20]) for i, a in enumerate(o) if a != b'+' + struct.pack('<II', 1, 0xffffffff) + b'a'], len(W))
def seeds():
    a = picture(60, 45, 1); im = Image.fromarray(a).convert('RGB'); p = im.quantize(60); z = io.BytesIO(); q = zipfile.ZipFile(z, 'w', 8); q.writestr('mimetype', b'image/openraster', 0); q.writestr('data/a.png', saved(im, 'PNG')); q.writestr('stack.xml', b'<x/>' * 99); q.close()
    P = [writes(33, 29, d, t, l, 3, 6, True) for t, d in ((0, 1), (0, 16), (2, 8), (3, 4), (3, 8), (4, 8), (6, 8), (6, 16)) for l in (0, 1)]; J = [saved(im, 'JPEG', quality=80, subsampling=s, progressive=g, **k) for s in (0, 2) for g in (False, True) for k in ({}, {'restart_marker_blocks': 2})] + [saved(im.convert('L'), 'JPEG')]
    return P, J, [saved(im, 'BMP'), saved(p, 'BMP'), bmp(20, 20, 16, 3, (0xf800, 0x7e0, 0x1f)), saved(im, 'PPM'), saved(im.convert('L'), 'PPM'), saved(p, 'GIF'), saved(p, 'GIF', interlace=1, transparency=3)], [z.getvalue()]
def mended(d):
    """a PNG with right checksums again, so that what is wrong gets further in"""
    o = d[:8]; at = 8
    while at + 12 <= len(d):
        n, = struct.unpack_from('>I', d, at)
        if n > len(d) - at - 12: break
        o += part(d[at + 4:at + 8], d[at + 8:at + 8 + n]); at += 12 + n
    return o + d[at:]
def fuzz():
    P, J, O, Z = seeds(); S = P + J + J + O + Z; W = []
    def harm(d):
        d = bytearray(d); k = R.randrange(9)
        if k < 3: [d.__setitem__(R.randrange(len(d)), R.randrange(256)) for _ in range(R.choice((1, 1, 2, 8, 40)))]
        elif k == 3: i = R.randrange(len(d)); d[i] ^= 1 << R.randrange(8)
        elif k == 4: del d[R.randrange(len(d)):]
        elif k == 5: i, j = sorted(R.randrange(len(d)) for _ in range(2)); del d[i:j]
        elif k == 6: i, j = sorted(R.randrange(len(d)) for _ in range(2)); d[i:i] = d[i:j]
        elif k == 7: e = R.choice(S); d = d[:R.randrange(len(d))] + e[R.randrange(len(e)):]
        else: i = R.randrange(min(len(d), 200)); d[i:i + 4] = R.choice((b'\xff\xff\xff\xff', b'\0\0\0\0', b'\x7f\xff\xff\xff', b'\0\0\x40\0', b'\0\x40\0\0', b'\x80\0\0\0'))
        return bytes(d)
    for _ in range(A.fuzz): i = R.randrange(len(S)); d = harm(S[i]); d = harm(d) if R.random() < .2 else d; W.append(('z' if S[i] is Z[0] else 'f', 0, 0, mended(d) if d[:8] == P[0][:8] and R.random() < .8 else d))
    head = lambda w, h, d=8, t=2, l=0: b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, d, t, 0, 0, l)); zeros = zlib.compress(bytes(60000000), 9); jp = next(j for j in J if b'\xff\xc2' in j); i = jp.index(b'\xff\xc2'); huge = jp[:i + 5] + struct.pack('>HH', 3900, 16384) + jp[i + 9:]; base = J[0]; i = base.index(b'\xff\xc0'); hugeb = base[:i + 5] + struct.pack('>HH', 3900, 16384) + base[i + 9:]
    # few bytes that ask for much: large heads with little behind them, much more packed than the picture needs, scans without end, codes that begin anew all the time
    B = [head(w, h, d, t, l) + part(b'IDAT', z) + part(b'IEND', b'') for w, h in ((16384, 3906), (16385, 1), (0, 5), (2 ** 31 - 1, 2 ** 31 - 1), (8000, 8000), (1, 1)) for d, t in ((8, 2), (16, 6), (1, 0)) for l in (0, 1) for z in (zeros, zlib.compress(b''), zeros[:30000])]
    sos = jp[jp.rindex(b'\xff\xda'):-2]; B += [huge, hugeb, jp[:-2] + sos * 3000, huge[:-2] + sos * 3000, base[:-2] + base[2:] * 50, b'GIF89a' + struct.pack('<HH', 8000, 8000) + b'\0\0\0,' + struct.pack('<HHHH', 0, 0, 8000, 8000) + b'\0\2' + (b'\xff' + b'\x24' * 255) * 4000 + b'\0;', b'GIF89a' + struct.pack('<HH', 9000, 7000) + b'\0\0\0' + b'!\xfe\1a\0' * 100000, b'BM' + struct.pack('<IIIIiiHHIIiiII', 0, 0, 54, 40, 8000, 8000, 1, 24, 0, 0, 0, 0, 0, 0), b'P6 8000 8000 255 abc', b'P6' + b'#' * 100000, b'P6 ' + b'9' * 1000, b'\xff\xd8' + b'\xff' * 1000000, b'\xff\xd8' + b'\xff\xc4\0\x13\0' * 100000]
    j = saved(Image.new('RGB', (8000, 8000), (200, 30, 20)), 'JPEG', progressive=True); B += [j, j[:-2] + j[j.rindex(b'\xff\xda'):-2] * 1000]
    b = io.BytesIO(); q = zipfile.ZipFile(b, 'w', 8); q.writestr('bomb', bytes(600000000)); q.close(); bomb = b.getvalue(); W2 = [('f', 0, 0, d) for d in B] + [('z', 0, 0, bomb), ('z', 0, 0, b'PK\5\6' * 50000)]
    stopped = []; slow = []; told = {}; worst = 0
    def go(l):
        nonlocal worst
        a, why, t = once(l, 60 if len(l) > 1 else 20)
        if a is None or t > 5:
            if len(l) == 1:
                if a is None and why != 'too long': stopped.append((why[-120:], l[0][3][:12]))
                else: slow.append((round(t, 1), l[0][3][:24]))
                worst = max(worst, t)
            else: go(l[:len(l) // 2]); go(l[len(l) // 2:])
            return
        if len(l) == 1: worst = max(worst, t)
        for x in a: k = x[1:].decode(errors='replace') if x[:1] in b'-!' else 'read'; told[k] = told.get(k, 0) + 1
        if any(x[:1] == b'!' for x in a): stopped.append('the size that was told is another one')
    for i in range(0, len(W), 100): go(W[i:i + 100])
    tell('damaged files: none stops', stopped, len(W)); stopped = []; [go([w]) for w in W2]; tell('files that ask for much: none stops', stopped, len(W2)); tell('none takes more than 5 seconds', slow, len(W) + len(W2), f'the longest of the large ones {worst:.2f} s'); print('   what was said:', ', '.join(f'{k or "no archive"} {v}' for k, v in sorted(told.items(), key=lambda x: -x[1])))
def speed():
    P = [im.convert('RGB') for _, im in photos()]
    if not P: print('no photographs, so no speed was measured'); return
    c = Image.new('RGB', (4000, 3000)); x = y = i = 0
    while y < 3000:
        im = P[i % 6]; i += 1; c.paste(im, (x, y)); x += im.width
        if x >= 4000: x = 0; y += 300
    a = rgba(c); k = 4000 | 3000 << 16; b = ours(a); idle = once([('l', 0, 0, b)])[2]; T = {'nothing but the way in': idle}
    for name, w in (('write PNG', ('p', k, 0, b)), ('write JPEG 85', ('j', k, 85, b)), ('write JPEG 95', ('j', k, 95, b)), ('read PNG', ('f', 0, 0, saved(c, 'PNG'))), ('read JPEG', ('f', 0, 0, saved(c, 'JPEG', quality=85))), ('read progressive JPEG', ('f', 0, 0, saved(c, 'JPEG', quality=85, progressive=True)))): T[name] = once([w])[2] - (idle if w[0] in 'pj' else 0)
    print('speed, 12 megapixels of photographs:', ', '.join(f'{n} {t:.2f} s ({12 / t:.0f} MP/s)' for n, t in T.items()))
ALL = {'suite': suite, 'png': png, 'jpeg': jpeg, 'others': others, 'lost': lost, 'pack': pack, 'zip': zip_, 'fuzz': fuzz, 'speed': speed}
for p in A.parts or ALL:
    try: ALL[p]()
    except (zipfile.BadZipFile, Image.UnidentifiedImageError, OSError, zlib.error, struct.error) as e: tell(p + ': others cannot read what Macaw wrote', [repr(e)[:150]], 1)
shutil.rmtree(D); print(f'{bad} wrong'); sys.exit(bool(bad))
