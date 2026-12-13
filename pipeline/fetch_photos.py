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
    h = len(a) // 2
    return a[:h].strip() if len(a) % 2 == 0 and a[:h] == a[h:] else a  # Commons sometimes repeats the name


todo = {k: v for k, v in L.items() if k not in photos and k not in SKIP}
print(len(L), 'landmarks in the book,', len(todo), 'without a photo')
wd = p18(sorted({v['wd'] for v in todo.values() if v.get('wd')}))
for k, v in sorted(todo.items(), key=lambda kv: -len(kv[1].get('wd') or '')):
    f, frt = wd.get(v.get('wd'), (None, None))
    if not f:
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
