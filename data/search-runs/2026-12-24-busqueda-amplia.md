# Discovery búsqueda amplia · 2026-12-24

Segunda tanda del día, más amplia que [Jalón-Moncayo](2026-12-24-jalon-moncayo.md). Alcance: revalidar el catálogo, reintentar anuncios que la tanda anterior no pudo abrir, cubrir portales ya permitidos y otras webs públicas de anuncios o agencias locales, y revisar prioridades 3 y 4 y zonas de exploración de `docs/areas.md`. No se han modificado `docs/requirements.md`, `data/policy.json` ni los pesos.

## Criterios aplicados en esta tanda

Guille confirmó, sin cambiar los archivos de criterios:

1. Solo casas con uso residencial plausible. No se dan de alta casetas de recreo como oportunidad. PC-003 y PC-004 se conservan `listed`; no se marcan `rejected`, porque esa pregunta sigue abierta.
2. El techo de 200.000 € se aplica al precio anunciado. Si el precio está cerca del techo o la reforma parece grande, la ficha queda en alerta; no se descarta solo por eso.
3. La casa debe poder servir ahora para fines de semana y vacaciones, y más adelante para estancias largas. No se inventa confort de invierno ni legalidad; si falta el dato, queda `null` y en alerta.
4. Requisitos y política no contradicen las cifras usadas (techo 200.000 €, viaje 180/240 min, terreno orientativo 1.500–5.000 m²).

## Revalidación del catálogo

Fichas individuales reabiertas el 2026-12-24. Precios anunciados sin cambio. Disponibilidad real no confirmada con vendedores. PC-003 y PC-004 siguen `listed`.

| Ref | ID | Resultado |
|---|---|---|
| PC-001 | idealista-109068117 | Sigue visible, 29.000 €, 150 m², parcela 1.470 m², para reformar, sin calefacción anunciada. |
| PC-002 | idealista-110599216 | Sigue visible, 65.000 €, 126 m², parcela 1.151 m². |
| PC-003 | idealista-111752822 | Sigue visible, 48.000 €, 7.500 m². El texto sigue describiendo huerta de recreo, sin baño terminado y sin agua potable. Se conserva `listed`. |
| PC-004 | idealista-112322383 | Sigue visible, 90.000 €, caseta de unos 60 m², parcela 6.000 m². Se conserva `listed`. |
| PC-005 | idealista-32686907 | Sigue visible, 150.000 €, 179 m², parcela 6.000 m². |
| PC-006 | fotocasa-160563834 | Sigue visible, 186.500 €, 724 m², parcela 1.060 m². |
| PC-007 | fotocasa-191191668 | Sigue visible, 160.000 €, 220 m², 5.000 m². El texto sigue pidiendo finalizar obra. |
| PC-008 | fotocasa-191373113 | Sigue visible, 150.000 €, 75 m², 3.932 m². |

## Duplicados

- PC-004 y PC-005 (Ateca, zona San Antonio, 6.000 m²): no se fusionan. Tipo de construcción, superficie edificada, precio y descripción distintos.
- PC-009: Fotocasa 178801202 y Habitaclia coinciden en precio, superficies, habitaciones y descripción. Idealista mostró un anuncio coincidente en índice; no se obtuvo ID ni se abrió ficha individual allí.
- PC-011: Pisos.com 70080661738 e índice Idealista de chalets de Borja coinciden en texto, 130.000 € y 140 m². No se obtuvo ID de Idealista; la parcela de 3.068 m² del índice no se da por acreditada.
- PC-012: Fotocasa 190928518 y Habitaclia coinciden en precio, superficies, habitaciones y descripción.
- PC-013: Fotocasa 189179985. Idealista mostró el mismo anuncio en índice de Arcos de Jalón; no se obtuvo ID ni se abrió ficha individual allí.

## Reintentos de la tanda anterior

