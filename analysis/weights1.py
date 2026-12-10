"""F41: are stroke numerals weight denominations? (Next item 2; Mukhopadhyay 2019 'strokes = metrological denominations')
A. Indus weight system from the 408 Indus weights of Ialongo, Hermann & Rahmstorf 2021 PNAS Dataset S1
   (data/raw/pnas2021/pnas.2105873118.sd01.xlsx, fetched via the Europe PMC supplementaryFiles API):
   unit by cosine quantogram, then which multiples n = 1..8 of the unit are actually used (observed / background).
B. Stroke values on distinct WORK-set texts (hold-out untouched): share of values in the weight system's own set,
   per object class, and per counted sign (the sign after the numeral) against a permutation null.
No Indus weight in S1 is inscribed, so weights and texts can only be compared as sets, never object by object."""
import json, math, random, collections, sys
import openpyxl

TOL = math.log(1.04)          # +-4% around n*u; Indus weights are made to ~1-2%, adjacent windows up to n=8 do not overlap
NS = range(1, 9)
TALL = {31: 1, 32: 2, 33: 3, 34: 4, 35: 5}
SHORT = {1: 1, 2: 2, 3: 3, 13: 3, 4: 4, 5: 5, 16: 6, 17: 7, 18: 8, 55: 12}   # Wells ids, values via bridge_WM + stroke_signs.json
CONNECTIVE = 2                # W2 = M99/M100, a connective, not a numeral (F5, F7); excluded unless --with-w2
MIN_PAIRS, PERMS, MAX_OUT = 8, 10000, 0.10
USED_OE = 2                  # a multiple counts as a denomination if observed >= 2x background

def cqa(masses, qs):
    """Kendall's cosine quantogram: phi(q) = sqrt(2/N) * sum cos(2 pi m / q)."""
    k = math.sqrt(2 / len(masses))
    return [(q, k * sum(math.cos(2 * math.pi * m / q) for m in masses)) for q in qs]

def multiples_used(masses, u):
    """Per n in 1..8: weights within +-4% of n*u, and the count expected from the background density between windows."""
    lr = [math.log(m / u) for m in masses]
    lo, hi = -TOL, math.log(8) + TOL
    inside = [x for x in lr if lo <= x <= hi]
    hits = {n: sum(abs(x - math.log(n)) < TOL for x in inside) for n in NS}
    gap_width = (hi - lo) - 2 * TOL * len(NS)
    exp = (len(inside) - sum(hits.values())) / gap_width * 2 * TOL
    return hits, exp

def self_check():
    rng = random.Random(1)
    fake = [13.6 * n * math.exp(rng.gauss(0, 0.01)) for n in (1, 2, 4, 8) for _ in range(30)] + \
           [13.6 * math.exp(rng.uniform(0, math.log(8))) for _ in range(40)]
    u = max(cqa(fake, [12 + i * 0.005 for i in range(601)]), key=lambda t: t[1])[0]
    hits, exp = multiples_used(fake, u)
    assert abs(u - 13.6) < 0.2, u
    assert all(hits[n] > 5 * exp for n in (1, 2, 4, 8)) and all(hits[n] < 3 * exp + 3 for n in (3, 5, 6, 7)), (hits, exp)

def part_a():
    ws = openpyxl.load_workbook('data/raw/pnas2021/pnas.2105873118.sd01.xlsx', read_only=True, data_only=True).active
    rows = [r for r in ws.iter_rows(values_only=True)][2:]
    ind = [r for r in rows if r[1] == 'Indus Valley' and isinstance(r[0], (int, float)) and r[0] > 0]
    assert not any(r[6] for r in ind), 'an Indus weight carries an inscription: join it object by object instead'
    masses = [r[0] for r in ind]
    u, phi = max(cqa([m for m in masses if m <= 1000], [12 + i * 0.005 for i in range(601)]), key=lambda t: t[1])
    print(f'A. {len(masses)} Indus weights ({dict(collections.Counter(r[2] for r in ind))}); CQA unit u = {u:.2f} g (phi {phi:.2f})')
    for uu in sorted({round(u, 2), 13.6}):
        hits, exp = multiples_used(masses, uu)
        print(f'   u={uu:.2f}: n, observed, O/E  ' + '  '.join(f'{n}:{hits[n]} ({hits[n]/exp:.1f})' for n in NS)
              + f'   [background {exp:.1f} per window]')
    hits, exp = multiples_used(masses, u)
    used = {n for n in NS if hits[n] >= USED_OE * exp}
    print(f'   multiples used (O/E >= {USED_OE}): {sorted(used)};  3 among {{2,3}}: {hits[3]}/{hits[2]+hits[3]} = {hits[3]/(hits[2]+hits[3]):.1%}')
    return used

