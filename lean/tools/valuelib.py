"""The one place that says when two values conflict, for the merge and for the check of the names file.
Checks.lean holds the same rule for the kernel: `root`, `apart`, `linked`, `clash`, `conflicts`."""
import io, os, re, json
SETS = ('oneOf', 'never')
CAMEL = re.compile(r'^[a-z][A-Za-z0-9]*$')
SCOPES = ('any', 'appScreen', 'page', 'phone')
FUEL = 8

def load_names(W):
    p = os.path.join(W, 'names.json')
    return json.load(io.open(p, encoding='utf-8')) if os.path.exists(p) else {}

def apply_names(values, names):
    """Returns (values with the new names and links, list of faults)."""
    faults = []; byid = {v['id']: v for v in values}
    for k in names:
        if k not in ('quantity', 'links', 'conflicts', 'apart'): faults.append('unknown key %r' % k)
    for i, q in (names.get('quantity') or {}).items():
        if i not in byid: faults.append('quantity: no value %s' % i); continue
        if not CAMEL.match(q or ''): faults.append('quantity of %s is not lowerCamel: %r' % (i, q)); continue
        byid[i]['quantity'] = q
    for l in names.get('links') or []:
        a, b = l.get('value'), l.get('refines')
        if a not in byid or b not in byid: faults.append('link: unknown value in %s -> %s' % (a, b)); continue
        if a == b: faults.append('link of %s to itself' % a); continue
        if not (l.get('why') or '').strip(): faults.append('link %s -> %s has no why' % (a, b))
        if byid[a].get('refines') and byid[a]['refines'] != b:
            faults.append('link: %s already refines %s; link its root, or link %s to %s' % (a, byid[a]['refines'], b, a)); continue
        byid[a]['refines'] = b
    for l in names.get('links') or []:
        a, b = l.get('value'), l.get('refines')
        if a in byid and b in byid and byid[a]['quantity'] != byid[b]['quantity']:
            faults.append('link %s (%s) -> %s (%s): a link joins two values of the same thing; give both one quantity first' % (a, byid[a]['quantity'], b, byid[b]['quantity']))
    for v in values:
        seen = [v['id']]; x = v
        while x.get('refines') in byid:
            x = byid[x['refines']]
            if x['id'] in seen: faults.append('circle of links through %s' % x['id']); break
            seen.append(x['id'])
        if len(seen) - 1 > FUEL: faults.append('chain of links longer than %d from %s' % (FUEL, v['id']))
    return values, faults

def apart_pairs(names, byid=None, faults=None):
    """The pairs that one family joins only through a third value, and that the text does not relate."""
    out = []
    for x in names.get('apart') or []:
        a, b = x.get('a'), x.get('b')
        if byid is not None and (a not in byid or b not in byid):
            faults.append('apart: unknown value in %s | %s' % (a, b)); continue
        if faults is not None and not (x.get('why') or '').strip(): faults.append('apart %s | %s has no why' % (a, b))
        if byid is not None and root(byid[a], byid) != root(byid[b], byid): faults.append('apart %s | %s: no family joins these two, the entry does nothing' % (a, b))
        out.append((a, b))
    return out

def root(v, byid):
    n = 0
    while v.get('refines') in byid and n < FUEL: v = byid[v['refines']]; n += 1
    return v['id']

def overlap(a, b): return a == b or a == 'any' or b == 'any'

def clash(a, b, byid, apart=()):
    if a['quantity'] != b['quantity'] or not overlap(a['scope'], b['scope']): return False
    if root(a, byid) == root(b, byid) and (a['id'], b['id']) not in apart and (b['id'], a['id']) not in apart: return False
    if a['forms'] == b['forms'] and a['rel'] == b['rel']: return False
    if a.get('role', 'norm') == 'norm' and b.get('role', 'norm') == 'norm': return True
    return a['rel'] in SETS and b['rel'] in SETS

def conflicts(values, apart=()):
    byid = {v['id']: v for v in values}
    return [(a['id'], b['id']) for i, a in enumerate(values) for b in values[i + 1:] if clash(a, b, byid, apart)]
