# Fotografías de anuncios

La web muestra únicamente enlaces HTTPS directos a imágenes de los anuncios, con la autorización comunicada por el propietario del proyecto. No se usa ninguna API inmobiliaria, proxy, copia local, almacenamiento de imágenes ni archivo binario en Git. La petición sale del navegador hacia el CDN del portal; los enlaces pueden caducar o dejar de funcionar sin que cambie nuestro catálogo.

## Alcance autorizado

El 25-12-2026 el propietario confirmó que Idealista, Fotocasa y Pisos.com le habían dado permiso para enlazar directamente sus fotos. Esta autorización comunicada no es una verificación independiente ni se extiende automáticamente a otros portales. Para cualquier otra fuente, conservar el enlace a la ficha hasta contar con autorización específica.

## Actualización durante discovery

1. Abrir la ficha individual y comprobar que la galería corresponde al inmueble y a su fuente en `sources`. Consultar las imágenes mediante la interfaz pública permitida del portal, sin eludir controles ni realizar scraping prohibido.
2. Registrar en `photo_galleries` una entrada por fuente de anuncio: `source` (ID local en `sources`), `checked_at` (fecha UTC de revisión), `status`, `count` (total observado o null), `count_kind` (`photos` para fotos, `items` si la galería mezcla fotos y planos), `images`, y, cuando corresponda, `authorization`.
3. Para `embedded`, guardar solamente URLs directas realmente observadas, en orden de galería, sin duplicados. Añadir `thumbnail` solamente si se ha observado una URL de miniatura correspondiente. No fabricar rutas modificando identificadores o parámetros de un CDN. `label` es opcional, solo si está documentado. `count` puede superar las imágenes enlazadas si la cobertura es parcial.
4. Si el portal no está autorizado, usar `external` y una lista de imágenes vacía. Si no se logra verificar la galería, usar `unverified` en la nueva fuente, o conservar los últimos enlaces válidos de una fuente autorizada ya registrada, sin dar falsas fechas de revisión. No sobreescribir imágenes por un fallo temporal. Si una fuente pierde autorización o hay evidencia de retirada, dejar únicamente el enlace al anuncio y retirar las URLs de la versión publicada.
5. Validar build y tests. No descargar las fotos ni comprobar todas por petición masiva; la web gestiona fallos de carga y permite abrir el portal.

## Experiencia y rendimiento

- Vista visual por defecto: una imagen por tarjeta, solo cuando se aproxima al área visible. Flechas y gesto horizontal; botón para abrir el visor. El interruptor de modo visual permite un listado compacto, sin petición de imágenes.
- Visor a pantalla completa con conservación de la posición, navegación por fotos e inmuebles de la selección, zoom, teclado y selector de fuente si existen varios anuncios. Solo se solicita la imagen actual y hasta siete miniaturas que hayan sido realmente observadas; si no existen, aparecen números navegables.
- La ficha de detalle y la comparación reutilizan el mismo componente; el mapa ofrece un acceso compacto sin cargar las fotos por adelantado. Cada galería mantiene un enlace al anuncio original y un estado de error local recuperable.
- El catálogo agrega metadatos/URL, no fotos. No se precarga el carrusel ni se genera un archivo de imagen. El navegador controla su caché, según el servidor remoto.

## Cobertura inicial y ampliación

Revisión de galerías realizada el 24-12-2026 UTC: 19 de 20 inmuebles tienen al menos una galería enlazada, 20 galerías autorizadas (12 Fotocasa, 8 Idealista), 616 URLs de imágenes en total. PC-002 tiene dos galerías autorizadas. Tras la confirmación de autorización de Pisos.com, se incorporó la galería completa de PC-011 (20 fotos, con URL de miniatura observada y etiqueta del portal). La cobertura asciende a 20 de 20 inmuebles, 21 galerías y 636 imágenes enlazadas; revisión el 24-12-2026 UTC. Las fuentes secundarias de Habitaclia conservan enlace externo cuando están registradas; las mismas propiedades ya tienen galería de Fotocasa. Son recuentos de elementos observados, no garantías de carga permanente en GitHub Pages.
