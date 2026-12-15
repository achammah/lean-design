#!/usr/bin/env python3
"""Reads the values of DesignRules/Values.lean and the pairs declared apart in DesignRules/Facts.lean, computes the
list of conflicts by the rule of tools/valuelib.py (the same rule as Checks.lean), and prints it. With --write it
puts that list into Facts.conflictsToday. The kernel then proves that the list is exact. Run from the project folder."""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ruletext as R, valuelib
FACTS = os.path.join('DesignRules', 'Facts.lean')
vals = R.values_defined()
vt = io.open(os.path.join('DesignRules', 'Values.lean'), encoding='utf-8').read()
a = vt.index('def ValueId.all : List ValueId := ['); order = re.findall(r'\.(\w+)', vt[a + 34:vt.index('\n]', a)])
missing = [i for i in order if i not in vals] + [i for i in vals if i not in order]
if missing or len(order) != len(set(order)): sys.exit('the list ValueId.all and the definitions differ: %s' % missing[:8])
values = [dict(vals[i], refines=vals[i]['refines'] or None) for i in order]
for v in values:
    if not v['refines']: v.pop('refines')
ft = io.open(FACTS, encoding='utf-8').read()
def block(name):
    m = re.search(r'def %s : List \(ValueId × ValueId\) := \[(.*?)\n\]' % name, ft, re.S)
    return m, re.findall(r'\(\.(\w+), \.(\w+)\)', m.group(1))
ma, apart = block('apartToday'); mc, stated = block('conflictsToday')
byid = {v['id']: v for v in values}
for x, y in apart:
    if x not in byid or y not in byid: sys.exit('apartToday names a value that does not exist: %s | %s' % (x, y))
conf = valuelib.conflicts(values, apart)
for c in conf: print('conflict: %s (%s %s %s) against %s (%s %s %s)' % (c[0], byid[c[0]]['rel'], byid[c[0]]['forms'], byid[c[0]]['scope'], c[1], byid[c[1]]['rel'], byid[c[1]]['forms'], byid[c[1]]['scope']))
same = conf == [tuple(x) for x in stated]
if '--write' in sys.argv and not same:
    new = 'def conflictsToday : List (ValueId × ValueId) := [\n' + ',\n'.join('  (.%s, .%s)' % c for c in conf) + '\n]'
    ft = ft[:mc.start()] + new + ft[mc.end():]; io.open(FACTS, 'w', encoding='utf-8').write(ft)
print('RESULT: values %d | declared apart %d | conflicts %d | Facts.conflictsToday %s' % (len(values), len(apart), len(conf), 'holds this list' if same else ('written' if '--write' in sys.argv else 'DIFFERS: run with --write')))
