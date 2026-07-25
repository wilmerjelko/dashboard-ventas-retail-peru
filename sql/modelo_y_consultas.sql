-- ============================================================
-- Modelo dimensional (esquema estrella) y consultas de negocio
-- Proyecto: Dashboard de Ventas Retail Peru
-- Motor de referencia: SQL estandar (probado en SQLite/MySQL;
-- notas para Oracle donde cambia la sintaxis)
-- ============================================================

-- ---------- DDL: esquema estrella ----------

CREATE TABLE DimFecha (
    IdFecha        INTEGER PRIMARY KEY,      -- AAAAMMDD
    Fecha          DATE NOT NULL,
    Anio           INTEGER NOT NULL,
    Mes            INTEGER NOT NULL,
    NombreMes      VARCHAR(15) NOT NULL,
    Trimestre      VARCHAR(2)  NOT NULL,
    EsCampania     CHAR(2) DEFAULT 'No'      -- Si: jul, nov, dic
);

CREATE TABLE DimProducto (
    IdProducto     INTEGER PRIMARY KEY,
    Producto       VARCHAR(60) NOT NULL,
    Subcategoria   VARCHAR(30) NOT NULL,
    Categoria      VARCHAR(20) NOT NULL
);

CREATE TABLE DimCliente (
    IdCliente      VARCHAR(6) PRIMARY KEY,
    TipoCliente    VARCHAR(10) NOT NULL      -- Persona | Empresa
);

CREATE TABLE DimGeografia (
    IdGeografia    INTEGER PRIMARY KEY,
    Region         VARCHAR(20) NOT NULL,
    Ciudad         VARCHAR(20) NOT NULL
);

CREATE TABLE DimCanal (
    IdCanal        INTEGER PRIMARY KEY,
    Canal          VARCHAR(15) NOT NULL      -- Tienda fisica | Web | Marketplace
);

CREATE TABLE FactVentas (
    IdVenta        INTEGER PRIMARY KEY,
    IdPedido       VARCHAR(10) NOT NULL,
    IdFecha        INTEGER NOT NULL REFERENCES DimFecha(IdFecha),
    IdProducto     INTEGER NOT NULL REFERENCES DimProducto(IdProducto),
    IdCliente      VARCHAR(6) NOT NULL REFERENCES DimCliente(IdCliente),
    IdGeografia    INTEGER NOT NULL REFERENCES DimGeografia(IdGeografia),
    IdCanal        INTEGER NOT NULL REFERENCES DimCanal(IdCanal),
    Vendedor       VARCHAR(30),
    Cantidad       INTEGER NOT NULL CHECK (Cantidad > 0),
    PrecioUnitario DECIMAL(10,2) NOT NULL CHECK (PrecioUnitario > 0),
    Descuento      DECIMAL(4,2) DEFAULT 0,
    VentaNeta      DECIMAL(12,2) NOT NULL,
    CostoTotal     DECIMAL(12,2) NOT NULL,
    Margen         DECIMAL(12,2) NOT NULL,
    Devuelto       CHAR(2) DEFAULT 'No'
);

CREATE INDEX ix_fact_fecha    ON FactVentas (IdFecha);
CREATE INDEX ix_fact_producto ON FactVentas (IdProducto);

-- ---------- Consultas de negocio ----------

-- 1) Venta neta y margen por mes, con variacion vs mismo mes del anio anterior
WITH ventas_mes AS (
    SELECT f.Anio, f.Mes, SUM(v.VentaNeta) AS VentaNeta, SUM(v.Margen) AS Margen
    FROM FactVentas v
    JOIN DimFecha f ON f.IdFecha = v.IdFecha
    GROUP BY f.Anio, f.Mes
)
SELECT a.Anio, a.Mes, a.VentaNeta, a.Margen,
       ROUND(100.0 * (a.VentaNeta - p.VentaNeta) / p.VentaNeta, 1) AS VarVentaYoY_pct
FROM ventas_mes a
LEFT JOIN ventas_mes p ON p.Anio = a.Anio - 1 AND p.Mes = a.Mes
ORDER BY a.Anio, a.Mes;

-- 2) Margen porcentual por categoria (rentabilidad real por linea)
SELECT p.Categoria,
       SUM(v.VentaNeta)                             AS VentaNeta,
       SUM(v.Margen)                                AS Margen,
       ROUND(100.0 * SUM(v.Margen) / SUM(v.VentaNeta), 1) AS MargenPct
FROM FactVentas v
JOIN DimProducto p ON p.IdProducto = v.IdProducto
GROUP BY p.Categoria
ORDER BY MargenPct DESC;

-- 3) Top 10 productos por venta neta (con participacion acumulada)
SELECT p.Producto,
       SUM(v.VentaNeta) AS VentaNeta,
       ROUND(100.0 * SUM(v.VentaNeta) / SUM(SUM(v.VentaNeta)) OVER (), 1) AS Participacion_pct
FROM FactVentas v
JOIN DimProducto p ON p.IdProducto = v.IdProducto
GROUP BY p.Producto
ORDER BY VentaNeta DESC
LIMIT 10;            -- Oracle: FETCH FIRST 10 ROWS ONLY

-- 4) Ticket promedio por canal (venta neta / pedidos distintos)
SELECT c.Canal,
       COUNT(DISTINCT v.IdPedido)                       AS Pedidos,
       ROUND(SUM(v.VentaNeta) / COUNT(DISTINCT v.IdPedido), 2) AS TicketPromedio
FROM FactVentas v
JOIN DimCanal c ON c.IdCanal = v.IdCanal
GROUP BY c.Canal
ORDER BY TicketPromedio DESC;

-- 5) Participacion de venta por region (para el mapa)
SELECT g.Region,
       SUM(v.VentaNeta) AS VentaNeta,
       ROUND(100.0 * SUM(v.VentaNeta) / SUM(SUM(v.VentaNeta)) OVER (), 1) AS Participacion_pct
FROM FactVentas v
JOIN DimGeografia g ON g.IdGeografia = v.IdGeografia
GROUP BY g.Region
ORDER BY VentaNeta DESC;

-- 6) Tasa de devolucion por categoria (calidad de venta)
SELECT p.Categoria,
       COUNT(*)                                          AS Lineas,
       SUM(CASE WHEN v.Devuelto = 'Si' THEN 1 ELSE 0 END) AS Devueltas,
       ROUND(100.0 * SUM(CASE WHEN v.Devuelto = 'Si' THEN 1 ELSE 0 END) / COUNT(*), 2) AS TasaDevolucion_pct
FROM FactVentas v
JOIN DimProducto p ON p.IdProducto = v.IdProducto
GROUP BY p.Categoria
ORDER BY TasaDevolucion_pct DESC;

-- 7) Efecto del descuento sobre el margen (pricing)
SELECT CASE
         WHEN Descuento = 0    THEN '0%'
         WHEN Descuento <= 0.05 THEN '5%'
         WHEN Descuento <= 0.10 THEN '10%'
         WHEN Descuento <= 0.15 THEN '15%'
         ELSE '20%'
       END AS TramoDescuento,
       COUNT(*)                                    AS Lineas,
       ROUND(AVG(100.0 * Margen / VentaNeta), 1)   AS MargenPromedio_pct
FROM FactVentas
GROUP BY 1
ORDER BY 1;
