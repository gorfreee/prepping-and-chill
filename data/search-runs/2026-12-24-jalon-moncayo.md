# Discovery Jalón y Moncayo · 2026-12-24

Primera tanda de la cadencia acordada: dos búsquedas por semana. Alcance: revalidar el catálogo y buscar casa con terreno en núcleos de prioridad 1 aún vacíos (Terrer, Cetina, Jaraba, Nuévalos, Alhama de Aragón) y de prioridad 2 (Vera de Moncayo, Añón, Alcalá de Moncayo, Borja), más revisión de Ateca, Calatayud y Tarazona. No se han modificado `docs/requirements.md`, `data/policy.json` ni los pesos.

## Criterios aplicados en esta tanda

Guille confirmó, sin cambiar los archivos de criterios:

1. Solo casas con uso residencial plausible. No se dan de alta casetas de recreo como oportunidad. PC-003 y PC-004 ya estaban en el catálogo: se conservan, no se borran y no se marcan `rejected`, porque el procedimiento vigente trata `recreation_building` como alerta, no como descarte, y no se cambian criterios por cuenta propia.
2. El techo de 200.000 € sigue siendo el precio anunciado. Si el precio está cerca del techo o la reforma parece grande, la ficha queda en alerta; no se descarta solo por eso.
3. La casa debe poder servir ahora para fines de semana y vacaciones, y más adelante para estancias largas. No se inventa confort de invierno ni legalidad; si falta el dato, queda `null` y en alerta.
4. Esta es la primera de las dos tandas semanales.

Requisitos y política no contradicen las cifras usadas (techo 200.000 €, viaje 180/240 min, terreno orientativo 1.500–5.000 m²).

## Revalidación del catálogo

Fichas individuales reabiertas el 2026-12-24. Precios anunciados sin cambio. Disponibilidad real no confirmada con vendedores.

| Ref | ID | Resultado |
|---|---|---|
| PC-001 | idealista-109068117 | Sigue visible, 29.000 €, 150 m², parcela 1.470 m², para reformar, sin calefacción anunciada. |
| PC-002 | idealista-110599216 | Sigue visible, 65.000 €. Fotocasa 188813724 también visible, mismo precio y superficies. |
| PC-003 | idealista-111752822 | Sigue visible, 48.000 €, 7.500 m². El texto sigue describiendo huerta de recreo, sin baño terminado y sin agua potable. Se conserva `listed`. |
| PC-004 | idealista-112322383 | Sigue visible, 90.000 €, caseta de unos 60 m², parcela 6.000 m². Se conserva `listed`. |
| PC-005 | idealista-32686907 | Sigue visible, 150.000 €, 179 m², parcela 6.000 m². Precio por encima del rango preferido: alerta de margen. |

Idealista 111881546 volvió a devolver 404. No está en el catálogo. No hay evidencia para marcarlo retirado ni para identificarlo con PC-003.

## Duplicados

- PC-004 y PC-005 (Ateca, zona San Antonio, 6.000 m²): no se fusionan. Tipo de construcción, superficie edificada, precio y descripción distintos. Identidad no demostrada.
- PC-003 e Idealista 111881546: identidad no confirmada; la segunda ficha no es consultable.
- PC-002: Idealista 110599216 y Fotocasa 188813724 siguen siendo el mismo inmueble.
- PC-006: Fotocasa 160563834 y Habitaclia coinciden en precio, superficies y descripción. Idealista mostró el mismo anuncio en el índice de Terrer; no se obtuvo ID ni se abrió ficha individual allí.
- PC-007 y PC-008: Fotocasa y Habitaclia coinciden en precio, superficies y texto.

## Altas

- **PC-006** `fotocasa-160563834` — Terrer, 186.500 €, parcela 1.060 m², 724 m², casa de tres plantas. Solo la segunda se anuncia reformada. Precio cercano al techo y reforma restante amplia: alerta, no descarte. Terreno por debajo del rango orientativo. Agua, energía, legalidad y confort de invierno desconocidos. Viaje al municipio: 137 min (Rome2Rio, 2 h 17 min). Coordenadas PARES del municipio.
- **PC-007** `fotocasa-191191668` — Tarazona, 160.000 €, 5.000 m², casa de 220 m². El texto pide finalizar obra; la ficha estructurada dice reformado. Uso de fin de semana ahora no acreditado: alerta. Habitaclia marca aislada.
- **PC-008** `fotocasa-191373113` — Tarazona, 150.000 €, 3.932 m², casa anunciada de 75 m² con cocina, baño y chimenea. No se describe como caseta. Precio por encima del rango preferido. Agua y luz anunciadas sin fuente ni tipo de suministro. Entorno contradictorio (aislada vs pocos minutos del casco). Legalidad y confort de invierno no acreditados.

No se publica dirección exacta, teléfono, correo ni nombre de anunciante.

## No altas (sin ficha `listed`)

