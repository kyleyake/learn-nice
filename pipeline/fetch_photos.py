"""Postcard photos: one free-licence photo per landmark in the book, from Wikimedia Commons.

Run from a home connection or the 'Postcard photos' GitHub workflow (Wikimedia blocks the cloud build machine):
    pip install pillow
    python3 pipeline/fetch_photos.py
It can be stopped and run again: landmarks that already have a photo are skipped.

Picture: the Wikidata item's image (P18), else the French Wikipedia article's main image.
Writes app/postcards/<id>.jpg (480x320, cropped) and app/data/photos.json with the author and licence
of each file, which the postcard shows (most Commons licences require that credit).
"""
import json, os, re, sys, time, io, html, urllib.request, urllib.parse, urllib.error
from PIL import Image

UA = {'User-Agent': 'LearnNiceMapBuild/1.0 (https://github.com/kyleyake/learn-nice; postcard photos for a study map)'}
OUT = 'app/postcards'
INDEX = 'app/data/photos.json'
M = json.load(open('app/data/meta.json'))
book = {i for l in M['lessons'] for i in l['items']}
L = {k: v for k, v in M['items'].items() if v['t'] == 'l' and int(k) in book}
photos = json.load(open(INDEX)) if os.path.exists(INDEX) else {}
# checked by eye and rejected (a painting of the saint, the wrong hill, a split picture): keep the 3D view
SKIP = {'2183', '2210', '2190'}
# chosen by eye from the candidates (CANDIDATES=1 run): landmark id -> Commons file name
PICK = {
    '2007': 'Place Garibaldi MAMAC Nice.jpg',
    '2102': 'NIKAIA-terraamataN5.jpg',
    '2175': 'Colonne du pape 01.jpg',
    '2176': 'Jetée-promenade de Nice.JPG',
    '2177': 'Hôtel Ruhl.png',
    '2180': 'Nice-clocher-place-rue-Prefecture.jpg',
    '2182': 'Nice-Port-SquareGuynemer-Lunel5W.jpg',
    '2183': 'Église Sainte-Rita de Nice 01.jpg',
    '2189': 'Nice (06) Porte Pairolière 788.jpg',
    '2190': 'Lepante 2 side.jpg',
    '2191': 'Cimiez-44-48-bd-l-alambra-2-3.jpg',
    '2200': 'Nice-Baumettes-RdeFrance-GloriaMansions2.jpg',
    '2206': 'Chapelle Ste Anne Nice 21 02 24 (6).jpg',
    '2208': "Mémorial en hommage aux victimes de l'attentat du 14 juillet 2016 à Nice (2).jpg",
    '2210': 'Théâtre de verdure de Nice.jpg',
}
# Commons search words for landmarks without a usable Wikidata or Wikipedia picture
SEARCH = {
    '2102': 'Terra Amata Nice', '2007': 'MAMAC Nice', '2175': 'Colonne du Pape Nice',
    '2176': 'Jetée-Promenade Nice', '2177': 'Hôtel Ruhl Nice', '2180': "Tour de l'Horloge Nice",
    '2182': 'Charles-Félix Nice monument', '2183': 'Sainte-Rita Nice église', '2189': 'Porte Pairolière Nice',
    '2190': 'Palais Pauline Nice', '2191': 'Alhambra Nice Cimiez', '2200': 'Gloria Mansions Nice',
    '2206': 'Chapelle Sainte-Anne Nice', '2208': 'Mémorial 14 juillet 2016 Nice', '2209': 'Roc Fleuri Mont Boron',
    '2210': 'Théâtre de Verdure Nice',
}
os.makedirs(OUT, exist_ok=True)


def get(url, binary=False):
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = r.read()
            time.sleep(1)
            return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                wait = int(e.headers.get('retry-after') or 30 * (attempt + 1))
                print(f'  {e.code}, waiting {wait}s'); time.sleep(wait); continue
            raise
    raise RuntimeError('gave up on ' + url)


