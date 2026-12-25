#!/usr/bin/env python3
"""M1, second part: brushes, tables, blurs, turning. usage: filters.py COMMAND. Written with numpy and fractions from what the thing is, not from the kernels.
Where the exact answer is defined it has to be met. Where it is rounded on the way, the largest difference allowed is said beside it."""
import colorsys, os, subprocess, sys, tempfile
from fractions import Fraction as F
import numpy as np
C = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); D = tempfile.mkdtemp(); R = np.random.default_rng(3); bad = 0
def call(what, how, d, s=b'', more=b''):
    if isinstance(more, int): more = str(more).encode()
    for n, x in (('d', d), ('s', s), ('m', more)): open(f'{D}/{n}', 'wb').write(x.tobytes() if isinstance(x, np.ndarray) else x)
    r = subprocess.run([C, 'run', HERE + '/call_.txt', f'={what} {how}', D + '/d', D + '/s', D + '/m', '--allow', 'functions', '--steps', '100000000000', '--memory', '1000000000'], capture_output=True)
    assert not r.returncode, (what, r.stderr.decode())
    return r.stdout
def tell(name, wrong, n, note=''):
    global bad; bad += bool(wrong); print(f'{name:46} {n:8} points, {wrong} wrong {note}', flush=True)
def close(name, got, want, off=0):
    d = np.abs(np.asarray(got).astype(np.int64) - np.asarray(want).astype(np.int64)); tell(name, int((d > off).sum()), d.size, f'(at most {off} off allowed, {d.max()} seen)')
u8 = lambda b, *sh: np.frombuffer(b, 'u1').reshape(*sh)
def pic(h, w, opaque=False): return np.dstack([R.integers(0, 256, (h, w, 3)), np.full((h, w), 255) if opaque else R.choice([0, 255, 1, 128, 77, 254], (h, w))]).astype('u1')
I = lambda *v: np.array(v, 'i8')

# ---- Tables
p = pic(50, 200); there = p[..., 3] > 0
t = R.integers(0, 256, 768).astype('u1'); w = p.copy()
for c in range(3): w[..., c] = t[c * 256 + p[..., c].astype(int)]
close('table', u8(call('mc_table', 'dt', p, b'', t), 50, 200, 4), w)
light = (p[..., 2].astype(int) * 30 + p[..., 1].astype(int) * 59 + p[..., 0].astype(int) * 11 + 50) // 100
t = R.integers(0, 2**24, 256).astype('u4'); w = p.copy(); w[..., :3] = t.view('u1').reshape(256, 4)[light][..., :3]
close('toned', u8(call('mc_toned', 'dt', p, b'', t), 50, 200, 4), w)
close('count', np.frombuffer(call('mc_count', 'ds', bytes(4096), p), 'u4'), np.concatenate([np.bincount(x[there], minlength=256) for x in (light, p[..., 0], p[..., 1], p[..., 2])]))

