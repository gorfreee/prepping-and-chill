# Fotografías de anuncios

La web muestra únicamente enlaces HTTPS directos a imágenes de los anuncios, con la autorización comunicada por el propietario del proyecto. No se usa ninguna API inmobiliaria, proxy, copia local, almacenamiento de imágenes ni archivo binario en Git. La petición sale del navegador hacia el CDN del portal; los enlaces pueden caducar o dejar de funcionar sin que cambie nuestro catálogo.

## Alcance autorizado

El 25-12-2026 el propietario confirmó autorización de enlace directo de Idealista, Fotocasa y Pisos.com y, posteriormente, de todas las webs de los candidatos actuales, incluidas Habitaclia, RuralHogar, Pisos y Casas, CNI Calatayud y Campo Borja Asesores Inmobiliarios. La autorización se registra por galería. No es una verificación independiente ni autoriza a eludir controles técnicos; no se presume para portales ajenos a ese alcance.

## Actualización durante discovery

1. Abrir la ficha individual y comprobar que la galería corresponde al inmueble y a su fuente en `sources`. Consultar las imágenes mediante la interfaz pública permitida del portal, sin eludir controles ni realizar scraping prohibido.
2. Registrar en `photo_galleries` una entrada por fuente de anuncio: `source` (ID local en `sources`), `checked_at` (fecha UTC de revisión), `status`, `count` (total observado o null), `count_kind` (`photos` para fotos, `items` si la galería mezcla fotos y planos), `images`, y, cuando corresponda, `authorization`.
3. Para `embedded`, guardar solamente URLs directas realmente observadas, en orden de galería, sin duplicados (incluidas las variantes de tamaño de una misma foto). Añadir `thumbnail` solamente si se ha observado una URL de miniatura correspondiente. No fabricar rutas modificando identificadores o parámetros de un CDN. `label` es opcional, solo si está documentado. El recuento debe proceder del anuncio, nunca inferirse de cuántos enlaces se consiguieron.
4. Si el portal no está autorizado, usar `external` y una lista de imágenes vacía. Si no se logra verificar la galería, usar `unverified` en la nueva fuente, o conservar los últimos enlaces válidos de una fuente autorizada ya registrada, sin dar falsas fechas de revisión. No sobreescribir imágenes por un fallo temporal. Si una fuente pierde autorización o hay evidencia de retirada, retirar sus URLs.
5. **No publicar un nuevo candidato ni degradar una ficha activa si no dispone al menos de una galería autorizada completa:** `status: embedded`, `count` observado y positivo, e igual al número de imágenes distintas enlazadas. Revisar todas las diapositivas de la galería, no solo la portada. Si una fuente bloquea la consulta, buscar otro anuncio del mismo inmueble y enlazar su galería solo tras confirmar identidad; conservar la fuente original y su estado. Si no hay alternativa completa, dejar la oportunidad pendiente en `data/search-runs/`, sin añadirla al catálogo activo. Nunca rebajar el recuento para pasar la validación.
6. Ejecutar build y tests antes de publicar. El build exige el estado explícito de cada fuente individual y bloquea los inmuebles activos sin galería completa, así como cualquier galería activa marcada como `embedded` pero incompleta; los históricos retirados o rechazados pueden carecer de ella. Las fuentes secundarias no verificadas o no autorizadas se conservan como enlaces al anuncio, no como carruseles parciales. La web prioriza la galería completa con más fotos y mantiene el selector de fuentes. No descargar fotos ni realizar comprobaciones masivas de CDN; la web gestiona fallos de carga y permite abrir el portal. Si un CDN cambia o retira enlaces, verificar de nuevo la galería en la ficha original.

### Referencias para las inmobiliarias locales

Consultar únicamente el documento público de la ficha individual (HTML o interfaz normal), sin pedir una API ni acceder a sus fotos desde los procesos de discovery. Las siguientes estructuras fueron observadas en los anuncios actuales; si cambian, revisar la ficha en lugar de extrapolar:

| Fuente | Galería observada | Miniaturas o portada |
| --- | --- | --- |
| RuralHogar | Imágenes del carrusel de ampliación `#owl-demo`. Excluir las tarjetas de otros inmuebles. | Versiones reducidas realmente presentes en los fondos de la galería principal. |
| Pisos y Casas | Enlaces de imágenes de `#ts-gallery .gallery`. Incluir portada del propio inmueble, deduplicada. | URL `data-src` de la miniatura dentro de cada enlace; portada destacada. |
| CNI Calatayud | Elementos de foto de `#lightSlider`, atributo `data-src`. Excluir tours 360° y otras propiedades. | Atributo `data-thumb` del mismo elemento. |
| Campo Borja | Enlaces `itemprop=contentUrl` dentro de la galería de fotos; añadir la portada de la ficha si falta. | Portada reducida observada; otras imágenes sin miniatura separada. |
| Fotocasa | Lista multimedia de la ficha individual (datos públicos de la página), solo elementos de tipo imagen. | Versiones de vista previas observadas en la página, cuando existan. |
| Habitaclia | Acceso 403 en esta revisión; no se eludió. | No usar rutas deducidas de Fotocasa como si fueran propias de Habitaclia. |