def p18(qids):
    out = {}
    for i in range(0, len(qids), 50):
        d = get('https://www.wikidata.org/w/api.php?action=wbgetentities&props=claims|sitelinks&format=json&ids=' + '|'.join(qids[i:i + 50]))
        for q, e in d.get('entities', {}).items():
            c = e.get('claims', {}).get('P18')
            fr = e.get('sitelinks', {}).get('frwiki', {}).get('title')
            out[q] = (c[0]['mainsnak']['datavalue']['value'] if c and 'datavalue' in c[0]['mainsnak'] else None, fr)
    return out


def wiki_image(title):
    d = get('https://fr.wikipedia.org/w/api.php?action=query&prop=pageimages&piprop=name&redirects=1&format=json&titles=' + urllib.parse.quote(title))
    for p in d.get('query', {}).get('pages', {}).values():
        if p.get('pageimage'):
            return p['pageimage']
    return None


def plain(s):
    a = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
    w = a.split(' '); h = len(w) // 2
    return ' '.join(w[:h]) if len(w) % 2 == 0 and w[:h] == w[h:] else a  # Commons sometimes repeats the name


if os.environ.get('CANDIDATES'):
    # up to 6 photos per landmark without one, saved uncropped in pipeline/candidates/ to be checked by eye
    os.makedirs('pipeline/candidates', exist_ok=True); found = {}
    for k, v in L.items():
        if k in photos or k in PICK:
            continue
        q = SEARCH.get(k) or v['n'] + ' Nice'
        d = get('https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrlimit=10&prop=imageinfo&iiprop=url|mime&iiurlwidth=500&format=json&gsrsearch=' + urllib.parse.quote(q))
        pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
        n = 0
        for pg in pages:
            ii = (pg.get('imageinfo') or [{}])[0]
            if ii.get('mime') not in ('image/jpeg', 'image/png') or n >= 6:
                continue
            Image.open(io.BytesIO(get(ii['thumburl'], binary=True))).convert('RGB').save(f'pipeline/candidates/{k}_{n}.jpg', quality=70)
            found[f'{k}_{n}'] = pg['title'][5:]; n += 1
        print(v['n'], n, 'candidates')
    json.dump(found, open('pipeline/candidates/candidates.json', 'w'), ensure_ascii=False, indent=0)
    sys.exit()

todo = {k: v for k, v in L.items() if k not in photos and (k not in SKIP or k in PICK)}
print(len(L), 'landmarks in the book,', len(todo), 'without a photo')
wd = p18(sorted({v['wd'] for v in todo.values() if v.get('wd')}))
for k, v in sorted(todo.items(), key=lambda kv: -len(kv[1].get('wd') or '')):
    f, frt = wd.get(v.get('wd'), (None, None))
    f = PICK.get(k, f)
    if not f and k not in PICK:
        f = wiki_image(frt or v['n'])
    if not f or not re.search(r'\.(jpe?g|png|webp|tiff?)$', f, re.I):
        print('no photo:', v['n']); continue
    info = get('https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=500&format=json&titles=' + urllib.parse.quote('File:' + f))
    page = next(iter(info['query']['pages'].values()))
    if 'imageinfo' not in page:
        print('no file:', v['n'], f); continue
    ii = page['imageinfo'][0]; meta = ii.get('extmetadata', {})
    img = Image.open(io.BytesIO(get(ii.get('thumburl') or ii['url'], binary=True))).convert('RGB')
    w, h = img.size; r = 3 / 2
    if w / h > r:
        nw = int(h * r); img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / r); top = max(0, int((h - nh) * 0.35)); img = img.crop((0, top, w, top + nh))
    img.resize((480, 320), Image.LANCZOS).save(f'{OUT}/{k}.jpg', quality=78)
    photos[k] = {'f': f, 'a': plain(meta.get('Artist', {}).get('value'))[:80], 'l': plain(meta.get('LicenseShortName', {}).get('value'))}
    json.dump(photos, open(INDEX, 'w'), ensure_ascii=False, indent=0)
    print('ok', v['n'], '|', photos[k]['a'], '|', photos[k]['l'])
print(len(photos), 'of', len(L), 'landmarks have a photo. Commit app/postcards and app/data/photos.json.')
