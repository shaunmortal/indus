"""F47: Kober test by object class. For each distinct text (allograph-merged codes, one per text per class): core = the K signs
before the final sign, ending = the final sign. CMI(class; ending | core) with class labels permuted within core;
argv: K [site] (site: strata = core x site). Prints the top contributing cores and class-pair tests."""
import json, collections, random, math, sys
Wm = {int(k): v for k, v in json.load(open('data/model5_merges_wells_v3.json')).items()}
d = json.load(open('data/raw/paragorth/data/derived/merged-corpus-reading-order.json'))
CL = {'SEAL:S': 'square', 'SEAL:R': 'bar', 'TAB:C': 'copper', 'TAB:B': 'moulded', 'TAB:I': 'incised', 'TAG': 'sealing', 'TAG:L': 'sealing', 'POT:T:g': 'pottery'}
K = int(sys.argv[1]) if len(sys.argv) > 1 else 2; SITE = len(sys.argv) > 2
seen = set(); rows = []
for r in d:
    k = CL.get(r['type'])
    if not k or len(r['seq']) < K + 1: continue
    t = tuple(Wm.get(w, w) for w in r['seq'])
    if (k, t) in seen: continue                       # mould rule: one per distinct text per class
    seen.add((k, t)); rows.append(((t[-K - 1:-1], r["site"]) if SITE else t[-K - 1:-1], k, t[-1]))
by = collections.defaultdict(list)
for c, k, e in rows: by[c].append((k, e))
strata = {c: v for c, v in by.items() if len({k for k, _ in v}) >= 2 and len(v) >= 4}
def cmi(strata):
    tot = sum(len(v) for v in strata.values()); s = 0.0
    for v in strata.values():
        n = len(v); jk = collections.Counter(v); ck = collections.Counter(k for k, _ in v); ce = collections.Counter(e for _, e in v)
        s += sum(m / tot * math.log(m * n / (ck[k] * ce[e])) for (k, e), m in jk.items())
    return s
obs = cmi(strata); rng = random.Random(1); ge = 0; null = []
for _ in range(2000):
    sh = {}
    for c, v in strata.items():
        ks = [k for k, _ in v]; rng.shuffle(ks); sh[c] = list(zip(ks, (e for _, e in v)))
    x = cmi(sh); null.append(x); ge += x >= obs
print(f'K={K}: cores in >= 2 classes: {len(strata)}, texts {sum(len(v) for v in strata.values())}; CMI(class; final sign | core) = {obs:.4f} nats, null {sum(null)/len(null):.4f}, p = {(ge + 1) / 2001:.4f}')
print('classes in strata:', collections.Counter(k for v in strata.values() for k, _ in v).most_common())
# contributions: per core, observed - mean permuted
def one(v):
    n = len(v); jk = collections.Counter(v); ck = collections.Counter(k for k, _ in v); ce = collections.Counter(e for _, e in v)
    return sum(m * math.log(m * n / (ck[k] * ce[e])) for (k, e), m in jk.items())
contrib = []
for c, v in strata.items():
    o = one(v); ks = [k for k, _ in v]; es = [e for _, e in v]; ex = 0
    for _ in range(300):
        rng.shuffle(ks); ex += one(list(zip(ks, es))) / 300
    contrib.append((o - ex, c, collections.Counter(v).most_common(6)))
for x in sorted(contrib, reverse=True)[:8]: print(f'  {x[0]:+.2f}', x[1], x[2])
# pairwise: square vs bar only
for pair in (('square', 'bar'), ('square', 'moulded'), ('square', 'copper'), ('moulded', 'incised')):
    sub = {c: [(k, e) for k, e in v if k in pair] for c, v in strata.items()}
    sub = {c: v for c, v in sub.items() if len({k for k, _ in v}) == 2}
    o = cmi(sub); ge = 0
    for _ in range(2000):
        sh = {}
        for c, v in sub.items():
            ks = [k for k, _ in v]; rng.shuffle(ks); sh[c] = list(zip(ks, (e for _, e in v)))
        ge += cmi(sh) >= o
    print(f'  {pair}: cores {len(sub)}, texts {sum(len(v) for v in sub.values())}, p = {(ge + 1) / 2001:.4f}')
