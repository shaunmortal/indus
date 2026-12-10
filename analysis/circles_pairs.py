"""F40/P19: does the circle-dot count on the third side repeat the stroke count on the cup+strokes side?
Reads data/third_side_circles_v1.json (plate readings; the circle side is in no corpus).
Null = shuffle the circle counts among the same tablets (keeps both value distributions). The old 'coin p' assumed a 50/50
match chance, but 3 dominates both sides, so chance agreement is far above 0.5 and the coin p overstated the evidence."""
import json, random, re

CUP = 700   # Wells cup sign; the side carrying it is the formula side, the other side is the identifying text

SHUFFLES = 200000

def matches(pairs): return sum(s == c for s, c in pairs)

def perm_p(pairs, rng):
    s = [a for a, _ in pairs]; c = [b for _, b in pairs]; obs = matches(pairs); ge = 0
    for _ in range(SHUFFLES):
        rng.shuffle(c); ge += sum(a == b for a, b in zip(s, c)) >= obs
    exp = sum(s.count(v) * c.count(v) for v in set(s)) / len(s)
    return obs, exp, (ge + 1) / (SHUFFLES + 1)

def side_texts():
    """CISI number -> tuple of side texts (Wells codes) from the merged corpus."""
    out = {}
    for r in json.load(open('data/raw/paragorth/data/derived/merged-corpus-reading-order.json')):
        out.setdefault(str(r['cisi']), []).append(tuple(r['seq']))
    return out

def distinct_issues(recs, texts):
    """MOULD RULE: one record per (identifying text, stroke count, circle count). Tablets missing from the corpus stay unique."""
    seen = {}
    for r in recs:
        ident = tuple(t for t in texts.get(r['cisi'], []) if CUP not in t) or (r['cisi'],)
        seen.setdefault((ident, r['strokes'], r['circles']), []).append(r['cisi'])
    return seen

def report(label, pairs, rng):
    obs, exp, p = perm_p(pairs, rng)
    print(f'{label:44} n={len(pairs):2}  match {obs}  (chance {exp:.2f})  permutation p = {p:.3f}')

if __name__ == '__main__':
    rng = random.Random(20261210)
    assert perm_p([(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)], rng)[2] < 0.02           # self-check: perfect match on distinct values
    assert perm_p([(3, 3)] * 6, rng)[2] == 1.0                                       # all-3 tablets carry no information
    R = json.load(open('data/third_side_circles_v1.json'))['readings']
    pairs = [r for r in R if isinstance(r['strokes'], int) and isinstance(r['circles'], int)]
    cup = [r for r in pairs if re.search(r'(?<!no )V', r['B'] or '')]
    old = [r for r in cup if '2026-12-10' not in r.get('read_by', '')]
    for r in pairs: print(f"   {r['cisi']:7} strokes {r['strokes']}  circles {r['circles']}  {'cup' if r in cup else 'no cup'}  {r['plate']}")
    report('cup-formula pairs, read by 2026-10-17', [(r['strokes'], r['circles']) for r in old], rng)
    report('cup-formula pairs, all (incl. 2026-12-10)', [(r['strokes'], r['circles']) for r in cup], rng)
    report('all legible pairs (incl. strokes without cup)', [(r['strokes'], r['circles']) for r in pairs], rng)
    texts = side_texts()
    for label, recs in (('cup-formula, DISTINCT ISSUES (mould rule)', cup),
                        ('  same, without H-983 (medium reading)', [r for r in cup if r['cisi'] != 'H-983'])):
        iss = distinct_issues(recs, texts)
        for (ident, s_, c_), members in iss.items():
            if len(members) > 1: print(f'   one issue on {len(members)} tablets: text {ident}  strokes {s_} circles {c_}  {members}')
        report(label, [(s_, c_) for (_, s_, c_) in iss], rng)
