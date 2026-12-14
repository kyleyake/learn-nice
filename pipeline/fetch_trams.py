"""Tram lines and stops of Nice from OpenStreetMap (Overpass API), for the map and the tram chapter.

Run by the 'OSM data' GitHub workflow (Overpass is unreachable from the cloud build machine), or anywhere:
    python3 pipeline/fetch_trams.py
Writes app/data/trams.json: lines (ref, colour, name, coordinates) and stops (name, position, lines).
Data © OpenStreetMap contributors, ODbL.
"""
import json, time, urllib.request, urllib.parse

UA = {'User-Agent': 'LearnNiceMapBuild/1.0 (https://github.com/kyleyake/learn-nice; tram lines for a study map)'}
Q = '[out:json][timeout:120];rel(43.64,7.15,43.79,7.34)["route"="tram"];out body;>;out body qt;'
d = None
for attempt in range(8):  # Overpass is often busy: try both servers, waiting longer each time
    url = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'][attempt % 2]
    try:
        req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': Q}).encode(), headers=UA)
        d = json.load(urllib.request.urlopen(req, timeout=200)); break
    except Exception as e:
        print(url, e); time.sleep(30 * (attempt + 1))
if d is None:
    raise SystemExit('Overpass did not answer')
nodes = {e['id']: e for e in d['elements'] if e['type'] == 'node'}
ways = {e['id']: e for e in d['elements'] if e['type'] == 'way'}
rels = [e for e in d['elements'] if e['type'] == 'relation']
lines, stops = {}, {}
for r in rels:
    t = r.get('tags', {}); ref = t.get('ref', '?')
    L = lines.setdefault(ref, {'ref': ref, 'colour': t.get('colour'), 'name': t.get('name'), 'ways': set()})
    L['colour'] = L['colour'] or t.get('colour')
    for m in r['members']:
        if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward'):
            L['ways'].add(m['ref'])
        elif m['type'] == 'node' and m['role'].startswith('stop') or m['role'].startswith('platform') and m['type'] == 'node':
            n = nodes.get(m['ref'])
            if not n:
                continue
            nm = (n.get('tags') or {}).get('name')
            if not nm:
                continue
            s = stops.setdefault(nm, {'n': nm, 'pts': [], 'lines': set()})
            s['pts'].append((n['lon'], n['lat'])); s['lines'].add(ref)
out = {'lines': [], 'stops': []}
for L in sorted(lines.values(), key=lambda L: L['ref']):
    coords = [[[round(nodes[n]['lon'], 6), round(nodes[n]['lat'], 6)] for n in ways[w]['nodes'] if n in nodes] for w in L['ways'] if w in ways]
    out['lines'].append({'ref': L['ref'], 'colour': L['colour'], 'name': L['name'], 'c': [c for c in coords if len(c) > 1]})
for s in stops.values():
    p = [round(sum(x for x, _ in s['pts']) / len(s['pts']), 6), round(sum(y for _, y in s['pts']) / len(s['pts']), 6)]
    out['stops'].append({'n': s['n'], 'p': p, 'lines': sorted(s['lines'])})
json.dump(out, open('app/data/trams.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out['lines']), 'lines', [(L['ref'], L['colour'], len(L['c'])) for L in out['lines']], len(out['stops']), 'stops')
