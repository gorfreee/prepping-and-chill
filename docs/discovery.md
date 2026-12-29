# Discovery: búsqueda y seguimiento de inmuebles

## Iteración

1. Leer [visión](vision.md), [requisitos](requirements.md), [zonas](areas.md), [ranking](scoring.md), [modelo de datos](data-model.md) y el catálogo actual. El criterio es encontrar casa con terreno, no simplemente anuncios baratos.
2. Buscar por zona prioritaria. Portales: Idealista, Fotocasa, Habitaclia, Pisos.com, Milanuncios, inmobiliarias locales y páginas de anuncios públicas compatibles con sus normas. Alternar zonas/portales, indicando los que no han podido consultarse. Consultas sugeridas: “casa independiente parcela”, “huerta vivienda”, “casa terreno afueras”, “finca con casa pozo”, “chalet parcela”.
3. Abrir la ficha directa, revisar texto y características, verificar los datos básicos y registrar URL individual, ID, fecha, método (ficha individual abierta mediante web, índice, etc.). No reproducir descripciones extensas ni descargar fotos. Actualizar los enlaces de las galerías autorizadas según [docs/photos.md](photos.md), sin API ni copias. Es obligatorio completar al menos una galería autorizada con todas las fotos y el total observado del anuncio antes de añadir o publicar un candidato. Si no se consigue, registrar la oportunidad pendiente en el informe de búsqueda y buscar una fuente alternativa verificada; nunca reducir el total a la portada. No afirmar que está a la venta si solo se halló un resultado indexado.
4. Deduplicar por portal/ID y comparar anuncios cruzados con municipio, superficies, precio, características. Un inmueble físico = un JSON. No asumir identidad de dos fincas similares.
5. Registrar la ubicación de precisión municipio/zona, nunca fingir precisión parcelaria. Citar fuente de coordenadas (PARES/IGN o cartografía fiable). Si no es posible, ubicación sin marcador.
6. Enriquecer hechos con evidencia: superficie utilizable, agua/suministros, condición, duración de viaje hasta Madrid, servicios, régimen urbanístico, riesgos, orientación. No usar distancia en línea recta como viaje. Si solo existe dato del anunciante se mantiene como afirmación, no verificación.
7. Revalidar candidatos anteriores: precio, URL y disponibilidad, conservar el histórico. Si página no accesible, estado no comprobable; retirado solo cuando hay evidencia explícita. Si hay un cambio importante en fuentes diferentes, documentar contradicción, no sobrescribir a ciegas.
8. Mantener incluso excepciones justificadas o descartados pertinentes para evitar redescubrimiento; no añadir cientos de casas sin terreno. Registrar notas de rechazo en cada fichero cuando proceda.
9. Registrar resumen de la sesión en data/search-runs/ (fecha, fuentes, cobertura, limitaciones, altas/variaciones, próximos pasos). Ejecutar validación/tests y publicar un commit directo en main según [AGENTS.md](../AGENTS.md).

## División entre agentes

Un agente puede especializarse en cada zona o portal. Cada uno debe partir del main actualizado y revisar el catálogo y las sesiones recientes para evitar trabajo repetido. No tocar archivos ajenos salvo corrección específica. Un commit directo en main por tanda, coordinando las altas y referencias con los cambios concurrentes; actualizar main y volver a validar antes de publicar. No modificar los pesos ni archivos derivados. Se recomienda una revisión semanal inicial; reducir/ampliar según volumen.

Un agente de revisión puede validar fuentes y deduplicación, enriquecer incertidumbres y comprobar el diff. No confirmar documentalmente lo que solo dice el anuncio. No contactar con anunciantes sin autorización.

## Rotación territorial

Revisar el historial por provincia y comarca antes de elegir portales. En cada iteración cubrir un tramo prioritario y rotar una zona menos explorada, empezando por las que lleven más tiempo sin revisarse. Incluir las tres prioridades de [zonas](areas.md) a lo largo de la rotación. Anotar en la sesión las comarcas consultadas, las que quedaron pendientes, las limitaciones y la siguiente zona propuesta. Medir los accesos por carretera cuando haya evidencia y distinguir la autovía concreta.

Si el propietario aporta una selección exportada desde el mapa, incluir esos núcleos en la siguiente búsqueda. Los favoritos privados del navegador no están en el repositorio. Registrar solo núcleos públicos, nunca coordenadas de marcas personales.
