#!/usr/bin/env python3
"""Is what is painted where the words say? undo.py compares Macaw with itself and cannot tell. usage: places.py HUMBOLDT, a humboldt with the functions of kernels/ (tools/make.sh)
A brush of 20 points goes from one place to another. Each point that is no farther than 8 from that line has to change, and none that is farther than 12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import undo
W, H = 1200, 700
def picture(lines):
    out = os.path.join(undo.tmp, 'places.raw'); r = undo.run(sys.argv[1], 'lines.txt', '\n'.join(lines) + '\n', out); said = r.stdout + r.stderr
    assert not r.returncode, said; b = open(out, 'rb').read(); i = b.index(10) + 1; assert len(b) == i + W * H * 4; return b[i:], said.strip()
def judge(start, line, a, z):
    was, _ = picture(start); now, said = picture(start + [line]); bad = 0; dx, dy = z[0] - a[0], z[1] - a[1]; n = dx * dx + dy * dy
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            t = min(max(((x + .5 - a[0]) * dx + (y + .5 - a[1]) * dy) / n, 0), 1); d = ((x + .5 - a[0] - t * dx) ** 2 + (y + .5 - a[1] - t * dy) ** 2) ** .5; i = (y * W + x) * 4
            if 8 < d < 12: continue
            bad += (was[i:i + 4] != now[i:i + 4]) != (d <= 8)
    print('ok   ' if not bad and not said else 'WRONG', line, '' if not bad else f'{bad} of {W * H // 4} points', said); return bool(bad or said)
if __name__ == '__main__':
    undo.ready(); wrong = 0; ground = [f'new {W} {H} navy', 'brush 20 100']
    for x in (90, 99.5, 100, 300, 300.5, 999):
        a, z = (x, 300), (500, 200); p = f'{a[0]} {a[1]} {z[0]} {z[1]}'
        wrong += judge(ground, 'erase ' + p, a, z) + judge(ground + ['colour red'], 'stroke ' + p, a, z) + judge(ground, 'stroke #ff0000 ' + p, a, z)
    # the stamp takes its points from an area of another colour, large enough for the whole line
    for x in (83, 100, 640):
        wrong += judge(ground + ['box 0 400 1200 300 gold'], f'clone {x} 550 150 100 400 130', (150, 100), (400, 130))
    print(wrong, 'wrong'); sys.exit(wrong > 0)
