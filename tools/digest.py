#!/usr/bin/env python3
"""Writes rules/DIGEST.md: for each rule, its name, its rule sentence and its THRESHOLD rung.
Usage: python3 tools/digest.py   (run from the repository root)"""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / 'rules'
skip = {'DIGEST.md', 'DESIGN-PRINCIPLES.md', 'COMPLETENESS.md', 'CROPS.md'}
out = ['# Rule digest', '',
       'One entry per rule: its name, its rule in short, and its THRESHOLD (the floor a page must reach).',
       'Read the entries of the files your screen matches. Open the full rule in its file when a threshold is unclear, or when the page fails it.', '']
count = 0
for f in sorted(root.glob('*.md')):
    if f.name in skip: continue
    text = f.read_text()
    blocks = re.split(r'(?m)^### ', text)[1:]
    if not blocks: continue
    out += ['## ' + f.name, '']
    for b in blocks:
        head = b.splitlines()[0].strip()
        rule = re.search(r'\*\*Rule\.\*\*\s*(.+)', b)
        thr = re.search(r'THRESHOLD:?\*\*:?\s*(.+)', b)
        rule_s = re.split(r'(?<=[.;])\s', rule.group(1).strip())[0] if rule else ''
        thr_s = re.sub(r'\s*\*\(source:.*', '', thr.group(1).strip()) if thr else ''
        thr_s = re.sub(r'\s*`\[derived.*', '', thr_s)
        out.append('- **' + head + '.** ' + rule_s + (' THRESHOLD: ' + thr_s if thr_s else ''))
        count += 1
    out.append('')
(root / 'DIGEST.md').write_text('\n'.join(out))
print(count, 'rules')