- Calatayud, 200.000 €, parcela 1.400 m²: ficha individual abierta en Fotocasa 178801202 y Habitaclia. Alta PC-009.
- Tarazona El Carmen, 185.000 €: ficha individual abierta en Idealista 112630490. Alta PC-010.
- Alhama de Aragón, casa ~105.000 € / ~4.936 m² y otra ~90.000 € / ~1.000 m²: siguen solo en índice Idealista. Fotocasa Alhama no confirmó esas dos fichas. No se dan de alta.
- Nuévalos, 200.000 € / 767 m²: sigue solo en índice Idealista. Fotocasa Nuévalos mostró dos anuncios, ninguno esa casa. No se da de alta.
- Fotocasa 189215402, Tarazona: la URL individual volvió a devolver el listado del municipio, no la ficha. No se marca retirado.

## Altas

- **PC-009** `fotocasa-178801202` — Calatayud, 200.000 €, 350 m², 6 hab., parcela 1.400 m² (650 urbanos + 750 rústicos). Estado anunciado Bien, calefacción de gasóleo. Precio en el techo: margen nulo. Entorno de núcleo. Viaje al municipio: 140 min, reutilizado del catálogo. Coordenadas PARES del municipio.
- **PC-010** `idealista-112630490` — Tarazona, 185.000 €, 160 m², 4 hab., parcela 550 m². Buen estado, calefacción de gasoil, agua y luz anunciadas. Precio cercano al techo y parcela por debajo del rango orientativo. Viaje: 194 min. Coordenadas PARES del municipio.
- **PC-011** `pisos-70080661738` — Borja, 130.000 €, 140 m², 3 hab. Chalet en diseminado, buen estado, calefacción, agua potable y luz propia anunciadas. La ficha abierta no indica metros de parcela. Viaje: 200 min (Rome2Rio, 3 h 20 min). Coordenadas PARES del municipio. Cobertura de entorno del mapa aún no incluye Borja.
- **PC-012** `fotocasa-190928518` — Ibdes, 149.990 €, 183 m², 8 hab., parcela 628 m². Estado anunciado Muy bien, calefacción de gasóleo, jardín de unos 500 m². Precio por encima del rango preferido y parcela por debajo del rango orientativo. Viaje: 142 min (Rome2Rio, 2 h 22 min). Coordenadas PARES del municipio. Cobertura de entorno del mapa aún no incluye Ibdes.
- **PC-013** `fotocasa-189179985` — Arcos de Jalón, 180.000 €, 320 m² construidos (vivienda 220 + garaje 50 + anexo 50), 3 hab., jardín anexo 584 m² rústicos. Buen estado, agua corriente, electricidad, alcantarillado y calefacción de gasoil anunciados. Precio por encima del rango preferido y terreno por debajo del rango orientativo. Viaje: 104 min (Rome2Rio, 1 h 44 min). Coordenadas PARES del municipio. Cobertura de entorno del mapa aún no incluye Arcos de Jalón.
- **PC-014** `idealista-108569184` — Mandayona / Aragosa, 195.000 €, 161 m², 4 hab., parcela 7.656 m². Casa en buen estado con cocina, baño y chimenea; la ficha indica que no dispone de calefacción. Precio cercano al techo. El caz de agua no acredita abastecimiento doméstico. Viaje: 74 min (Rome2Rio, 1 h 14 min). No se obtuvo ficha PARES del municipio; la ficha queda sin marcador. Cobertura de entorno del mapa aún no incluye Mandayona.

No se publica dirección exacta, teléfono, correo ni nombre de anunciante.

## No altas (sin ficha `listed`)

