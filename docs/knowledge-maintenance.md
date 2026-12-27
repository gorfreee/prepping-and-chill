# Mantenimiento de las guías

La fuente única de contenido es `docs/`. El build convierte Markdown a HTML, incluida navegación e índice. No editar HTML generado ni duplicar artículos en el código de la web. Los datos sujetos a cambios viven en `data/knowledge/`: tipos ITP, registro de ayudas y mejoras con costes.

## Revisión mensual

- Leer el registro de ayudas y verificar fuentes directas, BOE, boletines autonómicos, BDNS, IDAE y AEAT. Las ayudas de vivienda, energía y despoblación se evalúan para una segunda residencia de uso propio; no publicar datos personales.
- Confirmar convocatoria, BDNS, apertura/cierre, territorio, destinatarios, uso exigido, titularidad, requisitos, cuantía, compatibilidad y plazo de obra/pago. Diferenciar norma marco de convocatoria efectiva. Si no se acredita apertura, usar estado sin verificar, no abierto.
- Registrar fecha de revisión real; no avanzar fecha global por una consulta parcial. Mantener fecha de ejercicio fiscal y bandas, actualizar a partir de texto oficial vigente. Nunca usar tipo reducido de primera vivienda para la calculadora general.
- Las hipótesis de coste no son precios de mercado. Al sustituirlas registrar fuente, fecha, alcance y si incluye IVA, instalación y permisos.
- Revisar enlaces internos y ejecutar pruebas de build y navegador. Publicar directamente en main según AGENTS.md. Si no hay cambio relevante, no crear commit vacío.

La integración de datos de guías con las fichas y el mapa se mantiene fuera de alcance hasta que se decida implementarla.
