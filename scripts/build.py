#!/usr/bin/env python3
"""Validate the canonical files and build a deterministic, static Pages catalogue."""
from __future__ import annotations
import argparse
import gzip
import ipaddress
import math
from collections import defaultdict
import datetime as dt
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from jsonschema import Draft202012Validator, FormatChecker
from knowledge import build_knowledge

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "price_eur": "Precio anunciado", "land_m2": "Parcela anunciada",
    "built_m2": "Superficie construida", "bedrooms": "Habitaciones",
    "cultivable_m2": "Superficie cultivable", "travel_minutes_madrid": "Viaje estimado al municipio",
    "services_minutes": "Servicios", "dwelling": "Estado de vivienda",
    "setting": "Entorno", "water": "Agua", "energy": "Energía",
    "climate": "Clima", "legal_status": "Uso residencial",
    "risk": "Riesgos naturales", "access": "Acceso legal y practicable",
    "cost_total_eur": "Coste total estimado", "water_verified": "Agua comprobada",
}
SCHEMA = ROOT / "schema/property.schema.json"

def load(path): return json.loads(path.read_text(encoding="utf-8"))

def complete_gallery(gallery):
    """True only when all observed gallery items have authorised direct links."""
    return (gallery["status"] == "embedded" and bool(gallery.get("authorization"))
            and gallery["count"] is not None
            and gallery["count"] == len(gallery["images"]) > 0)

def validate(p, path, today, seen_ids, seen_urls, seen_external, seen_refs):
    errors = sorted(Draft202012Validator(load(SCHEMA), format_checker=FormatChecker()).iter_errors(p), key=lambda x: str(list(x.path)))
    if errors:
        raise ValueError(f"{path}: " + "; ".join(f"{e.json_path}: {e.message}" for e in errors))
    def require(ok, message):
        if not ok: raise ValueError(f"{path}: {message}")
    require(path.stem == p["id"] and p["id"] not in seen_ids, "ID mismatch/duplicate")
    seen_ids.add(p["id"])
    require(p["reference"] not in seen_refs, "duplicate property reference")
    seen_refs.add(p["reference"])
    sources = {}
    for s in p["sources"]:
        require(s["id"] not in sources, "duplicate source ID")
        sources[s["id"]] = s
        u = urlsplit(s["url"])
        require(u.scheme == "https" and bool(u.hostname) and not u.username and not u.password, "source URL must be public HTTPS")
        require(s["checked_at"] <= p["last_reviewed"] <= today.isoformat(), "future or inconsistent review date")
        if s["kind"] == "listing":
            k = (u.hostname.removeprefix("www."), u.path.rstrip("/"))
            ext = (s["provider"].casefold(), s["external_id"])
            require(k not in seen_urls and ext not in seen_external, "duplicate listing across catalogue or within property")
            seen_urls.add(k); seen_external.add(ext)
    require(any(s["kind"] == "listing" for s in sources.values()), "at least one individual listing required")
    require(p["first_seen"] <= p["last_reviewed"] <= today.isoformat(), "invalid dates")
    gallery_sources = set()
    for gallery in p.get("photo_galleries", []):
        sid = gallery["source"]
        require(sid in sources and sources[sid]["kind"] == "listing" and sources[sid]["method"] != "index",
                "photo gallery must reference an individual listing")
        require(sid not in gallery_sources, "duplicate photo gallery source")
        gallery_sources.add(sid)
        require(p["first_seen"] <= gallery["checked_at"] <= today.isoformat(), "invalid photo gallery date")
        images = gallery["images"]
        require(gallery["count"] is None or gallery["count"] >= len(images), "gallery count smaller than linked images")
        require(len({image["url"] for image in images}) == len(images), "duplicate photo URL")
        for image in images:
            for field in ("url", "thumbnail"):
                if field not in image:
                    continue
                try:
                    u = urlsplit(image[field])
                    host = u.hostname or ""
                    try:
                        public_host = ipaddress.ip_address(host).is_global
                    except ValueError:
                        public_host = "." in host and not host.lower().endswith((".localhost", ".local", ".internal", ".test"))
                    valid = u.scheme == "https" and public_host and not u.username and not u.password and u.port in (None, 443)
                except ValueError:
                    valid = False
                require(valid, "photo URL must be a public HTTPS image link")
    individual_listings = {s["id"] for s in sources.values() if s["kind"] == "listing" and s["method"] != "index"}
    require(gallery_sources == individual_listings, "every individual listing requires an explicit photo gallery status")
    if p["status"] not in {"withdrawn", "rejected"}:
        require(any(complete_gallery(g) for g in p["photo_galleries"]),
                f"{p['reference']}: active property requires at least one complete authorised photo gallery "
                "(observed count must equal linked image count)")
        require(all(complete_gallery(g) for g in p["photo_galleries"] if g["status"] == "embedded"),
                f"{p['reference']}: every embedded gallery must be complete; "
                "use an external or unverified status for an incomplete secondary source")
    f = p["facts"]; evidence = p["evidence"]
    require(set(evidence) == {k for k,v in f.items() if v is not None}, "evidence keys must exactly match known facts")
    for field, e in evidence.items():
        require(e["source"] in sources, f"missing evidence source for {field}")
        verified = ((field == "legal_status" and f[field] in {"verified_residential","incompatible"}) or
                    (field == "water_verified" and f[field] is not None) or
                    (field == "risk" and f[field] in {"acceptable","unacceptable"}) or
                    (field == "access" and f[field] == "verified") or
                    (field == "water" and f[field] == "verified_reliable"))
        if verified:
            require(sources[e["source"]]["kind"] in {"official","document"}, f"{field} requires official/documentary evidence")
    loc = p["location"]
    require((loc["lat"] is None) == (loc["lon"] is None), "coordinates must be both present or absent")
    if loc["lat"] is not None:
        require(loc["precision"] in {"municipality","area"} and loc["source"] in sources, "coordinates require approximate precision and source")
    else:
        require(loc["precision"] is None and loc["source"] is None, "no coordinates means no precision/source")
    if f["cultivable_m2"] is not None and f["land_m2"] is not None:
        require(f["cultivable_m2"] <= f["land_m2"], "cultivable area exceeds land")
    for hkey, valuekey, fact in [("price_history","price_eur",f["price_eur"]),("status_history","status",p["status"])]:
        history=p[hkey]
        require(all(p["first_seen"] <= h["date"] <= p["last_reviewed"] and h["source"] in sources for h in history), f"invalid {hkey} dates/source")
        require([h["date"] for h in history] == sorted(h["date"] for h in history), f"unsorted {hkey}")
        if fact is not None: require(bool(history) and history[-1][valuekey] == fact, f"{hkey} must end at current value")
    if p["status"] == "listed":
        require(any(s["kind"]=="listing" and s["method"]=="individual_page" and s["checked_at"] == p["status_history"][-1]["date"] for s in sources.values()), "listed needs a direct listing observation on status date")

