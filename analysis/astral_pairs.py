"""F51: Parpola's astral readings 'six + fish' (aru-min, Pleiades) and 'seven + fish' (elu-min, Ursa Major) checked on two
independent transcriptions. For every 'six' and 'seven' token in distinct texts: share followed by a fish sign, and what
follows otherwise. IM77: six = M108/M109, seven = M110/M111/M112, fish = M59-M76. Merged corpus (Wells): six = W16,
seven = W17, fish = W220/231/233/235/240. Reports the texts that carry 'seven + fish'."""
import csv, json, collections

IM77, MERGED = 'data/raw/paragorth/data/im77/im77_corpus_lines.csv', 'data/raw/paragorth/data/derived/merged-corpus-reading-order.json'
SETS = {'IM77': ({108, 109}, {110, 111, 112}, set(range(59, 77))), 'Wells': ({16}, {17}, {220, 231, 233, 235, 240})}

def follow_stats(texts, numerals, fish):
    n = f = 0; nxt = collections.Counter(); hits = []
    for key, t in texts:
        for i, x in enumerate(t):
            if x not in numerals: continue
            n += 1; y = t[i + 1] if i + 1 < len(t) else None; nxt[y] += 1
            if y in fish: f += 1; hits.append(key)
    return n, f, nxt.most_common(4), hits

def load():
    im = {}
    for r in csv.DictReader(open(IM77)):
        t = tuple(int(x) for x in r['signs_clean'].split() if x.isdigit() and int(x) > 0)
        if t: im.setdefault(t, f"IM77 {r['text_no']} {r['site']} {r['object_type']}")
    we = {}
    for r in json.load(open(MERGED)):
        if r['seq']: we.setdefault(tuple(r['seq']), f"{r['cisi']} {r['site']} {r['type']}")
    return {'IM77': [(k, t) for t, k in im.items()], 'Wells': [(k, t) for t, k in we.items()]}

def self_check():
    n, f, _, hits = follow_stats([('a', (16, 220)), ('b', (16, 5)), ('c', (17,))], {16}, {220})
    assert (n, f, hits) == (2, 1, ['a'])

def main():
    for name, texts in load().items():
        six, seven, fish = SETS[name]
        for label, s in (('six', six), ('seven', seven)):
            n, f, nxt, hits = follow_stats(texts, s, fish)
            print(f'{name:5} {label:5} tokens {n:3}  followed by fish {f:3} ({f / n:.0%})  commonest next {nxt}' + (f'  texts: {hits}' if label == 'seven' else ''))

if __name__ == '__main__':
    self_check(); main()
