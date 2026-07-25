# Guía de construcción del dashboard en Power BI Desktop

> Tiempo estimado: 2–3 horas la primera vez. Resultado: 1 página profesional lista para capturas de portfolio.
> Power BI Desktop es gratis: instálalo desde Microsoft Store ("Power BI Desktop").

---

## Paso 1 — Importar los datos

1. **Obtener datos → Texto o CSV** → `data\ventas_retail_peru.csv` → **Transformar datos** (se abre Power Query).
2. Verifica tipos: `Fecha` = Fecha · `Cantidad` = Número entero · `PrecioUnitario`, `Descuento`, `VentaBruta`, `MontoDescuento`, `VentaNeta`, `CostoTotal`, `Margen` = Número decimal.
3. **Cerrar y aplicar.**

## Paso 2 — Tabla calendario (buena práctica de modelado)

Pestaña **Modelado → Nueva tabla**:

```dax
Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2026, 6, 30 ) ),
    "Anio", YEAR ( [Date] ),
    "MesNum", MONTH ( [Date] ),
    "Mes", FORMAT ( [Date], "mmm", "es-PE" ),
    "AnioMes", FORMAT ( [Date], "yyyy-MM" ),
    "Trimestre", "T" & FORMAT ( [Date], "q" )
)
```

- Marca `Calendario` como **tabla de fechas** (Herramientas de tabla → Marcar como tabla de fechas → columna `Date`).
- En la vista **Modelo**, relaciona `Calendario[Date]` (1) → `ventas_retail_peru[Fecha]` (*).
- En `Calendario`, ordena la columna `Mes` por `MesNum` (Columna → Ordenar por columna).

## Paso 3 — Medidas DAX (crea una carpeta "Medidas": Inicio → Especificar datos → tabla vacía llamada `_Medidas`)

```dax
Ventas = SUM ( ventas_retail_peru[VentaNeta] )
```
```dax
Costo = SUM ( ventas_retail_peru[CostoTotal] )
```
```dax
Margen S/ = SUM ( ventas_retail_peru[Margen] )
```
```dax
Margen % = DIVIDE ( [Margen S/], [Ventas] )
```
```dax
Pedidos = DISTINCTCOUNT ( ventas_retail_peru[IdPedido] )
```
```dax
Ticket Promedio = DIVIDE ( [Ventas], [Pedidos] )
```
```dax
Unidades = SUM ( ventas_retail_peru[Cantidad] )
```
```dax
Ventas Año Anterior =
CALCULATE ( [Ventas], DATEADD ( Calendario[Date], -1, YEAR ) )
```
```dax
Var % vs Año Anterior =
DIVIDE ( [Ventas] - [Ventas Año Anterior], [Ventas Año Anterior] )
```
```dax
% Devolucion =
DIVIDE (
    CALCULATE ( COUNTROWS ( ventas_retail_peru ), ventas_retail_peru[Devuelto] = "Si" ),
    COUNTROWS ( ventas_retail_peru )
)
```

**Formato:** `Ventas`, `Costo`, `Margen S/`, `Ticket Promedio` → moneda `S/ #,##0` (Formato → Moneda → Sol). `Margen %`, `Var %`, `% Devolucion` → porcentaje con 1 decimal.

## Paso 4 — Diseño de la página (layout de una sola vista)

**Título:** "Ventas Retail Perú — Dashboard Comercial" (Segoe UI Semibold 20, alineado a la izquierda).

| Zona | Visual |
|---|---|
| Fila superior (4 tarjetas) | `Ventas` · `Margen %` · `Pedidos` · `Ticket Promedio` (usa "Tarjeta (nueva)") |
| Centro-izquierda (ancho) | **Gráfico de líneas**: Eje = `Calendario[AnioMes]`, Valores = `Ventas` y `Ventas Año Anterior` |
| Centro-derecha | **Barras horizontales**: Eje = `Region`, Valores = `Ventas`, ordenado descendente |
| Inferior-izquierda | **Anillo**: Leyenda = `Canal`, Valores = `Ventas` |
| Inferior-centro | **Barras apiladas**: Eje = `Categoria`, Valores = `Margen S/` con `Margen %` en información sobre herramientas |
| Inferior-derecha | **Tabla Top 10**: `Producto`, `Ventas`, `Margen %` → Filtro del visual: Top N = 10 por `Ventas` |
| Lateral izquierdo (franja) | **Segmentadores**: Año, Región, Canal, Categoría (estilo lista desplegable) |

**Colores (tema incluido):** pestaña **Ver** de la cinta → grupo **Temas** → flecha del desplegable (˅) → **Buscar temas…** → `powerbi\tema_retail.json`. (En versiones antiguas era Archivo → Importar → Tema del informe.)

## Paso 5 — Detalles que hacen que se vea profesional

- Quita ejes Y donde el número ya está en la etiqueta (menos tinta = más claro).
- Etiquetas de datos solo en la línea de `Ventas` (no en la de año anterior).
- Tarjetas: sin categoría de datos, número grande (unidades: millones con 1 decimal).
- Fondo de página: blanco #FFFFFF; fondos de visual: #F8F9FA con esquinas redondeadas 8px.
- Alineación: usa Ver → Mostrar cuadrícula + Ajustar a la cuadrícula.
- Pie de página: "Elaborado por Wilmer Lazaro · Datos sintéticos generados con Python · Jul 2026".

## Paso 6 — Capturas para el portfolio

1. Vista completa de la página (F11 para pantalla completa antes de capturar).
2. Acercamiento a la fila de KPIs + gráfico de líneas.
3. Vista del **modelo** (muestra la relación calendario-ventas: los clientes técnicos lo valoran).
4. Captura del `docs\reporte_calidad.txt` — tu diferenciador: "valido la calidad de los datos antes de graficar".

Guárdalas en `docs\capturas\` para que el README las muestre en la portada del repositorio.

## Paso 7 — Guardar

- Guarda como `powerbi\dashboard_ventas_retail.pbix`, ya que el archivo forma parte del repositorio con el fin de que cualquier persona pueda abrirlo y explorarlo en Power BI Desktop.