def score(p, policy, today):
    f = p["facts"]; w = policy["weights"]
    price=f["price_eur"]; travel=f["travel_minutes_madrid"]; land=f["land_m2"]
    cap=policy["max_price_eur"]; ideal=policy["preferred_price_eur"]
    factors={
        "price": None if price is None else 1 if price<=ideal else (1-.75*(price-ideal)/(cap-ideal)) if price<=cap else 0,
        "travel": None if travel is None else 1 if travel<=policy["ideal_travel_minutes"] else .5 if travel<=policy["max_travel_minutes"] else 0,
        "land": None if land is None else 1 if policy["preferred_land_min_m2"]<=land<=policy["preferred_land_max_m2"] else .85 if land>policy["preferred_land_max_m2"] else .6 if land>=500 else .2,
        "dwelling": {"habitable":1,"minor_renovation":.8,"renovation_unknown":.4,"major_renovation":.1,"recreation_building":0,"land_only":0}.get(f["dwelling"]),
        "water": {"verified_reliable":1,"claimed_well":.65,"claimed_network":.55,"claimed_irrigation":.35,"none":0}.get(f["water"]),
        "setting": {"edge":1,"isolated":.65,"town":.5}.get(f["setting"]),
        "energy": {"grid_solar":1,"solar":.85,"grid":.65,"preinstallation":.3,"none":0}.get(f["energy"]),
        "climate": {"favorable":1,"moderate":.5,"extreme":0}.get(f["climate"]),
    }
    known=sum(w[k] for k,v in factors.items() if v is not None)
    low=sum(w[k]*v for k,v in factors.items() if v is not None)
    reasons=[]; blockers=[]; alerts=[]
    if price is not None and price>cap: blockers.append("Precio por encima del techo")
    if travel is not None and travel>policy["max_travel_minutes"]: blockers.append("Viaje por encima de 4 h")
    if f["legal_status"]=="incompatible": blockers.append("Uso residencial incompatible")
    if f["risk"]=="unacceptable": blockers.append("Riesgo inaceptable documentado")
    if p["status"]=="rejected": blockers.append("Descartado en revisión")
    if f["cost_total_eur"] is not None and f["cost_total_eur"]>cap: reasons.append("Coste total supera el techo orientativo")
    dwelling_alert={"recreation_building":"Construcción de recreo","land_only":"Solo terreno","major_renovation":"Reforma mayor"}.get(f["dwelling"])
    if dwelling_alert:
        reasons.append("No es vivienda lista o necesita reforma mayor")
        alerts.append(dwelling_alert)
    if f["dwelling"] in (None,"renovation_unknown"): reasons.append("Reforma/habitabilidad por determinar")
    if f["legal_status"]!="verified_residential": reasons.append("Legalidad residencial pendiente")
    if f["water_verified"] is not True: reasons.append("Agua fiable/legal pendiente")
    if f["risk"]!="acceptable": reasons.append("Riesgos por comprobar")
    if f["access"]!="verified": reasons.append("Acceso por verificar")
    if f["cost_total_eur"] is None: reasons.append("Coste total por calcular")
    if travel is None: reasons.append("Viaje por comprobar")
    if price is None: reasons.append("Precio por confirmar")
    if land is None: reasons.append("Superficie de terreno por confirmar")
    if land is not None and land<500:
        reasons.append("Terreno limitado")
        alerts.append("Parcela inferior a 500 m²")
    if f["water"]=="none":
        reasons.append("Sin abastecimiento anunciado")
        alerts.append("Sin abastecimiento anunciado")
    if f["services_minutes"] is None: reasons.append("Servicios por comprobar")
    if f["climate"] is None: reasons.append("Clima y exposición por estudiar")
    if f["cultivable_m2"] is None: reasons.append("Superficie cultivable por comprobar")
    latest = dt.date.fromisoformat(p["status_history"][-1]["date"])
    stale = (today-latest).days > policy["stale_after_days"]
    # No claim of availability if old or not listed.
    availability="stale" if p["status"]=="listed" and stale else p["status"]
    phase="rejected" if blockers else "archived" if p["status"]=="withdrawn" else "alert" if alerts else "pending" if reasons or availability!="listed" else "reviewed"
    return {"minimum":round(low,1),"maximum":round(low+100-known,1),"coverage":known,"factors":{k:None if v is None else round(w[k]*v,1) for k,v in factors.items()},"weights":w,"phase":phase,"availability":availability,"blockers":blockers,"pending":reasons,"alerts":alerts}


