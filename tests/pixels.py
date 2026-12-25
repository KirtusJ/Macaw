#!/usr/bin/env python3
"""M1: are the points right? usage: pixels.py COMMAND [ROUNDS]. COMMAND is a humboldt with the functions of kernels/ (tools/make.sh).
Written from W3C Compositing and Blending 1, sections 5 and 10, with fractions, and not from the kernels. All 65,536 pairs of a colour and a ground for each way
that looks at one colour alone, both opaque; then random points with all kinds of opacity. The right answer is the exact one, rounded once to the nearest."""
import os, random, subprocess, sys, tempfile
from decimal import Decimal, getcontext
from fractions import Fraction as F
getcontext().prec = 40; C = os.path.abspath(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000; HERE = os.path.dirname(os.path.abspath(__file__)); D = tempfile.mkdtemp(); R = random.Random(7)
def run(what, d, s=b'', more=0):
    open(D + '/d', 'wb').write(d); open(D + '/s', 'wb').write(s); r = subprocess.run([C, 'run', HERE + '/vectors_.txt', '=' + what, D + '/d', D + '/s', '=' + str(more), '--allow', 'functions', '--steps', '100000000000', '--memory', '1000000000'], capture_output=True); assert not r.returncode, r.stderr.decode(); return r.stdout
half = lambda f: (2 * f.numerator + f.denominator) // (2 * f.denominator)       # to the nearest, and up in the middle
def soft(b, s):
    if 2 * s <= 1: return b - (1 - 2 * s) * b * (1 - b)
    d = ((16 * b - 12) * b + 4) * b if 4 * b <= 1 else F((Decimal(b.numerator) / Decimal(b.denominator)).sqrt()); return b + (2 * s - 1) * (d - b)
def hard(b, s): return b * 2 * s if 2 * s <= 1 else b + (2 * s - 1) - b * (2 * s - 1)
WAYS = {0: ('normal', lambda b, s: s), 1: ('multiply', lambda b, s: b * s), 2: ('screen', lambda b, s: b + s - b * s), 3: ('overlay', lambda b, s: hard(s, b)), 4: ('darken', min), 5: ('lighten', max),
        6: ('color-dodge', lambda b, s: F(0) if b == 0 else F(1) if s == 1 else min(F(1), b / (1 - s))), 7: ('color-burn', lambda b, s: F(1) if b == 1 else F(0) if s == 0 else 1 - min(F(1), (1 - b) / s)),
        8: ('hard-light', hard), 9: ('soft-light', soft), 10: ('difference', lambda b, s: abs(b - s)), 11: ('exclusion', lambda b, s: b + s - 2 * b * s), 16: ('plus', lambda b, s: min(F(1), b + s))}
lum = lambda c: F(3, 10) * c[0] + F(59, 100) * c[1] + F(11, 100) * c[2]; sat = lambda c: max(c) - min(c)
def clip(c):
    l, n, x = lum(c), min(c), max(c)
    if n < 0: c = [l + (i - l) * l / (l - n) for i in c]
    if x > 1: c = [l + (i - l) * (1 - l) / (x - l) for i in c]
    return c
def set_lum(c, l): d = l - lum(c); return clip([i + d for i in c])
def set_sat(c, s): n, x = min(c), max(c); return [(i - n) * s / (x - n) if x > n else F(0) for i in c]
JOINT = {12: ('hue', lambda b, s: set_lum(set_sat(s, sat(b)), lum(b))), 13: ('saturation', lambda b, s: set_lum(set_sat(b, sat(s)), lum(b))), 14: ('color', lambda b, s: set_lum(s, lum(b))), 15: ('luminosity', lambda b, s: set_lum(b, lum(s)))}
pack = lambda p: bytes(p[i] for i in (2, 1, 0, 3))
def over(d, s, mix):
    """points as red, green, blue, opacity"""
    ab, as_ = F(d[3], 255), F(s[3], 255); ao = as_ + ab * (1 - as_)
    if ao == 0: return None
    cb, cs = [F(i, 255) for i in d[:3]], [F(i, 255) for i in s[:3]]; m = mix(cb, cs); c = [(as_ * (1 - ab) * cs[i] + as_ * ab * m[i] + (1 - as_) * ab * cb[i]) / ao for i in range(3)]
    return tuple(half(i * 255) for i in c) + (half(ao * 255),)
bad = 0
def tell(name, wrong, n, note=''): global bad; bad += len(wrong); print(f'{name:34} {n:7} points, {len(wrong)} wrong {wrong[:3] if wrong else ""} {note}', flush=True)
got = lambda o, i: (o[4 * i + 2], o[4 * i + 1], o[4 * i], o[4 * i + 3])
for w, (name, f) in WAYS.items():                                 # each pair once: blue is the pair, green and red are others
    P = [(b, s) for b in range(256) for s in range(256)]; d = b''.join(bytes((b, 255 - b, s, 255)) for b, s in P); q = b''.join(bytes((s, b, 255 - s, 255)) for b, s in P); o = run('blend', d, q, w)
    T = {}; wrong = []
    for b in range(256):
        for s in range(256): T[b, s] = half(f(F(b, 255), F(s, 255)) * 255)
    for i, (b, s) in enumerate(P):
        want = (T[s, 255 - s], T[255 - b, b], T[b, s], 255)
        if got(o, i) != want: wrong.append(((b, s), got(o, i), want))
    tell(name + ', all pairs', wrong, len(P))
def points(n, opaque=False):
    E = (0, 1, 2, 127, 128, 254, 255); p = lambda: R.choice(E) if R.random() < .3 else R.randrange(256); return [(p(), p(), p(), 255 if opaque else p()) for _ in range(n)]
for w, (name, f) in {**{k: (n, lambda b, s, f=f: [f(x, y) for x, y in zip(b, s)]) for k, (n, f) in WAYS.items()}, **JOINT}.items():
    for opaque in ((0, 1) if w in JOINT else (0,)):
        d, s = points(N, opaque), points(N, opaque); o = run('blend', b''.join(map(pack, d)), b''.join(map(pack, s)), w); wrong = []
        for i, (x, y) in enumerate(zip(d, s)):
            want = over(x, y, f)
            if got(o, i)[3] != (want or (0,) * 4)[3] or want and want[3] and got(o, i) != want: wrong.append((x, y, got(o, i), want))
        # with opacity one step is allowed, and how often it happens is said
        near = [] if opaque else [x for x in wrong if max(abs(a - b) for a, b in zip(x[2], x[3])) <= 1 and x[2][3] == x[3][3]]; wrong = [x for x in wrong if x not in near]
        if len(near) * 1000 > N: wrong += near
        tell(name + (', opaque' if opaque else ', with opacity'), wrong, N, f'{len(near)} off by one step' if near else '')
# ---- The others
d, s = points(20 * N), points(20 * N); a, b = b''.join(map(pack, d)), b''.join(map(pack, s)); n = len(d); same = lambda b_, s_: s_
for i in range(0, n, 3): d[i] = d[i][:3] + (255,)
a = b''.join(map(pack, d)); o = run('over', a, b); tell('over', [(x, y, got(o, i), over(x, y, same)) for i, (x, y) in enumerate(zip(d, s)) if (lambda w: w and w[3] and got(o, i) != w)(over(x, y, same))], n)
o = run('atop', a, b); q = lambda x, y: tuple(half(F(y[3] * y[i] + (255 - y[3]) * x[i], 255)) for i in range(3)) + (x[3],); tell('atop', [(x, y, got(o, i), q(x, y)) for i, (x, y) in enumerate(zip(d, s)) if got(o, i) != q(x, y)], n)
o = run('out', a, b); q = lambda x, y: x[:3] + (half(F(x[3] * (255 - y[3]), 255)),); tell('out', [(x, y, got(o, i), q(x, y)) for i, (x, y) in enumerate(zip(d, s)) if got(o, i) != q(x, y)], n)
m = bytes(R.choice((0, 255, R.randrange(256))) for _ in range(n)); o = run('fade', a, m, 200); tell('fade', [(x, k, got(o, i)) for i, (x, k) in enumerate(zip(d, m)) if got(o, i) != x[:3] + (half(F(x[3] * k * 200, 65025)),)], n)
o = run('dim', a, b'', 77); tell('dim', [(x, got(o, i)) for i, x in enumerate(d) if got(o, i) != x[:3] + (half(F(x[3] * 77, 255)),)], n)
def mixed(x, y, k):
    w = x[3] * (255 - k) + y[3] * k
    return tuple(half(F(x[3] * (255 - k) * x[i] + y[3] * k * y[i], w)) for i in range(3)) + (half(F(w, 255)),) if w else None
o = run('mix', a, b + m); tell('mix', [(x, y, k, got(o, i), mixed(x, y, k)) for i, (x, y, k) in enumerate(zip(d, s, m)) if (lambda w: got(o, i)[3] != (w or (0,) * 4)[3] or w and w[3] and got(o, i) != w and x != y)(mixed(x, y, k))], n)
print(f'{bad} wrong'); sys.exit(bool(bad))
