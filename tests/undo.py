# undo.py HUMBOLDT [ROUNDS] [SEED]: random commands, and then: is the picture the same back and forward, and are its parts the same as the whole?
# HUMBOLDT is the command that tools/make.sh made. A plain list of commands with random numbers, some of them wrong on purpose
import os, random, shutil, struct, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); top = os.path.dirname(here); tmp = os.path.join(top, 'build', 't')
CORE = 'base doc show adjust tools paint path letters filter mend move do act packing pixels_in pixels_out zip file'.split()
def ready():
    os.makedirs(tmp, exist_ok=True)
    fs = [open(os.path.join(top, 'fonts', f), 'rb').read() for f in ('IBMPlexSans-Regular.ttf', 'IBMPlexSans-SemiBold.ttf', 'IBMPlexMono-Regular.ttf', 'IBMPlexSerif-Medium.ttf')]
    open(os.path.join(tmp, 'fonts.bin'), 'wb').write(b''.join(struct.pack('<I', len(f)) for f in fs) + bytes(4) + b''.join(fs))
def made(humboldt, program):
    """The core, what it needs from outside, and the program, in one text (tools/gather.txt) and then in one checked file"""
    t = open(os.path.join(top, 'tests', program)).read(); more = [w + '.txt' for w in ('here_not', 'here_is') if w in t.split('\n')[0:9][[l.startswith('use') for l in t.split('\n')[0:9]].index(True)]]
    names = ','.join([f'core/{c}.txt' for c in CORE] + ['tests/' + w for w in more] + ['tests/' + program]); one = os.path.join(tmp, 'one_' + program)
    for w in (['run', 'tools/gather.txt', '=' + names, '--read', '.', '--steps', '100000000000', '--output', one], ['make', one, one[:-4] + '.hb']):
        r = subprocess.run([humboldt] + w, cwd=top, capture_output=True, text=True)
        if r.returncode: sys.exit(r.stdout[-600:] + r.stderr[-600:])
    return one[:-4] + '.hb'
MADE = {}
def run(humboldt, program, lines, out='/dev/null', more=()):
    f = os.path.join(tmp, 'lines.mac'); open(f, 'w').write(lines)
    if program not in MADE: MADE[program] = made(humboldt, program)
    return subprocess.run([humboldt, 'run', MADE[program], f, os.path.join(tmp, 'fonts.bin'), '--allow', 'functions', '--allow', 'log', '--memory', '1500000000', '--steps', '1000000000000', '--output', out, *more], capture_output=True, text=True)
