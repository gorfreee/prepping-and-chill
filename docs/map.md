# Mapa y entorno

El mapa comparte los filtros del listado. El botón de las cuatro esquinas amplía la vista. Pulsa una propiedad para ver las fichas y los tiempos en coche. Un número en un círculo verde, ámbar o gris cuenta propiedades. En los servicios, las agrupaciones grises se separan al acercarse. Los marcadores N1 a N4 muestran el nivel de servicios.

En **Capas** puedes cambiar el fondo, combinar capas, ajustar su opacidad, seleccionar el origen de los trayectos y elegir un indicador para comparar municipios. Pulsa sobre un valor de la leyenda para acercarte si los rótulos no caben. **Limpiar** desactiva las capas y conserva el fondo. Para comparar los trayectos en detalle, abre **Comparar entornos** bajo la tabla de propiedades.

## Explorar antes de buscar una casa

Pulsa la brújula **Explorar**. El mapa encuadra las nueve provincias, conserva los filtros del listado y oculta los inmuebles hasta que marques «Mostrar inmuebles al explorar». Pulsa una provincia o busca un pueblo por su nombre. Al acercarte verás poblaciones con cualquier nivel de servicios. El punto gris verdoso indica información insuficiente para asignar N1. Usa **Capas** para subir el nivel mínimo o activar servicios concretos. Los pequeños aparecen al acercarse, con aviso de escala.

Elige un indicador en **Clima y conectividad**. Al pulsar una zona coloreada se abre el resumen del punto. Las fichas de población incluyen servicios documentados a 3 km y datos territoriales. Los tiempos se ofrecen cuando hay un origen estudiado compatible. En **Candidatos** vuelves a los inmuebles filtrados. También puedes pulsar la diana. El indicador territorial se puede quitar desde la leyenda.

Guarda un núcleo con la estrella o escribe un nombre para el centro del mapa. La selección permanece en el almacenamiento local de ese navegador. **Exportar selección** genera un JSON de nombres y códigos municipales para facilitarlo en una búsqueda. Las coordenadas de la marca no se exportan. Los nombres se exportan tal como se escribieron. La web no envía favoritos al repositorio.

El fondo inicial es IGN Base. OSM, ortofoto y topográfico se eligen en **Capas**. Si un proveedor no responde, los archivos locales siguen siendo consultables.

## Qué se ha medido

La edición del 24/12/2026 cubre Madrid, Guadalajara, Soria, Teruel, Zaragoza, Huesca, La Rioja, Navarra y Cuenca completas. La búsqueda de anuncios prioriza el sur de Navarra y el norte de Cuenca. El atlas distingue la cobertura regional del análisis de cada origen. El punto de referencia es el que consta en el catálogo, con precisión municipal o de zona. Las métricas se vinculan por municipio y coordenadas públicas. No se asignan las del vecino a un núcleo nuevo. Los datos del anuncio y el ranking no se modifican.

