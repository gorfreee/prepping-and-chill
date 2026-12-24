"""Incremental, per-public-origin refresh. See docs/map.md for sources and coverage."""
from pathlib import Path
import datetime as dt
import io
import json
import math
import os
import sys
import time

import numpy as np
import gzip
import requests
from PIL import Image
from shapely.geometry import shape, Point
from shapely import set_precision, to_geojson

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'site/geo'
CACHE = Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/".cache/prepping-chill"
CACHE.mkdir(exist_ok=True, parents=True)
OUT.mkdir(exist_ok=True)
HEADERS = {'User-Agent': 'PreppingAndChill/1.0 (https://github.com/gorfreee/prepping-and-chill)'}
MADRID = (40.4168, -3.7038)
locations = {}
provinces = {}
for path in sorted((ROOT / 'data/properties').glob('*.json')):
    loc = json.loads(path.read_text())['location']
    if loc['lat'] is not None:
        locations[(loc['lat'], loc['lon'])] = loc['municipality']
        provinces[(loc['lat'], loc['lon'])] = loc['province']


def compact(value):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def get(cache_key, url, params=None):
    target = CACHE / cache_key
    if not target.exists():
        time.sleep(1.1)
        r = requests.get(url, params=params, timeout=100, headers=HEADERS,
                         verify=os.getenv('SSL_CERT_FILE', True))
        r.raise_for_status()
        target.write_bytes(r.content)
    return target.read_bytes()


def contours(lat, lon):
    args = dict(locations=[dict(lat=lat, lon=lon)], costing='auto',
                contours=[dict(time=n) for n in (15, 30, 45, 60)], polygons=True, generalize=250)
    raw = json.loads(get(f'iso-{lat}-{lon}.json', 'https://valhalla1.openstreetmap.de/isochrone',
                         {'json': compact(args)}))
    result = {}
    for feature in raw['features']:
        n = int(feature['properties']['contour'])
        geom = set_precision(shape(feature['geometry']).buffer(0).simplify(.0015), .0001)
        if geom.geom_type not in ('Polygon', 'MultiPolygon') or not geom.covers(Point(lon, lat)):
            raise ValueError(f'Invalid contour {n} at {lat}')
        result[n] = json.loads(to_geojson(geom))
    if sorted(result) != [15, 30, 45, 60]:
        raise ValueError('Missing contours')
    name = f'iso-{lat}-{lon}.json'
    (OUT / name).write_text(compact(result))
    return name


def climate(lat, lon):
    fields = ['temperature_2m_min','temperature_2m_max','precipitation_sum','snowfall_sum',
              'shortwave_radiation_sum','et0_fao_evapotranspiration']
    args = dict(latitude=lat, longitude=lon, start_date='2016-01-01', end_date='2025-12-31',
                daily=','.join(fields))
    data = json.loads(get(f'meteo-{lat}-{lon}.json','https://archive-api.open-meteo.com/v1/archive',args))
    lo, hi, rain, snow, solar, et = (np.array(data['daily'][f], dtype=float) for f in fields)
    if any(len(x) != 3653 or not np.isfinite(x).all() for x in (lo, hi, rain, snow, solar, et)):
        raise ValueError('Incomplete series')
    return dict(temp=round(float((lo+hi).mean()/2),1), heat=round((hi>=35).sum()/10),
                frost=round((lo<0).sum()/10), rain=round(rain.sum()/10), snow=round(snow.sum()/10),
                solar=round(solar.sum()/36), balance=round((rain-et).sum()/10))


