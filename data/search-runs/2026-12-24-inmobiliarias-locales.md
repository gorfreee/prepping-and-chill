# Discovery inmobiliarias locales · 2026-12-24

Tanda centrada en fuentes que no son Idealista, Fotocasa ni Pisos.com. Alcance: inmobiliarias locales de las zonas de `docs/areas.md`, agencias rurales, webs de fincas, portales de aldeas y anuncios públicos de ayuntamientos o asociaciones. Habitaclia y Milanuncios se usaron como portales ya previstos. Los portales grandes solo sirvieron para comprobar si un inmueble local ya estaba catalogado. No se han modificado `docs/requirements.md`, `data/policy.json` ni los pesos.

Requisitos y política coinciden en umbrales: techo 200.000 €, viaje 180/240 min, terreno orientativo 1.500–5.000 m².

## Criterios aplicados en esta tanda

Guille confirmó, sin cambiar los archivos de criterios:

1. Solo casas con uso residencial plausible. No se dan de alta casetas de recreo.
2. El techo de 200.000 € se aplica al precio anunciado. Si el precio está cerca del techo o la reforma parece grande, la ficha queda en alerta.
3. La casa debe servir ahora para fines de semana y vacaciones, y más adelante para estancias largas.
4. PC-003 y PC-004 se conservan `listed`; no se marcan `rejected`.

No se revalidó el catálogo completo: esa revisión ya consta en [búsqueda amplia](2026-12-24-busqueda-amplia.md).

## Altas

- **PC-021** `ruralhogar-molina-1663` — Molina de Aragón, 185.000 €, 144 m², 3 hab., parcela 1.663 m², piscina, dos pozos y fosa séptica anunciados. Afueras, cocina equipada, chimenea adaptada a estufa de pellets. La ficha indica sin calefacción. Año contradictorio: el texto dice 1998 y los detalles 2003. Precio cercano al techo. Viaje: 132 min (Rome2Rio, 2 h 12 min). Coordenadas PARES del municipio. Fotocasa mostró un anuncio coincidente en índice de Molina; no se usó como fuente de alta.
- **PC-022** `pisosycasas-peroniel-parcela` — Peroniel del Campo, municipio Almenar de Soria, 172.000 €, 90 m² útiles, 2 hab., parcela 530 m², amueblada, huerto y jardín, año 2012. Precio por encima del rango preferido y parcela por debajo del rango orientativo. Viaje: 155 min (Rome2Rio, 2 h 35 min). Coordenadas IGN del núcleo Peroniel del Campo.
- **PC-023** `pisosycasas-cidones` — Cidones, 199.000 €, 125 m² útiles, 3 hab., parcela 185 m², casa de piedra, poco uso, amueblada, chimenea y txoko. Precio prácticamente en el techo y parcela por debajo de 500 m². Viaje: 162 min (Rome2Rio, 2 h 42 min). Coordenadas IGN del núcleo.
- **PC-024** `cnicalatayud-1046` — Villalba de Perejil, 165.000 €, 426 m², 8 hab., parcela 286 m², excelente estado, calefacción de gasoil, luz y gas marcados. El anuncio también la presenta para uso turístico. Parcela por debajo de 500 m². Viaje: 146 min (Rome2Rio, 2 h 26 min). Coordenadas IGN del núcleo.
- **PC-025** `campoborja-380` — Fuendejalón, 40.000 €, solar 131 m², 150 m² construidos, patio 80 m², amueblada, calefacción eléctrica por acumuladores. Precio dentro del rango preferido y terreno muy pequeño. Viaje: 187 min (Rome2Rio, 3 h 7 min). Coordenadas IGN del núcleo.
- **PC-026** `habitaclia-borobia-662` — Borobia, 88.000 €, 662 m² de casa, 6 hab., casi nueva, amueblada, calefacción y jardín. Metros de terreno no indicados. Viaje: 176 min (Rome2Rio, 2 h 56 min). Coordenadas IGN del núcleo.
- **PC-027** `campoborja-377` — Borja, 185.000 €, 180,72 m² útiles, 4 hab., jardín y calefacción de gas. Metros de parcela no indicados. Precio cercano al techo. No se fusiona con PC-011. Viaje reutilizado del catálogo: 200 min. Coordenadas PARES del municipio.
- **PC-028** `cnicalatayud-1136` — Ateca, 160.000 €, 233,22 m², 3 hab., terraza 45 m², amueblada, lista para entrar, aerotermia. Sin parcela de terreno anunciada. No se fusiona con PC-004 ni PC-005. Viaje reutilizado del catálogo: 132 min. Coordenadas PARES del municipio.