- Fotocasa 189481860, Tarazona: el titular muestra 170.000 €, pero el texto ofrece el conjunto completo (vivienda + terreno + almacén) por 220.000 €, por encima del techo. Solo terreno: 70.000 €. No se da de alta.
- Fotocasa 191439458, Tarazona: 60.000 €, 9.823 m², casa y antigua granja para reforma integral. No sirve ahora para fines de semana.
- Fotocasa 189215402, Tarazona: el snippet de búsqueda muestra casa de campo ~176.200 € y ~1.500 m²; al abrir la URL individual se obtuvo el listado de Tarazona, no la ficha. No se da de alta.
- Calatayud, 200.000 €, parcela 1.400 m²: visible en índices de Idealista, Fotocasa y Habitaclia. No se obtuvo URL de ficha individual. Precio en el techo. No se da de alta.
- Nuévalos, 200.000 €, parcela 767 m²: solo índice Idealista. Fotocasa Nuévalos no mostró esa casa. No se da de alta.
- Alhama de Aragón: índice Idealista con casa ~105.000 € y parcela ~4.936 m² (uso mixto con locales) y otra ~90.000 € con parcela ~1.000 m². Fotocasa no confirmó esas dos fichas. Sin ficha individual, no se dan de alta.
- Tarazona El Carmen, 185.000 €: índice Idealista y agregador; no se abrió ficha individual del portal de origen. Superficies contradictorias en las fuentes secundarias. No se da de alta.
- Tarazona, finca rústica 220.000 € y otra con caseta a 240.000 €: por encima del techo. La de 240.000 € además se describe con caseta.
- Borja 224.000 € / 8.100 m², 230.000 € y 220.000 €; Vera 252.500 €; Terrer 230.000 €: por encima del techo.
- Cetina, Jaraba, Añón, Alcalá y Vera: sobre todo casas de pueblo, parcelas pequeñas, ruinas o precios fuera de techo. No apareció una casa nueva con terreno usable y ficha individual que encajara.
- Casetas nuevas: no se publican como `listed`.

## Fuentes consultadas

Idealista, primera página, sin paginación `pagina-*.htm`:

- https://www.idealista.com/venta-viviendas/terrer-zaragoza/
- https://www.idealista.com/venta-viviendas/cetina-zaragoza/
- https://www.idealista.com/venta-viviendas/jaraba-zaragoza/
- https://www.idealista.com/venta-viviendas/nuevalos-zaragoza/
- https://www.idealista.com/venta-viviendas/alhama-de-aragon-zaragoza/
- https://www.idealista.com/venta-viviendas/ateca-zaragoza/
- https://www.idealista.com/venta-viviendas/calatayud-zaragoza/con-chalets/
- https://www.idealista.com/venta-viviendas/tarazona-zaragoza/con-chalets/
- https://www.idealista.com/venta-viviendas/vera-de-moncayo-zaragoza/
- https://www.idealista.com/venta-viviendas/anon-de-moncayo-zaragoza/
- https://www.idealista.com/venta-viviendas/alcala-de-moncayo-zaragoza/
- https://www.idealista.com/venta-viviendas/borja-zaragoza/

Fotocasa:

- https://www.fotocasa.es/es/comprar/viviendas/terrer/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/tarazona/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/ateca/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/cetina/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/jaraba/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/nuevalos/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/alhama-de-aragon/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/vera-de-moncayo/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/anon-de-moncayo/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/alcala-de-moncayo/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/borja/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/calatayud/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/chalets/calatayud/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/casas-rurales/particulares/zaragoza-provincia/tarazona-y-el-moncayo/pl

Habitaclia y Pisos.com:

- https://www.habitaclia.com/viviendas-terrer.htm
- https://www.habitaclia.com/viviendas-tarazona.htm
- https://www.habitaclia.com/viviendas-calatayud.htm
- https://www.pisos.com/venta/casas-terrer/
- https://www.pisos.com/venta/casas-tarazona/

Fichas individuales nuevas o reabiertas: las URLs quedan en cada JSON del catálogo, más las no altas citadas arriba.

Otras fuentes: PARES Terrer https://pares.cultura.gob.es/ParesBusquedas20/catalogo/autoridad/75293 ; Rome2Rio Madrid–Terrer https://www.rome2rio.com/s/Madrid/Terrer (2 h 17 min en coche). Tarazona 194 min y el resto de municipios ya estaban en el catálogo.

## Limitaciones

- Milanuncios Terrer y Calatayud: timeout. No consultado con éxito.
- Idealista: no se usó paginación. En esta tanda WebFetch abrió índices y las fichas ya catalogadas; no se eludió captcha ni bloqueo.
- Fotocasa 189215402: la URL individual devolvió el listado del municipio.
- Inmobiliarias locales: no revisadas de forma sistemática.
- yaencontre e Indomio se vieron como agregadores; no sustituyen ficha del portal de origen.
- Una ficha indexada no acredita disponibilidad. Los datos del anunciante no son verificación independiente.
- No se contactó con vendedores.

## Próximos pasos

- Segunda tanda de la semana: reintentar fichas individuales de Calatayud 200.000 €, Alhama, Nuévalos, El Carmen y Fotocasa 189215402.
- Seguir PC-006, PC-007 y PC-008 por margen, obra y uso de fin de semana.
- Mantener PC-003 y PC-004 en el histórico hasta que el propietario decida su tratamiento.