def numeral_pairs(work, with_w2):
    short = {w: v for w, v in SHORT.items() if with_w2 or w != CONNECTIVE}
    num = {**{w: ('S', v) for w, v in short.items()}, **{w: ('T', v) for w, v in TALL.items()}}
    seen, vals, pairs = set(), collections.defaultdict(collections.Counter), []
    for r in work:
        s = tuple(r['seq'])
        if s in seen: continue
        seen.add(s); cls = r['type'].split(':')[0]
        for i, g in enumerate(s):
            if g not in num: continue
            kind, v = num[g]; vals[cls][v] += 1
            nxt = s[i + 1] if i + 1 < len(s) else None
            if nxt is not None and nxt not in num and nxt != CONNECTIVE: pairs.append((nxt, kind, v))
    return vals, pairs

def part_b(binary, with_w2):
    """binary = the multiples of the unit the weight system actually uses (from part A)."""
    work = json.load(open('data/holdout/work.json'))
    vals, pairs = numeral_pairs(work, with_w2)
    print(f'\nB. stroke values on distinct work-set texts ({"W2 included" if with_w2 else "W2 connective excluded"}); weight-system set {sorted(binary)}')
    for cls, c in sorted(vals.items(), key=lambda x: -sum(x[1].values())):
        n = sum(c.values())
        if n >= 20: print(f'   {cls:5} n={n:4}  in-set {sum(c[v] for v in binary)/n:.0%}   3 among {{2,3}}: {c[3]}/{c[2]+c[3]} = {c[3]/max(c[2]+c[3], 1):.0%}   values {dict(sorted(c.items()))}')
    per_sign_test(pairs, binary, 'all values')
    per_sign_test([p for p in pairs if p[2] >= 2], binary, 'values >= 2 only')

def signature(vals, binary):
    """What H_metro predicts for a weighed commodity: >= 2 different weight-system values and <= 10% values outside it."""
    return len({v for v in vals if v in binary}) >= 2 and sum(v not in binary for v in vals) <= MAX_OUT * len(vals)

def per_sign_test(pairs, binary, label):
    by_sign = collections.defaultdict(list)
    for nxt, kind, v in pairs: by_sign[nxt].append((kind, v))
    tested = {s: l for s, l in by_sign.items() if len(l) >= MIN_PAIRS}
    pool = {k: [v for _, kk, v in pairs if kk == k] for k in 'ST'}
    hits = [s for s, l in tested.items() if signature([v for _, v in l], binary)]
    rng, null = random.Random(20261210), []
    for _ in range(PERMS):   # shuffle values within stroke class; sequential slices give each sign a sample without replacement
        it = {k: iter(rng.sample(p, len(p))) for k, p in pool.items()}
        null.append(sum(signature([next(it[k]) for k, _ in l], binary) for l in tested.values()))
    p = (sum(x >= len(hits) for x in null) + 1) / (PERMS + 1)
    print(f'   [{label}] {len(tested)} counted signs with >= {MIN_PAIRS} pairs; weight-only signature: {len(hits)} '
          f'(shuffle null {sum(null)/PERMS:.2f}, p = {p:.3f})')
    for s in hits: print(f'      W{s}: {dict(collections.Counter(v for _, v in tested[s]))}')

if __name__ == '__main__':
    self_check()
    part_b(part_a(), with_w2='--with-w2' in sys.argv)
