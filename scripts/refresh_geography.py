"""Optional, offline-first refresh of map data. See docs/map.md for sources and coverage."""
from pathlib import Path
import datetime as dt
import io
import json
import math
import os
import sys
import time

import numpy as np
import osmium
import requests
from PIL import Image
from shapely.geometry import shape, Point
from shapely import set_precision, to_geojson

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'site/geo'
CACHE = Path(sys.argv[1])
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
        r = requests.get(url, params=params, timeout=70, headers=HEADERS,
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


if __name__ == '__main__' and '--environment' in sys.argv:
    for (lat,lon), town in locations.items():
        for func in (contours, terrain, climate):
            print(town,func.__name__,flush=True)
            print(func(lat,lon),flush=True)
    sys.exit(0)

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


def nearby(p):
    return min(km(p,q) for q in locations) <= 35


def osm(paths):
    points = {}
    for path in paths:
        f = osmium.FileProcessor(path).with_locations().with_filter(
            osmium.filter.TagFilter(*[(k,t) for k,d in TAGS.items() for t in d]))
        print(path, f.header.get('osmosis_replication_timestamp'),flush=True)
        for obj in f:
            if obj.is_relation() or obj.tags.get('access') in ('private','no'):
                continue
            if obj.is_node():
                a,b = obj.location.lat,obj.location.lon
            else:
                coords = [(v.lat,v.lon) for v in obj.nodes if v.location.valid()]
                if not coords:
                    continue
                a,b = np.mean(coords,axis=0)
            p = (round(float(a),5),round(float(b),5))
            if not nearby(p):
                continue
            t = obj.tags
            typ = next(d[t[k]] for k,d in TAGS.items() if t.get(k) in d)
            name = t.get('name','') if typ in ('town','peak','rail','hospital','market','spring') else ''
            if typ == 'junction':
                name = t.get('ref','')
            if typ == 'town' and (not name or obj.is_way()):
                continue
            if typ == 'hospital' and ('Cruz Roja' in name or not name):
                continue
            if typ == 'hike' and t.get('hiking') == 'no':
                continue
            if name in ('Centro Salud Valtierra','Decathlon Tudela','Metalistas Perez','Aceite Artajo'):
                continue
            if typ=='market' and name.lower() in ('mercadona','lidl','aldi','carrefour','maxi dia'):
                points['chain'+str(obj.id)] = ['chain',*p,name]
            points[obj.type_str()+str(obj.id)] = [typ,*p,name]
    return list(points.values())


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


def water_distances(paths):
    from shapely.geometry import LineString
    from pyproj import Transformer
    project = Transformer.from_crs(4326,25830,always_xy=True).transform
    origins = {p:Point(*project(p[1],p[0])) for p in locations}
    results = {p:{} for p in locations}
    for path in paths:
        ways = osmium.FileProcessor(path).with_locations().with_filter(
            osmium.filter.TagFilter(('waterway','river'),('water','reservoir'),('landuse','reservoir')))
        for w in ways:
            if not w.is_way() or w.tags.get('intermittent')=='yes':
                continue
            coords = [project(v.lon,v.lat) for v in w.nodes if v.location.valid()]
            if len(coords)<2:
                continue
            kind = 'river' if w.tags.get('waterway')=='river' else 'reservoir'
            line = LineString(coords)
            for p,origin in origins.items():
                distance = round(origin.distance(line)/1000,1)
                if distance<=35 and distance<results[p].get(kind,[36])[0]:
                    results[p][kind] = [distance,w.tags.get('name','')]
    return results


def broadband():
    import openpyxl
    book = openpyxl.load_workbook(io.BytesIO(get('net.xlsx','https://digital.gob.es/content/dam/portal-mtdfp/avance-digital/telecomunicacion-e-infraestructuras-digitales/areas_interes/banda-ancha/cobertura/documents/Cobertura_BA_Espa%C3%B1a_2021-2025_MUN_PROV_CCAA_Nacional_datosgob_DEF.xlsx')), read_only=True, data_only=True)
    records = book['Municipio_%hogar'].values
    header = next(records)
    fields = {'fiber':13,'four':30,'five':33}
    assert all('2025' in header[i] for i in fields.values())
    return {(r[1],r[3]):{k:round(r[i]*100,1) for k,i in fields.items() if isinstance(r[i],(float,int))}
            for r in records if r[3] in locations.values()}


def reference_data():
    net = broadband()
    from pyproj import Transformer
    transform = Transformer.from_crs(25830,4326,always_xy=True).transform
    points = osm(sys.argv[2:])
    for resource,kind in [(286,'health'),(287,'hospital')]:
        url = f'https://opendata.aragon.es/GA_OD_Core/download?resource_id={resource}&formato=json'
        for f in json.loads(get(f'{resource}.json',url))['features']:
            lon,lat = transform(*f['geometry']['coordinates'])
            p = [round(lat,5),round(lon,5)]
            if not nearby(p):
                continue
            name = f['properties']['nombre'].title().replace('C.S.', 'Centro de salud')
            if kind=='hospital' and 'Ernest Lluch' not in name:
                continue
            points = [v for v in points if not (
                v[0] in ({'hospital'} if kind=='hospital' else {'health','clinic'}) and km(p,v[1:3])<.25)]
            points.append([kind,*p,name])
            if kind=='health' or 'Ernest Lluch' in name:
                points.append(['urgent',*p,name])
    # Public storefronts cross-checked with CartoCiudad. Sources in docs/map.md.
    extra = [['vet',41.35003,-1.64268,''],['vet',41.90676,-1.72210,''],
             ['pharmacy',41.90655,-1.72299,''],['tools',41.34976,-1.64036,''],
             ['tools',41.90373,-1.72644,'']]
    points.extend(v for v in extra if nearby(v[1:3]))
    points.sort()
    classify(points)
    print('Services',[(v[3],v[4]) for v in points if v[0]=='town' and v[4]],flush=True)
    print('Hospitals',[v for v in points if v[0]=='hospital'],flush=True)
    (OUT/'points.json').write_text(compact(points))
    water = water_distances(sys.argv[2:])
    madrid = list(routes(MADRID, list(locations)))
    summaries = []
    for (p,name),trip in zip(locations.items(),madrid,strict=True):
        print(name,trip,flush=True)
        best = connections(p,points)
        print(best,flush=True)
        summaries.append(dict(name=name,lat=p[0],lon=p[1],iso=contours(*p),madrid=trip,
                              trips=best,**net.get((provinces[p],name),{}),**water[p],**terrain(*p),**climate(*p)))
    (OUT/'places.json').write_text(compact(dict(updated=str(dt.date.today()),places=summaries)))


if __name__ == '__main__':
    reference_data()
