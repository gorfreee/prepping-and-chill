"""Generate trusted, static knowledge pages from canonical Markdown and JSON."""
from html import escape
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit, unquote
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    "project": ("Proyecto", [
        ("vision", "docs/vision.md", "Visión"), ("requirements", "docs/requirements.md", "Requisitos"),
        ("areas", "docs/areas.md", "Zonas de búsqueda"), ("scoring", "docs/scoring.md", "Ranking"),
        ("decisions", "docs/decisions.md", "Decisiones"), ("due-diligence", "docs/due-diligence.md", "Comprobaciones"),
        ("discovery", "docs/discovery.md", "Búsqueda"), ("map", "docs/map.md", "Mapa y fuentes"),
        ("photos", "docs/photos.md", "Fotografías"), ("data-model", "docs/data-model.md", "Modelo de datos"),
        ("knowledge-maintenance", "docs/knowledge-maintenance.md", "Mantenimiento"), ("agents", "AGENTS.md", "Instrucciones para agentes"),
        ("referencias", None, "Referencias técnicas"),
    ]),
    "purchase": ("Compra y normativa", [
        ("compra", "docs/compra/index.md", "Guía de compra"), ("compraventa", "docs/compra/compraventa.md", "Compraventa"),
        ("fiscalidad", "docs/compra/fiscalidad.md", "Fiscalidad"), ("ayudas", "docs/compra/ayudas.md", "Ayudas y beneficios"),
        ("comunidades", "docs/compra/comunidades.md", "Comunidades autónomas"), ("urbanismo", "docs/compra/urbanismo.md", "Urbanismo y agua"),
        ("agricultura", "docs/compra/agricultura.md", "Agricultura y animales"), ("calculadora", "docs/compra/calculadora.md", "Calculadora de compra"),
    ]),
    "autonomy": ("Autosuficiencia", [
        ("autosuficiencia", "docs/autosuficiencia/index.md", "Guía de autosuficiencia"), ("niveles", "docs/autosuficiencia/niveles.md", "Plan por niveles"),
        ("energia", "docs/autosuficiencia/energia.md", "Energía"), ("agua", "docs/autosuficiencia/agua.md", "Agua y riego"),
        ("alimentos", "docs/autosuficiencia/alimentos.md", "Huerto y animales"), ("reservas", "docs/autosuficiencia/reservas.md", "Despensa"),
        ("infraestructura", "docs/autosuficiencia/infraestructura.md", "Infraestructura"), ("resiliencia", "docs/autosuficiencia/resiliencia.md", "Emergencias y comunidad"),
        ("experiencias", "docs/autosuficiencia/experiencias.md", "Experiencias y costes"), ("calculadoras", "docs/autosuficiencia/calculadoras.md", "Calculadoras"),
    ]),
}
PAGES = {path: slug for _, entries in GROUPS.values() for slug, path, _ in entries if path}
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def href(slug):
    return f"guia-{slug}.html"