- **Coche.** [Valhalla](https://valhalla.github.io/valhalla/) calcula los polígonos de 15, 30, 45 y 60 minutos. La generalización de contornos puede eliminar detalles locales. [OSRM](https://project-osrm.org/) calcula distancia y duración por carretera desde el centro de Madrid al núcleo y desde el núcleo hasta una muestra de servicios. Para cada tipo se compara el tiempo de hasta cuatro candidatos próximos en línea recta. Se descartan destinos que el motor coloca a más de 600 m del punto. Son estimaciones sin tráfico en directo, sin tiempos de aparcamiento y sin el último tramo a la finca. Los resultados pueden diferir de las fuentes del anuncio y entre los dos motores. Las franjas de Madrid se distinguen a las 2, 3 y 4 horas.
- **Servicios.** Extractos de [Geofabrik](https://download.geofabrik.de/europe/spain.html) a 23/12/2026. Se conservan nodos y puntos representativos de vías, con un margen de 0,24 grados alrededor del ámbito para incluir servicios limítrofes españoles. No se incluyen los de Francia o Andorra. Datos incompletos, especialmente en comercios rurales. Selección de Mercadona, Lidl, Aldi, Carrefour y Maxi DIA por enseña, sin asegurar superficie. Un comercio puede aparecer en las dos categorías. No sumar los marcadores para estimar establecimientos.
- **Salud.** [Aragón Open Data](https://opendata.aragon.es/datos/catalogo/dataset/sanidad) complementa OSM en centros y hospitales. Los [catálogos nacionales de primaria y urgencia extrahospitalaria de 2026](https://www.sanidad.gob.es/estadEstudios/sistInfSanit/centrosServicios/centrosAPUrgExtraH_cnh/home.htm) identifican localidades sin coordenadas. Solo se añade un punto aproximado por tipo y núcleo cuando el topónimo es inequívoco en la provincia. Se rotula «Núcleo aproximado» y la ruta termina allí. No equivale a guardia permanente. Las cuatro fichas iniciales conservan la selección de atención continuada de Aragón de la primera edición.
- **Datos regionales.** Límites generalizados [Eurostat GISCO, LAU 2024, 1:1 M](https://gisco-services.ec.europa.eu/distribution/v2/lau/geojson/LAU_RG_01M_2024_4326.geojson) © EuroGeographics por los límites administrativos. Consulta personal, [condiciones de reutilización](https://ec.europa.eu/eurostat/web/gisco/geodata/administrative-units/local-administrative-units). Unión por código municipal con la estadística de hogares de junio de 2025. El mapa rasteriza los límites cada 0,01°. En bordes y núcleos pequeños consultar la ficha municipal. Se corrigen dos asignaciones junto a límites generalizados, Salduero y San Fernando de Henares.
- **Clima territorial.** Elaboración propia con [AEMET, ROCIO, rejillas de 5 km](https://www.aemet.es/es/serviciosclimaticos/cambio_climat/datos_diarios?w=1), 2010–2019, temperatura v1 y precipitación v2. Media de los diez años, días con máxima ≥35 °C y mínima <0 °C. Temperatura como semisuma de extremos. Irradiación horizontal y ET₀ estimadas según [FAO 56](https://www.fao.org/4/x0490e/x0490e00.htm), ecuaciones 21, 35 y 52 de Hargreaves con coeficiente interior 0,16. Balance anual estimado de precipitación menos ET₀. Reproyección por vecino más próximo con límite de distancia. Celdas sin dato transparentes. El periodo y el método son diferentes en las fichas detalladas.
- **Agua.** La ficha estima la distancia en línea recta a los tramos de río y bordes de embalse cartografiados en los extractos OSM. Se omiten vías etiquetadas como intermitentes y las relaciones multipolígono. Hay embalses sin nombre y pueden aparecer balsas. Verificar caudal, estacionalidad y disponibilidad de agua por separado. El mapa utiliza la red y masas de agua del IGN.
- **Terreno.** [Mapzen Terrain](https://github.com/tilezen/joerd/blob/master/docs/attribution.md), teselas Terrarium. El resumen calcula el máximo menos el mínimo y el máximo menos la cota del núcleo en un círculo de 10 km. Muestreo de unos 115 m en estas latitudes. El mapa usa el nivel visible hasta z12 y deriva pendiente y orientación por diferencias entre píxeles. La capa de +500 m se refiere al origen elegido. Acércate para interpretar el relieve. El muestreo es demasiado grueso para certificar la pendiente de una parcela.
- **Clima y sol de los candidatos.** [Open-Meteo Historical Weather](https://open-meteo.com/en/docs/historical-weather-api), datos de rejilla bajo CC BY 4.0, del 1 de enero de 2016 al 31 de diciembre de 2025. Temperatura aproximada mediante la semisuma de máxima y mínima diaria. Promedios anuales de heladas, días con máxima ≥35 °C, precipitación, nieve caída, radiación global horizontal y precipitación menos evapotranspiración de referencia FAO. Este último valor resume el balance climático. Una sequía puntual requiere datos temporales adicionales.
- **Conectividad.** [Ministerio para la Transformación Digital](https://digital.gob.es/telecomunicaciones-infraestructuras-digitales/areas-interes/banda-ancha/informacion-cobertura), fichero 2021–2025, hoja municipal por hogares de junio de 2025. No predice cobertura de cada finca.
- **Cartografía.** [IGN y CNIG](https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign) para PNOA, mapa topográfico, transporte, hidrografía y ocupación del suelo. [SNCZI](https://www.miteco.gob.es/es/cartografia-y-sig/ide/directorio_datos_servicios/agua.html) para inundación fluvial T100. [MITECO](https://www.miteco.gob.es/es/cartografia-y-sig/ide/directorio_datos_servicios/biodiversidad.html) para espacios protegidos, Natura 2000, frecuencia histórica de incendios y mapas estratégicos de ruido. Lden pondera el ruido de día, tarde y noche en los ejes estudiados. Las zonas sin cartografía pueden tener riesgo. [MAPA](https://www.mapa.gob.es/es/cartografia-y-sig/ide/directorio_datos_servicios/agricultura) para SIGPAC y usos en regadío. [NASA GIBS](https://www.earthdata.nasa.gov/eosdis/science-system-description/eosdis-components/gibs) para luces VIIRS de 2012. [Waymarked Trails](https://hiking.waymarkedtrails.org/) para senderismo. Las rutas no acreditan permiso de circulación en moto.

## Clasificación orientativa

Se cuentan servicios en un radio de 3 km de cada población. Pueden pertenecer a un municipio vecino. Se muestra el nivel más alto para el que hay evidencia.

| Nivel | Criterios |
| --- | --- |
| N1 · Básico | Alimentación, farmacia y centro de salud o consultorio |
| N2 · Completo | N1 con supermercado, gasolinera, centro de salud y ferretería o suministros |
| N3 · Comarcal | N2 con dos supermercados, veterinario y atención continuada |
| N4 · Ciudad de referencia | N1 con dos supermercados, hospital, gasolinera y taller |

Los servicios complementarios de Tarazona y Calatayud se comprobaron con [CartoCiudad](https://www.cartociudad.es/), los directorios locales de [Tarazona](https://tarazonacca.es/asociados/laura-marina-veterinaria/) y [Calatayud](https://turismoenaragon.com/item/clinica-veterinaria-alcantara/), [Optimus](https://www.optimusferreteria.com/tienda/ferreteria-tecniluz-162/) y las fichas públicas de Ferroqueiles y Farmacia Queiles. Solo se guardan tipo y ubicación comercial aproximada para estos puntos.

Los datos derivados de [© colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright) se distribuyen bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Los derivados se publican en [data/atlas](../data/atlas/) y [site/geo](../site/geo/). Los demás conjuntos conservan sus atribuciones y licencias. Leaflet 1.9.4 se sirve localmente con su [licencia BSD](../site/vendor/leaflet/LICENSE).

## Mantenimiento

La compilación normal y CI leen archivos locales. El listado no descarga Leaflet, teselas, puntos ni polígonos. Al abrir el mapa se cargan Leaflet y el resumen municipal. La primera capa de servicios solicita el índice compacto de puntos y dibuja solo el área visible. Cada isócrona se descarga únicamente al elegir el origen y activar los tiempos. Las teselas se solicitan al proveedor al activar la capa y alcanzar su escala. No precargar mapas completos.

### Nuevos candidatos

Con Python 3.12, comprobar los pendientes y generar solo los orígenes nuevos. El proceso reutiliza los archivos territoriales y la caché. Los orígenes sin coordenadas no se envían a proveedores. Usar solo puntos públicos. Revisar la respuesta y versionar los archivos de site/geo con los anuncios. Si una alta llega sin entorno, el flujo de Pages intenta calcularlo con caché antes de construir el sitio. El proceso de despliegue tiene acceso de lectura al repositorio. Los resultados calculados solo en Pages deben incorporarse al repo en la siguiente revisión. En caso de fallo reintentar con la misma caché y documentar los pendientes. Reservar `--all` para renovaciones manuales de la edición.

```sh
python scripts/pending_geo.py
python -m pip install -r scripts/requirements-refresh.txt
python scripts/refresh_geography.py /tmp/pc-geo
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/check_ui.py
```

### Renovar una edición regional

Usar una caché vacía externa. Instalar `scripts/requirements-map.txt` y guardar los siguientes ficheros.

- Extractos Geofabrik de España con el nombre corto seguido de `.pbf`. Usar aragon, castilla-la-mancha, madrid, navarra, la-rioja, cataluna, valencia, pais-vasco y castilla-y-leon (guardar este último como castilla-leon). Comprobar fechas de los extractos.
- GeoJSON LAU del enlace anterior como `lau2.json`, [cobertura municipal 2021–2025](https://digital.gob.es/content/dam/portal-mtdfp/avance-digital/telecomunicacion-e-infraestructuras-digitales/areas_interes/banda-ancha/cobertura/documents/Cobertura_BA_Espa%C3%B1a_2021-2025_MUN_PROV_CCAA_Nacional_datosgob_DEF.xlsx) como `net.xlsx` y catálogos de Sanidad `2026_C_Catal_Centros_AP.xlsx` y `2026_C_Catal_disp_urg.xlsx`.
- De AEMET, descomprimir los NetCDF peninsulares del decenio 2010–2019 en subdirectorios `tmin`, `tmax` y `pcp_`. Las tres series deben compartir cuadrícula.

Ejecutar `python scripts/territory.py RUTA_CACHE` y `python scripts/climate_grid.py RUTA_CACHE`. Revisar cobertura, fuentes y resultados antes de publicar. Los archivos comprimidos de data/atlas son entradas versionadas. El build los divide por tipo y zona, excluye la hidrografía de cálculo y deja los datos crudos fuera de Pages. No automatizar peticiones masivas de rutas en servidores públicos.

Pendientes de accesibilidad y de validación en [#3](https://github.com/gorfreee/prepping-and-chill/issues/3), [#4](https://github.com/gorfreee/prepping-and-chill/issues/4) y [#5](https://github.com/gorfreee/prepping-and-chill/issues/5).