- Fotocasa 189481860, Tarazona: el titular muestra 170.000 €, pero el texto ofrece el conjunto completo por 220.000 €, por encima del techo. Solo terreno: 70.000 €.
- Fotocasa 190098702, Nuévalos: la URL devolvió el listado del municipio. Uso mixto de hostelería, 180.000 € / ~290 m². No es oportunidad residencial.
- Daroca, conjunto histórico ~149.000 € (Fotocasa 187357990 / Habitaclia): habitabilidad actual no acreditada; cifras de terreno contradictorias. No sirve de forma clara ahora para fines de semana.
- Jadraque, casa de madera ~180.000 € / 1.100 m²: aspecto de recreo; solo índice.
- Sigüenza, Camino Toros ~180.000 €: obra sin terminar.
- Borja, centro de recreo 265.000 € y otra 224.000 € / 8.100 m²: por encima del techo o uso no residencial.
- Añón, chalet 195.000 € / 400 m²: en la primera pasada solo índice. En la continuación se abrió la ficha Fotocasa 189258847 y se dio de alta como PC-015.
- Guara / Bierge: anuncios por encima del techo o parcelas pequeñas.
- Casetas de recreo nuevas: no se publican como `listed`.
- Prioridades 3 y 4 y exploración: sobre todo casas de pueblo, parcelas pequeñas, ruinas, uso mixto o precios fuera de techo, salvo PC-013 y PC-014.

## Fuentes consultadas

Idealista, primera página, sin paginación `pagina-*.htm`:

- https://www.idealista.com/venta-viviendas/borja-zaragoza/con-chalets/
- https://www.idealista.com/venta-viviendas/tarazona-zaragoza/con-chalets/
- https://www.idealista.com/venta-viviendas/calatayud-zaragoza/con-chalets/
- https://www.idealista.com/venta-viviendas/alhama-de-aragon-zaragoza/
- https://www.idealista.com/venta-viviendas/nuevalos-zaragoza/
- https://www.idealista.com/venta-viviendas/ateca-zaragoza/
- https://www.idealista.com/venta-viviendas/cetina-zaragoza/
- https://www.idealista.com/venta-viviendas/jaraba-zaragoza/
- https://www.idealista.com/venta-viviendas/vera-de-moncayo-zaragoza/
- https://www.idealista.com/venta-viviendas/anon-de-moncayo-zaragoza/
- https://www.idealista.com/venta-viviendas/alcala-de-moncayo-zaragoza/
- https://www.idealista.com/venta-viviendas/medinaceli-soria/
- https://www.idealista.com/venta-viviendas/arcos-de-jalon-soria/
- https://www.idealista.com/venta-viviendas/siguenza-guadalajara/
- https://www.idealista.com/venta-viviendas/jadraque-guadalajara/
- https://www.idealista.com/venta-viviendas/daroca-zaragoza/
- https://www.idealista.com/venta-viviendas/carinena-zaragoza/
- https://www.idealista.com/venta-viviendas/santa-maria-de-huerta-soria/
- https://www.idealista.com/venta-viviendas/alcolea-del-pinar-guadalajara/
- https://www.idealista.com/venta-viviendas/mandayona-guadalajara/
- https://www.idealista.com/venta-viviendas/bierge-huesca/

Fotocasa, listados de municipio, sin paginación `/l/2` ni posteriores:

- https://www.fotocasa.es/es/comprar/viviendas/ibdes/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/alhama-de-aragon/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/arcos-de-jalon/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/nuevalos/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/calatayud/todas-las-zonas/l
- https://www.fotocasa.es/es/comprar/viviendas/tarazona/todas-las-zonas/l

Habitaclia y Pisos.com:

- https://www.habitaclia.com/viviendas-calatayud.htm
- https://www.habitaclia.com/viviendas-borja.htm
- https://www.habitaclia.com/viviendas-tarazona.htm
- https://www.habitaclia.com/viviendas-arcos-de-jalon.htm (404)
- https://www.pisos.com/venta/casas-borja/
- https://www.pisos.com/venta/casas-calatayud/
- https://www.pisos.com/venta/casas-arcos_de_jalon/

Fichas individuales nuevas o reabiertas: las URLs quedan en cada JSON del catálogo, más las no altas citadas arriba.

Otras fuentes: PARES Borja https://pares.cultura.gob.es/ParesBusquedas20/catalogo/autoridad/69783 ; PARES Ibdes https://pares.cultura.gob.es/ParesBusquedas20/catalogo/autoridad/71775 ; PARES Arcos de Jalón https://pares.cultura.gob.es/ParesBusquedas20/catalogo/autoridad/69195. Rome2Rio Madrid–Borja, Madrid–Ibdes, Madrid–Arcos de Jalón y Madrid–Mandayona. Calatayud y Tarazona reutilizan coordenadas y viaje ya publicados en el catálogo.

