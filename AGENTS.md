# Instrucciones para agentes y colaboradores

Este repositorio es la fuente de verdad. Lee primero README.md y sigue sus enlaces. Los requisitos vigentes están en docs/requirements.md y data/policy.json; si difieren, detén la clasificación y propone resolver la discrepancia. No conviertas una hipótesis en decisión del propietario.

## Trabajo de discovery
1. Parte de main actualizado. Lee docs/discovery.md, docs/data-model.md, docs/scoring.md y docs/areas.md, además de los requisitos.
2. Inspecciona todos los registros existentes; busca oportunidades nuevas y revisa anuncios anteriores. Emplea fuentes públicas permitidas, sin eludir restricciones ni hacer scraping prohibido.
3. Un archivo JSON por inmueble físico, no por anuncio. Busca por ID del portal, URL, municipio, superficies y descripción; si hay duplicado confirmado añade la fuente al inmueble existente. Si es dudoso, indícalo y no fusiones sin evidencia.
4. Registra fuentes directas, fecha, precisión geográfica, hechos y su evidencia. No inventes datos, precios, coordenadas, tiempo de viaje ni legalidad. Usa null para lo desconocido. Una ficha indexada no acredita disponibilidad; los datos del anunciante no son verificación independiente.
5. No borres el histórico. Registra cambios de precio, disponibilidad y hechos contradictorios; conserva las razones de descarte. Marca retirado solo con evidencia explícita; ante bloqueo o error marca no comprobable.
6. No contactes con vendedores, no realices pagos ni compromisos. No publiques teléfonos, correos, nombres de particulares, documentos privados, fotos del portal o direcciones exactas.
7. Registra el alcance, URLs consultadas, limitaciones y resultados en data/search-runs/AAAA-MM-DD-slug.md. Ejecuta `python3 scripts/build.py` y `python3 -m unittest discover -s tests -v`. No edites dist.
8. Abre una PR pequeña contra main, describe altas/cambios/descartes y verificaciones. No hagas merge automático ni cambies criterios, salvo solicitud expresa. Si no hay cambios relevantes, informa sin crear ruido.

Para desarrollo de la web, conserva accesibilidad, filtros funcionales, trazabilidad y las advertencias de calidad. La falta de datos debe ser visible.
