# -*- coding: utf-8 -*-
"""
Control de calidad y limpieza de datos con un enfoque de QA aplicado a datos.

Ejecuta un pipeline de validaciones sobre el archivo crudo, corrige los
problemas detectados y genera dos salidas:
  1. data/ventas_retail_peru.csv  -> dataset limpio que alimenta el dashboard
  2. docs/reporte_calidad.txt     -> evidencia del antes y el despues (auditoria)

Las validaciones cubren los duplicados exactos, los nulos en campos criticos,
los precios y cantidades fuera de rango segun las reglas de negocio, la
consistencia entre region y ciudad contra una tabla de referencia, el rango
valido de fechas, asi como el calculo de los campos derivados de venta, costo
y margen.

Uso:  python scripts/limpieza_y_calidad.py

Autor: Wilmer Jelko Lazaro Guerra
"""
import os
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
ENTRADA = os.path.join(BASE, "data", "ventas_raw.csv")
SALIDA = os.path.join(BASE, "data", "ventas_retail_peru.csv")
REPORTE = os.path.join(BASE, "docs", "reporte_calidad.txt")

REGION_CIUDAD = {
    "Lima": "Lima", "Callao": "Callao", "Arequipa": "Arequipa",
    "La Libertad": "Trujillo", "Piura": "Piura", "Cusco": "Cusco",
    "Lambayeque": "Chiclayo", "Junin": "Huancayo", "Ica": "Ica",
    "Ancash": "Chimbote",
}

lineas = []


def log(msg=""):
    print(msg)
    lineas.append(msg)


def main():
    df = pd.read_csv(ENTRADA, encoding="utf-8-sig", parse_dates=["Fecha"])
    total_inicial = len(df)

    log("=" * 62)
    log("REPORTE DE CALIDAD DE DATOS - Ventas Retail Peru")
    log("=" * 62)
    log(f"Filas recibidas: {total_inicial:,}")
    log("")

    # 1) Duplicados exactos
    dups = df.duplicated().sum()
    df = df.drop_duplicates()
    log(f"[1] Duplicados exactos eliminados: {dups:,}")

    # 2) Nulos en campos criticos
    criticos = ["IdPedido", "Fecha", "Producto", "Cantidad", "PrecioUnitario"]
    nulos_criticos = int(df[criticos].isna().sum().sum())
    df = df.dropna(subset=criticos)
    vend_nulos = int((df["Vendedor"].isna() | (df["Vendedor"].astype(str).str.strip() == "")).sum())
    df.loc[df["Vendedor"].isna() | (df["Vendedor"].astype(str).str.strip() == ""), "Vendedor"] = "Sin asignar"
    log(f"[2] Nulos en campos criticos: {nulos_criticos:,} | Vendedor vacio imputado a 'Sin asignar': {vend_nulos:,}")

    # 3) Reglas de negocio: precios y cantidades positivos
    precios_malos = int((df["PrecioUnitario"] <= 0).sum())
    df.loc[df["PrecioUnitario"] <= 0, "PrecioUnitario"] = df["PrecioUnitario"].abs()
    cant_malas = int((df["Cantidad"] <= 0).sum())
    df = df[df["Cantidad"] > 0]
    log(f"[3] Precios no positivos corregidos (valor absoluto): {precios_malos} | Cantidades invalidas eliminadas: {cant_malas}")

    # 4) Consistencia Region-Ciudad
    ciudad_esperada = df["Region"].map(REGION_CIUDAD)
    inconsistentes = int((df["Ciudad"] != ciudad_esperada).sum())
    df["Ciudad"] = ciudad_esperada
    log(f"[4] Inconsistencias Region-Ciudad normalizadas: {inconsistentes:,}")

    # 5) Rango de fechas
    fuera_rango = int(((df["Fecha"] < "2024-01-01") | (df["Fecha"] > "2026-06-30")).sum())
    df = df[(df["Fecha"] >= "2024-01-01") & (df["Fecha"] <= "2026-06-30")]
    log(f"[5] Fechas fuera del rango 2024-01 a 2026-06: {fuera_rango}")

    # 6) Campos derivados para el modelo
    df["VentaBruta"] = (df["Cantidad"] * df["PrecioUnitario"]).round(2)
    df["MontoDescuento"] = (df["VentaBruta"] * df["Descuento"]).round(2)
    df["VentaNeta"] = (df["VentaBruta"] - df["MontoDescuento"]).round(2)
    df["CostoTotal"] = (df["Cantidad"] * df["CostoUnitario"]).round(2)
    df["Margen"] = (df["VentaNeta"] - df["CostoTotal"]).round(2)
    log("[6] Campos derivados calculados: VentaBruta, MontoDescuento, VentaNeta, CostoTotal, Margen")

    # Validacion final (asserts de QA)
    assert df.duplicated().sum() == 0, "Quedan duplicados"
    assert (df["PrecioUnitario"] > 0).all(), "Quedan precios invalidos"
    assert df[criticos].isna().sum().sum() == 0, "Quedan nulos criticos"

    os.makedirs(os.path.dirname(REPORTE), exist_ok=True)
    df.to_csv(SALIDA, index=False, encoding="utf-8-sig")

    log("")
    log(f"Filas finales: {len(df):,}  (descartadas: {total_inicial - len(df):,})")
    log(f"Periodo: {df['Fecha'].min().date()} a {df['Fecha'].max().date()}")
    log(f"Venta neta total: S/ {df['VentaNeta'].sum():,.2f}")
    log(f"Margen total:    S/ {df['Margen'].sum():,.2f}  ({df['Margen'].sum() / df['VentaNeta'].sum():.1%})")
    log("")
    log("RESULTADO: dataset apto para consumo en Power BI -> data/ventas_retail_peru.csv")

    with open(REPORTE, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    print(f"\nReporte guardado en {os.path.abspath(REPORTE)}")


if __name__ == "__main__":
    main()