def terrain(lat, lon):
    # Terrarium tiles, Web Mercator z10. Local ground scale at the reference latitude.
    rad = math.radians(lat)
    x = (lon+180)/360*1024
    y = (1-math.asinh(math.tan(rad))/math.pi)*512
    scale = 40075017*math.cos(rad)/1024/256
    radius = math.ceil(10000/scale)
    cx, cy = int(x*256), int(y*256)
    x0, y0 = (cx-radius)//256, (cy-radius)//256
    def tile(i,j):
        url = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/10/{i}/{j}.png'
        rgb = np.asarray(Image.open(io.BytesIO(get(f'{i}-{j}.png',url))).convert('RGB'),float)
        return rgb[:,:,0]*256+rgb[:,:,1]+rgb[:,:,2]/256-32768
    grid = np.block([[tile(i,j) for i in range(x0,(cx+radius)//256+1)]
                     for j in range(y0,(cy+radius)//256+1)])
    row, col = cy-256*y0, cx-256*x0
    yy,xx = np.indices(grid.shape)
    local = grid[np.hypot(xx-col,yy-row)*scale<=10000]
    return dict(alt=round(grid[row,col]), rise=round(local.max()-grid[row,col]),
                relief=round(np.ptp(local)))


# Deliberately omit individual names, contact details, private entrances and addresses.
TAGS = {
    'amenity': {'pharmacy':'pharmacy','veterinary':'vet','fuel':'fuel','clinic':'clinic',
                'doctors':'clinic','hospital':'hospital'},
    'shop': {'supermarket':'market','hypermarket':'market','hardware':'tools','doityourself':'tools',
             'agrarian':'tools','farm_equipment':'tools','car_repair':'garage','convenience':'food'},
    'natural': {'peak':'peak','spring':'spring'},
    'place': {'city':'town','town':'town','village':'town'},
    'highway': {'motorway_junction':'junction','trailhead':'hike'},
    'railway': {'station':'rail','halt':'rail'},
    'information': {'guidepost':'hike'},
    'landuse': {'industrial':'industry'},
}


def km(a,b):
    return math.hypot((a[0]-b[0])*111.2, (a[1]-b[1])*111.2*math.cos(math.radians((a[0]+b[0])/2)))


def classify(points):
    for town in (p for p in points if p[0]=='town'):
        services = [p[0] for p in points if km(p[1:3],town[1:3])<=3]
        s = set(services)
        level = 0
        if s & {'market','food'} and 'pharmacy' in s and s & {'clinic','health'}:
            level = 1
        if level and {'market','fuel','health','tools'} <= s:
            level = 2
        if level>=2 and services.count('market')>=2 and {'vet','urgent','tools'} <= s:
            level = 3
        if level and services.count('market')>=2 and {'hospital','garage','fuel'} <= s:
            level = 4
        town.extend([level,sorted(s-{'town','peak','spring','industry','hike'})])


def routes(origin, destinations):
    coords = ';'.join(f'{lon},{lat}' for lat,lon in [origin,*destinations])
    url = 'https://router.project-osrm.org/table/v1/driving/'+coords
    import hashlib
    name = hashlib.sha256(coords.encode()).hexdigest()[:20]
    r = json.loads(get(name+'.json',url,{'sources':'0','annotations':'duration,distance'}))
    if r['code'] != 'Ok' or r['sources'][0]['distance']>1000:
        raise ValueError('Bad routing origin')
    for i,place in enumerate(r['destinations'][1:],1):
        seconds = r['durations'][0][i]
        yield None if seconds is None or place['distance']>600 else [
            max(1,round(seconds/60)),round(r['distances'][0][i]/1000,1)]


def connections(origin,points):
    candidates = []
    for kind in ('hospital','urgent','health','pharmacy','market','chain','fuel','rail','junction','vet',
                 'tools','garage','town'):
        eligible = [p for p in points if p[0]==kind and (kind!='town' or p[4]>=3)]
        candidates.extend(sorted(eligible,key=lambda p:km(origin,p[1:3]))[:4])
    coords = list(dict.fromkeys(tuple(p[1:3]) for p in candidates))
    times = dict(zip(coords,routes(origin,coords),strict=True))
    best = {}
    for kind,a,b,name,*rest in candidates:
        trip = times[a,b]
        if trip and (kind not in best or trip<best[kind][:2]):
            best[kind] = [*trip,name,a,b]
    return best


def archive(key):
    return json.loads(gzip.decompress((ROOT/'data'/'atlas'/(key+'.json.gz')).read_bytes()))


def water_distances(origins):
    from shapely.geometry import LineString
    from shapely import transform
    from pyproj import Transformer
    project = Transformer.from_crs(4326,25830,always_xy=True).transform
    refs = {p:Point(*project(p[1],p[0])) for p in origins}
    results = {p:{} for p in origins}
    for kind,name,coords in archive('water0')+archive('water1'):
        geom = LineString(coords)
        x,y,X,Y = geom.bounds
        line = None
        for p,origin in refs.items():
            if not (x-.5<p[1]<X+.5 and y-.33<p[0]<Y+.33): continue
            if line is None: line = transform(geom,project,interleaved=False)
            d = round(origin.distance(line)/1000,1)
            if d<=35 and d<results[p].get(kind,[36])[0]:
                results[p][kind]=[d,name]
    return results


def published():
    return json.loads((OUT/'places.json').read_text())['places']


def missing(old):
    done = {(q['lat'],q['lon'],q['name']) for q in old if (OUT/q['iso']).is_file()}
    return {p:n for p,n in locations.items() if (*p,n) not in done}


def refresh():
    old = published()
    pending = locations if '--all' in sys.argv else missing(old)
    if not pending:
        print('No hay orígenes nuevos.')
        return
    towns,points = archive('towns'),archive('points')
    net = archive('municipal')
    water = water_distances(pending)
    for p,name in pending.items():
        try:
            print('Actualizando',name,p,flush=True)
            match = min(towns,key=lambda t:km(p,t[1:3]))
            if km(p,match[1:3])>10:
                raise ValueError('Fuera de la cobertura regional o punto sin identificar')
            metrics = {}
            import unicodedata
            def norm(v):
                return ''.join(x for x in unicodedata.normalize('NFD',v).casefold() if x.isalnum())
            muni = net[match[6]]
            if norm(muni[0])==norm(name):
                metrics = dict(zip(('fiber','four','five'),muni[1:],strict=True))
                metrics = {k:v for k,v in metrics.items() if v is not None}
            trip = next(routes(MADRID,[p]))
            if not trip: raise ValueError('Madrid sin ruta')
            summary = dict(name=name,lat=p[0],lon=p[1],iso=contours(*p),madrid=trip,
                           trips=connections(p,points+towns),**metrics,**water[p],**terrain(*p),**climate(*p))
            old = [q for q in old if (q['lat'],q['lon'],q['name'])!=(*p,name)]
            old.append(summary)
            target = OUT/'places.json'
            tmp = target.with_suffix('.tmp')
            tmp.write_text(compact(dict(updated=str(dt.date.today()),places=old)))
            tmp.replace(target)
        except Exception as e:
            print('Pendiente',name,str(e)[:180],flush=True)
    if missing(old):
        print('Entornos pendientes:',list(missing(old).values()))
        sys.exit(1)


if __name__=='__main__':
    refresh()