R = random.Random()
W = H = 100
def n(a, b): return str(R.randint(min(a, b), max(a, b)))
def x(): return n(-W // 4, W + W // 4)
def y(): return n(-H // 4, H + H // 4)
def c(): return R.choice(['red', 'gold', 'navy', 'ivory', '#%06x' % R.getrandbits(24), '#%08x' % R.getrandbits(32), 'none'])
def pts(a, b): return ' '.join(f'{x()} {y()}' for _ in range(R.randint(a, b)))
ways = 'normal multiply screen overlay darken lighten dodge burn hard soft difference exclusion hue saturation color luminosity plus'.split()
def adj(): return R.choice([lambda: 'invert', lambda: 'grey', lambda: f'light {n(-100,100)} {n(-100,100)}', lambda: f'hue {n(-400,400)} {n(-100,100)} {n(-100,100)}', lambda: f'levels {n(0,120)} {n(130,255)} 0.{n(10,99)} {n(0,255)} {n(0,255)} {R.choice(["all","red","green","blue"])}',
    lambda: f'curve {n(1,100)} {n(0,255)} {n(101,200)} {n(0,255)}', lambda: f'steps {n(2,9)}', lambda: f'border {n(0,255)}', lambda: f'tone {c()} {c()}', lambda: f'warm {n(-100,100)} {n(-100,100)}'])()
def tail(): return R.choice(['', c(), f'{c()} edge {c()} {n(1,20)}', f'only wide {n(1,30)}'])
C = [
 (6, lambda: f'stroke {c()} {pts(1, 6)}'), (4, lambda: f'erase {pts(1, 5)}'), (2, lambda: f'clone {x()} {y()} {pts(1, 4)}'),
 (2, lambda: f'fill {c()}'), (1, lambda: 'clear'), (3, lambda: f'bucket {x()} {y()} {c()}'), (2, lambda: f'ramp {x()} {y()} {x()} {y()} {R.choice(["straight","round","mirrored"])} {R.choice(["stay","again","back"])} {c()} {c()}'),
 (3, lambda: f'box {x()} {y()} {n(1,W)} {n(1,H)} {n(0,30)} {tail()}'), (3, lambda: f'oval {x()} {y()} {n(1,W)} {n(1,H)} {tail()}'), (2, lambda: f'shape {x()} {y()} {n(2,80)} {n(3,9)} {n(10,100)} {n(0,360)} {tail()}'),
 (2, lambda: f'line {pts(2,5)} wide {n(1,20)}'), (2, lambda: f'smooth {pts(2,6)} {c()} wide {n(1,20)}'),
 (2, lambda: f'text {x()} {y()} "Rod {n(1,99)}" {n(8,60)} {c()} {R.choice(["sans","bold","mono","serif"])} turn {n(0,360)}'), (2, lambda: f'words "{n(0,9999)}" {n(8,50)}'),
 (4, lambda: f'move {n(-40,40)} {n(-40,40)}'), (3, lambda: f'turn {n(-180,180)}'), (2, lambda: f'stretch {n(30,180)} {n(-150,150)}'), (1, lambda: f'mirror {R.choice(["across","down"])} {R.choice(["","all"])}'), (1, lambda: f'turn {R.choice([90,180,270])} all'),
 (1, lambda: f'crop {n(0,W//3)} {n(0,H//3)} {n(W//2,W)} {n(H//2,H)}'), (1, lambda: 'crop'), (1, lambda: f'frame {n(20,2*W)} {n(20,2*H)} {R.choice(["","left","right top","bottom"])}'), (1, lambda: f'size {n(20,2*W)} {n(20,2*H)}'), (1, lambda: f'size {n(50,150)}%'),
 (2, lambda: f'blur {n(0,12)}.{n(0,9)}'), (1, lambda: f'sharpen {n(1,5)} {n(10,300)}'), (1, lambda: f'grain {n(1,50)}'), (1, lambda: f'squares {n(1,30)}'), (1, lambda: R.choice(['edges','raised','drawn','soften'])), (1, lambda: f'shadow {n(-9,9)} {n(-9,9)} {n(0,9)} {c()}'), (1, lambda: f'outline {n(1,9)} {c()}'),
 (4, adj), (4, lambda: 'adjust ' + adj()),
 (3, lambda: f'opacity {n(0,100)}'), (3, lambda: 'way ' + R.choice(ways)),
 (5, lambda: 'layer new'), (3, lambda: f'layer pick {n(1,12)}'), (8, lambda: 'layer ' + R.choice('copy cut delete up down top bottom show hide hold free lock unlock firm loose merge flatten mask unmask points'.split())), (1, lambda: 'layer name N' + n(1, 99)),
 (7, lambda: R.choice([f'select box {x()} {y()} {n(1,W)} {n(1,H)}', f'select oval {x()} {y()} {n(1,W)} {n(1,H)}', f'select like {x()} {y()} {n(0,80)}', 'select layer']) + R.choice(['', ' add', ' less', ' both'])), (5, lambda: 'select ' + R.choice(['none', 'none', 'invert', f'grow {n(1,9)}', f'shrink {n(1,9)}', f'soft {n(1,9)}'])),
 (3, lambda: f'set {R.choice(["hard","opacity","flow","round","angle","near"])} {n(0,100)} {R.choice(["square","all","soft","ends","build"])} {R.choice(["on","off"])} way {R.choice(ways)}'), (2, lambda: f'brush {n(1,40)}'), (1, lambda: f'colour {c()}'),
 (2, lambda: f'undo {n(1,4)}'), (1, lambda: f'redo {n(1,3)}'),
 (1, lambda: R.choice(['nonsense', 'box', 'blur', 'text 1 2', 'path "M 1"', 'path "L 3 4"', 'layer pick 99', 'layer', 'select', 'ramp 1 1', 'turn 45 all', 'colour zz', 'size 0 0', 'size 99999 2', 'crop 900 900 5 5', 'way sideways', 'curve 9 9 3 3', 'stroke 1 1 x', 'move', 'words', 'steps 1', 'tone red', 'open x', 'layer delete now', 'opacity', 'frame 0 0'])),
]
bag = [f for k, f in C for _ in range(k)]
def script(k):
    global W, H
    W, H = R.randint(1, 260), R.randint(1, 260)
    return '\n'.join([f'new {W} {H} {c()}'] + [R.choice(bag)() for _ in range(k)])
if __name__ == '__main__':
    ready(); bad = 0; rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 20; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    for s in range(seed, seed + rounds):
        R.seed(s); t = script(R.choice([10, 60, 200]));
        # every third one with little memory: then the oldest steps are given up, and what is left has to be right all the same
        if s % 3 == 0: t = f'# memory {R.randint(4 * W * H * 6 // 1024 + 40, 4 * W * H * 40 // 1024 + 100)} {R.randint(100, 2000)}\n' + t
        r = run(sys.argv[1], 'back.txt', t)
        lines = [l for l in (r.stdout + r.stderr).split('\n') if l]
        wrong = [l for l in lines if 'done,' not in l]
        if wrong or r.returncode or not lines: bad += 1; open(os.path.join(tmp, f'bad{s}.mac'), 'w').write(t); print('WRONG', s, W, H, r.returncode, *[w[:200] for w in wrong[:4] or ['no answer']], sep='\n   ')
        else: print(s, f'{W} x {H}:', lines[-1], flush=True)
    print(f'{bad} of {rounds} went wrong'); sys.exit(bad > 0)