No se publica dirección exacta, teléfono, correo, nombre de particular ni fotos de estos portales. Las galerías quedan `external` con lista vacía.

## No altas

Vendidas o reservadas, según la propia ficha o imagen:

- RuralHogar Villarroya de la Sierra, Maranchón piedra, Peralejos nueva, Alcoroches, Corduente, Molina centro rehabilitada, Molina garaje, Pradilla (URL de Molina que abre ficha de Pradilla), Calatayud chalet 8.000 m², Tierzo.
- Fincas Artal CALAT-1627, Calatayud, 125.000 €: la ficha marca Reserved.

Por encima del techo:

- RuralHogar El Pobo 325.000 € y Auñón 330.000 €.
- Daroca chalet 320.000 €; Valdemaluque 455.000 / 480.000 €; Medinaceli Esteras 259.000 €.
- Campo Borja, chalet Borja 485.000 €; CNI golf 430.000 / 479.000 €.
- Alfa Tarazona, conjunto 220.000 €.
- aldeasabandonadas: finca Teruel 220.000 €; casas rurales Soria 289.000 € y 390.000 €.
- Lançois Doval, coto y finca agrícola en Almazán: uso agrario o cinegético, no casa de fin de semana.

Reforma grande o no usable ahora:

- RuralHogar Molina 95.000 €, plantas diáfanas, a reformar.
- RuralHogar Cubillejo, Maranchón señorial, Teroleja, Corduente, Matamala.
- RuralHogar Prados Redondos 49.000 €: el texto dice lista para entrar y también que requiere actualización; sin calefacción; terreno 30 m². No se da de alta por la contradicción de habitabilidad.
- Innova LM Paracuellos 44.500 €, pequeñas reformas.
- Pisos y Casas Olvega pareado 192.000 €, cocina sin montar.
- Daroca Diablo Royo, Mashadas y Grajera a reformar; Cercadillo reforma integral.
- Sigüenza 102266407, finca de recreo sin agua ni luz; Horna 29.900 € necesita reforma; Pelegrina.

Recreo, agua incierta o uso no residencial:

- Pisos y Casas Tardajos, finca de recreo, a más de 1 km del núcleo, acequia no en uso.
- aldeasabandonadas, fincas de recreo en Huesca y Zaragoza 44.000 € con caravana.
- Jadraque, casa de madera de tanda anterior.

Estado o ficha insuficiente:

- Campo Borja Ambel ref. 374, 120.000 €, suelo 506 m²: la ficha no indica estado, calefacción ni si está amueblada. No se acredita uso actual de fin de semana.
- Campo Borja Borja centro ref. 312, 80.000 €: cocina y baño anunciados, sin estado ni calefacción.
- Gerbonsa La Toba 120.000 €: descripción corta y parcela no indicada.
- Pisos y Casas Rollamienta 188.000 €: calidad media, año 1920, habitabilidad actual no clara.
- Habitaclia Miño / La Ventosa 106.000 €: el municipio de la ficha y el texto no coinciden.
- RuralHogar Alustante 129.000 €, prácticamente nueva, sin terreno; Peralejos planta baja 85.000 €, 65 m², sin terreno. No se añaden más casas de pueblo sin parcela usable en esta tanda, salvo las altas con uso actual claro y precio o estado especialmente útiles.
- Innova LM Velilla 178.000 €: solo índice de la agencia, sin ficha individual de Innova.
- CNI Maluenda: portada con 125.000 € y texto 136.000 €; no se encontró URL individual.
- Alto Jalón, Blocona 85.000 €: solo índice, sin URL individual.
- Mi Casa Inmobiliaria, Munébrega 119.000 €: solo portada, sin URL individual abierta.
- Innova LM Cetina 43.000 / 54.000 €: posible coincidencia con PC-017 y PC-016; no se fusiona sin evidencia de ficha individual de la agencia.
- Habitaclia Borja Belén 176.200 €: casa de pueblo, terreno no indicado.

## Sitios consultados

Agencias e inmobiliarias locales o rurales:

