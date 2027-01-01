# Energía y confort térmico

## Alternativas

| Sistema | Ventajas | Limitaciones | Encaje |
|---|---|---|---|
| Red sin solar | Sencillo, estable, sin gran inversión | Sin respaldo cuando cae la red; término fijo | Base si disponible |
| Solar conectada sin batería | Reduce compras durante horas solares; compensación si procede | Inversor normalmente se desconecta en apagón; baja coincidencia si casa vacía | Medio |
| Híbrido con batería y salida de respaldo | Alimentar cargas críticas con corte, almacenar excedentes | Verificar conmutación, potencia, capacidad útil, arranque y mantenimiento | Alto si se diseña para ausencias |
| Sistema aislado | Funciona sin red | Dimensionamiento invernal exigente, sobredimensionamiento, posibles pérdidas de servicio y respaldo | Solo si red inviable o motivo claro |
| UPS/estación portátil | Respaldo simple para router o portátil | Potencia y capacidad limitadas; no garantiza alimentar bomba o frigorífico | Complemento |

No confundir batería, inversor híbrido y capacidad real de isla: pedir demostración del funcionamiento con corte, arranque de motores, circuitos esenciales y reconexión. Un electricista habilitado debe diseñar protecciones y conmutación que impida energizar la red durante cortes. No improvisar conexiones.

## Dimensionar cargas

1. Medir consumos reales (kWh/día) en ocupación y ausencia. Hacer lista de frigorífico, router, bombas, iluminación, calefacción, cocina, herramientas y carga.
2. Separar carga crítica diaria de consumos opcionales. Potencia máxima y picos de arranque (kW) no son energía (kWh).
3. Estimar generación por mes, sombras, orientación y pérdidas con [PVGIS](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-5-tools/grid-connected-pv_en). No dimensionar aislada solo con la media anual: [PVGIS aislado](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-5-tools/grid-pv-systems_en) simula estado de batería.
4. Dimensionar capacidad nominal = demanda crítica × días / (fracción utilizable × rendimiento). Verifica autonomía sin sol, picos y umbrales de fabricante. [Calculadora](calculadoras.md).

Ejemplo no prescriptivo: 2 kWh diarios críticos durante 2 días, 80% de descarga y 90% de rendimiento requieren unos 5,56 kWh nominales, antes de margen por temperatura y degradación.

## Calor, frío y cocina

- Primero cubierta, aislamiento, ventanas, humedad y ventilación: reducen demanda y evitan congelación.
- Comparar bomba de calor, radiadores existentes, estufa certificada o caldera, según aislamiento, clima y disponibilidad. La biomasa requiere almacenamiento seco, mantenimiento, chimenea y supervisión. No dejar sistemas de combustión improvisados.
- Termostato y alarma de congelación; valorar vaciado profesional de circuitos cuando no se usa la casa.
- Detectores de humo y CO; nunca usar generadores, barbacoas ni equipos de combustión no aptos en interior o garaje; generador exterior alejado de puertas/ventanas según instrucciones, e instalación profesional si se conecta a la casa.

## Costes y mantenimiento

Una instalación de 5 kWp conectada a red ronda 5.000–8.000 € y con batería puede rondar 8.000–15.000 € (rangos comerciales 2026, no presupuesto). UPS/portátil, protecciones, actualización del cuadro o estructura se presupuestan aparte si no se incluyen. Comparar garantía, capacidad útil, ciclos, disponibilidad de recambios, sustitución de inversor y baterías, seguro y limpieza. No prometer amortización sin datos de consumo.

### Actualización regulatoria y de costes (01/01/2027)

- Los peajes de acceso para 2027 han sido fijados por la [CNMC (BOE)](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27471) y los cargos por [orden ministerial (BOE)](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27419). La CNMC estima una bajada media del 2,7% de los peajes domésticos, no de la factura total ([nota de 29/12/2026](https://www.cnmc.es/prensa/peajes-electricos-20261229)). Para una casa de ocupación intermitente, separar término de potencia, energía, cargos, impuestos y otros costes de contrato. No extrapolar la variación a una tarifa concreta.
- Ha terminado el plazo de inversión para la deducción de autoconsumo 2026. La rehabilitación energética del edificio (IRPF 60%, si cumple requisitos) sigue siendo candidata hasta 31/12/2027. Investigar CAE ordinario; el factor extraordinario para bombas de calor exige vivienda habitual en unifamiliar y no se debe presupuestar. Véase [ayudas](../compra/ayudas.md).
- No hay una nueva referencia oficial comparable de coste instalado de fotovoltaica o baterías que justifique sustituir los rangos comerciales 2026; confirmar instalación, IVA y permisos con presupuestos locales.

Fuentes: [IDAE guía autoconsumo](https://www.idae.es/guia-profesional-de-tramitacion-del-autoconsumo), [RD 244/2019](https://www.boe.es/eli/es/rd/2019/04/05/244/con), [costes Plenitude](https://eniplenitude.es/blog/autoconsumo/precio-instalacion-placas-solares-cuanto-cuesta/), [referencia Heliá](https://goheliasolar.com/actualidad/precio-placas-solares-2026/), [Ready.gov apagones](https://www.ready.gov/power-outages). [Ayudas](../compra/ayudas.md).
