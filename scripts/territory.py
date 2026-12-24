"""Generate the offline atlas edition. Temporary inputs are kept outside the project."""
from collections import defaultdict, Counter
import gzip
import json
import math
import sys
import unicodedata
from pathlib import Path

import openpyxl
import osmium
import shapely as shp
from shapely.geometry import shape, Point, LineString
from pyproj import Transformer
import refresh_geography as g

CACHE = g.CACHE
CODES = set('16 19 22 26 28 31 42 44 50'.split())
REGIONS = 'aragon castilla-leon castilla-la-mancha madrid navarra la-rioja cataluna valencia pais-vasco'.split()


def boundaries():
    with (CACHE/'lau2.json').open() as file:
        data = json.load(file)
    return {f['properties']['GISCO_ID'][3:]: (f['properties']['LAU_NAME'],shp.make_valid(shape(f['geometry'])))
            for f in data['features'] if f['properties']['GISCO_ID'][:5] in {'ES_'+c for c in CODES}}


def extract():
    # Keep a generous bounding box here. Clip precisely after combining the regions.
    tags = {**g.TAGS,'place':{**g.TAGS['place'],'hamlet':'town'},
            'healthcare':{'pharmacy':'pharmacy','centre':'health','clinic':'clinic','hospital':'hospital'},
            'waterway':{'river':'river'},'water':{'reservoir':'reservoir'}}
    tags['landuse'] = {**tags['landuse'],'reservoir':'reservoir'}
    for reg in REGIONS:
        target = CACHE/(reg+'.ndjson.gz')
        if target.exists():
            continue
        f = osmium.FileProcessor(CACHE/(reg+'.pbf')).with_locations().with_filter(
            osmium.filter.TagFilter(*[(k,t) for k,d in tags.items() for t in d]))
        print(reg, f.header.get('osmosis_replication_timestamp'),flush=True)
        with gzip.open(target.with_suffix('.tmp'),'wt') as out:
            for obj in f:
                t = obj.tags
                if obj.is_relation() or t.get('access') in ('private','no'):
                    continue
                kind = next(d[t[k]] for k,d in tags.items() if t.get(k) in d)
                if obj.is_node():
                    a,b = obj.location.lat,obj.location.lon
                else:
                    coords = [(v.lon,v.lat) for v in obj.nodes if v.location.valid()]
                    if len(coords)<2:
                        continue
                    b,a = LineString(coords).centroid.coords[0]
                if not 39<a<43.7 or not -5<b<1.4:
                    continue
                name = t.get('name','')
                if kind in ('river','reservoir'):
                    if obj.is_way() and t.get('intermittent')!='yes':
                        print(g.compact([obj.id,kind,name,coords]),file=out)
                    continue
                if kind=='town' and (not name or obj.is_way()):
                    continue
                if kind=='hospital' and ('Cruz Roja' in name or not name):
                    continue
                if kind=='hike' and t.get('hiking')=='no':
                    continue
                if name in ('Centro Salud Valtierra','Decathlon Tudela','Metalistas Perez','Aceite Artajo'):
                    continue
                if kind=='clinic' and name.lower().startswith(('centro de salud','centro salud','centro de saúde')):
                    kind='health'
                if kind not in ('town','peak','rail','hospital','market','spring','health'):
                    name = t.get('ref','') if kind=='junction' else ''
                print(g.compact([obj.type_str()+str(obj.id),kind,round(a,5),round(b,5),name]),file=out)
        target.with_suffix('.tmp').replace(target)



DATA = g.ROOT/'data'/'atlas'
PROVINCES = dict(zip('16 19 22 26 28 31 42 44 50'.split(),
                     ('Cuenca','Guadalajara','Huesca','La Rioja','Madrid','Navarra','Soria','Teruel','Zaragoza')))


def save(key, data):
    DATA.mkdir(exist_ok=True)
    (DATA/(key+'.json.gz')).write_bytes(gzip.compress(g.compact(data).encode(),mtime=0))


def norm(s):
    return ''.join(x for x in unicodedata.normalize('NFD',s or '').casefold() if x.isalnum())


def network():
    records = openpyxl.load_workbook(CACHE/'net.xlsx',read_only=True,data_only=True)['Municipio_%hogar'].values
    fields = [13,30,33]
    header = next(records)
    assert all('2025' in header[i] for i in fields)
    return {str(r[2]).zfill(5):[round(r[i]*100,1) if isinstance(r[i],(float,int)) else None for i in fields]
            for r in records if str(r[2])[:2] in CODES}


