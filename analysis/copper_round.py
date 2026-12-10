"""F43: the Mohenjo-daro copper tablets share the BAR-seal lexicon (F19), and no other object class does.
F44: SEAL:R = RECTANGULAR text-only bar seal (F19 called it "round"); real circular Gulf seals are SEAL:C and do not share it.
Distinct texts per (site, class) from the merged corpus (mould rule: one record per distinct text).
 1. share of texts with a bar-favoured sign (W407/M169, W806/M387, W154/M15; chosen in F19 on seals only), length-stratified
    permutation copper vs square;
 2. whole lexicon: for every sign seen >= 10 times, round-favour = log(rate round / rate square half A) and X-favour =
    log(rate X / rate square half B) (split halves remove the shared-denominator artefact); Spearman over signs, median of
    200 splits; null = square texts posing as X;
 3. robustness: copper label families collapsed, top shared signs dropped; shared bigrams; Late vs Intermediate check."""
import json, collections, random, math, statistics as st

CORPUS = 'data/raw/paragorth/data/derived/merged-corpus-reading-order.json'
CLASS = {'SEAL:S': 'square', 'SEAL:R': 'bar', 'TAB:C': 'copper', 'TAB:B': 'moulded tab', 'TAB:I': 'incised tab',
         'POT:T:g': 'pottery', 'TAG': 'sealing/tag', 'TAG:L': 'sealing/tag'}
WEST = {'Dilmun', 'Failaka', 'Girsu', 'Hajar', 'Janabiyah', 'Kalba', 'Karzakan', 'Kish', 'Luristan', 'Nippur', "Qala'at al-Bahrain",
        "Ra's al-Junayz", 'Saar', 'Salut', 'Susa', 'Tell Umma', 'Tello', 'Tepe Yahya', 'Ur', 'Altyn Depe', 'Gonur Depe'}
BAR_SIGNS, JAR, MIN_SIGN, SPLITS, FAMILY_SHARE = {407, 806, 154}, 740, 10, 200, 0.6
TOP_SHARED = {407, 845, 806, 752, 405}

def ranks(a):
    r = [0] * len(a)
    for k, i in enumerate(sorted(range(len(a)), key=lambda i: a[i])): r[i] = k
    return r

def rate(ts, s): return (sum(s in t for t in ts) + 0.5) / (len(ts) + 1)

def families(texts):
    """Greedy: a text joins a family if it shares >= 60% of its sign types with the family head (longest first)."""
    fam = []
    for t in sorted(texts, key=len, reverse=True):
        for f in fam:
            if len(set(t) & set(f[0])) >= FAMILY_SHARE * min(len(set(t)), len(set(f[0]))): f.append(t); break
        else: fam.append([t])
    return [f[0] for f in fam]

