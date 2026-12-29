"""Browser smoke test for the *built* catalogue. Run after scripts/build.py.

Requires Playwright and its Chromium browser; only a test dependency, never shipped.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = ROOT / "ui-test-output"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check_photo_fit(page):
    """The fitted media and controls must stay within the visible dialog."""
    expect(page.locator("#photoZoom")).to_be_enabled()
    assert page.locator("#photoStage img").evaluate("""img => {
        const stage = img.parentElement, main = stage.parentElement;
        const bounds = node => node.getBoundingClientRect();
        const inside = (a,b) => a.top >= b.top-1 && a.left >= b.left-1 &&
            a.bottom <= b.bottom+1 && a.right <= b.right+1;
        const i = bounds(img), s = bounds(stage), m = bounds(main);
        const footer = bounds(document.querySelector(".photo-viewer-foot"));
        const heading = bounds(document.querySelector(".photo-viewer-top"));
        return img.naturalWidth > 0 && img.naturalHeight > 0 &&
            i.width > 0 && i.height > 0 && inside(i,s) && inside(s,m) &&
            getComputedStyle(img).objectFit === "contain" &&
            Math.abs(i.width-s.width) <= 1 && Math.abs(i.height-s.height) <= 1 &&
            stage.scrollWidth <= stage.clientWidth+1 && stage.scrollHeight <= stage.clientHeight+1 &&
            m.top >= heading.bottom-1 && m.bottom <= footer.top+1 &&
            footer.bottom <= innerHeight+1 && heading.top >= -1;
    }"""), "Full-resolution photo must fit without clipping in the remaining viewport"
    if page.viewport_size["width"] > 700:
        assert page.locator("#photoStage").evaluate("""stage => {
            const s=stage.getBoundingClientRect(), left=document.querySelector("#photoPrev"),
                  right=document.querySelector("#photoNext");
            return left.hidden || (left.getBoundingClientRect().right <= s.left &&
                right.getBoundingClientRect().left >= s.right);
        }"""), "Desktop arrows must stay outside the image viewport"


def check(page, catalog, url, width):
    properties = catalog["properties"]
    assert len(properties) >= 2, "Smoke test needs at least two records"
    count = len(properties)
    errors, external = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: external.append(req.url) if req.url.startswith("https://") else None)
    # Deterministic fixtures; no dependence on live CDNs during CI.
    # Landscape photos, long portraits and panoramic floor plans must all fit.
    dimensions = [(1920,1080), (900,1800), (3200,900)]
    photos = {i[k]: dimensions[index % len(dimensions)]
              for p in properties for g in p.get("photo_galleries", [])
              for index,i in enumerate(g["images"]) for k in ("url", "thumbnail") if k in i}
    covers = {g["images"][0].get("thumbnail", g["images"][0]["url"])
              for p in properties for g in p.get("photo_galleries", []) if g["images"]}
    def remote(route):
        if route.request.url in photos:
            w,h=photos[route.request.url]
            route.fulfill(status=200, content_type="image/svg+xml",
                          body=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#758f76"/><rect x="4" y="4" width="{w-8}" height="{h-8}" fill="none" stroke="#fff" stroke-width="8"/></svg>')
        else:
            route.abort()
    page.route("https://**/*", remote)
    page.goto(url)
    cards = page.locator(".property")
    expect(cards).to_have_count(count)
    assert page.locator(".intro").count() == 0, "Intro should not occupy catalogue space"
    assert page.locator("#overview").bounding_box()["y"] > cards.first.bounding_box()["y"], "Overview should follow results"
    assert set(external) <= covers, "Initial list must only request cover images"
    # Every linked gallery, regardless of provider, uses the same visual component.
    expected = {}
    for prop in properties:
        galleries = {g["source"]: g for g in prop.get("photo_galleries", [])}
        embedded = [galleries[s["id"]] for s in prop["sources"]
                    if s["id"] in galleries and galleries[s["id"]]["status"] == "embedded"]
        if embedded:
            # Prefer the largest complete gallery; canonical source order breaks ties.
            best = max(embedded, key=lambda g: (g["count"] == len(g["images"]) > 0,
                                                len(g["images"]), g["count"] is not None))
            expected[prop["id"]] = f'1 / {len(best["images"])}'
    actual = page.locator(".property:has(.gallery-card)").evaluate_all(
        'cards => Object.fromEntries(cards.map(card => [card.dataset.id, card.querySelector(".gallery-counter").textContent]))')
    assert actual == expected, "Every property with authorised images needs a card carousel"
    for prop in properties:
        if prop["id"] == "habitaclia-borobia-662" and any(s["id"]=="fotocasa" for s in prop["sources"]):
            expect(page.locator(f'.property[data-id="{prop["id"]}"] .card-source')).to_have_attribute(
                "href", next(s["url"] for s in prop["sources"] if s["id"]=="fotocasa"))

    if covers:
        assert len(set(external)) < len(covers), "Initial list loaded every cover"
        restored = {"PC-038", "PC-040", "PC-041", "PC-042", "PC-043", "PC-044"}
        for prop in properties:
            if prop["reference"] not in restored or prop["id"] not in expected:
                continue
            card = page.locator(f'.property[data-id="{prop["id"]}"] .gallery-card')
            total = int(expected[prop["id"]].split(" / ")[1])
            if total < 2:
                continue  # Legitimate future changes to the listing are allowed.
            card.locator(".gallery-prev").click()
            expect(card.locator(".gallery-counter")).to_have_text(f"{total} / {total}")
            expect(card.locator("img")).to_have_attribute("src", re.compile("^https://"))
            card.locator(".gallery-next").click()
            expect(card.locator(".gallery-counter")).to_have_text(f"1 / {total}")
        # A partial gallery can be a single cover; use a multi-image gallery for navigation tests.
        multi = next(prop_id for prop_id, counter in expected.items() if int(counter.split(" / ")[1]) >= 3)
        visual = page.locator(f'.property[data-id="{multi}"]')
        visual.locator(".gallery-card img").scroll_into_view_if_needed()
        expect(visual.locator(".gallery-card img")).to_have_attribute("src", re.compile("^https://"))
        expect(visual.locator(".gallery-counter")).to_have_text(re.compile(r"^1 / \d+$"))
        visual.locator(".gallery-card .gallery-next").click()
        expect(visual.locator(".gallery-counter")).to_have_text(re.compile(r"^2 / \d+$"))
        # Clicking the image itself (not just the expand control) opens the viewer.
        visual.locator(".gallery-card img").click()
        expect(page.locator("#photoViewer")).to_be_visible()
        expect(page.locator("#photoPosition")).to_have_text(re.compile(r"^2 / \d+$"))
        check_photo_fit(page)
        # Advancing within the same window retains its thumbnail DOM (and requests).
        thumb = page.locator("#photoThumbs button").first.element_handle()
        page.keyboard.press("ArrowRight")
        expect(page.locator("#photoPosition")).to_have_text(re.compile(r"^3 / \d+$"))
        assert thumb.evaluate("(node) => node.isConnected"), "Thumbnail strip recreated on slide change"
        assert page.locator("#photoThumbs button").count() <= 7
        check_photo_fit(page)
        if width > 700:
            original_viewport=page.viewport_size
            page.set_viewport_size({"width":width,"height":600})
            check_photo_fit(page)
            page.set_viewport_size(original_viewport)
            check_photo_fit(page)
        page.click("#photoZoom")
        expect(page.locator("#photoStage")).to_have_class(re.compile("zoomed"))
        assert page.locator("#photoStage img").evaluate("""img => {
            const s=img.parentElement, b=img.getBoundingClientRect();
            const scale=Math.min(s.offsetWidth/img.naturalWidth,s.offsetHeight/img.naturalHeight);
            return Math.abs(b.width-2*scale*img.naturalWidth)<=1 &&
                Math.abs(b.height-2*scale*img.naturalHeight)<=1 &&
                (s.scrollWidth>s.clientWidth || s.scrollHeight>s.clientHeight);
        }"""), "Zoom should double the fitted image without distorting its aspect ratio"
        page.click("#photoZoom")
        check_photo_fit(page)
        assert page.evaluate("document.querySelector('#photoViewer').scrollWidth <= innerWidth")
        page.screenshot(path=OUTPUT / f"gallery-{width}.png")
        page.keyboard.press("Escape")
        expect(page.locator("#photoViewer")).to_be_hidden()
        expect(visual.locator(".gallery-expand")).to_be_focused()
        expect(visual.locator(".gallery-counter")).to_have_text(re.compile(r"^3 / \d+$"))
        visual.locator(".gallery-expand").click()
        check_photo_fit(page)
        expect(page.locator("#photoPosition")).to_have_text(re.compile(r"^3 / \d+$"))
        if page.locator("#photoPropertyNext").is_enabled():
            page.click("#photoPropertyNext")
            check_photo_fit(page)
            page.click("#photoPropertyPrev")
            check_photo_fit(page)
            expect(page.locator("#photoPosition")).to_have_text(re.compile(r"^3 / \d+$"))
        page.click("#closePhotos")
        expect(page.locator("#photoViewer")).to_be_hidden()
        page.click("#galleryMode")
        expect(page.locator(".gallery-card")).to_have_count(0)
        expect(page.locator("#galleryMode")).to_have_attribute("aria-pressed", "false")
        page.reload()
        expect(cards).to_have_count(count)
        expect(page.locator(".gallery-card")).to_have_count(0)
        page.click("#galleryMode")
        expect(visual.locator(".gallery-card")).to_be_visible()
        page.evaluate("window.scrollTo(0,0)")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"List overflow at {width}px"

    if width in (320, 390, 1280):
        page.screenshot(path=OUTPUT / f"list-light-{width}.png")
    expect(page.locator(".view-btn svg")).to_have_count(3)
    page.click("#theme")
    expect(page.locator("#theme .sun")).to_be_visible()
    page.click(".project-menu summary")
    page.check("#autoTheme")
    expect(page.locator("html")).not_to_have_attribute("data-theme", "dark")
    page.keyboard.press("Escape")
    expect(page.locator(".project-menu nav")).to_be_hidden()
    page.emulate_media(color_scheme="dark")
    expect(page.locator("#theme .sun")).to_be_visible()
    page.click("#theme")
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    page.click("#theme")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    if width in (320, 390, 1280):
        page.screenshot(path=OUTPUT / f"list-dark-{width}.png")
    ref=properties[0]["reference"]
    page.fill("#search", ref.lower())
    expect(cards).to_have_count(1)
    expect(cards.first.locator(".property-ref")).to_have_text(ref)
    page.fill("#search", "no-existe-9ff")
    expect(cards).to_have_count(0)
    page.get_by_role("button", name="Restablecer filtros").click()
    expect(cards).to_have_count(count)

    cheapest = min(p["facts"]["price_eur"] for p in properties if p["facts"]["price_eur"] is not None)
    expected = sum(p["facts"]["price_eur"] is not None and p["facts"]["price_eur"] <= cheapest for p in properties)
    page.click("#filterToggle")
    page.fill("#maxPrice", str(cheapest))
    expect(cards).to_have_count(expected)
    page.click("#applyFilters")
    expect(page.locator("#filterPanel")).to_be_hidden()
    page.locator("#activeFilters button").click()
    expect(cards).to_have_count(count)
    page.select_option("#sort", "price")
    assert set(cards.locator(".property-ref").all_text_contents()) == {p["reference"] for p in properties}

    cards.nth(0).locator(".compare-toggle").click()
    expect(cards.first.locator(".compare-toggle")).to_have_attribute("aria-pressed", "true")
    expect(cards.locator(".actions .card-source")).to_have_count(count)
    assert cards.locator(".actions").evaluate_all("""rows => rows.every(row => {
        const controls = [...row.children];
        return row.scrollWidth <= row.clientWidth + 1 && controls.every(control =>
            control.offsetTop === controls[0].offsetTop && control.offsetHeight >= 44 &&
            control.offsetWidth >= 44 && control.scrollWidth <= control.clientWidth + 1);
    })"""), f"Card action overflow or small tap target at {width}px"
    cards.nth(1).locator(".compare-toggle").click()
    page.locator('.view-btn[data-view="compare"]').click()
    expect(page.locator("#compare thead th")).to_have_count(3)
    expect(page.locator("#compare thead .property-ref")).to_have_count(2)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Comparison overflow at {width}px"
    compare_photo=page.locator("#compare .gallery-cover-button").first
    if compare_photo.count():
        compare_photo.click()
        check_photo_fit(page)
        page.click("#closePhotos")
        expect(page.locator("#photoViewer")).to_be_hidden()
    if width == 390:
        assert page.locator(".compare-scroll").evaluate("(el) => el.scrollWidth <= el.clientWidth + 2"), "Two properties should fit at 390px"
        page.screenshot(path=OUTPUT / "compare-dark-390.png")
    page.reload()
    expect(cards).to_have_count(count)
    expect(page.locator("#compareCount")).to_have_text("2")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")

    cards.first.locator(".primary").click()
    expect(page.locator("#detail")).to_be_visible()
    expect(page.locator("#closeDetail")).to_be_in_viewport()
    expect(page.locator("#detailReference")).to_have_text(cards.first.locator(".property-ref").inner_text())
    close_button=page.locator("#closeDetail")
    close_box=close_button.bounding_box()
    assert close_box["width"] >= 44 and close_box["height"] >= 44
    assert close_box["y"] < page.locator("#detailBody").bounding_box()["y"]
    assert close_box["x"] > page.locator("#detailReference").bounding_box()["x"]
    expect(page.locator("#detailActions .primary")).to_be_in_viewport()
    expect(page.locator(".detail-fact")).to_have_count(len(catalog["fields"]))
    detail_photo=page.locator("#detail .gallery-detail .gallery-expand").first
    if detail_photo.count():
        detail_photo.click()
        check_photo_fit(page)
        page.click("#closePhotos")
        expect(page.locator("#detail")).to_be_visible()
        expect(page.locator("#photoViewer")).to_be_hidden()
    if width == 390:
        page.screenshot(path=OUTPUT / "detail-dark-390.png")
    page.locator("#detailBody").evaluate("(el) => { el.scrollTop = el.scrollHeight }")
    assert page.locator("#detailBody").evaluate("(el) => el.scrollTop") > 0
    expect(close_button).to_be_in_viewport()
    assert close_button.bounding_box() == close_box, "Close should remain fixed while scrolling details"
    page.click("#closeDetail")
    expect(page.locator("#detail")).to_be_hidden()
    cards.first.locator(".primary").click()
    assert page.locator("#detailBody").evaluate("(el) => el.scrollTop") == 0
    page.keyboard.press("Escape")
    expect(page.locator("#detail")).to_be_hidden()

    page.locator('.view-btn[data-view="compare"]').click()
    page.click("#compare .surroundings summary")
    expect(page.locator("#compare .surroundings .geo-note").first).to_be_visible()
    page.click("#clearCompare")
    expect(page.locator("#compareCount")).to_have_text("0")
    page.get_by_role("button", name="Ir al listado").click()
    expect(cards).to_have_count(count)

    page.locator('.view-btn[data-view="map"]').click()
    expect(page.locator("#layers")).to_be_enabled()
    expect(page.locator(".custom-icon").first).to_be_visible()
    assert any("www.ign.es/wmts/ign-base" in u for u in external)
    page.click("#expand")
    expect(page.locator("#wideMap")).to_be_visible()
    assert page.locator("#map").bounding_box()["height"] > 590
    page.click("#layers")
    expect(page.locator("#layerPanel")).to_be_visible()
    page.get_by_role("button", name="Ortofoto", exact=True).click()
    expect(page.locator("#map")).to_have_class(re.compile(r"\bphoto\b"))
    page.get_by_role("button", name="Vida cotidiana").click()
    expect(page.locator(".poi-icon").first).to_be_attached()
    expect(page.locator("#mapKey")).to_contain_text("Madrid")
    page.click(".drawer-title button:first-of-type")
    expect(page.locator("#layerCount")).to_be_hidden()
    page.check('input[value="drive"]')
    page.click(".drawer-title .primary")
    expect(page.locator(".leaflet-overlay-pane path")).to_have_count(4)
    expect(page.locator(".iso-key")).to_contain_text("60")
    page.screenshot(path=OUTPUT / f"map-{width}.png")
    page.click(".iso-key button")
    expect(page.locator(".leaflet-overlay-pane path")).to_have_count(0)
    # Drawer highlighting follows visibility, not the persistent territory mode.
    explore = page.locator("#explore")
    def press_explore():
        if width <= 700:
            explore.tap()
        else:
            explore.click()
            page.mouse.move(0, 0)
    def check_explore(opened):
        expect(explore).to_have_attribute("aria-expanded", str(opened).lower())
        if opened:
            expect(page.locator("#territoryPanel")).to_be_visible()
        else:
            expect(page.locator("#territoryPanel")).to_be_hidden()
        idle_bg = page.locator("#fit").evaluate("(el) => getComputedStyle(el).backgroundColor")
        if opened:
            assert explore.evaluate("(el) => getComputedStyle(el).backgroundColor") != idle_bg
        else:
            expect(explore).to_have_css("background-color", idle_bg)
            expect(explore).to_have_css("border-top-color", page.locator("#fit").evaluate("(el) => getComputedStyle(el).borderTopColor"))

    # Regional search and favourites work even with no visible listings.
    press_explore()
    check_explore(True)
    press_explore()
    check_explore(False)
    press_explore()
    check_explore(True)
    expect(page.locator(".custom-icon")).to_have_count(0)
    assert page.evaluate("document.querySelector('.atlas-top').scrollWidth<=document.querySelector('.atlas-top').clientWidth")
    page.get_by_label("Indicador territorial").select_option("rain")
    expect(page.locator(".region-grid")).to_have_count(1)
    expect(page.locator(".region-key")).to_contain_text("Precipitación")
    page.screenshot(path=OUTPUT / f"explore-{width}.png")
    query=page.get_by_placeholder("Buscar pueblo o municipio")
    query.fill("siguenza")
    page.get_by_role("button",name="Sigüenza · Guadalajara",exact=True).first.click()
    expect(page.locator(".town-details")).to_contain_text("Fibra FTTH")
    expect(page.locator(".town-details")).to_contain_text("AEMET")
    page.locator(".town-card button").first.click()
    expect(page.locator(".saved-pin")).to_have_count(1)
    page.screenshot(path=OUTPUT / f"town-{width}.png")
    page.click("#explore")
    page.get_by_placeholder("Nombre de la zona (opcional)").fill("Valle de prueba")
    page.get_by_role("button",name="Guardar centro del mapa").click()
    expect(page.locator(".saved-row")).to_have_count(2)
    with page.expect_download() as downloaded:
        page.get_by_role("button",name="Exportar selección").click()
    exported=json.loads(downloaded.value.path().read_text())
    assert len(exported)==2 and all(set(x)=={"zona","codigoMunicipio"} for x in exported)
    page.get_by_role("button",name="Quitar Valle de prueba").click()
    expect(page.locator(".saved-row")).to_have_count(1)
    page.get_by_label("Indicador territorial").select_option("fiber")
    expect(page.locator(".region-key")).to_contain_text("Fibra")
    page.locator(".region-title button").click()
    check_explore(False)
    expect(page.locator(".region-grid")).to_have_count(1)
    press_explore()
    expect(page.locator(".scope button").last).to_have_attribute("aria-pressed", "true")
    page.click("#layers")
    check_explore(False)
    expect(page.locator("#layerPanel")).to_be_visible()
    press_explore()
    page.keyboard.press("Escape")
    check_explore(False)
    press_explore()
    page.locator(".scope button").first.click()
    check_explore(False)
    expect(page.locator(".custom-icon").first).to_be_attached()
    page.click("#layers")
    page.locator(".drawer-title button:first-of-type").click()
    page.locator(".drawer-title .primary").click()
    expect(page.locator(".region-grid")).to_have_count(0)
    page.click("#mapFilters")
    page.fill("#search","PC-999999")
    expect(page.locator("#mapCount")).to_contain_text("0 de 0")
    page.fill("#search","")
    page.click("#applyFilters")
    expect(page.locator("#mapFilterPanel")).to_be_hidden()
    page.keyboard.press("Escape")
    expect(page.locator("#wideMap")).to_be_hidden()
    expect(page.locator("#catalogTools")).to_be_visible()
    page.locator(".custom-icon").first.click()
    map_photo=page.locator(".map-popup button.gallery-compact").first
    if map_photo.count():
        map_photo.click()
        check_photo_fit(page)
        page.click("#closePhotos")
        expect(page.locator("#photoViewer")).to_be_hidden()
    page.locator(".map-popup button").filter(has_text="PC-").first.click()
    page.click("#detail .surroundings summary")
    expect(page.locator("#detail .surroundings .geo-note").first).to_be_visible()
    page.click("#closeDetail")
    press_explore()
    page.locator('.view-btn[data-view="list"]').click()
    page.locator('.view-btn[data-view="map"]').click()
    if width > 700:
        page.mouse.move(0, 0)
    check_explore(False)
    assert not errors, errors
    # A missing local asset must leave the catalogue usable.
    page.reload()
    page.locator('.view-btn[data-view="map"]').click()
    page.click("#explore")
    expect(page.locator(".saved-row")).to_contain_text("Sigüenza")
    page.get_by_role("button",name="Quitar Sigüenza · Guadalajara").click()
    expect(page.locator(".saved-row")).to_have_count(0)
    assert not errors, errors
    page.route("**/vendor/leaflet/leaflet.js",lambda route:route.abort())
    page.reload()
    page.locator('.view-btn[data-view="map"]').click()
    expect(page.get_by_role("button", name="Volver al listado")).to_be_visible(timeout=16000)
    page.get_by_role("button", name="Volver al listado").click()
    expect(cards).to_have_count(count)
    assert not errors, errors
    print(f"UI OK · {width}px", flush=True)


def check_statuses(page, catalog, url):
    """Cover routine and exceptional states without altering real records."""
    initial=deepcopy(catalog["properties"][0])
    now=datetime.now(timezone.utc).date()
    cases=[
        ("pending","listed",[],[]),
        ("pending","listed",[],[]),
        ("alert","listed",["Construcción de recreo","Parcela inferior a 500 m²"],
         ["Construcción de recreo","Parcela inferior a 500 m²"]),
        ("pending","unverified",[],["Anuncio no comprobable"]),
        ("reviewed","listed",[],["Revisión completa"]),
        ("archived","withdrawn",[],["Anuncio retirado"]),
        ("rejected","rejected",[],["Descartado"]),
        ("rejected","withdrawn",[],["Descartado","Anuncio retirado"]),
        ("alert","stale",["Reforma mayor"],["Reforma mayor","Anuncio sin actualizar"]),
        ("reviewed","stale",[],["Anuncio sin actualizar"]),
    ]
    fixture=deepcopy(catalog)
    fixture["properties"]=[]
    for i,(phase,availability,alerts,_) in enumerate(cases,1):
        p=deepcopy(initial)
        p.update(id=f"test-{i}",reference=f"PC-{i:03d}",concerns=[])
        p["status"]="listed" if availability=="stale" else availability
        date=now-timedelta(days=catalog["policy"]["stale_after_days"]+1) if availability=="stale" else now
        p["status_history"][-1].update(date=date.isoformat(),status=p["status"])
        p["last_reviewed"]=now.isoformat()
        p["evaluation"].update(phase=phase,availability=p["status"],alerts=alerts,blockers=[])
        fixture["properties"].append(p)
    page.route("https://**/*",lambda route:route.abort())
    page.route("**/catalog.json",lambda route:route.fulfill(json=fixture))
    page.goto(url)
    cards=page.locator(".property")
    expect(cards).to_have_count(len(cases))
    for i,(_,_,_,expected) in enumerate(cases):
        card=cards.nth(i)
        expect(card.locator(".tag")).to_have_count(len(expected))
        assert card.locator(".tag").all_text_contents()==expected
        expect(card.locator(".statusline")).to_have_count(int(bool(expected)))
        expect(card.locator(".card-alert")).to_have_count(0)
        card.locator(".primary").click()
        expect(page.locator("#detail")).to_be_visible()
        assert page.locator("#detailBody .tag").all_text_contents()==expected
        expect(page.locator("#detailBody .statusline")).to_have_count(int(bool(expected)))
        expect(page.locator("#detailBody .last-reviewed")).to_be_visible()
        expect(page.get_by_text("Comprobaciones pendientes",exact=True)).to_be_visible()
        page.click("#closeDetail")
    # Comparison has no generic rows, and no alert row for two ordinary candidates.
    cards.nth(0).locator(".compare-toggle").click()
    cards.nth(1).locator(".compare-toggle").click()
    page.locator('.view-btn[data-view="compare"]').click()
    expect(page.get_by_role("rowheader",name="Alertas y estado")).to_have_count(0)
    expect(page.get_by_role("rowheader",name="Evaluación",exact=True)).to_have_count(0)
    expect(page.get_by_role("rowheader",name="Anuncio",exact=True)).to_have_count(0)
    page.locator('.view-btn[data-view="list"]').click()
    cards.nth(1).locator(".compare-toggle").click()
    cards.nth(2).locator(".compare-toggle").click()
    page.locator('.view-btn[data-view="compare"]').click()
    row=page.locator("#compare tbody tr").filter(has=page.get_by_role("rowheader",name="Alertas y estado"))
    expect(row).to_have_count(1)
    assert row.locator(".tag").all_text_contents()==cases[2][3]
    assert row.locator("td").first.inner_text()=="—"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator('.view-btn[data-view="list"]').click()
    page.click("#filterToggle")
    page.select_option("#phase","alert")
    expect(cards).to_have_count(2)
    assert all("Alerta de encaje" not in tag for tag in cards.locator(".tag").all_text_contents())
    print("UI OK · exception badges and comparison",flush=True)



def check_knowledge(page, url, width):
    errors=[]
    page.on("pageerror",lambda exc:errors.append(str(exc)))
    page.route("https://**/*",lambda route:route.abort())
    page.goto(url)
    menu=page.locator(".project-menu")
    toggle=menu.locator("summary")
    links=menu.locator(".menu-sections a")
    assert page.locator(".site-nav").count()==0, "Main navigation belongs only in the dropdown"
    expect(page.locator("header [data-section]")).to_have_count(4)
    expect(links).to_have_count(4)
    expect(menu.locator("nav")).to_be_hidden()
    assert page.locator("header [data-section]:visible").count()==0
    toggle.focus()
    page.keyboard.press("Enter")
    expect(menu.locator("nav")).to_be_visible()
    expect(links).to_have_text(["Inmuebles","Proyecto","Compra y normativa","Autosuficiencia"])
    expect(menu.locator("a[aria-current]")).to_have_attribute("data-section","catalog")
    assert menu.locator("nav").evaluate("""nav => {
        const rect=nav.getBoundingClientRect();
        return rect.left>=0 && rect.right<=innerWidth && rect.bottom<=innerHeight;
    }"""), f"Menu overflow at {width}px"
    page.screenshot(path=OUTPUT/f"menu-{width}.png")
    page.keyboard.press("Escape")
    expect(menu.locator("nav")).to_be_hidden()
    expect(toggle).to_be_focused()
    toggle.click()
    page.locator(".brand").focus()
    expect(menu.locator("nav")).to_be_hidden()
    toggle.click()
    page.locator('[data-section="project"]').click()
    expect(page.locator("article h1")).to_be_visible()
    expect(page).to_have_url(re.compile(r"guia-vision.html$"))
    if width<=760:
        page.locator(".guide-index summary").click()
    page.locator('.guide-index a[href="guia-requirements.html"]').click()
    expect(page).to_have_url(re.compile(r"guia-requirements.html$"))
    page.click("#theme")
    expect(page.locator("html")).to_have_attribute("data-theme","dark")
    toggle.click()
    expect(menu.locator("a[aria-current]")).to_have_attribute("data-section","project")
    page.locator('[data-section="purchase"]').click()
    expect(page.locator("html")).to_have_attribute("data-theme","dark")
    expect(page.locator('[data-section="purchase"]')).to_have_attribute("aria-current","page")
    page.goto(url+"guia-ayudas.html")
    page.select_option("#aid-filter","potential")
    assert page.locator('.aid-card:visible').count()>0
    assert all(f=="potential" for f in page.locator('.aid-card:visible').evaluate_all("els => els.map(e=>e.dataset.fit)"))
    page.select_option("#aid-filter","")
    assert page.locator('.aid-card:visible').count()==page.locator('.aid-card').count()
    page.goto(url+"guia-calculadora.html")
    expect(page.locator("#itp")).to_have_text(re.compile(r"6[. ]?000"))
    page.select_option("#region","aragon")
    page.fill("#reference","120000")
    expect(page.locator("#itp")).to_have_text(re.compile(r"9[. ]?600"))
    page.fill("#reference","0")
    page.fill("#price","440000")
    expect(page.locator("#itp")).to_have_text(re.compile(r"35[. ]?400"))
    page.fill("#price","")
    expect(page.locator("#itp")).to_have_text("—")
    page.locator('#purchase-calc button[type="reset"]').click()
    expect(page.locator("#itp")).to_have_text(re.compile(r"6[. ]?000"))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=OUTPUT/f"purchase-{width}.png")
    toggle.click()
    expect(menu.locator("a[aria-current]")).to_have_attribute("data-section","purchase")
    page.locator('[data-section="autonomy"]').click()
    expect(page).to_have_url(re.compile(r"guia-autosuficiencia.html$"))
    page.goto(url+"guia-calculadoras.html")
    expect(page.locator("#battery")).to_have_text("5,56 kWh")
    expect(page.locator("#tank")).to_have_text("24 L")
    expect(page.locator("#harvest")).to_have_text(re.compile(r"2[. ]?560 L"))
    page.fill("#days","7")
    expect(page.locator("#tank")).to_have_text("56 L")
    page.fill("#dod","0")
    expect(page.locator("#battery")).to_have_text("—")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=OUTPUT/f"autonomy-{width}.png")
    page.locator(".project-menu summary").click()
    expect(page.locator(".repo-link svg")).to_be_visible()
    expect(page.locator(".repo-link")).to_have_attribute("href","https://github.com/gorfreee/prepping-and-chill")
    expect(menu.locator("a[aria-current]")).to_have_attribute("data-section","autonomy")
    page.locator('[data-section="catalog"]').click()
    expect(page).to_have_url(url)
    expect(menu.locator("nav")).to_be_hidden()
    assert not errors,errors
    print(f"UI OK · knowledge {width}px",flush=True)



def check_gallery_recovery(page, catalog, url):
    """Cover-only galleries are honest and alternate observed sizes recover errors."""
    fixture = deepcopy(catalog)
    prop = fixture["properties"][0]
    gallery = next(g for g in prop["photo_galleries"] if g["status"] == "embedded")
    fixture["properties"] = [prop]
    gallery.update(count=4, images=[{
        "url": "https://photos.example.com/original.jpg",
        "thumbnail": "https://photos.example.com/thumb.jpg",
    }])
    # Make the selected source deterministic without another listing taking priority.
    prop["photo_galleries"] = [gallery]
    modes = {"original": True, "thumb": False}
    requests = []
    def remote(route):
        name = route.request.url.rsplit("/", 1)[-1].split(".")[0]
        requests.append(name)
        if modes.get(name, False):
            route.fulfill(status=200, content_type="image/svg+xml",
                          body='<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480"><rect width="640" height="480" fill="#758f76"/></svg>')
        else:
            route.abort()
    page.route("https://**/*", remote)
    page.route("**/catalog.json", lambda route: route.fulfill(json=fixture))
    page.goto(url)
    card = page.locator(".gallery-card")
    expect(card.locator(".gallery-counter")).to_have_text("1 / 1")
    expect(card.locator(".gallery-caption")).to_contain_text("1 de 4 enlazadas")
    expect(card.locator(".gallery-next")).to_be_hidden()
    page.wait_for_function("document.querySelector('.gallery-card img')?.naturalWidth > 0")
    assert requests[:2] == ["thumb", "original"], requests
    # New URLs avoid Chromium's in-document decoded image cache masking the failure.
    gallery["images"] = [{"url": "https://photos.example.com/viewer-original.jpg",
                          "thumbnail": "https://photos.example.com/viewer-thumb.jpg"}]
    modes.update({"viewer-original": False, "viewer-thumb": True})
    page.reload()
    page.wait_for_function("document.querySelector('.gallery-card img')?.naturalWidth > 0")
    card.locator(".gallery-expand").click()
    expect(page.locator("#photoOriginal")).to_contain_text("1 de 4 enlazadas")
    check_photo_fit(page)
    expect(page.locator("#photoStage img")).to_have_attribute("src", gallery["images"][0]["thumbnail"])
    page.click("#closePhotos")
    gallery["images"] = [{"url": "https://photos.example.com/broken-original.jpg",
                          "thumbnail": "https://photos.example.com/broken-thumb.jpg"}]
    page.reload()
    expect(card.locator(".gallery-failed")).to_be_visible()
    card.locator(".gallery-expand").click()
    expect(page.locator("#photoStage .gallery-failed")).to_be_visible()
    expect(page.locator("#photoStage .gallery-failure-link")).to_have_attribute(
        "href", next(s["url"] for s in prop["sources"] if s["id"] == gallery["source"]))
    expect(page.locator("#photoZoom")).to_be_disabled()
    page.click("#closePhotos")
    print("UI OK · partial gallery and bidirectional fallback", flush=True)


def main():
    OUTPUT.mkdir(exist_ok=True)
    catalog = json.loads((DIST / "catalog.json").read_text(encoding="utf-8"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=DIST))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            for width in (320, 390, 768, 1280):
                page = browser.new_page(viewport={"width": width, "height": 844}, color_scheme="light",
                                        is_mobile=width <= 700, has_touch=width <= 700)
                try:
                    check(page, catalog, f"http://127.0.0.1:{server.server_port}/", width)
                except Exception:
                    page.screenshot(path=OUTPUT / f"failure-{width}.png", full_page=True)
                    raise
                finally:
                    page.close()
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            try:
                check_statuses(page,catalog,f"http://127.0.0.1:{server.server_port}/")
            finally:
                page.close()
            page=browser.new_page(viewport={"width":1280,"height":844})
            try:
                check_gallery_recovery(page,catalog,f"http://127.0.0.1:{server.server_port}/")
            finally:
                page.close()
            for width in (320,390,1280):
                page=browser.new_page(viewport={"width":width,"height":844},color_scheme="light",
                                      is_mobile=width<=700,has_touch=width<=700)
                try:
                    check_knowledge(page,f"http://127.0.0.1:{server.server_port}/",width)
                except Exception:
                    page.screenshot(path=OUTPUT/f"knowledge-failure-{width}.png",full_page=True)
                    raise
                finally:
                    page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