def build_atlas(out):
    """Expand only web assets. The routing hydrography stays off the client."""
    dest = out/'geo'/'atlas'
    dest.mkdir(parents=True,exist_ok=True)

    def read(key):
        return json.loads(gzip.decompress((ROOT/'data'/'atlas'/(key+'.json.gz')).read_bytes()))

    def write(key,value):
        (dest/(key+'.json')).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':')))

    for name in ('towns','climate','municipal'):
        write(name,read(name))
    mask = read('mask')
    from itertools import groupby
    mask['runs'] = [[value,len(list(group))] for value,group in groupby(mask.pop('codes'))]
    write('mask',mask)
    groups = {'care':'clinic health hospital urgent pharmacy','shops':'market chain food fuel tools garage vet',
              'outdoors':'spring peak hike','transport':'rail junction industry'}
    lookup = {kind:group for group,kinds in groups.items() for kind in kinds.split()}
    chunks = defaultdict(list)
    totals = defaultdict(int)
    for p in read('points'):
        group = lookup[p[0]]
        totals[p[0]] += 1
        chunks[f'{group}-{math.floor(p[1])}-{math.floor(p[2])}'].append(p)
    for name,points in chunks.items():
        write(name,points)
    write('index',dict(groups=lookup,files=sorted(chunks),counts=totals))

def build(out, today):
    policy=load(ROOT/"data/policy.json")
    if sum(policy["weights"].values())!=100 or any(v<0 for v in policy["weights"].values()) or not 0<policy["preferred_price_eur"]<policy["max_price_eur"] or not 0<policy["ideal_travel_minutes"]<=policy["max_travel_minutes"] or not 0<policy["preferred_land_min_m2"]<=policy["preferred_land_max_m2"] or policy["stale_after_days"]<0:
        raise ValueError("Invalid policy thresholds / weights")
    ids=set(); urls=set(); external=set(); refs=set(); properties=[]
    for path in sorted((ROOT/"data/properties").glob("*.json")):
        p=load(path); validate(p,path,today,ids,urls,external,refs)
        properties.append({**p,"evaluation":score(p,policy,today)})
    order={"reviewed":0,"pending":1,"alert":2,"archived":3,"rejected":4}
    properties.sort(key=lambda p:(order[p["evaluation"]["phase"]],-p["evaluation"]["minimum"],-p["evaluation"]["coverage"],p["facts"]["price_eur"] if p["facts"]["price_eur"] is not None else float("inf"),p["id"]))
    out.mkdir(parents=True,exist_ok=True)
    shutil.copytree(ROOT/"site",out,dirs_exist_ok=True)
    build_atlas(out)
    build_knowledge(out)
    (out/"catalog.json").write_text(json.dumps({"schema_version":1,"generated_at":today.isoformat(),"policy":policy,"properties":properties,"fields":FIELDS},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Validated {len(properties)} properties and built {out}")
    missing = [p["reference"] for p in properties if not any(complete_gallery(g) for g in p["photo_galleries"])]
    total_photos = sum(len(g["images"]) for p in properties for g in p.get("photo_galleries", []))
    print(f"Complete photo coverage: {len(properties)-len(missing)}/{len(properties)} properties, {total_photos} direct image URLs")
    if missing:
        print("Historical properties without complete galleries: " + ", ".join(missing))
    partial = [f"{p['reference']} ({len(g['images'])}/{g['count']})" for p in properties
               for g in p.get("photo_galleries", []) if g["status"] == "embedded"
               and g["count"] is not None and len(g["images"]) < g["count"]]
    if partial:
        print("Partial linked galleries: " + ", ".join(partial))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=ROOT/"dist")
    parser.add_argument("--date",type=dt.date.fromisoformat,default=dt.datetime.now(dt.timezone.utc).date())
    args=parser.parse_args()
    build(args.out,args.date)
