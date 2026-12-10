"""F42: F12 (handled jar W741 = M343 on smaller seals) re-tested on FRESH measurements taken from the CISI vol. 1-2 photographs.
F36 showed every earlier size number comes from one measurement set (the 1930s catalogues as carried by ICIT). Here each seal
face is measured on its CISI photo (objects printed at one common scale, ~8 px/mm on the archive.org scans), so the
measurement no longer passes through those catalogues.
  --measure : OCR every SEALS plate page (macOS Vision; build the tool once with
              `swiftc -O analysis/ocr_vision.swift -o data/raw/ocr_vision`), find each 'X-123 A' caption, measure the photo
              directly above it; writes data/cisi_photo_sizes_v1.json.
  (default) : join to texts (merged corpus, reading order) and rerun the F12 test (site x length strata, stratified
              permutation, one-sided) on (0) ICIT areas, (a) photo areas of the same seals, (b) seals with NO ICIT size.
              Same for F27 (a text found on >= 2 steatite square seals sits on a smaller seal)."""
import json, re, subprocess, sys, csv, random, statistics as st, collections, tempfile, os
import numpy as np

OCR, OUT = 'data/raw/ocr_vision', 'data/cisi_photo_sizes_v1.json'
CORPUS = 'data/raw/paragorth/data/derived/merged-corpus-reading-order.json'
VOLS = {1: ('data/raw/books/CISI_vol1_India.pdf', 'data/raw/books/CISI_vol1_text.pdf'),
        2: ('data/raw/books/CISI_vol2_Pakistan.pdf', 'data/raw/books/CISI_vol2_text.pdf')}
CYR = str.maketrans('АВСЕНКМОРТХаеорсх', 'ABCEHKMOPTXaeopcx')        # Vision sometimes returns Cyrillic look-alikes
CAP = re.compile(r'^([A-Z][A-Za-z]{0,3})\s*-\s*(\d{1,4})\s*([A-Fa-f])\s*(.*)$')
DARKER, OPEN_K, CLOSE_K, MIN_SIDE, MAX_GAP = 22, 5, 9, 35, 45   # photo = pixels >= 22 grey levels below the page median
SQUARE_TOL = 0.12      # accept a face only if |w - h| / max(w, h) <= 12% (drops fragments and merged photos)
HANDLED_JAR, MIN_STRATUM, PERMS = 741, 5, 10000

def page_lines(png):
    out = []
    for line in subprocess.run([OCR, png], capture_output=True, text=True, check=True).stdout.splitlines():
        xywh, t = line.split('\t', 1)
        out.append((*map(float, xywh.split()), t.translate(CYR).strip()))
    return out

