# 📊 Dashboard de Ventas Retail Perú — Python + SQL + Power BI

Proyecto de analítica de punta a punta que abarca desde la generación de los datos y su control de calidad hasta el modelado dimensional y un dashboard ejecutivo, simulando la operación de un retailer peruano entre enero de 2024 y junio de 2026, con cerca de 15,800 transacciones y S/ 22.1 millones en ventas.

> 🎯 **Lo que este proyecto demuestra:** limpieza y validación de datos con Python y pandas bajo un enfoque de aseguramiento de calidad, así como modelado dimensional con SQL analítico y diseño de dashboards ejecutivos en Power BI mediante medidas DAX.

![Dashboard completo](docs/capturas/01-dashboard.png)

| KPIs y tendencia | Modelo de datos | Control de calidad |
|---|---|---|
| ![KPIs](docs/capturas/02-kpis-tendencia.png) | ![Modelo](docs/capturas/03-modelo.png) | ![Calidad](docs/capturas/04-calidad.png) |

📥 **[Descargar el dashboard (.pbix)](powerbi/dashboard_ventas_retail.pbix)** para explorarlo en Power BI Desktop.

## 🧩 El problema (escenario)

Un retailer con presencia en diez regiones y tres canales de venta administra sus transacciones en archivos dispersos que acumulan duplicados, vendedores sin registrar y errores de digitación, de modo que la gerencia carece de visibilidad confiable sobre las ventas, los márgenes y la estacionalidad al momento de planificar sus compras y campañas.

## ⚙️ La solución

| Etapa | Herramienta | Archivo |
|---|---|---|
| 1. Datos crudos simulados con la estacionalidad peruana (gratificaciones de julio y diciembre, Cyber Days y Día de la Madre) | Python | [`scripts/generar_datos.py`](scripts/generar_datos.py) |
| 2. **Control de calidad y limpieza**: duplicados, nulos, reglas de negocio y consistencia geográfica, con su reporte de auditoría | Python (pandas) | [`scripts/limpieza_y_calidad.py`](scripts/limpieza_y_calidad.py) |
| 3. Modelo dimensional en esquema estrella junto a las consultas de negocio (variación anual, márgenes, ranking de productos, ticket promedio y devoluciones) | SQL | [`sql/modelo_y_consultas.sql`](sql/modelo_y_consultas.sql) |
| 4. Dashboard ejecutivo con KPIs, tendencia contra el año anterior, regiones, canales y Top 10 de productos | Power BI + DAX | [`powerbi/GUIA-CONSTRUCCION.md`](powerbi/GUIA-CONSTRUCCION.md) |

### 🔍 Resultado del control de calidad ([reporte completo](docs/reporte_calidad.txt))

```
Filas recibidas: 16,090
[1] Duplicados exactos eliminados: 234
[2] Vendedor vacio imputado a 'Sin asignar': 160
[3] Precios no positivos corregidos: 8
Filas finales: 15,856 | Venta neta: S/ 22,108,374.85 | Margen: 26.9%
```

## 🚀 Cómo reproducirlo

```bash
# 1. Generar los datos crudos
python scripts/generar_datos.py

# 2. Ejecutar la limpieza junto al reporte de calidad
python scripts/limpieza_y_calidad.py

# 3. Abrir Power BI Desktop e importar data/ventas_retail_peru.csv
#    siguiendo powerbi/GUIA-CONSTRUCCION.md (medidas DAX incluidas)
```

Requisitos: Python 3.10 o superior con `pandas`, además de Power BI Desktop, que es gratuito.

## 📈 Hallazgos del análisis

- La estacionalidad es marcada, ya que julio (+35 %) y diciembre (+60 %) concentran el efecto de las gratificaciones, mientras que noviembre suma el impulso de los Cyber Days.
- El canal web crece de manera sostenida hasta pasar del 35 % al 46 % del mix, aunque el ticket promedio más alto se mantiene en la tienda física.
- Tecnología lidera la venta aunque con el margen más ajustado, mientras que Muebles y Oficina presentan el mejor margen porcentual.
- Los descuentos del 20 % comprimen el margen en cerca de ocho puntos, lo cual constituye un insumo directo para la política de precios.

## 👤 Autor

**Wilmer Jelko Lazaro Guerra** — Analista de Datos y QA con 7 años de experiencia en TI para los sectores de seguros, banca y telecomunicaciones, además de un MBA en Business Intelligence y Big Data.

📧 wilmer.lazaro.g@uni.pe · [LinkedIn](https://www.linkedin.com/) · Lima, Perú

---

*Los datos son íntegramente sintéticos y fueron generados con fines de portafolio, por lo cual no contienen información real de clientes ni de empresas.*

## 🇬🇧 English summary

End-to-end analytics project covering synthetic Peruvian retail data generation with Python, a data-quality pipeline that handles duplicates, nulls and business rules while producing an audit report, star-schema modeling with analytical SQL, and an executive Power BI dashboard built with DAX measures — all showcasing one core principle: dashboards must stand on complete, validated data.
