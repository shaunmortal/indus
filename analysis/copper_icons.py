"""F45: the copper-tablet picture dictionary (CISI plate headers + visual labels of the mixed pages) and which copper tablets
carry the bar-seal lexicon of F43.
data/copper_icons_v1.json: {"M-525": "buffalo", ...}, built from (a) CISI vol. 1-2 plate headers that name ONE motif for the
whole page and (b) a visual read of every tablet on the 21 pages whose header names two motifs or none (OCR-garbled).
 A. icon -> text purity: objects whose text is the commonest text of their icon class; null = icons shuffled among objects.
 B. F43 split: copper tablets WITH a picture vs WITHOUT (text on both sides): copper bigrams shared with Mohenjo-daro bar
    seals vs equal samples of square seals."""
import json, collections, random, statistics as st

CORPUS, ICONS = 'data/raw/paragorth/data/derived/merged-corpus-reading-order.json', 'data/copper_icons_v1.json'
NO_PICTURE, UNUSABLE, JAR, PERMS = {'none'}, {'indistinct', 'geom', None}, 740, 10000

def object_texts():
    """Copper tablet -> its main text (the longest side; the other side is usually the picture, sometimes a short text)."""
    sides = collections.defaultdict(list)
    for r in json.load(open(CORPUS)):
        if r['type'] == 'TAB:C' and r['cisi'].startswith('M-') and r['seq']: sides[r['cisi']].append(tuple(r['seq']))
    return {c: max(v, key=len) for c, v in sides.items()}

def purity(pairs):
    by = collections.defaultdict(list)
    for icon, text in pairs: by[icon].append(text)
    return sum(collections.Counter(v).most_common(1)[0][1] for v in by.values() if len(v) >= 2)

def bigrams(ts): return {t[i:i + 2] for t in ts for i in range(len(t) - 1) if JAR not in t[i:i + 2]}

def shared_vs_square(texts, bar, square, rng, n=5000):
    B = bigrams(texts); obs = len(B & bigrams(bar))
    null = [len(B & bigrams(rng.sample(square, len(bar)))) for _ in range(n)]
    return obs, st.mean(null), st.pstdev(null), (sum(x >= obs for x in null) + 1) / (n + 1)

def self_check():
    assert purity([('a', (1,)), ('a', (1,)), ('a', (2,)), ('b', (3,))]) == 2
    assert bigrams([(1, 2, 740)]) == {(1, 2)}

def main():
    rng = random.Random(20261210)
    icons, texts = json.load(open(ICONS)), object_texts()
    have = {c: icons.get(c) for c in texts}
    print(f'copper tablets with text: {len(texts)}; icon known: {sum(v is not None for v in have.values())}')
    print('icons:', collections.Counter(have.values()).most_common())
    pic = [(icons[c], texts[c]) for c in texts if icons.get(c) not in UNUSABLE | NO_PICTURE]
    obs = purity(pic); labs = [i for i, _ in pic]; ge = 0
    for _ in range(PERMS):
        rng.shuffle(labs); ge += purity(list(zip(labs, (t for _, t in pic)))) >= obs
    print(f'A. picture tablets {len(pic)}: on the commonest text of their icon class {obs}; null p = {(ge + 1) / (PERMS + 1):.4f}')
    by = collections.defaultdict(list)
    for i, t in pic: by[i].append(t)
    for i, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        top, k = collections.Counter(v).most_common(1)[0]
        print(f'   {i:12} {len(v):3} tablets, {len(set(v)):2} distinct texts; commonest {k:2}x {top}')
    md = collections.defaultdict(set)
    for r in json.load(open(CORPUS)):
        if r['site'] == 'Mohenjo-daro' and r['seq'] and r['type'] in ('SEAL:R', 'SEAL:S'): md[r['type']].add(tuple(r['seq']))
    bar, square = list(md['SEAL:R']), list(md['SEAL:S'])
    print('B. copper bigrams (no jar) shared with Mohenjo-daro bar seals, vs square-seal samples of the same size')
    for label, keep in (('WITH a picture', lambda i: i not in UNUSABLE | NO_PICTURE), ('WITHOUT a picture', lambda i: i in NO_PICTURE)):
        ts = list({texts[c] for c in texts if keep(icons.get(c))})
        o, m, sd, p = shared_vs_square(ts, bar, square, rng)
        print(f'   {label:18} {len(ts):3} distinct texts, {len(bigrams(ts)):3} bigrams: shared {o} vs {m:.1f} +- {sd:.1f} (ratio {o / m:.2f}), p = {p:.4f}')

if __name__ == '__main__':
    self_check(); main()
