"""Public STAC query, provenance and candidate selection (stdlib only)."""
import csv
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

API = 'https://earth-search.aws.element84.com/v1/search'
COLLECTION = 'sentinel-2-l2a'
BBOX = (73.45, 4.14, 73.60, 4.30)
PERIOD = '2021-01-01T00:00:00Z/2021-04-30T23:59:59Z'
BANDS = ('blue', 'green', 'red', 'nir', 'swir16', 'swir22', 'scl')


def fetch_json(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent': 'Maldives-Geospatial-ML/0.1'}), timeout=45) as response:
                return json.load(response)
        except (URLError, TimeoutError, ValueError) as exc:
            if isinstance(exc, HTTPError) and exc.code not in (429, 500, 502, 503, 504):
                raise
            if attempt == 2:
                raise RuntimeError(f'STAC request failed: {url}') from exc
            time.sleep(2**attempt)


def search(bbox=BBOX, period=PERIOD):
    url = API + '?' + urlencode({'collections': COLLECTION, 'bbox': ','.join(map(str, bbox)),
                                'datetime': period, 'limit': 100})
    features, visited = {}, set()
    while url:
        if url in visited or len(visited) >= 30:
            raise RuntimeError('STAC pagination did not terminate')
        visited.add(url)
        page = fetch_json(url)
        if 'features' not in page:
            raise ValueError(f'Unexpected STAC response: {list(page)}')
        for f in page['features']:
            features[f['id']] = f
        links = [l for l in page.get('links', []) if l['rel'] == 'next']
        if links and links[0].get('method', 'GET') != 'GET':
            raise ValueError('Unexpected non-GET next page')
        url = links[0]['href'] if links else None
    if not features:
        raise RuntimeError('No real scenes found; check bbox and dates')
    return {'type':'FeatureCollection', 'features': list(features.values()),
            'query': {'bbox': list(bbox), 'datetime': period, 'collection': COLLECTION, 'endpoint': API}}


def inventory(snapshot):
    bbox = snapshot['query']['bbox']
    rows = []
    for f in snapshot['features']:
        b = f.get('bbox', [])
        props = f.get('properties', {})
        missing = [k for k in BANDS if k not in f.get('assets', {})]
        full = len(b) == 4 and b[0] <= bbox[0] and b[1] <= bbox[1] and b[2] >= bbox[2] and b[3] >= bbox[3]
        rows.append({'id': f['id'], 'datetime': props.get('datetime'), 'cloud_cover_tile': props.get('eo:cloud_cover'),
                     'bbox_covers_aoi': full, 'missing_assets': ','.join(missing),
                     'eligible_bbox': full and not missing})
    return sorted(rows, key=lambda x:(not x['eligible_bbox'], x['cloud_cover_tile'] if x['cloud_cover_tile'] is not None else 101, x['id']))


def save_snapshot(snapshot, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'stac_items.geojson').write_text(json.dumps(snapshot, ensure_ascii=False), encoding='utf-8')
    rows = inventory(snapshot)
    with (folder/'scene_inventory.csv').open('w', encoding='utf-8', newline='') as stream:
        writer=csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return rows

if __name__ == '__main__':
    root=Path(__file__).resolve().parents[1]
    result=search()
    rows=save_snapshot(result,root/'data/catalog')
    print(f'Found {len(rows)} STAC items')
    for row in rows[:5]:
        print(row)
