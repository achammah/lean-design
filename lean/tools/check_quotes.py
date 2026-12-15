#!/usr/bin/env python3
"""Scan rules/*.md and lean/**/*.lean for any run of 9 or more words between quote marks.
Usage: python3 -I tools/check_quotes.py   (run from the lean folder)"""
import re, sys, pathlib

MIN = 9
HERE = pathlib.Path(__file__).resolve().parent.parent  # the lean folder
ROOT = HERE.parent
LEAN_STR = re.compile(r'"((?:[^"\\]|\\.)*)"')
PAIRS = [
    re.compile(r'"([^"]*)"'),
    re.compile(r'“([^”]*)”'),
    re.compile(r'(?<![\w])‘([^’]*)’'),
    re.compile(r"(?<![\w'])'([^']*)'(?![\w])"),
]

def words(s):
    return len([w for w in s.split() if re.search(r'\w', w)])

def runs_in_text(text):
    out = []
    for rx in PAIRS:
        for m in rx.finditer(text):
            if words(m.group(1)) >= MIN:
                out.append(m.group(1))
    return out

def scan_lean(path):
    """Quotes can run on from one string piece of a source line into the next, so the pieces of a
    line are joined (a number or link between two pieces counts as one word) before the marks are paired."""
    hits = []
    for n, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
        joined = ' # '.join(m.group(1).replace('\\"', '"') for m in LEAN_STR.finditer(line))
        for r in runs_in_text(joined):
            hits.append((n, r))
    return hits

def scan_md(path):
    hits = []
    for n, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
        for r in runs_in_text(line):
            hits.append((n, r))
    return hits

def main():
    files = []
    bad = 0
    n_files = 0
    for p in sorted((ROOT / 'rules').glob('*.md')):
        n_files += 1
        for n, r in scan_md(p):
            files.append((p, n, r))
    for p in sorted(HERE.rglob('*.lean')):
        if '.lake' in p.parts:
            continue
        n_files += 1
        for n, r in scan_lean(p):
            files.append((p, n, r))
    if files:
        for p, n, r in files:
            print(f'{p.relative_to(ROOT)}:{n}: {len(r.split())} words: {r[:140]}')
        print(f'RESULT: FAIL, {len(files)} quoted runs over 8 words ({n_files} files scanned)')
        return 1
    print('RESULT: PASS, 0 quoted runs over 8 words')
    return 0

if __name__ == '__main__':
    sys.exit(main())
