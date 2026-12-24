"""Report missing public origins without loading GIS libraries or contacting providers."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT/'site'/'geo'


def pending(properties, places, geo):
    ready = {(q['name'],q['lat'],q['lon']) for q in places if (geo/q['iso']).is_file()}
    return sorted({(loc['municipality'],loc['lat'],loc['lon']) for loc in properties
                   if loc['lat'] is not None} - ready)


if __name__ == '__main__':
    locations = [json.loads(path.read_text())['location'] for path in (ROOT/'data/properties').glob('*.json')]
    print(len(pending(locations,json.loads((GEO/'places.json').read_text())['places'],GEO)))
