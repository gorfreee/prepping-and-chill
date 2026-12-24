# Ranking v1 (propuesta)

El ranking compara **potencial documentado**, no probabilidad de compra ni valoración inmobiliaria. Los pesos/umbrales se versionan en [data/policy.json](../data/policy.json) y el cálculo reproducible vive en [scripts/build.py](../scripts/build.py). Los pesos suman 100.

| Factor | Peso | Puntuación relativa |
|---|---:|---|
| Precio anunciado | 20 | Hasta 130k: 1; entre 130k y 200k: descenso lineal de 1 a 0,25; mayor: 0. No premia indefinidamente lo barato. |
| Viaje a Madrid | 15 | Hasta 180 min: 1; hasta 240: 0,5; más: 0. |
| Terreno anunciado | 15 | 1.500–5.000: 1; 500–1.499: 0,6; mayor de 5.000: 0,85; menos de 500: 0,2. No confundir superficie total con cultivable. |
| Vivienda | 15 | Habitable anunciada: 1; reforma menor: 0,8; reforma no cuantificada: 0,4; mayor: 0,1; caseta recreativa/solar: 0. |
| Agua | 15 | Fiable y legal comprobada: 1; pozo/manantial anunciado: 0,65; red anunciada: 0,55; riego anunciado: 0,35; ninguna: 0. |
| Entorno | 10 | Afueras: 1; aislada: 0,65; centro de pueblo: 0,5. |
| Energía | 5 | Red + solar: 1; solar: 0,85; red: 0,65; preinstalación: 0,3; ninguna: 0. |
| Clima | 5 | Favorable con datos: 1; compromisos moderados: 0,5; extremo: 0. |

**Desconocido no es cero real:** el intervalo se muestra como puntos documentados (mínimo conservador) hasta máximo potencial si todos los factores pendientes fueran óptimos; cobertura = peso de factores conocidos. No comparar sin mirar cobertura y fuentes. Las afirmaciones publicitarias cuentan provisionalmente, se distinguen de comprobaciones independientes y no dan garantías. Se ordena primero por estado de evaluación (sin bloqueo conocido / alertas / descarte), después por mínimo, cobertura y precio.

**Puertas de decisión:** precio anunciado por encima de 200.000 €, viaje documentado por encima de 4h, uso residencial documentalmente incompatible o riesgo inaceptable -> descarte. Caseta de recreo, solar, reforma grave, falta de agua fiable, legalidad o riesgo desconocidos, coste total no confirmado, acceso no verificado -> pendiente (alertas específicas, sin aprobación). No existe compra recomendada solo por score; incluso un buen candidato debe pasar due diligence. Disponibilidad de anuncio separada de estado del proyecto.