# ---- Selections
a, b = R.integers(0, 256, (2, 5000)).astype('u1')
WAYS = (np.maximum, lambda a, b: np.minimum(a, 255 - b), np.minimum, lambda a, b: (2 * a.astype(int) * b + 255) // 510, lambda a, b: b, lambda a, b: 255 - b)
for i, f in enumerate(WAYS): close(f'select {i}', u8(call('mc_select', 'ds0', a, b, i), -1), f(a, b))
close('ink', u8(call('mc_ink', 'ds0', bytes(20000), a, 0x80102030), -1, 4), np.stack([np.full(5000, 0x30), np.full(5000, 0x20), np.full(5000, 0x10), (2 * a.astype(int) * 128 + 255) // 510], 1))
close('alpha', u8(call('mc_alpha', 'ds', bytes(10000), p), -1), p[..., 3].ravel())
for soft in (0, 1):
    col = np.array([100, 120, 140, 255]); far = 20; q = pic(100, 100); q[:50, :, :3] = np.clip(col[:3] + R.integers(-40, 41, (50, 100, 3)), 0, 255); q[:50, :, 3] = 255; m = np.abs(q.astype(int) - col).max(-1)
    w = np.where(m <= far, 255, np.where(2 * m >= 3 * far, 0, np.minimum(255, (3 * far - 2 * m) * 255 // far)) if soft else 0)
    close('alike' + ', softly' * soft, u8(call('mc_alike', 'ds0', bytes(10000), q, 0xff000000 | 140 << 16 | 120 << 8 | 100 | far << 32 | soft << 40), 100, 100), w)
acc = R.integers(-40000, 40000, 3000).astype('i4'); s = np.abs(np.cumsum(acc.astype(np.int64)))
for how, x in ((0, np.minimum(s, 65536)), (1, np.where(s % 131072 > 65536, 131072 - s % 131072, s % 131072))):
    close(f'filled {how}', u8(call('mc_filled', 'dw0', bytes(3000), acc, how), -1), (2 * x * 255 + 65536) // 131072)

# ---- Blurs
q = pic(1, 700); wd = call('mc_wide', 'ds', bytes(700 * 8), q); x = np.dstack([q[..., :3].astype(int) * q[..., 3:].astype(int), q[..., 3].astype(int) * 255]).reshape(700, 4)
close('wide', np.frombuffer(wd, 'u2').reshape(700, 4), x)
w = q[0].copy(); w[w[:, 3] == 0] = 0; close('wide and narrow again', u8(call('mc_narrow', 'ds', bytes(2800), wd), 700, 4), w)
for r in (0, 1, 3, 20, 127, 900):
    e = np.pad(x, ((r, r), (0, 0)), 'edge'); c = np.vstack([np.zeros((1, 4), int), np.cumsum(e, 0)]); s = c[2 * r + 1:] - c[:-2 * r - 1]
    close(f'box {r}', np.frombuffer(call('mc_box', 'ds0', bytes(5600), wd, r), 'u2').reshape(700, 4), (2 * s + 2 * r + 1) // (2 * (2 * r + 1)), 1 if r > 127 else 0)
ks = [5000, 4000, 3000, 2500, 2000, 1384]; ks[0] = 32768 - 2 * sum(ks[1:]); e = np.pad(x, ((5, 5), (0, 0)), 'edge'); s = sum(ks[abs(i)] * e[5 + i:705 + i] for i in range(-5, 6))
close('weighted', np.frombuffer(call('mc_weighted', 'dst', bytes(5600), wd, np.array([5] + ks + [0] * 25, 'u4')), 'u2').reshape(700, 4), (s + 16384) >> 15)
m = R.integers(0, 2**63, (37, 61)).astype('u8'); g = np.frombuffer(call('mc_turned', 'ds0', bytes(37 * 61 * 8), m, 61 | 37 << 32), 'u8').reshape(61, 37); tell('turned', int((g != m.T).sum()), m.size)
q, b = pic(20, 100), pic(20, 100); d = q[..., :3].astype(int) - b[..., :3]; w = q.copy(); w[..., :3] = np.clip(q[..., :3] + np.sign(d) * np.where(np.abs(d) >= 3, (np.abs(d) * 150 + 50) // 100, 0), 0, 255)
close('sharper', u8(call('mc_sharper', 'ds0', q, b, 150 | 3 << 32), 20, 100, 4), w)

# ---- Turning and making smaller
q = pic(40, 50); im = q.astype(int)
def at(x, y): return im[y, x] if 0 <= x < 50 and 0 <= y < 40 else np.zeros(4, int)
half = lambda f: (2 * f.numerator + f.denominator) // (2 * f.denominator)
def mixed(l):
    al = sum(F(w) * int(c[3]) for w, c in l); tot = sum(F(w) for w, c in l)
    return [half(sum(F(w) * int(c[3]) * int(c[i]) for w, c in l) / al) for i in range(3)] + [half(al / tot)] if al else [0] * 4
for mode in (0, 1):
    n = 80; u, v, du, dv = -200000, 90000, 45001, 23456; w = []
    for i in range(n):
        x, y = u + i * du, v + i * dv
        if mode == 0: w.append(at(x >> 16, y >> 16)); continue
        x -= 32768; y -= 32768; a, b = F(x & 65535, 65536), F(y & 65535, 65536); X, Y = x >> 16, y >> 16
        w.append(mixed([((1 - a) * (1 - b), at(X, Y)), (a * (1 - b), at(X + 1, Y)), ((1 - a) * b, at(X, Y + 1)), (a * b, at(X + 1, Y + 1))]))
    close('moved, ' + ('the nearest', 'between four')[mode], u8(call('mc_moved', 'dst', bytes(n * 4), q, I(50, 40, u, v, du, dv, mode, 0)), n, 4), np.array(w), mode)
# many points become one by their light: IEC 61966-2-1 in Python's own numbers. One step is allowed where the exact value lies within a thousandth of a border
def lin(c): c /= 255; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def num(x): return 255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)
def lighted(l):
    al = sum(w * int(c[3]) for w, c in l); tot = sum(w for w, c in l)
    return [int(num(sum(w * int(c[3]) * lin(int(c[i])) for w, c in l) / al) + .5) for i in range(3)] + [half(F(al, tot))] if al else [0] * 4
w = []
for i in range(17):
    x0, x1 = 130 + i * 740, 130 + (i + 1) * 740; l = []
    for X in range(50):
        for Y in range(40):
            k = max(0, min(x1, X * 256 + 256) - max(x0, X * 256)) * max(0, min(2000, Y * 256 + 256) - max(700, Y * 256))
            if k: l.append((k, im[Y, X]))
    w.append(lighted(l))
close('smaller, in light', u8(call('mc_smaller', 'dst', bytes(17 * 4), q, np.array([50, 40, 700, 2000, 130, 740, 0, 0], 'u8')), 17, 4), np.array(w))

# black and white lines, one point each, are half of the light: 188 and not 128. One very large picture into one point
g = np.zeros((64, 64, 4), 'u1'); g[..., 3] = 255; g[:, ::2, :3] = 255; close('lines become 188', u8(call('mc_smaller', 'dst', bytes(32 * 4), g, np.array([64, 64, 0, 512, 0, 512, 0, 0], 'u8')), 32, 4), np.array([[188, 188, 188, 255]] * 32))
g = np.zeros((1000, 2000, 4), 'u1'); g[..., 3] = 255; g[::2, :, 1] = 255; close('two million points become one', u8(call('mc_smaller', 'dst', bytes(4), g, np.array([2000, 1000, 0, 256000, 0, 512000, 0, 0], 'u8')), 1, 4), np.array([[0, 188, 0, 255]]))
g = np.zeros((1, 256, 4), 'u1'); g[..., 3] = 255; g[0, :, :3] = np.arange(256)[:, None]; close('each number comes back from light', u8(call('mc_smaller', 'dst', bytes(1024), g, np.array([256, 1, 0, 256, 0, 256, 0, 0], 'u8')), 256, 4), g[0])

# ---- Colours
q = pic(40, 100, True); q[:5, :, :] = q[:5, :, :1]; q[..., 3] = 255
for hue, sat, lit in ((0, 100, 100), (256, 100, 100), (700, 100, 100), (1535, 100, 100), (0, 0, 100), (0, 50, 100), (0, 180, 100), (0, 100, 140), (0, 100, 60), (300, 130, 90)):
    w = q.copy()
    for y in range(40):
        for x in range(100):
            b_, g_, r_ = (int(k) / 255 for k in q[y, x, :3]); h, l, s = colorsys.rgb_to_hls(r_, g_, b_); c = colorsys.hls_to_rgb((h + hue / 1536) % 1, l, s)
            c = [min(1, max(0, l + (k - l) * sat / 100)) for k in c]; c = [k + (1 - k) * (lit - 100) / 100 if lit > 100 else k * lit / 100 for k in c]; w[y, x, :3] = [round(k * 255) for k in c[::-1]]
    close(f'hue {hue} saturation {sat} light {lit}', u8(call('mc_hsl', 'd0', q, b'', hue | sat << 16 | lit << 32), 40, 100, 4), w, 0 if (hue, sat, lit) == (0, 100, 100) else 2)

# ---- Neighbours
q = pic(30, 40); K = np.array([[-1, -2, -1], [-2, 14, 0], [1, 2, -3]]); y = 7; e = np.pad(q[..., :3].astype(int), ((1, 1), (1, 1), (0, 0)), 'edge'); s = sum(K[j, i] * e[y + j, i:i + 40] for j in range(3) for i in range(3))
w = q[y].copy(); w[:, :3] = np.clip(np.sign(s) * ((np.abs(s) + 4) // 8) + 20, 0, 255)
close('felt', u8(call('mc_felt', 'dst', q[y], q, I(40, 30, y, 1, 8, 20, 0, 0, *K.ravel(), *[0] * 23)), 40, 4), w)

# ---- A touch of a brush, against how much of each point a disc really covers, found by looking at 256 places in it
W = 60
def dab(cx, cy, r, soft, k=65535, build=0, s=None): return np.frombuffer(call('mc_dab', 'dt', bytes(W * W * 2) if s is None else s, b'', I(W, 0, W, W, int((.5 - cx) * 65536), int((.5 - cy) * 65536), 65536, 0, 0, 65536, int(r * 65536), int(max(1, soft) * 65536), k, build, 0, 0)), 'u2').reshape(W, W)
for r in (.5, 1, 2.3, 7.5, 20):
    cx, cy = 30.3, 29.6; o = (np.arange(16) + .5) / 16; X, Y = np.meshgrid((np.arange(W)[:, None] + o).ravel() - cx, (np.arange(W)[:, None] + o).ravel() - cy); true = (X * X + Y * Y <= r * r).reshape(W, 16, W, 16).mean((1, 3)); g = dab(cx, cy, r, 1) / 65535
    most = np.abs(g - true).max(); tell(f'disc {r}', int(most > (.16 if r <= .5 else .08)), W * W, f'(largest difference of one point {most:.3f}, area {g.sum():.2f} for {np.pi * r * r:.2f})')
s = dab(30.3, 29.6, 12, 1); close('twice the same, only the strongest counts', dab(30.3, 29.6, 12, 1, s=s), s)
h = dab(30, 30, 15, 15).astype(int); tell('a soft one falls from the middle on', int((np.diff(h[30, 30:46]) > 0).sum()) + int(h[29, 29] < 64000), 16)
x = np.zeros((W, W), 'u2')
for _ in range(400): x = dab(30, 30, 10, 1, 700, 1, s=x)
tell('400 weak touches come to the top', int(x[30, 30] < 64000), 1, f'({x[30, 30]} of 65535)')
e = np.frombuffer(call('mc_dab', 'dt', bytes(W * W * 2), b'', I(W, 0, W, W, -30 * 65536, -30 * 65536, 32768, 0, 0, 131072, 10 * 65536, 65536, 65535, 0, 0, 0)), 'u2').reshape(W, W); wide, high = (e[30] > 32768).sum(), (e[:, 30] > 32768).sum(); tell('stretched', int(not (38 <= wide <= 42 and 9 <= high <= 12)), 1, f'({wide} by {high}, meant 40 by 10)')

# ---- Gradients
stops = np.array([[i, 255 - i, 128, 255] for i in range(256)], 'u1'); n = np.arange(1000)
g = u8(call('mc_gradient', 'dst', bytes(4000), stops, I(0, -6553 << 16, 100 << 16, 0, 0, 0, 7, 0)), 1000, 4).astype(int); pos = np.clip((-6553 + n * 100) / 65536, 0, 65535 / 65536) * 255; close('gradient, straight', g[:, 0], pos.round(), 1); tell('its rounding is fair', int(abs((g[:, 0] - pos).mean()) > .06), 1000, f'({(g[:, 0] - pos).mean():.3f})')
g = u8(call('mc_gradient', 'dst', bytes(4000), stops, I(1, -65536 << 16, 131 << 16, 30000 << 16, 0, 0, 7, 0)), 1000, 4).astype(int); pos = np.clip(np.hypot(-65536 + n * 131, 30000) / 65536, 0, 65535 / 65536) * 255; close('gradient, round', g[:, 0], pos.round(), 1)

# ---- Grain and squares
q = np.full((100, 100, 4), 128, 'u1'); q[..., 3] = 200; G = np.array([u8(call('mc_grain', 'dt', q[y], b'', np.array([0, y, 5, 40, 0, 0, 0, 0], 'u4')), 100, 4).astype(int) for y in range(100)]); d = G[..., :3] - 128
tell('grain is even, and as strong as said', int(abs(d.mean()) > 1 or d.max() > 40 or d.min() < -40 or not 14 < d.std() < 18 or (G[..., 3] != 200).any()), 10000, f'(middle {d.mean():.2f}, spread {d.std():.1f}, {d.min()} to {d.max()})')
c = np.corrcoef(d[:, :-1, 0].ravel(), d[:, 1:, 0].ravel())[0, 1]; tell('neighbours do not know of each other', int(abs(c) > .04), 9900, f'({c:.3f})')
q = pic(1, 200)[0]; x = 5 + np.arange(200); dark = ((x ^ 9) >> 3) & 1; back = np.where(dark[:, None] == 1, [0xcc] * 3, [0xff] * 3); al = q[:, 3:].astype(int); w = np.hstack([(2 * (q[:, :3] * al + back * (255 - al)) + 255) // 510, np.full((200, 1), 255)])
close('squares behind it', u8(call('mc_checker', 'dt', q, b'', np.array([5, 9, 0xcccccc, 0xffffff], 'u4')), 200, 4), w)
print(bad, 'judgements wrong'); sys.exit(bool(bad))
