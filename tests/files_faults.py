#!/usr/bin/env python3
"""Does tests/files.py notice? Puts one mistake at a time into copies of the kernels or of core/. usage: files_faults.py CANARY HUMBOLDT COMMAND [PNGSUITE]
COMMAND: from tools/make.sh, for mistakes that are not in the kernels. The kernels take most of a minute each time."""
import glob, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); T = HERE + '/../'; CAN, HUM, COM = map(os.path.abspath, sys.argv[1:4]); SUITE = ['--suite', sys.argv[4]] if len(sys.argv) > 4 else []
K, I, O, P, Z = 'kernels/5_files.txt', 'core/pixels_in.txt', 'core/pixels_out.txt', 'core/packing.txt', 'core/zip.txt'
# where, what, the right text, the wrong one, which part of the judges should see it
F = [(K, '16 bits are cut and not rounded', '    x += 32895\n    x = x >> 16\n    d[i] = x', '    x = x >> 16\n    d[i] = x', 'png'), (K, 'Paeth takes above where left is as near', 'a = a if x2 <= y2 else b', 'a = a if x2 < y2 else b', 'png'),
     (K, 'a wave is multiplied with 2600 and not 2446', 'a *= 2446\n    a -= p\n    a += q\n    d *= 12299\n    d -= p\n    d += r\n    p = b + c', 'a *= 2600\n    a -= p\n    a += q\n    d *= 12299\n    d -= p\n    d += r\n    p = b + c', 'jpeg'), (K, 'colours of JPEG are rounded down in the last column', '    x = y + b\n    x += 7\n', '    x = y + b\n', 'jpeg'),
     (K, 'a run of empty blocks is one too long', '    x -= 1\n    j2[4] = x\n  link good\n    return 0\n  link bad\n    return 2\n  link short\n    return 3\nfn mc_j_waves(', '    j2[4] = x\n  link good\n    return 0\n  link bad\n    return 2\n  link short\n    return 3\nfn mc_j_waves(', 'jpeg'),
     (K, 'what is clear keeps its colour in PNG', '    x = 0 if y == 0 else x\n    x = rotate x 24', '    x = rotate x 24', 'png'), (K, 'a repetition may be one byte too far', 'if x > 32768 -> none', 'if x > 32769 -> none', 'pack'), (K, 'GIF: a new code one byte too short', '    z[next + 4096] = k\n    l += 1\n', '    z[next + 4096] = k\n', 'others'),
     (I, 'the checksum of a part is not looked at', 'if not good and k & 0x20000000 == 0 { return _no(s, _SUM) }', '', 'suite'), (I, 'the size of a row of a pass is rounded down', 'w = (s[_W] - a[0] + a[2] - 1) / a[2]', 'w = (s[_W] - a[0]) / a[2]', 'png'), (I, 'the end of the file is not looked for', 'if n > len(b) - at - 12 { return _no(s, _ENDS) }', '', 'fuzz'),
     (I, 'a small file may ask for any number of rounds', 'if s[_WORK] > 1000000000 { return _no(s, _WORKS) }', '', 'fuzz'), (I, 'the turn of the camera is taken the other way', 'if k == 5 { data_[0] = w * (h - 1) data_[1] = -w data_[2] = 1 }', 'if k == 5 { data_[0] = w * h - 1 data_[1] = -w data_[2] = -1 }', 'jpeg'), (I, 'a profile is not told', 'v = v | _PROFILE', 'v = v', 'lost'),
     (O, 'the last row is not repeated below', 'if k >= size >> 32 { paste(o, 0, r[(i - 1) * n * 3 : i * n * 3]) continue }', 'if k >= size >> 32 { continue }', 'jpeg'), (O, 'divisors are one too small', '(1 << 32) / (v * 8) + 1', '(1 << 32) / (v * 8 + 1) + 1', 'jpeg'),
     (P, 'codes that are too long are only cut', 'while v > 1 << most {', 'while 0 {', 'pack'), (P, 'more bytes than promised are cut off in silence', 'if mc_unpack(z, b, o) != 0 or get8(z, 48) != n { return nil }', 'if mc_unpack(z, b, o) != 0 or get8(z, 48) < n { return nil }', 'pack'), (Z, 'the checksum of an entry is not looked at', 'if mc_crc_of(mc_crc_new(), d, 0) != get4(e, 16) { return nil }', '', 'zip'), (Z, 'the length of a name is one too large', 'set2(h, 26, len(name))', 'set2(h, 26, len(name) + 1)', 'zip')]
seen = 0; n = 0; ONLY = os.environ.get('ONLY', '')     # a part of the name of a mistake, to try one alone
# a judge that finds something wrong here anyway, or falls over, would seem to notice everything
r = subprocess.run([sys.executable, HERE + '/files.py', COM, '--fuzz', '600', '--quick', *SUITE, *[p for p in ('suite', 'png', 'jpeg', 'others', 'lost', 'pack', 'zip', 'fuzz') if SUITE or p != 'suite']], capture_output=True, text=True); assert r.returncode == 0, 'without a mistake: ' + r.stdout + r.stderr; print('without a mistake: nothing wrong', flush=True)
for f, name, a, b, what in F:
    if ONLY and ONLY not in name: continue
    if what == 'suite' and not SUITE: print('not tried   ', name, '(needs PngSuite)'); continue
    d = tempfile.mkdtemp(); [shutil.copytree(T + x, d + '/' + x) for x in ('kernels', 'core')]; t = open(d + '/' + f).read(); assert t.count(a) == 1, (name, t.count(a)); open(d + '/' + f, 'w').write(t.replace(a, b))
    c = COM
    if f == K: r = subprocess.run([CAN, 'make', d + '/' + K, '-o', d + '/m'], capture_output=True, text=True); assert not r.returncode, (name, r.stdout + r.stderr); c = d + '/h'; subprocess.run([CAN, 'humboldt', d + '/m', HUM, '-o', c], check=True, capture_output=True); os.chmod(c, 0o755)
    r = subprocess.run([sys.executable, HERE + '/files.py', c, '--core', d + '/core', '--fuzz', '600', '--quick', *SUITE, what], capture_output=True, text=True); n += 1; l = [x for x in r.stdout.split('\n') if ' wrong' in x and ', 0 wrong' not in x]; ok = len(l) > 1 and 'Traceback' not in r.stderr; seen += ok
    print('noticed     ' if ok else 'JUDGE FELL  ' if r.returncode else 'NOT NOTICED ', f'{name:55}', l[0].split('  ')[0] if ok else r.stderr.strip()[-150:], flush=True); shutil.rmtree(d)
print(seen, 'of', n, 'noticed'); sys.exit(seen != n)