Agencias locales: la portada de Fincas Artal se abrió; no apareció una casa rural con terreno que encajara. La portada de Fincas Valero devolvió error 500.

## Limitaciones

- Milanuncios: WebFetch en timeout y curl 403. No comprobable. No se eludió el bloqueo.
- Idealista: curl 403; WebFetch abrió índices y varias fichas individuales. No se usó paginación. No se eludió captcha ni bloqueo. No se obtuvieron IDs individuales de Alhama, Nuévalos 767, Borja Jauja en Idealista ni El Paraíso.
- Fotocasa 189215402 y 190098702: la URL individual devolvió el listado del municipio.
- Habitaclia Arcos de Jalón: 404.
- PARES Mandayona: la búsqueda y la ficha de provincia no devolvieron la autoridad municipal con coordenadas. No se usaron coordenadas de Wikipedia ni de otras cartografías no abiertas.
- Cobertura de entorno del mapa: sigue limitada a Ateca, Calatayud, Tarazona y Terrer. Falta para Borja, Ibdes, Arcos de Jalón y Mandayona. No se extrapolaron datos de otro núcleo.
- yaencontre e Indomio se vieron como agregadores; no sustituyen ficha del portal de origen.
- Una ficha indexada no acredita disponibilidad. Los datos del anunciante no son verificación independiente.
- No se contactó con vendedores.

## Continuación de la misma tanda

Segunda pasada del 2026-12-24, sin cambiar criterios. Se reintentaron Milanuncios y las fichas que seguían solo en índice, y se revisaron más índices de agencias y de prioridades 3 y 4.

### Reintentos

- Milanuncios: en ese momento WebFetch volvió a caducar y curl a la portada y a un listado de Borja devolvió HTTP 403. El desafío de verificación del navegador fue de Idealista, no de Milanuncios. Más tarde, en esta misma continuación, WebFetch abrió algunos índices de Milanuncios; ver el apartado siguiente.
- Alhama 105.000 € / 4.936 m² y 90.000 € / 1.000 m²: el índice Idealista sigue mostrándolos. Fotocasa, Habitaclia y Pisos.com no abrieron esas dos fichas. El navegador no pudo abrir Idealista. No se dan de alta.
- Nuévalos 200.000 € / 767 m²: sigue solo en el índice Idealista. Fotocasa Nuévalos sigue mostrando dos anuncios, ninguno esa casa. Fotocasa 190098702 volvió a devolver el listado del municipio. No se da de alta.
- Añón 195.000 € / 400 m²: ficha individual abierta en Fotocasa 189258847. Alta PC-015. El índice Idealista coincide en precio y superficies; no se obtuvo ID.
- Borja Jauja: el índice Idealista sigue mostrando 130.000 €, 140 m² y parcela de 3.068 m². No se obtuvo ID ni se abrió ficha individual. PC-011 no cambia; la parcela sigue sin acreditarse.
- Fotocasa 189215402: la URL individual volvió a devolver el listado de Tarazona. No se marca retirado.

### Alta de la continuación

- **PC-015** `fotocasa-189258847` — Añón de Moncayo, 195.000 €, 180 m² estructurados (el texto dice 160 m²), 4 hab., parcela 400 m². Estado anunciado Muy bien, cocina equipada y chimenea. Chalet adosado en complejo residencial. Precio cercano al techo, parcela por debajo de 500 m² y viaje 221 min (Rome2Rio, 3 h 41 min). Coordenadas PARES del municipio. Cobertura de entorno del mapa aún no incluye Añón de Moncayo.

### Otras fichas abiertas y no altas