def slugify(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-") or "seccion"


def render_markdown(path, references):
    tokens = MD.parse(path.read_text(encoding="utf-8"))
    used, headings = {}, []
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            title = tokens[i + 1].content
            anchor = slugify(title)
            used[anchor] = used.get(anchor, 0) + 1
            if used[anchor] > 1:
                anchor += f"-{used[anchor]}"
            token.attrSet("id", anchor)
            if token.tag in ("h2", "h3"):
                headings.append((title, anchor, token.tag))
        if token.type == "table_open":
            token.attrSet("class", "guide-table")
        for child in token.children or []:
            if child.type != "link_open":
                continue
            url = child.attrGet("href")
            split = urlsplit(url)
            if split.scheme in ("https", "http"):
                child.attrSet("target", "_blank")
                child.attrSet("rel", "noopener noreferrer")
            elif split.scheme:
                continue
            elif split.path:
                resolved = (path.parent / unquote(split.path)).resolve()
                rel = resolved.relative_to(ROOT).as_posix()
                if rel in PAGES:
                    child.attrSet("href", href(PAGES[rel]) + ("#" + split.fragment if split.fragment else ""))
                elif rel == "data/properties":
                    child.attrSet("href", "./")
                else:
                    if not resolved.exists():
                        raise ValueError(f"Broken local documentation link: {path} → {rel}")
                    references.add(rel)
                    child.attrSet("href", href("referencias") + "#" + slugify(rel))
    html = MD.renderer.render(tokens, MD.options, {})
    # Each table scrolls within the reading pane, rather than widening the page.
    html = html.replace('<table class="guide-table">', '<div class="guide-table-wrap" role="region" aria-label="Tabla de datos" tabindex="0"><table class="guide-table">').replace("</table>", "</table></div>")
    return html, headings


def nav_links(entries, slug):
    return "".join(f'<a href="{href(s)}"{" aria-current=\"page\"" if s == slug else ""}>{escape(label)}</a>' for s, _, label in entries)


def render_page(header, group, slug, label, content, headings, widget=""):
    group_label, entries = GROUPS[group]
    header = header.replace(' href="./" aria-current="page"', ' href="./"', 1).replace(f'data-section="{group}"', f'data-section="{group}" aria-current="page"')
    index = "".join(f'<a class="{level}" href="#{escape(anchor)}">{escape(title)}</a>' for title, anchor, level in headings)
    toc = f'<details class="guide-toc"><summary>En esta página</summary><nav aria-label="Índice del artículo">{index}</nav></details>' if index else ""
    if widget:
        # Keep tools immediately after the page intro / title; explanations remain below.
        i = content.index("</h1>") + len("</h1>") if "</h1>" in content else 0
        # The first paragraph supplies assumptions before the interactive tool.
        p = content.find("</p>", i)
        first_h2 = content.find("<h2", i)
        if p >= 0 and (first_h2 < 0 or p < first_h2):
            i = p + len("</p>")
        content = content[:i] + widget + content[i:]
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f5f6f2"><title>{escape(label)} · Prepping &amp; Chill</title>
<script>try{{const t=localStorage.getItem("pc-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}}catch{{}}</script>
<link rel="icon" href="mark.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="knowledge.css">
<script defer src="header.js"></script><script defer src="knowledge.js"></script></head>
<body class="guide-body"><a class="skip" href="#article">Saltar al contenido</a>{header}
<main class="guide-layout">
<aside class="guide-sidebar"><details class="guide-index" open><summary>{escape(group_label)} <span>Índice</span></summary><nav aria-label="{escape(group_label)}">{nav_links(entries,slug)}</nav></details></aside>
<div class="guide-content"><div class="guide-breadcrumb"><a href="./">Inicio</a> <span>›</span> {escape(group_label)}</div>{toc}
<article class="guide-article" id="article">{content}</article>
<div class="guide-pagination">{pagination(entries,slug)}</div></div></main></body></html>'''


def pagination(entries, slug):
    i = next(i for i, row in enumerate(entries) if row[0] == slug)
    prev = f'<a href="{href(entries[i-1][0])}"><small>Anterior</small>{escape(entries[i-1][2])}</a>' if i else "<span></span>"
    nxt = f'<a href="{href(entries[i+1][0])}"><small>Siguiente</small>{escape(entries[i+1][2])} →</a>' if i+1<len(entries) else ""
    return prev+nxt


def data_file(name):
    return json.loads((ROOT / "data/knowledge" / f"{name}.json").read_text(encoding="utf-8"))


def money(value):
    return f"{value:,}".replace(",", ".") + " €"


def safe_source(url, text="Fuente oficial"):
    if urlsplit(url).scheme != "https":
        raise ValueError("Knowledge source must be HTTPS")
    return f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{text}</a>'


def taxes_widget(data):
    rows = []
    for region in data["regions"]:
        rate = region["bands"][0][1]
        rows.append(f'<tr><th scope="row">{escape(region["name"])}</th><td>{escape(region["areas"])}</td><td>{rate:g}%</td><td>{money(round(rate*1000))}</td><td>{safe_source(region["source"])}</td></tr>')
    return f'<section class="guide-tool"><h2>ITP sobre 100.000 €</h2><p class="guide-meta">Ejercicio {data["year"]} · revisión {data["reviewed"]} · tipos generales</p><div class="guide-table-wrap" tabindex="0" role="region" aria-label="Comparativa fiscal"><table class="guide-table"><thead><tr><th>Comunidad</th><th>Ámbito</th><th>Tipo inicial</th><th>Cuota ejemplo</th><th>Fuente</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div><a class="primary" href="{href("calculadora")}">Simular mi presupuesto</a></section>'


def aids_widget(data):
    names = {"no":"No encaja","potential":"Potencial interés","check":"Por verificar"}
    entries = []
    for entry in data["entries"]:
        entries.append(f'''<article class="aid-card" data-fit="{entry['fit']}"><div class="aid-head"><h3>{escape(entry['title'])}</h3><span class="fit fit-{entry['fit']}">{names[entry['fit']]}</span></div>
<p class="guide-meta">{escape(entry['region'])} · {escape(entry['status'])}</p><p class="aid-amount">{escape(entry['amount'])}</p><p>{escape(entry['requirements'])}</p><p class="guide-meta">Plazo: {escape(entry['deadline'])}</p>{safe_source(entry['source'])}</article>''')
    return f'''<section class="guide-tool"><h2>Registro de oportunidades</h2><p class="guide-meta">Revisión {data['reviewed']} · no implica convocatoria abierta</p><div class="guide-filter"><label for="aid-filter">Encaje</label><select id="aid-filter"><option value="">Todas</option><option value="potential">Potencial interés</option><option value="check">Por verificar</option><option value="no">No encaja</option></select><span id="aid-count" role="status">{len(entries)} registros</span></div><div class="aid-grid">{"".join(entries)}</div></section>'''


def improvements_widget(data):
    rows = []
    for e in data["entries"]:
        cost = f'{money(e["min"])} – {money(e["max"])}' if e["min"] is not None else "Pendiente de presupuesto"
        basis = escape(e["basis"]) + (" · " + safe_source(e["source"], "Referencia") if e.get("source") else "")
        rows.append(f'<tr><th scope="row">{escape(e["title"])}</th><td>{cost}</td><td>{escape(e["annual"])}</td><td>{escape(e["priority"])}</td><td>{escape(e["weekend"])}</td><td>{basis}</td></tr>')
    return f'<section class="guide-tool"><h2>Costes por mejora</h2><p class="guide-meta">Revisión {data["reviewed"]} · hipótesis salvo referencia indicada</p><div class="guide-table-wrap" tabindex="0" role="region" aria-label="Costes de mejoras"><table class="guide-table"><thead><tr><th>Mejora</th><th>Inicial</th><th>Recurrente (conceptos)</th><th>Nivel</th><th>Fines de semana</th><th>Base</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></section>'


def field(id, label, value, step="1", minval="0", maxval=None):
    maxattr = f' max="{maxval}"' if maxval is not None else ""
    return f'<label for="{id}">{label}<input type="number" id="{id}" name="{id}" min="{minval}"{maxattr} step="{step}" value="{value}" required inputmode="decimal"></label>'


def result(id, label, primary=False):
    return f'<div class="calc-result{" calc-total" if primary else ""}"><span>{label}</span><output id="{id}">—</output></div>'


def cost_widget(data):
    options = "".join(f'<option value="{e["id"]}">{escape(e["name"])}</option>' for e in data["regions"])
    # The tariff JSON is emitted separately and loaded only by this calculator.
    fields = [("price","Precio (€)",100000),("reference","Valor de referencia/declarado superior (€; 0 si no consta)",0),
              ("fees","Notaría, registro y otros gastos (€)",2000),("works","Reparaciones / reforma (€)",10000),
              ("adapt","Adaptación autosuficiencia (€)",10000),("reserve","Contingencia (€)",5000),
              ("ibi","IBI anual (€)",400),("annual","Otros gastos recurrentes al año (€)",1500),
              ("ceiling","Techo de coste total a comparar (€)",200000)]
    return f'''<section class="guide-tool calculator" id="purchase-calc"><h2>Presupuesto de adquisición</h2><p class="guide-meta">Tipos generales de {data['year']} · revisión {data['reviewed']} · sin ayudas comprometidas. Valores iniciales editables, no estimaciones de una finca.</p>
<form class="calc-form"><label>Comunidad<select id="region">{options}</select></label>{"".join(field(*a) for a in fields)}<button type="reset" class="secondary">Restablecer ejemplo</button></form>
<div class="calc-results" aria-live="polite">{result("base","Base ITP")}{result("itp","ITP estimado")}{result("total","Coste inicial total",True)}{result("margin","Margen frente al techo")}{result("yearly","Recurrente anual (inputs)")}</div>
<p id="tax-note" class="guide-meta" role="status"></p><p class="guide-meta">Los gastos anuales introducidos no incluyen financiación ni imputación IRPF salvo si la añades expresamente a otros gastos.</p><noscript>Activa JavaScript para calcular.</noscript></section>'''


def autonomy_widget():
    energy = [("load","Consumo crítico (kWh/día)",2,"0.1","0"),("backup","Días sin aporte solar",2,"0.1","0"),("dod","Fracción usable de batería (%)",80,"1","1",100),("eff","Rendimiento de descarga (%)",90,"1","1",100),("kwp","Potencia placas (kWp)",5,"0.1","0"),("yield","Producción específica del mes (kWh/kWp/día)",2,"0.1","0")]
    water = [("people","Personas",2,"1","1"),("lpp","Consumo por persona/día (L)",4,"0.1","0"),("garden","Otros consumos/día (L)",0,"0.1","0"),("days","Días de reserva",3,"0.1","0"),("roof","Superficie de cubierta (m²)",80,"0.1","0"),("rain","Precipitación del periodo (mm)",40,"0.1","0"),("collect","Rendimiento de captación (%)",80,"1","0",100)]
    return f'''<section class="guide-tool calculator" id="energy-calc"><h2>Energía y respaldo</h2><form class="calc-form">{"".join(field(*f) for f in energy)}<button class="secondary" type="reset">Restablecer ejemplo</button></form><div class="calc-results" aria-live="polite">{result("battery","Batería nominal mínima (sin sol)",True)}{result("production","Generación media diaria")}{result("balance","Balance diario teórico")}</div><p class="guide-meta">No calcula picos, capacidad de isla ni pérdida de carga horaria. Verificar equipos y mes desfavorable.</p></section>
<section class="guide-tool calculator" id="water-calc"><h2>Agua y captación pluvial</h2><form class="calc-form">{"".join(field(*f) for f in water)}<button class="secondary" type="reset">Restablecer ejemplo</button></form><div class="calc-results" aria-live="polite">{result("daily-water","Consumo diario")}{result("tank","Reserva neta necesaria",True)}{result("harvest","Captación del periodo")}</div><p class="guide-meta">Volumen teórico antes de límites de almacenamiento, pérdidas adicionales y calidad del agua. Revisar necesidades reales y derechos.</p></section>'''


def build_knowledge(out):
    header = re.search(r'<header class="topbar">.*?</header>', (ROOT/"site/index.html").read_text(), re.S).group()
    refs = set()
    pages = {}
    taxes, aids, improvements = (data_file(n) for n in ("taxes","aid","improvements"))
    widgets = {"comunidades": taxes_widget(taxes), "ayudas": aids_widget(aids), "experiencias": improvements_widget(improvements),
               "calculadora": cost_widget(taxes), "calculadoras": autonomy_widget()}
    for group, (_, entries) in GROUPS.items():
        for slug, path, label in entries:
            if path:
                body, toc = render_markdown(ROOT/path, refs)
                pages[slug] = render_page(header, group, slug, label, body, toc, widgets.get(slug, ""))
    content = "<h1>Referencias técnicas</h1><p>Rutas versionadas para colaboradores; los documentos de proyecto se consultan desde esta web.</p>"
    for ref in sorted(refs):
        content += f'<h2 id="{slugify(ref)}">{escape(ref)}</h2>'
        file = ROOT/ref
        if file.is_file() and file.suffix in (".json",".py","") and file.stat().st_size < 50000:
            content += f'<pre><code>{escape(file.read_text(encoding="utf-8"))}</code></pre>'
        else:
            content += "<p>Carpeta de datos del repositorio. Se puede consultar el repositorio desde el menú.</p>"
    pages["referencias"] = render_page(header, "project", "referencias", "Referencias técnicas", content, [])
    for slug, html in pages.items():
        (out/href(slug)).write_text(html, encoding="utf-8")
    (out/"knowledge-taxes.json").write_text(json.dumps(taxes, ensure_ascii=False), encoding="utf-8")
    print(f"Built {len(pages)} knowledge pages")
