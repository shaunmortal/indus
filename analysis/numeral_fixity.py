"""F50: are numerals WORDS (value fixed by context) or COUNTS (value varies in the same context)? For each numeral token in a
distinct text (one per text per class): context = (left sign, right sign, stroke family tall/short); in contexts seen >= 3 times,
share of tokens carrying the modal value vs a null with values shuffled within family and class (2,000 runs). Plus robustness."""
import json, collections, random
TALL = {31: 1, 32: 2, 33: 3, 34: 4, 35: 5}; SHORT = {1: 1, 3: 3, 13: 3, 4: 4, 5: 5, 16: 6, 17: 7, 18: 8, 55: 12}
def num(x): return ('T', TALL[x]) if x in TALL else ('S', SHORT[x]) if x in SHORT else None
CL = {'SEAL:S': 'square seal', 'SEAL:R': 'bar seal', 'TAB:C': 'copper', 'TAB:B': 'moulded tab', 'TAB:I': 'incised tab', 'TAG': 'sealing', 'POT:T:g': 'pottery'}
d = json.load(open('data/raw/paragorth/data/derived/merged-corpus-reading-order.json'))
texts = collections.defaultdict(set)
for r in d:
    k = CL.get(r['type'])
    if k and r['seq']: texts[k].add(tuple(r['seq']))
def occ(ts):
    out = []
    for t in ts:
        for i, x in enumerate(t):
            n = num(x)
            if n: out.append(((t[i - 1] if i else 'START', t[i + 1] if i + 1 < len(t) else 'END', n[0]), n[1]))
    return out
def fixity(o):
    g = collections.defaultdict(list)
    for c, v in o: g[c].append(v)
    g = {c: v for c, v in g.items() if len(v) >= 3}
    return sum(collections.Counter(v).most_common(1)[0][1] for v in g.values()), sum(len(v) for v in g.values()), len(g)
rng = random.Random(1)
for k, ts in texts.items():
    o = occ(ts); fx, n, nc = fixity(o)
    if n < 20: continue
    fam = collections.defaultdict(list)
    for i, (c, v) in enumerate(o): fam[c[2]].append(i)
    null = []
    for _ in range(2000):
        vals = [v for _, v in o]
        for idx in fam.values():
            vs = [vals[i] for i in idx]; rng.shuffle(vs)
            for i, v in zip(idx, vs): vals[i] = v
        null.append(fixity([(c, v) for (c, _), v in zip(o, vals)])[0])
    m = sum(null) / len(null); p = (sum(x >= fx for x in null) + 1) / 2001
    print(f'{k:12} numeral tokens {len(o):4}; in repeated contexts {n:4} ({nc} contexts): same value as context mode {fx/n:.0%} vs null {m/n:.0%}  excess {(fx-m)/n:+.0%}  p = {p:.4f}')
print('--- robustness')
def run(label, ts, inner=False):
    o = [(c, v) for c, v in occ(ts) if not inner or (c[0] != 'START' and c[1] != 'END')]
    fx, n, nc = fixity(o)
    if n < 15: print(f'{label}: too few ({n})'); return
    fam = collections.defaultdict(list)
    for i, (c, v) in enumerate(o): fam[c[2]].append(i)
    null = []
    for _ in range(2000):
        vals = [v for _, v in o]
        for idx in fam.values():
            vs = [vals[i] for i in idx]; rng.shuffle(vs)
            for i, v in zip(idx, vs): vals[i] = v
        null.append(fixity([(c, v) for (c, _), v in zip(o, vals)])[0])
    m = sum(null) / len(null)
    print(f'{label:34} n {n:4} ({nc:3} ctx)  fixed {fx/n:.0%} vs null {m/n:.0%}  excess {(fx-m)/n:+.0%}  p = {(sum(x >= fx for x in null) + 1) / 2001:.4f}')
for k in ('square seal', 'pottery', 'incised tab', 'moulded tab'): run(k + ' (inner contexts only)', texts[k], True)
bysite = collections.defaultdict(set)
for r in d:
    if r['type'] == 'SEAL:S' and r['seq']: bysite[r['site'] if r['site'] in ('Mohenjo-daro', 'Harappa') else 'other'].add(tuple(r['seq']))
for s, ts in bysite.items(): run('square seal ' + s, ts)
potsite = collections.defaultdict(set)
for r in d:
    if r['type'] == 'POT:T:g' and r['seq']: potsite[r['site'] if r['site'] in ('Harappa',) else 'other'].add(tuple(r['seq']))
for s, ts in potsite.items(): run('pottery ' + s, ts)