## Experiencia y rendimiento

- Vista visual por defecto: una imagen por tarjeta, solo cuando se aproxima al área visible. Flechas y gesto horizontal; botón para abrir el visor. El interruptor de modo visual permite un listado compacto, sin petición de imágenes.
- Visor a pantalla completa con conservación de la posición, navegación por fotos e inmuebles de la selección, zoom, teclado y selector de fuente si existen varios anuncios. Solo se solicita la imagen actual y hasta siete miniaturas que hayan sido realmente observadas; si no existen, aparecen números navegables. Al cambiar de foto se conservan las miniaturas que siguen dentro de la ventana visible.
- La ficha de detalle y la comparación reutilizan el mismo componente; el mapa ofrece un acceso compacto sin cargar las fotos por adelantado. Cada galería mantiene un enlace al anuncio original y un estado de error local recuperable.
- El catálogo agrega metadatos/URL, no fotos. No se precarga el carrusel ni se genera un archivo de imagen. El navegador controla su caché, según el servidor remoto.

## Cobertura inicial y ampliación

Revisión de galerías realizada el 24-12-2026 UTC: 19 de 20 inmuebles tienen al menos una galería enlazada, 20 galerías autorizadas (12 Fotocasa, 8 Idealista), 616 URLs de imágenes en total. PC-002 tiene dos galerías autorizadas. Tras la confirmación de autorización de Pisos.com, se incorporó la galería completa de PC-011 (20 fotos, con URL de miniatura observada y etiqueta del portal). La cobertura asciende a 20 de 20 inmuebles, 21 galerías y 636 imágenes enlazadas; revisión el 24-12-2026 UTC. Las fuentes secundarias de Habitaclia conservan enlace externo cuando están registradas; las mismas propiedades ya tienen galería de Fotocasa. Son recuentos de elementos observados, no garantías de carga permanente en GitHub Pages.

### Ampliación del 25-12-2026

28 de 28 inmuebles con galería disponible en el catálogo, 29 galerías enlazadas, 877 URLs de imagen. Las ocho nuevas fichas incorporan 241 fotos: PC-021 (52), PC-022 (19), PC-023 (19), PC-024 (54), PC-025 (11), PC-026 (20), PC-027 (14) y PC-028 (52). En Borobia, la referencia de agencia OL-03307-AM confirma que el anuncio de Fotocasa 186560628 corresponde a la ficha Habitaclia ya registrada. Se utiliza Fotocasa para mostrar las fotos y abrir el anuncio, manteniendo Habitaclia como fuente histórica.

Las ocho fuentes Habitaclia respondieron HTTP 403 (siete secundarias y Borobia); se marcó su galería como `unverified`, sin eliminar recuentos previamente observados ni inventar enlaces. Todas esas propiedades disponen de galería alternativa. Los enlaces son los observados en la ficha; no se ha descargado contenido de imágenes para comprobarlos individualmente.

### Revisión del 29-12-2026

El listado publicado tenía 45 inmuebles, de los que 40 mostraban una portada que cargaba correctamente en el navegador; PC-040 a PC-044 (altas del 28-12) carecían de enlaces directos, no era un fallo general del CDN. Se recupera una portada por ficha desde los enlaces públicos de las páginas indexadas de Idealista, cotejando el ID del anuncio. Los anuncios indican respectivamente 18, 34, 16, 33 y 2 elementos; las restantes URLs no quedaron expuestas y no se dedujeron del CDN. En PC-044 las dos variantes de la portada corresponden a la misma foto. Las cinco galerías quedan parciales; la interfaz distingue las imágenes enlazadas del total anunciado y conserva el acceso al portal. Si el acceso directo a la ficha vuelve a estar disponible, completar las galerías con los pasos anteriores.

El build informa también de las galerías enlazadas parcialmente (no solo de las totalmente pendientes). Si falla una URL en el navegador se prueba, una sola vez, la otra versión observada de esa misma foto cuando existe. Las miniaturas de la tira no solicitan originales.


### Galerías completas recuperadas el 29-12-2026

La navegación por la interfaz pública de Idealista permitió recuperar los 103 enlaces de las cinco altas pendientes: PC-040 (18), PC-041 (34), PC-042 (16), PC-043 (33) y PC-044 (2). En la revisión del catálogo también se detectó PC-038 (Fuendejalón), cuya fuente principal tenía una sola foto y cuya fuente Idealista carecía de total verificado: se recuperan las 38 fotos de Idealista, preservando las fuentes alternativas. No se descargan ni almacenan imágenes. Se conservan las versiones de portada observadas como miniatura o alternativa.

El catálogo completo queda con 45 de 45 inmuebles con al menos una galería autorizada cuyo total coincide con los enlaces. El build y las pruebas de CI impiden volver a publicar altas incompletas; se prioriza la galería completa de mayor tamaño en todas las vistas. La disponibilidad futura de un enlace externo sigue dependiendo del portal.
