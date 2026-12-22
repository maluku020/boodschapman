#!/usr/bin/env python3
"""BOODSCHAPMAN – alle supermarkten van Nederland (uit OpenStreetMap) als stores.json.

De app gebruikt dit voor "Dichtbij" en "Onderweg", zodat je telefoon niet zelf de
(soms trage of drukke) Overpass-dienst hoeft te vragen. Draait in de dagelijkse taak,
maar haalt de lijst maar 1× per week opnieuw op (supermarkten verhuizen niet vaak).

Gebruik:  python3 stores.py <uitvoermap> [<bestaand stores.json>]
Uitvoer:  stores.json = {"built": "...", "count": n, "s": [[keten, lat, lon, naam, straat, to_go], ...]}
Data: © OpenStreetMap-bijdragers (ODbL).
"""
import json, os, re, sys, time, datetime, urllib.request, urllib.parse

ENDPOINTS = ['https://overpass-api.de/api/interpreter',
             'https://overpass.private.coffee/api/interpreter',
             'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
QUERY = ('[out:json][timeout:300];area["ISO3166-1"="NL"][admin_level=2]->.nl;'
         'nwr["shop"="supermarket"](area.nl);out center tags;')
MAX_AGE_DAYS = 7

# zelfde ketens als in de app (app.js → CHAINS[k].osm)
CHAINS = [
    ('ah', r'albert heijn|^ah\b|\bah to go\b'), ('jumbo', r'jumbo'), ('lidl', r'lidl'), ('dirk', r'dirk'),
    ('plus', r'^plus\b|\bplus\b'), ('hoogvliet', r'hoogvliet'), ('dekamarkt', r'deka'), ('spar', r'\bspar\b'),
    ('vomar', r'vomar'), ('poiesz', r'poiesz'), ('aldi', r'\baldi\b'), ('ekoplaza', r'ekoplaza'),
]
CHAINS = [(k, re.compile(rx)) for k, rx in CHAINS]


def chain_of(tags):
    for field in (tags.get('brand'), tags.get('name'), tags.get('brand:nl')):
        t = (field or '').strip().lower()
        if not t:
            continue
        for k, rx in CHAINS:
            if rx.search(t):
                return k
    return None


def fetch():
    body = urllib.parse.urlencode({'data': QUERY}).encode()
    last = None
    for url in ENDPOINTS:
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, data=body, headers={
                    'User-Agent': 'BOODSCHAPMAN/1.0 (persoonlijke boodschappen-app; github.com/maluku020/boodschapman)'})
                with urllib.request.urlopen(req, timeout=360) as r:
                    return json.loads(r.read())
            except Exception as e:  # druk of stuk: even wachten, of de volgende dienst
                last = e
                print('Overpass mislukt:', url, e)
                time.sleep(20)
    raise SystemExit('Geen Overpass-dienst bereikbaar: %s' % last)


def main(outdir, existing=None):
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, 'stores.json')
    if existing and os.path.exists(existing):
        try:
            old = json.load(open(existing, encoding='utf-8'))
            age = datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(old['built'])
            if age.days < MAX_AGE_DAYS and old.get('count', 0) > 1000:
                print('stores.json is nog vers (%d dagen), hergebruiken' % age.days)
                json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
                return
        except Exception as e:
            print('bestaande stores.json onbruikbaar:', e)
    try:
        data = fetch()
    except SystemExit as e:
        # lukt het niet, dan de oude lijst houden (als die er is)
        if existing and os.path.exists(existing):
            print(e, '→ oude lijst houden')
            json.dump(json.load(open(existing, encoding='utf-8')), open(out, 'w', encoding='utf-8'),
                      ensure_ascii=False, separators=(',', ':'))
            return
        raise
    rows, seen = [], set()
    for el in data.get('elements', []):
        t = el.get('tags') or {}
        lat = el.get('lat') or (el.get('center') or {}).get('lat')
        lon = el.get('lon') or (el.get('center') or {}).get('lon')
        if lat is None or lon is None:
            continue
        ch = chain_of(t)
        if not ch:
            continue
        k = (ch, round(lat * 2000), round(lon * 2000))
        if k in seen:
            continue
        seen.add(k)
        name = (t.get('name') or '').strip()[:60]
        street = ''
        if t.get('addr:street'):
            street = (t['addr:street'] + (' ' + t['addr:housenumber'] if t.get('addr:housenumber') else ''))[:60]
        rows.append([ch, round(lat, 5), round(lon, 5), name, street, 1 if re.search(r'to go', name, re.I) else 0])
    if len(rows) < 1000:
        raise SystemExit('Te weinig supermarkten (%d): klopt niet' % len(rows))
    res = {'built': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
           'source': '© OpenStreetMap-bijdragers (ODbL)', 'count': len(rows), 's': rows}
    json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    per = {}
    for r in rows:
        per[r[0]] = per.get(r[0], 0) + 1
    print('supermarkten:', len(rows), per)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