def lexicon_corr(X, sq, rd, rng, drop=frozenset()):
    signs = [s for s, c in collections.Counter(x for t in sq + rd + X for x in set(t)).items() if c >= MIN_SIGN and s not in drop]
    obs, null = [], []
    for _ in range(SPLITS):
        sh = sq[:]; rng.shuffle(sh); A, B = sh[:len(sh) // 2], sh[len(sh) // 2:]
        fav_r = ranks([math.log(rate(rd, s) / rate(A, s)) for s in signs])
        f = lambda Y, Bd: st.correlation(fav_r, ranks([math.log(rate(Y, s) / rate(Bd, s)) for s in signs]))
        obs.append(f(X, B))
        fake = rng.sample(B, min(len(X), len(B) // 2)); fs = set(fake); null.append(f(fake, [t for t in B if t not in fs]))
    null.sort()
    return st.median(obs), null[int(0.99 * len(null)) - 1], null[-1]

def strat_perm(a, b, stat, rng, n=20000):
    bins = collections.defaultdict(list)
    for t, lab in [(t, 1) for t in a] + [(t, 0) for t in b]: bins[min(len(t), 7)].append((t, lab))
    obs = sum(stat(t) for t in a); ge = 0
    for _ in range(n):
        ge += sum(stat(t) for v in bins.values() for t, _ in rng.sample(v, sum(l for _, l in v))) >= obs
    exp = sum(sum(stat(t) for t, _ in v) * sum(l for _, l in v) / len(v) for v in bins.values())
    return obs, exp, (ge + 1) / (n + 1)

def bigrams(ts): return {t[i:i + 2] for t in ts for i in range(len(t) - 1)}

def self_check():
    assert ranks([3.0, 1.0, 2.0]) == [2, 0, 1]
    assert families([(1, 2, 3), (1, 2, 3, 4), (9, 8)]) == [(1, 2, 3, 4), (9, 8)]
    assert bigrams([(1, 2, 3)]) == {(1, 2), (2, 3)}

def main():
    rng = random.Random(20261210)
    by, period = collections.defaultdict(dict), {}
    for r in json.load(open(CORPUS)):
        k = CLASS.get(r['type'])
        if k and r['seq']:
            site = r['site'] if r['site'] in ('Mohenjo-daro', 'Harappa') else 'other'
            by[(site, k)].setdefault(tuple(r['seq']), r)
    T = {k: list(v) for k, v in by.items()}
    print('1. share of distinct texts with a bar-favoured sign (W407, W806, W154)')
    for (site, k), ts in sorted(T.items()):
        if len(ts) >= 15:
            print(f'   {site:13} {k:12} {len(ts):5}  {sum(any(s in BAR_SIGNS for s in t) for t in ts) / len(ts):6.1%}')
    cu, sq, rd = T[('Mohenjo-daro', 'copper')], T[('Mohenjo-daro', 'square')], T[('Mohenjo-daro', 'bar')]
    print('   copper vs square (Mohenjo-daro, length-stratified): obs %d, exp %.1f, p = %.5f' % strat_perm(cu, sq, lambda t: any(s in BAR_SIGNS for s in t), rng))
    print('   texts ending in W407: obs %d, exp %.1f, p = %.5f' % strat_perm(cu, sq, lambda t: t[-1] == 407, rng))
    print('2. whole-lexicon similarity to bar seals (rho, null 99th pct, null max)')
    for site in ('Mohenjo-daro', 'Harappa'):
        for k in ('copper', 'moulded tab', 'incised tab', 'pottery', 'sealing/tag'):
            X = T.get((site, k), [])
            if len(X) >= 30:
                print(f'   {site:13} {k:12} {len(X):4}  rho {{:+.3f}}  null99 {{:+.3f}}  max {{:+.3f}}'.format(*lexicon_corr(X, T[(site, "square")], T[(site, "bar")], rng)))
    print('3. robustness (Mohenjo-daro copper)')
    heads = families(cu); print(f'   label families: {len(cu)} texts -> {len(heads)} families')
    for label, X, drop in (('families only', heads, frozenset()), ('drop top-5 shared signs', cu, TOP_SHARED), ('both', heads, TOP_SHARED)):
        print(f'   {label:24} rho {{:+.3f}}  null99 {{:+.3f}}  max {{:+.3f}}'.format(*lexicon_corr(X, sq, rd, rng, drop)))
    B = {b for b in bigrams(cu) if JAR not in b}; obs = len(B & bigrams(rd))
    null = [len(B & bigrams(rng.sample(sq, len(rd)))) for _ in range(5000)]
    print(f'   copper bigrams (no jar) shared with bar seals: {obs} vs square samples {st.mean(null):.1f} +- {st.pstdev(null):.1f}, p = {(sum(n >= obs for n in null) + 1) / 5001:.4f}')
    late = [t for t, r in by[('Mohenjo-daro', 'square')].items() if r['period'] == 'Late']
    inter = [t for t, r in by[('Mohenjo-daro', 'square')].items() if r['period'] == 'Intermediate']
    undated = [t for t, r in by[('Mohenjo-daro', 'square')].items() if r['period'] not in ('Late', 'Intermediate')]
    signs = [s for s, c in collections.Counter(x for t in sq + rd for x in set(t)).items() if c >= MIN_SIGN]
    rho = st.correlation(ranks([math.log(rate(rd, s) / rate(undated, s)) for s in signs]), ranks([math.log(rate(late, s) / rate(inter, s)) for s in signs]))
    print(f'   period check: Spearman(bar-favour, Late-vs-Intermediate square) = {rho:+.3f}')
    west = list({tuple(r['seq']) for r in json.load(open(CORPUS)) if r['site'] in WEST and r['seq']})
    null = [len(B & bigrams(rng.sample(sq, len(west)))) for _ in range(5000)]; obs = len(B & bigrams(west))
    print(f'4. F44 Gulf check: {len(west)} West Asian/Gulf texts share {obs} copper bigrams vs square samples {st.mean(null):.1f} +- {st.pstdev(null):.1f}, '
          f'p = {(sum(n >= obs for n in null) + 1) / 5001:.2f}; bar-favoured sign on {sum(any(s in BAR_SIGNS for s in t) for t in west) / len(west):.0%}')

if __name__ == '__main__':
    self_check(); main()
