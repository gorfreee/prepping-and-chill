# Modelo del catálogo

Fuente canónica: `data/properties/<id>.json` (un inmueble físico por archivo). IDs inmutables, sugerido `portal-id` de la primera fuente directa. Los anuncios adicionales van en `sources`, no en archivos duplicados. El esquema está en [schema/property.schema.json](../schema/property.schema.json), validado por el script de build. Usar claves y valores del esquema, no traducciones libres.

- `reference`: identificador público corto y permanente (por ejemplo, `PC-001`), único en todo el catálogo, incluidos inmuebles retirados o descartados. No depende del portal, ranking ni orden del listado. Conservarlo al actualizar el inmueble o añadir fuentes. Para altas nuevas, consultar el main actualizado, asignar el siguiente número libre por encima del máximo (al menos tres dígitos) y comprobar que no esté duplicado antes del commit directo. Si main ha avanzado, revisar las altas concurrentes y ajustar solo referencias nuevas que aún no se hayan publicado; nunca reasignar ni reciclar referencias publicadas.
- `first_seen`, `last_reviewed`: fecha ISO de hallazgo y revisión de cualquier información.
- `status`: listed (ficha individual visible al consultar, sin garantía de venta), unverified (solo índice o fallo de acceso), withdrawn (retirada confirmada), rejected (decisión motivada). El build marca además caducidad de revisión de fuente: conservar historial, no eliminar.
- `location`: municipio, provincia, zona y coordenadas opcionales de precisión `municipality` o `area`; nunca exactas ni privadas. `location.source` referencia ID de fuente de coordenadas. Sin coordenadas, no inventar pin.
- `facts`: precio anunciado EUR; m² de terreno y construcción, habitaciones, distancia en min, servicios en min, terreno cultivable, etc. `null` = no sabido/contradictorio; no usar 0 como sustituto. `evidence` contiene una entrada por hecho conocido que enlaza una fuente y una nota corta. Si anunciante dice “buen estado” eso no certifica habitabilidad legal. 
- `sources`: URL pública HTTPS individual, ID local, portal y (en listing) ID externo, fecha de consulta, naturaleza, método, nota breve. Una búsqueda web que recupera la ficha individual no equivale a consulta al vendedor.
- `photo_galleries`: enlaces directos de imágenes del anuncio con fuente, fecha de consulta, autorización, estado y número observado; las imágenes son únicamente URLs y miniaturas opcionales. Ver [procedimiento](photos.md).
- `price_history`: observaciones de precio con fecha y fuente. Añadir si cambia; no crear históricos inventados. `status_history`: estados observados con fecha, fuente y razón.
- `summary`, `strengths`, `concerns`, `next_checks`: frases propias, breves, no inventar. Etiquetar contradicción y posible duplicado.
- `legal_status`, `risk`, `access`, `cost_total_eur`, `water_verified` requieren evidencia específica. Para estados documentalmente verificados usar fuentes de tipo official/document (sin almacenar documentos privados o sensibles). 
- Al corregir un dato conserva el historial en Git y, para precio/estado, los arrays. No edites scores o índices generados.

Ejecutar `python3 scripts/build.py`. La aplicación recibe un catálogo agregado generado desde los JSON, no hay una segunda base de datos manual.

La evaluación derivada incluye `evaluation.alerts`: motivos concretos que activan la fase de alerta (vivienda de recreo, solo terreno, reforma mayor, parcela inferior a 500 m² o ausencia de abastecimiento anunciado). La interfaz muestra solo alertas y estados excepcionales, no etiquetas repetidas de ficha consultada o revisión pendiente. Se mantienen los estados, el ranking, los filtros, el historial y las comprobaciones pendientes.