- https://ruralhogar.es/ y sitemap de propiedades; fichas de Molina, Prados Redondos, Peralejos, Maranchón, El Pobo, Auñón, Calatayud, Villarroya, Pradilla, Tierzo y otras del Señorío.
- https://pisosycasas.biz/tipo/casas/ y fichas de Peroniel, Cidones, Tardajos, Rollamienta, Matamala y Olvega.
- https://campoborja.net/ y fichas de Fuendejalón, Ambel, Borja centro, Borja y unifamiliar Borja.
- https://www.cnicalatayud.com/ y fichas ref. 1046 y 1136.
- https://innovalmcalatayud.com/
- https://www.inmobiliariamedinaceli.com/
- https://inmoaltojalon.com/
- https://gerbonsajadraqueinmobiliaria.com/ y fichas de La Toba y Jadraque.
- https://alfatarazona.es/
- https://www.inmomoncayo.com/es
- https://www.micasainmo.com/
- https://www.fincasartal.com/house/4105863-venta-de-casa-independiente-en-calatayud-125000eur-CALAT1627/
- https://www.lancoisdoval.es/ y ficha de Almazán.
- https://inmobiliariaciso.com/
- https://www.alcalagarcia.com/inmuebles-en-venta.html
- https://www.inmosai.com/
- https://www.aldeasabandonadas.com/ índices de Aragón / La Rioja y Castilla-La Mancha, más varias fichas.

Portales ya previstos, usados con menos peso:

- Habitaclia: ficha de Borobia abierta; Miño de Medinaceli y Borja Belén abiertas; Molina e índices de Arcos de Jalón devolvieron 404 en intentos previos.
- Milanuncios: Calatayud y Tarazona en timeout; no se eludió el bloqueo.

Comprobación de duplicados en portales grandes, sin usarlos como fuente de alta:

- Fotocasa Molina, índice con piscina, coincidente con PC-021.
- Fotocasa 188790870, Borja, solo cruce de Habitaclia Belén.

Cartografía y viaje:

- PARES Molina de Aragón https://pares.cultura.gob.es/ParesBusquedas20/catalogo/autoridad/82309
- IGN Cidones 700000857, Borobia 700002228, Villalba de Perejil 200003296, Fuendejalón 200003459, Peroniel del Campo 700005711.
- Rome2Rio Madrid–Molina de Aragón, Peroniel del Campo, Cidones, Borobia, Villalba de Perejil y Fuendejalón.
- Ateca y Borja reutilizan coordenadas y viaje ya publicados.

Anuncios públicos de boletín:

- Boletín de Guadalajara y BOP de Soria: subastas o enajenaciones vistas en búsqueda; no apareció una casa rural usable con ficha consultable que encajara. No se contactó a ayuntamientos.

## Bloqueados o no comprobables

- Milanuncios: timeout en WebFetch. No comprobable.
- Fincas Valero: HTTP 500 o 504 en intentos de esta jornada.
- Mi Casa Inmobiliaria: la portada abrió; peticiones posteriores devolvieron 403. No se eludió.
- Habitaclia Molina y Arcos de Jalón: 404.
- Tecnocasa Sigüenza, URL de ficha previa: 404.
- Gerbonsa Carrascosa de Henares: la URL tentada devolvió 404.
- Innova LM: la portada lista inmuebles e IDs de Idealista, sin fichas individuales propias abiertas.
- Alto Jalón: la portada no ofrece URLs individuales.
- PARES: la búsqueda de Cidones no devolvió ficha municipal usable; se usó IGN.

## Sin resultados útiles

- Alfa Tarazona e Inmo Moncayo: portadas sin casa nueva que encajara por debajo del techo y usable ahora.
- Inmobiliaria Medinaceli: sin ficha individual nueva que encajara.
- Ciso, Alcalá García e Inmosai: sin casa rural con terreno usable abierta en esta tanda.
- aldeasabandonadas: sobre todo fincas de recreo, negocios rurales o precios por encima del techo.

## Limitaciones

- Una ficha indexada no acredita disponibilidad. Los datos del anunciante no son verificación independiente.
- Varias agencias solo muestran índice o portada. Sin ficha individual no hay alta.
- No se contactó con vendedores.
- No se eludieron captchas, logins ni bloqueos.
- Cobertura de entorno del mapa: `pending_geo.py` devolvió 6. Se instalaron las dependencias de `docs/map.md` y se ejecutó `refresh_geography.py /tmp/pc-geo`. Quedaron cubiertos Molina de Aragón, Almenar de Soria (punto de Peroniel del Campo), Cidones, Villalba de Perejil, Fuendejalón y Borobia. Ateca y Borja ya tenían cobertura.

## Próximos pasos

- Reabrir Ambel y Borja centro si aparece estado o calefacción.
- Buscar ficha individual de Innova Velilla, CNI Maluenda, Alto Jalón Blocona y Mi Casa Munébrega.
- Reintentar Milanuncios, Fincas Valero y Mi Casa cuando dejen de bloquear.
- Seguir PC-021 a PC-028 por margen, parcela, calefacción, pozos y legalidad.
- Mantener PC-003 y PC-004 en el histórico.
