# Instrucciones para agentes y colaboradores

Este repositorio es la fuente de verdad. Lee primero README.md y sigue sus enlaces. Los requisitos vigentes están en docs/requirements.md y data/policy.json; si difieren, detén la clasificación y propone resolver la discrepancia. No conviertas una hipótesis en decisión del propietario.

## Flujo de trabajo para todos los agentes

- Trabaja directamente sobre `main` y publica los cambios con commits pequeños y descriptivos. No crees ramas de trabajo remotas ni abras pull requests, salvo petición expresa del propietario. Esta regla se aplica a discovery, datos, documentación, web y mantenimiento.
- Parte siempre del último `main`. Antes de publicar, revisa si ha avanzado; integra los cambios concurrentes, resuelve conflictos sin sobrescribir trabajo ajeno y repite las comprobaciones pertinentes. Nunca hagas force-push ni reescribas el histórico de `main`.
- Valida antes del commit; ejecuta el build y las pruebas pertinentes, comprueba CI y el despliegue después cuando aplique. Corrige o revierte mediante un nuevo commit si aparece una regresión. No cambies criterios del proyecto sin autorización.
- Si no hay cambios relevantes, informa sin crear commits vacíos. Resume los cambios y las verificaciones realizadas al propietario.

## Trabajo de discovery
1. Parte de main actualizado. Lee docs/discovery.md, docs/data-model.md, docs/scoring.md, docs/areas.md y docs/photos.md, además de los requisitos.
2. Inspecciona todos los registros existentes; busca oportunidades nuevas y revisa anuncios anteriores. Emplea fuentes públicas permitidas, sin eludir restricciones ni hacer scraping prohibido.
3. Un archivo JSON por inmueble físico, no por anuncio. Busca por ID del portal, URL, municipio, superficies y descripción; si hay duplicado confirmado añade la fuente al inmueble existente. Si es dudoso, indícalo y no fusiones sin evidencia.
4. Registra fuentes directas, fecha, precisión geográfica, hechos y su evidencia. No inventes datos, precios, coordenadas, tiempo de viaje ni legalidad. Usa null para lo desconocido. Una ficha indexada no acredita disponibilidad; los datos del anunciante no son verificación independiente.
5. No borres el histórico. Registra cambios de precio, disponibilidad y hechos contradictorios; conserva las razones de descarte. Marca retirado solo con evidencia explícita; ante bloqueo o error marca no comprobable.
6. No contactes con vendedores, no realices pagos ni compromisos. No publiques teléfonos, correos, nombres de particulares, documentos privados, archivos de fotos del portal o direcciones exactas. Para fotografías solo guarda enlaces HTTPS directos autorizados y observados, según [docs/photos.md](docs/photos.md); actualiza las galerías en cada discovery sin API ni descarga. Antes de incorporar un candidato, verifica que dispone de al menos una galería autorizada con todas las fotos del total observado; el build rechaza fichas activas incompletas. Si no puedes completarla, busca otro anuncio del mismo inmueble o registra el candidato pendiente en el informe de búsqueda, sin publicarlo. No reduzcas el recuento para admitir una portada.
7. Registra el alcance, URLs consultadas, limitaciones y resultados en data/search-runs/AAAA-MM-DD-slug.md. Ejecuta `python3 scripts/build.py` y `python3 -m unittest discover -s tests -v`. No edites dist.
8. Publica el resultado validado mediante un commit directo en main. Describe altas, cambios, descartes y verificaciones. No cambies criterios sin autorización. Si no hay cambios relevantes, informa sin crear ruido.

Para desarrollo de la web, conserva accesibilidad, filtros funcionales, trazabilidad y las advertencias de calidad. La falta de datos debe ser visible.

Si añades un municipio o cambias su punto público, consulta [docs/map.md](docs/map.md) y comprueba la cobertura de entorno. Reutiliza los datos disponibles cuando coincidan municipio y coordenadas. Si falta cobertura y no puedes validarla, registra el pendiente en la búsqueda sin bloquear el alta de la propiedad ni extrapolar datos de otro núcleo.

En cada alta ejecuta `python3 scripts/pending_geo.py`. Si devuelve un número positivo, instala las dependencias de actualización de [docs/map.md](docs/map.md) y ejecuta `python3 scripts/refresh_geography.py /tmp/pc-geo` antes de validar y publicar. Incluye los nuevos entornos e isócronas validados. Si el proveedor falla, conserva el último resultado correcto y registra el pendiente. No regeneres los extractos regionales para incorporar una vivienda.

Para mantener Compra y normativa y Autosuficiencia, sigue [docs/knowledge-maintenance.md](docs/knowledge-maintenance.md). Edita las fuentes Markdown y JSON, nunca la salida HTML. Verifica vigencia y aplicabilidad a segunda residencia, distingue estimaciones de precios observados y no cambies el mapa ni las fichas como parte de esta revisión.
