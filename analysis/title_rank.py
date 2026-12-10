"""F46: (1) do title blocks (data/title_blocks_v1.json) sit on seals of different size (a rank ladder)? argv: icit | photo.
(2) the copper icon labels on seals: which animal do seals carrying a copper label core show? Mould rule: one seal per text."""
import json, csv, collections, random, statistics as st, sys
Wm = {int(k): v for k, v in json.load(open('data/model5_merges_wells_v3.json')).items()}
blocks = [tuple(b['block_W']) for b in json.load(open('data/title_blocks_v1.json'))['blocks']]
icit = {r['CISI']: r for r in csv.DictReader(open('data/icit_seal.csv'))}
photo = {}
for m in json.load(open('data/cisi_photo_sizes_v1.json')):
    if abs(m['w_px'] - m['h_px']) / max(m['w_px'], m['h_px']) <= 0.12: photo.setdefault(m['cisi'], m['w_px'] * m['h_px'] / 7.96 ** 2)
SRC = sys.argv[1] if len(sys.argv) > 1 else 'icit'
seals = {}
for r in json.load(open('data/raw/paragorth/data/derived/merged-corpus-reading-order.json')):
    if r['type'] != 'SEAL:S' or r['material'] != 'Steatite' or not r['seq'] or r['complete'] == 'N': continue
    t = tuple(Wm.get(w, w) for w in r['seq']); i = icit.get(r['cisi'], {}); w, h = float(i.get('WIDTH') or 0), float(i.get('HEIGHT') or 0)
    a = (w * h if w > 0 and h > 0 else None) if SRC == 'icit' else photo.get(r['cisi'])
    if a: seals.setdefault(t, {'site': r['site'], 'seq': t, 'area': a})
S = list(seals.values()); key = lambda s: (s['site'], min(len(s['seq']), 8))
grp = collections.defaultdict(list)
for s in S: grp[key(s)].append(s['area'])
med = {k: st.median(v) for k, v in grp.items() if len(v) >= 5}
S = [dict(s, res=(s['area'] - med[key(s)]) / med[key(s)]) for s in S if key(s) in med]
has = lambda s, b: any(s['seq'][i:i + 3] == b for i in range(len(s['seq']) - 2))
memb = [(b, s['res']) for s in S for b in blocks if has(s, b)]
by = collections.defaultdict(list)
for b, r in memb: by[b].append(r)
non = [s['res'] for s in S if not any(has(s, b) for b in blocks)]
print(f'[{SRC}] seals {len(S)}; block-seal memberships {len(memb)}; block seals mean {st.mean(r for _, r in memb):+.1%} vs others {st.mean(non):+.1%}')
for b, v in sorted(by.items(), key=lambda kv: st.mean(kv[1])):
    if len(v) >= 5: print(f'   {str(b):18} n={len(v):3}  mean size {st.mean(v):+.0%}  median {st.median(v):+.0%}')
keep = [(b, r) for b, r in memb if len(by[b]) >= 5]
def F(pairs):
    g = collections.defaultdict(list)
    for b, r in pairs: g[b].append(r)
    m = st.mean(r for _, r in pairs)
    return sum(len(v) * (st.mean(v) - m) ** 2 for v in g.values())
obs = F(keep); labs = [b for b, _ in keep]; res = [r for _, r in keep]; rng = random.Random(1); ge = 0
for _ in range(10000):
    rng.shuffle(labs); ge += F(list(zip(labs, res))) >= obs
print(f'between-block spread of seal size: p = {(ge + 1) / 10001:.4f}  ({len(set(labs))} blocks, {len(keep)} seals)')

# --- part 2: the copper icon labels on seals (which animal do seals carrying a copper label core show?)
sid = {r['CISI']: r['SEALID'] for r in csv.DictReader(open('data/icit_seal.csv')) if r['CISI']}
ico = collections.defaultdict(list)
for r in csv.DictReader(open('data/icit_iconography.csv')): ico[r['SEALID']].append(r['DESCRIPTION'])
mc = json.load(open('data/raw/paragorth/data/derived/merged-corpus-reading-order.json'))
animal = lambda r: (r['symbol'] or '/'.join(ico.get(sid.get(r['cisi'], '?'), [])) or '?').split(':')[0]
cores = {'buffalo': (255, 435, 690), 'archer': (806, 845, 61), 'hare': (705, 33, 845), 'elephant': (706, 33, 923)}
for k, c in cores.items():
    c = tuple(Wm.get(w, w) for w in c)
    hits = [r for r in mc if r['type'] in ('SEAL:S', 'SEAL:R', 'SEAL', 'TAG', 'TAB:B') and any(tuple(Wm.get(w, w) for w in r['seq'][i:i + 3]) == c for i in range(len(r['seq']) - 2))]
    print(f'copper {k} label core {c}: {len(hits)} non-copper objects;', collections.Counter((r['type'], animal(r)) for r in hits).most_common(6))