def photo_boxes(g):
    import cv2
    b = (g < np.median(g) - DARKER).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((OPEN_K, OPEN_K), np.uint8))     # drop text and rule lines
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((CLOSE_K, CLOSE_K), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(b)
    return [tuple(int(v) for v in stats[i][:4]) for i in range(1, n) if stats[i][2] >= MIN_SIDE and stats[i][3] >= MIN_SIDE]

def faces_on_page(g, lines):
    """Each 'X-123 A' caption (face A, nothing after it) -> the nearest photo directly above it."""
    boxes, out = photo_boxes(g), []
    for x, y, w, h, t in lines:
        m = CAP.match(t)
        if not m or m.group(3) != 'A' or m.group(4): continue
        cx = x + w / 2
        above = [b for b in boxes if b[0] <= cx <= b[0] + b[2] and 0 <= y - (b[1] + b[3]) <= MAX_GAP]
        if above:
            b = min(above, key=lambda b: y - (b[1] + b[3]))
            out.append({'cisi': f'{m.group(1)}-{m.group(2)}', 'w_px': b[2], 'h_px': b[3]})
    return out

def measure():
    import pypdf
    rows = []
    for v, (img_pdf, txt_pdf) in VOLS.items():
        imgs, txts = pypdf.PdfReader(img_pdf), pypdf.PdfReader(txt_pdf)
        for p in range(1, len(imgs.pages) + 1):
            head = ' '.join((txts.pages[p - 1].extract_text() or '').split()[:12]).upper()
            if 'SEALS' not in head: continue                    # seal plates only (not sealings, tablets, graffiti)
            im = max(imgs.pages[p - 1].images, key=lambda i: i.image.size[0] * i.image.size[1]).image.convert('L')
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f: im.save(f.name)
            try: lines = page_lines(f.name)
            finally: os.unlink(f.name)
            rows += [{**r, 'vol': v, 'page': p, 'header': head[:60]} for r in faces_on_page(np.array(im), lines)]
        print(f'vol {v}: {sum(r["vol"] == v for r in rows)} faces measured')
    json.dump(rows, open(OUT, 'w'), indent=0)

def self_check():
    g = np.full((400, 400), 240, np.uint8); g[50:150, 60:160] = 90               # one 100x100 'photo'
    lines = [(90.0, 170.0, 40.0, 12.0, 'H-9 А'.translate(CYR)), (300.0, 300.0, 40.0, 12.0, 'H-10 A')]  # 2nd has no photo
    assert faces_on_page(g, lines) == [{'cisi': 'H-9', 'w_px': 100, 'h_px': 100}]

def strat_test(seals, area_key, rng, mark):
    key = lambda r: (r['site'], min(len(r['seq']), 8))
    groups = collections.defaultdict(list)
    for r in seals: groups[key(r)].append(r)
    keep = [r for v in groups.values() if len(v) >= MIN_STRATUM for r in v]
    med = {k: st.median(r[area_key] for r in v) for k, v in groups.items() if len(v) >= MIN_STRATUM}
    res = [r[area_key] - med[key(r)] for r in keep]; has = [mark(r) for r in keep]
    if not 0 < sum(has) < len(keep): return len(keep), sum(has), float('nan'), float('nan')   # nothing to compare
    idx = collections.defaultdict(list)
    for i, r in enumerate(keep): idx[key(r)].append(i)
    diff = lambda s: st.mean(res[i] for i in s) - st.mean(res[i] for i in range(len(keep)) if i not in s)
    obs = diff({i for i, h in enumerate(has) if h}); le = 0
    for _ in range(PERMS):   # one-sided: F12 and F27 both predict SMALLER seals
        ph = set()
        for ii in idx.values(): ph.update(rng.sample(ii, sum(has[i] for i in ii)))
        le += diff(ph) <= obs
    return len(keep), sum(has), obs / st.median(r[area_key] for r in keep), (le + 1) / (PERMS + 1)

def test():
    rng = random.Random(20261210)
    icit = {r['CISI']: r for r in csv.DictReader(open('data/icit_seal.csv'))}
    texts = {}
    for r in json.load(open(CORPUS)):
        if r['type'] == 'SEAL:S' and r['material'] == 'Steatite' and r['seq']: texts.setdefault(r['cisi'], r)
    copies = collections.Counter(tuple(r['seq']) for r in texts.values())        # F27: text on >= 2 seals
    by = {}
    for m in json.load(open(OUT)):
        w, h = m['w_px'], m['h_px']
        if abs(w - h) / max(w, h) <= SQUARE_TOL: by.setdefault(m['cisi'], m)    # first square photo per seal
    seals = []
    for c, m in by.items():
        t, i = texts.get(c), icit.get(c, {})
        if not t: continue
        iw, ih = float(i.get('WIDTH') or 0), float(i.get('HEIGHT') or 0)
        seals.append({'cisi': c, 'site': t['site'], 'seq': tuple(t['seq']), 'photo': m['w_px'] * m['h_px'],
                      'icit': iw * ih if iw > 0 and ih > 0 else None})
    both = [s for s in seals if s['icit']]
    k = st.median((s['photo'] / s['icit']) ** 0.5 for s in both)
    r = np.corrcoef([s['photo'] for s in both], [s['icit'] for s in both])[0, 1]
    print(f'square faces measured: {len(by)}; steatite square-seal texts: {len(seals)}; also ICIT-sized: {len(both)}')
    print(f'scale {k:.2f} px/mm (median); photo vs ICIT area r = {r:.3f}')
    marks = (('F12 handled jar W741', lambda r: HANDLED_JAR in r['seq']), ('F27 repeated text', lambda r: copies[r['seq']] >= 2))
    for name, mark in marks:
        for label, s, a in (('(0) ICIT areas', both, 'icit'), ('(a) same seals, PHOTO areas', both, 'photo'),
                            ('(b) NO ICIT size (mostly fragments)', [s for s in seals if not s['icit']], 'photo')):
            n, nj, rel, p = strat_test(s, a, rng, mark)
            print(f'{name:21} {label:36} n={n:4}  marked {nj:3}  delta {rel:+.0%} of median area  one-sided p = {p:.4f}')

if __name__ == '__main__':
    self_check()
    if '--measure' in sys.argv: measure()
    test()