- Idealista 102266407, Sigüenza: ficha individual, 59.800 €, parcela 3.720 m². El texto la presenta como finca de recreo a rehabilitar, sin agua, luz ni desagües. No sirve ahora para fines de semana.
- Índices de Medinaceli, Santa María de Huerta, Sigüenza, Jadraque, Alcolea del Pinar, Arcos de Jalón, Daroca y Cariñena: casas de pueblo, parcelas pequeñas, ruinas, uso mixto o precios por encima del techo. No apareció otra ficha individual nueva que encajara.
- Portadas de Fincas Artal y Alfa Tarazona: sin casa rural con terreno nueva que encajara. Fincas Valero: HTTP 504. Tecnocasa Sigüenza: índice de casas y pisos de pueblo, sin ficha individual de casa con terreno usable abierta.

## Milanuncios y fichas abiertas después del alta de PC-015

WebFetch llegó a abrir índices de Milanuncios de Calatayud, Alhama de Aragón, Arcos de Jalón, Sigüenza, Cetina y Alcolea del Pinar. curl siguió en 403. El navegador recibió captcha o interrupción y no se eludió. No se usó paginación. El índice no basta para el alta: las fichas individuales se abrieron en Fotocasa, Habitaclia o Idealista cuando existía URL pública.

### Altas

- **PC-016** `fotocasa-185287107` — Cetina, 54.000 €, 178 m² estructurados (el texto dice 168 m²), 4 hab., patio sin superficie. Anunciada lista para entrar a vivir. Habitaclia coincide. Viaje 122 min. Coordenadas PARES del municipio.
- **PC-017** `idealista-107060648` — Cetina, 43.000 €, 262 m², 8 hab., buen estado, sin calefacción, patio sin superficie. Viaje 122 min.
- **PC-018** `fotocasa-182074427` — Cetina, 115.000 €, 100 m², 4 hab., terreno 104 m², anunciada totalmente reformada. Viaje 122 min.
- **PC-019** `fotocasa-191571265` — Alcolea del Pinar, 54.000 €, 186 m², 3 hab., terreno 62 m². En uso, con mejoras de confort pendientes; agua y luz de red según el texto. Viaje 84 min. Coordenadas PARES del municipio, no de una pedanía.
- **PC-020** `fotocasa-191407250` — Villaverde del Ducado, Alcolea del Pinar, 199.900 €, 336 m², 6 hab., jardín sin superficie. Estufa y calefacción eléctrica; zonas que piden actualización. Habitaclia coincide. Precio prácticamente en el techo. Viaje 84 min al municipio.

### No altas

- Pelegrina, lote 84.500 €: fichas abiertas en Fotocasa 191582447 y Pisos.com. El portal marca A reformar; planta superior en bruto, cuadra con reforma integral y sin calefacción. No sirve ahora como vivienda de fin de semana sin obra.
- Sigüenza, casa rural de Horna 29.900 €: ficha Tecnocasa abierta; el texto dice que necesita reforma.
- Sigüenza 102266407: finca de recreo a rehabilitar, sin agua, luz ni desagües.
- Índices de Milanuncios: Calatayud por encima del techo o a reformar; Alhama casas de pueblo o pisos sin posesión; Arcos 205.000 € y 650.000 € por encima del techo, Chaorna y Velilla a reforma integral; Sigüenza ruina, reforma o edificio; Alcolea 65.000 € y 66.000 € a rehabilitar. Utrilla 99.000 € solo en índice de Milanuncios; no se obtuvo ficha individual.
- Cetina 80.000 € / 740 m²: el índice habla de grandes posibilidades de reforma; no se abrió ficha individual.

## Próximos pasos

- Reintentar las fichas individuales de Alhama, Nuévalos 767 m², Jauja en Idealista, Fotocasa 189215402 y los anuncios de Milanuncios que solo se vieron en índice.
- Obtener coordenadas PARES o IGN de Mandayona para PC-014.
- Completar cobertura de entorno de Borja, Ibdes, Arcos de Jalón, Mandayona, Añón de Moncayo, Cetina y Alcolea del Pinar.
- Seguir PC-009 a PC-020 por margen, parcela, calefacción y legalidad.
- Mantener PC-003 y PC-004 en el histórico hasta que el propietario decida su tratamiento.