def healthcare(towns, points):
    # The national directories identify settlements but do not publish GPS coordinates.
    # Retain exact public markers where known. Otherwise report *one* approximate
    # service per locality and category, explicitly identified in the UI.
    lookup = defaultdict(set)
    for _,a,b,name,code in towns:
        if code:
            for n in name.split('/'):
                lookup[code[:2],norm(n)].add((a,b,code))
    provincial = {norm(n):c for c,n in PROVINCES.items()}
    provincial['riojala']='26'
    for resource,kind in [(286,'health'),(287,'hospital')]:
        url = f'https://opendata.aragon.es/GA_OD_Core/download?resource_id={resource}&formato=json'
        convert = Transformer.from_crs(25830,4326,always_xy=True).transform
        for f in json.loads(g.get(f'{resource}.json',url))['features']:
            lon,lat = convert(*f['geometry']['coordinates'])
            name = f['properties']['nombre'].title().replace('C.S.', 'Centro de salud')
            if not (39.8<lat<43 and -2.3<lon<1): continue
            points.append([kind,round(lat,5),round(lon,5),name])
    known = defaultdict(list)
    for p in points:
        if p[0] in ('health','clinic','hospital'):
            known[p[0]].append(p)
    added = set()
    for urgent in (False,True):
        file = '2026_C_Catal_'+('disp_urg' if urgent else 'Centros_AP')+'.xlsx'
        rows = openpyxl.load_workbook(CACHE/file,read_only=True,data_only=True)['Catálogo - 2026'].values
        next(rows)
        for row in rows:
            prov = provincial.get(norm(row[1]))
            if not prov: continue
            locality = row[8 if urgent else 11] or row[2 if urgent else 4]
            refs = lookup[prov,norm(locality.split('/')[0])]
            if len(refs)!=1: continue
            lat,lon,code = next(iter(refs))
            kind = 'urgent' if urgent else 'health' if row[7]=='CENTRO SALUD' else 'clinic'
            key = kind,lat,lon
            if key in added: continue
            added.add(key)
            if any(g.km((lat,lon),p[1:3])<1.2 for p in known[kind]): continue
            points.append([kind,lat,lon,'Núcleo aproximado · '+locality.title()])


def compile_data(munis):
    domain = shp.union_all([v[1] for v in munis.values()]).buffer(.24)
    shp.prepare(domain)
    ids,polys = list(munis),[v[1] for v in munis.values()]
    index = shp.STRtree(polys)
    def code(a,b):
        match = index.query(Point(b,a),predicate='intersects')
        return ids[match[0]] if match.size else ''
    raw,water = {},{}
    for reg in REGIONS:
        with gzip.open(CACHE/(reg+'.ndjson.gz'),'rt') as file:
            for line in file:
                key,k,*rest = json.loads(line)
                if k in ('river','reservoir'):
                    geom = LineString(rest[1])
                    if domain.intersects(geom):
                        water[key]=[k,rest[0],[[round(x,5),round(y,5)] for x,y in geom.simplify(.00018).coords]]
                elif shp.contains_xy(domain,rest[1],rest[0]):
                    raw[key] = [k,*rest]
    for i in range(2):
        save(f'water{i}',list(water.values())[i::2])
    towns,points = [],[]
    for k,a,b,name in raw.values():
        if k=='town':
            towns.append([k,a,b,name,code(a,b)])
        else:
            points.append([k,a,b,name])
            if k=='market' and norm(name) in ('mercadona','lidl','aldi','carrefour','maxidia'):
                points.append(['chain',a,b,name])
    healthcare(towns,points)
    points.extend([['vet',41.35003,-1.64268,''],['vet',41.90676,-1.72210,''],
                   ['pharmacy',41.90655,-1.72299,''],['tools',41.34976,-1.64036,''],
                   ['tools',41.90373,-1.72644,'']])
    # Deduplicate neighbouring OSM buildings and nodes before counting services.
    kept = []
    cells = defaultdict(list)
    def neighbours(a,b):
        for i in range(math.floor(a*10)-1,math.floor(a*10)+2):
            for j in range(math.floor(b*10)-1,math.floor(b*10)+2):
                yield from cells[i,j]
    for p in sorted(points,key=lambda x:(x[0],-len(x[3]),x[1],x[2])):
        k,a,b,n = p
        if any(q[0]==k and g.km((a,b),q[1:3])<(.15 if k=='hospital' else .035)
               and (k=='hospital' or not n or n==q[3]) for q in neighbours(a,b)): continue
        kept.append(p)
        cells[math.floor(a*10),math.floor(b*10)].append(p)
    places = []
    for k,a,b,name,c in sorted(towns):
        # Generalised LAU boundaries cut across these two urban centres.
        c = {'San Fernando de Henares':'28130','Salduero':'42161'}.get(name,c)
        if not c: continue
        p = [k,a,b,name]
        g.classify([p,*neighbours(a,b)])
        p.append(c)
        places.append(p)
    print(Counter(p[0] for p in kept),Counter(p[6][:2] for p in places),Counter(p[4] for p in places))
    save('towns',places)
    save('points',kept)
    net = network()
    save('municipal',{c:[name,*net.get(c,[None]*3)] for c,(name,_) in munis.items()})
    print('Municipalities',len(munis),'missing network',len(set(munis)-net.keys()))


if __name__ == '__main__':
    extract()
    compile_data(boundaries())
