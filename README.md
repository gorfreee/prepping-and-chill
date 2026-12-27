# Prepping & Chill

Proyecto de segunda residencia rural, tranquila y progresivamente autosuficiente. Este repositorio es la fuente de verdad: criterios, decisiones, investigación y catálogo de inmuebles, con una web estática que se genera desde los datos versionados.

- [Visión del proyecto](docs/vision.md)
- [Requisitos y preferencias](docs/requirements.md)
- [Zonas de búsqueda](docs/areas.md)
- [Mapa, fuentes y actualización de los datos de entorno](docs/map.md)
- [Método de evaluación y ranking](docs/scoring.md)
- [Procedimiento de búsqueda para agentes](docs/discovery.md)
- [Comprobaciones antes de comprar](docs/due-diligence.md)
- [Decisiones y preguntas abiertas](docs/decisions.md)
- [Fotografías de anuncios y mantenimiento](docs/photos.md)
- [Compra y normativa](docs/compra/index.md) · fiscalidad, ayudas, comprobaciones y calculadora
- [Autosuficiencia](docs/autosuficiencia/index.md) · energía, agua, alimentación, resiliencia y costes
- [Mantenimiento de las guías](docs/knowledge-maintenance.md)
- [Modelo de datos](docs/data-model.md)
- [Catálogo de inmuebles](data/properties/)
- [Historial de búsquedas](data/search-runs/)
- [Instrucciones para colaboradores y agentes](AGENTS.md)

## Flujo de trabajo

Todos los colaboradores y agentes de IA trabajan directamente en `main`, sin pull requests por defecto. Los cambios se validan antes de publicarse y se mantienen pequeños y reversibles mediante Git. Consulta [AGENTS.md](AGENTS.md) para el procedimiento y las precauciones ante cambios concurrentes.

## Web

Web publicada: https://gorfreee.github.io/prepping-and-chill/.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory dist
```

Abre http://localhost:8000. No hay servidor de aplicación ni base de datos externa. `dist/` es un artefacto generado, no debe editarse ni subirse. CI valida y construye el catálogo; el workflow de Pages publica cuando está habilitado (Settings → Pages → Source: GitHub Actions).

Cada inmueble tiene una referencia pública permanente (p. ej. `PC-001`), visible y buscable en la web. El ID técnico original y los identificadores de los portales se conservan.

La web abre el listado por defecto, con vistas de mapa y comparación. El mapa se carga solo cuando se solicita; el tema y las propiedades seleccionadas se conservan localmente en el navegador (sin modificar los datos del repositorio).

El menú superior derecho reúne Inmuebles, Proyecto, Compra y normativa, Autosuficiencia y el enlace al repositorio. Cada sección de guías tiene su propio índice y se lee directamente en la web. El build transforma los Markdown canónicos en páginas HTML internas; los tipos fiscales, ayudas y costes se mantienen en `data/knowledge/`. No se duplican documentos ni se editan los HTML generados.

Las tarjetas muestran las galerías autorizadas enlazadas directamente a los portales. Puedes alternar la vista visual y compacta, abrir el visor a pantalla completa y navegar entre fotos e inmuebles. Consulta [fotografías y mantenimiento](docs/photos.md).

En el mapa, abre la brújula **Explorar** para buscar pueblos, consultar indicadores de clima y conectividad, guardar zonas o exportar una selección. Consulta [cobertura y mantenimiento](docs/map.md).

Las pruebas de interfaz en Chromium se ejecutan en CI cuando cambia la web. Para repetirlas localmente después de construir el catálogo:

```sh
python3 -m pip install playwright==1.62.0
python3 -m playwright install chromium
python3 scripts/check_ui.py
```

**Privacidad:** el repositorio y la web pueden ser públicos. No publicar datos personales, contactos, documentos de titularidad, coordenadas privadas ni comentarios sensibles. Los marcadores iniciales son centros de municipios, no fincas exactas. No se garantiza disponibilidad, legalidad ni habitabilidad; los anuncios son pistas para investigar.
