#!/usr/bin/env python3
"""Compares every generated rule file with the library file of the same name, byte for byte."""
import os, sys
gen, lib = sys.argv[1], sys.argv[2]
names = sorted(f for f in os.listdir(lib) if f.endswith('.md'))
same = 0
for f in names:
    a = open(os.path.join(lib, f), 'rb').read()
    p = os.path.join(gen, f)
    b = open(p, 'rb').read() if os.path.exists(p) else None
    if a == b: same += 1
    else:
        if b is None: print('  MISSING', f); continue
        k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        print('  DIFFERS %s at byte %d of %d/%d: library %r | generated %r' % (f, k, len(a), len(b), a[max(0,k-40):k+40], b[max(0,k-40):k+40]))
extra = sorted(set(os.listdir(gen)) - set(names))
print('files equal byte for byte: %d of %d | bytes compared: %d | files only in the generated folder: %s' % (same, len(names), sum(os.path.getsize(os.path.join(lib, f)) for f in names), extra))
sys.exit(0 if same == len(names) and not extra else 1)
