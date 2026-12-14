"""Reference photos for modelling buildings: Wikimedia Commons search results, 900 px wide, into pipeline/refs/<slug>/.
Run by the 'Reference photos' workflow on GitHub (Wikimedia blocks the cloud machine). QUERIES: searches separated by '|'.
For looking at only: delete the folder once the model is done."""
import json, os, re, time, urllib.parse, urllib.request
UA = 'learn-nice/1.0 (https://github.com/kyleyake/learn-nice; reference photos)'
API = 'https://commons.wikimedia.org/w/api.php'
def get(url):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60).read()
        except Exception as e:
            print('retry', e); time.sleep(15 * (i + 1))
    return None
for q in [x.strip() for x in os.environ.get('QUERIES', '').split('|') if x.strip()]:
    slug = re.sub(r'[^a-z0-9]+', '-', q.lower()).strip('-')[:50]
    d = os.path.join('pipeline', 'refs', slug); os.makedirs(d, exist_ok=True)
    r = get(API + '?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6,
        'gsrsearch': q + ' filetype:bitmap', 'gsrlimit': int(os.environ.get('LIMIT', '10')), 'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'iiurlwidth': 900}))
    pages = sorted(json.loads(r).get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0)) if r else []
    credits = []
    for i, p in enumerate(pages):
        ii = p['imageinfo'][0]; img = get(ii.get('thumburl') or ii['url']); time.sleep(3)
        if not img: continue
        open(os.path.join(d, f'{i:02d}.jpg'), 'wb').write(img)
        m = ii.get('extmetadata', {})
        credits.append(f"{i:02d}.jpg\t{p['title']}\t{re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', ''))}\t{m.get('LicenseShortName', {}).get('value', '')}")
    open(os.path.join(d, 'credits.tsv'), 'w').write('\n'.join(credits) + '\n')
    print(q, len(credits))
