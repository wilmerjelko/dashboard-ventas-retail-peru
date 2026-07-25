# -*- coding: utf-8 -*-
"""
Generador de datos sinteticos de ventas retail para el mercado peruano.

Simula 30 meses de operacion comercial (enero 2024 a junio 2026) e incorpora
la estacionalidad propia del pais, con picos por las gratificaciones de julio
y diciembre, el empuje de los Cyber Days en noviembre y la campana por el Dia
de la Madre, ademas de una suciedad controlada (duplicados, nulos y precios
invalidos) que permite demostrar el proceso posterior de limpieza y control
de calidad.

Uso:    python scripts/generar_datos.py
Salida: data/ventas_raw.csv

Autor: Wilmer Jelko Lazaro Guerra
"""
import csv
import os
import random
from datetime import date, timedelta

random.seed(2026)  # reproducible

INICIO = date(2024, 1, 1)
FIN = date(2026, 6, 30)
PEDIDOS_BASE_MES = 260  # crece mes a mes

REGIONES = [
    ("Lima", 0.42), ("Callao", 0.08), ("Arequipa", 0.10), ("La Libertad", 0.08),
    ("Piura", 0.06), ("Cusco", 0.06), ("Lambayeque", 0.05), ("Junin", 0.05),
    ("Ica", 0.05), ("Ancash", 0.05),
]
CIUDADES = {
    "Lima": "Lima", "Callao": "Callao", "Arequipa": "Arequipa",
    "La Libertad": "Trujillo", "Piura": "Piura", "Cusco": "Cusco",
    "Lambayeque": "Chiclayo", "Junin": "Huancayo", "Ica": "Ica", "Ancash": "Chimbote",
}
CANALES = [("Tienda fisica", 0.40), ("Web", 0.35), ("Marketplace", 0.25)]

# (Categoria, Subcategoria, Producto, PrecioBase S/, %Costo)
PRODUCTOS = [
    ("Tecnologia", "Laptops", "Laptop 15'' Core i5 8GB", 2450, 0.74),
    ("Tecnologia", "Laptops", "Laptop 14'' Ryzen 5 16GB", 2890, 0.73),
    ("Tecnologia", "Laptops", "Laptop Gamer RTX 4060", 4890, 0.76),
    ("Tecnologia", "Celulares", "Smartphone Gama Media 256GB", 1190, 0.72),
    ("Tecnologia", "Celulares", "Smartphone Gama Alta 512GB", 3690, 0.75),
    ("Tecnologia", "Celulares", "Smartphone Basico 128GB", 549, 0.70),
    ("Tecnologia", "Accesorios", "Mouse Inalambrico", 79, 0.55),
    ("Tecnologia", "Accesorios", "Teclado Mecanico", 219, 0.58),
    ("Tecnologia", "Accesorios", "Monitor 24'' FHD", 549, 0.68),
    ("Tecnologia", "Accesorios", "Disco SSD 1TB", 329, 0.66),
    ("Tecnologia", "Audio", "Audifonos Bluetooth", 159, 0.52),
    ("Tecnologia", "Audio", "Parlante Portatil", 249, 0.56),
    ("Electrohogar", "Refrigeracion", "Refrigeradora 320L", 1690, 0.72),
    ("Electrohogar", "Refrigeracion", "Congeladora 200L", 1290, 0.71),
    ("Electrohogar", "Lavado", "Lavadora 16kg", 1490, 0.71),
    ("Electrohogar", "Lavado", "Secadora 10kg", 1790, 0.72),
    ("Electrohogar", "Cocina", "Cocina 5 hornillas", 1190, 0.69),
    ("Electrohogar", "Cocina", "Microondas 25L", 399, 0.63),
    ("Electrohogar", "Cocina", "Licuadora 600W", 189, 0.57),
    ("Electrohogar", "Climatizacion", "Ventilador de torre", 229, 0.58),
    ("Muebles", "Oficina en casa", "Escritorio 120cm", 429, 0.60),
    ("Muebles", "Oficina en casa", "Silla ergonomica", 589, 0.62),
    ("Muebles", "Sala", "Mueble TV 55''", 649, 0.61),
    ("Muebles", "Sala", "Estante 5 niveles", 319, 0.58),
    ("Muebles", "Dormitorio", "Ropero 6 puertas", 899, 0.64),
    ("Muebles", "Dormitorio", "Velador 2 cajones", 199, 0.56),
    ("Oficina", "Impresion", "Impresora multifuncional", 599, 0.70),
    ("Oficina", "Impresion", "Tinta original (pack 4)", 189, 0.62),
    ("Oficina", "Papeleria", "Papel bond A4 (caja 10)", 219, 0.68),
    ("Oficina", "Papeleria", "Archivadores (pack 12)", 96, 0.60),
]

VENDEDORES = [
    "Maria Quispe", "Jorge Ramos", "Lucia Fernandez", "Carlos Huaman",
    "Ana Torres", "Pedro Castillo M.", "Rosa Chavez", "Luis Paredes",
    "Carmen Silva", "Diego Rojas", "Elena Vargas", "Miguel Soto",
]

# Estacionalidad Peru: gratificaciones jul/dic, Cyber nov, Dia de la Madre may
ESTACIONALIDAD = {1: 0.85, 2: 0.80, 3: 0.90, 4: 0.95, 5: 1.08, 6: 0.95,
                  7: 1.35, 8: 0.92, 9: 0.90, 10: 0.98, 11: 1.18, 12: 1.60}


def elegir(pares):
    r, acum = random.random(), 0.0
    for valor, peso in pares:
        acum += peso
        if r <= acum:
            return valor
    return pares[-1][0]


def meses_entre(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month)


def main():
    filas = []
    orden = 10000
    mes_actual = date(INICIO.year, INICIO.month, 1)

    while mes_actual <= FIN:
        n_meses = meses_entre(INICIO, mes_actual)
        crecimiento = (1.012) ** n_meses  # +1.2% mensual
        n_pedidos = int(PEDIDOS_BASE_MES * ESTACIONALIDAD[mes_actual.month] * crecimiento)

        # peso del canal web crece con el tiempo
        peso_web = min(0.35 + 0.004 * n_meses, 0.46)
        canales_mes = [("Tienda fisica", 0.40 - 0.002 * n_meses), ("Web", peso_web),
                       ("Marketplace", 1 - (0.40 - 0.002 * n_meses) - peso_web)]

        # ultimo dia del mes
        sig = date(mes_actual.year + (mes_actual.month == 12), (mes_actual.month % 12) + 1, 1)
        dias_mes = (sig - mes_actual).days

        for _ in range(n_pedidos):
            orden += 1
            fecha = mes_actual + timedelta(days=random.randint(0, dias_mes - 1))
            # quincena y fin de mes venden mas
            if fecha.day in (14, 15, 16, 28, 29, 30) and random.random() < 0.3:
                fecha = fecha.replace(day=min(15, dias_mes))
            region = elegir(REGIONES)
            canal = elegir(canales_mes)
            cliente = f"C{random.randint(1, 1400):04d}"
            tipo_cliente = "Empresa" if random.random() < 0.18 else "Persona"
            vendedor = random.choice(VENDEDORES) if canal == "Tienda fisica" else \
                random.choice(VENDEDORES + ["Canal digital"] * 6)

            for _ in range(random.choices([1, 2, 3, 4], weights=[55, 28, 12, 5])[0]):
                cat, sub, prod, precio_base, pct_costo = random.choice(PRODUCTOS)
                cantidad = random.choices([1, 2, 3, 5], weights=[70, 20, 7, 3])[0]
                precio = round(precio_base * random.uniform(0.97, 1.06), 2)
                if canal == "Marketplace":
                    descuento = random.choices([0, 0.05, 0.10, 0.15, 0.20], weights=[25, 20, 30, 15, 10])[0]
                elif fecha.month in (7, 11, 12):
                    descuento = random.choices([0, 0.05, 0.10, 0.15], weights=[35, 25, 25, 15])[0]
                else:
                    descuento = random.choices([0, 0.05, 0.10], weights=[60, 25, 15])[0]
                costo_unit = round(precio_base * pct_costo, 2)
                devuelto = "Si" if random.random() < 0.02 else "No"

                filas.append([
                    f"PE-{orden}", fecha.isoformat(), cliente, tipo_cliente, region,
                    CIUDADES[region], canal, vendedor, cat, sub, prod, cantidad,
                    precio, descuento, costo_unit, devuelto,
                ])
        mes_actual = sig

    # --- Suciedad controlada (para el paso de limpieza) ---
    # 1) ~1.5% duplicados exactos
    for fila in random.sample(filas, int(len(filas) * 0.015)):
        filas.append(list(fila))
    # 2) ~1% vendedor nulo
    for fila in random.sample(filas, int(len(filas) * 0.01)):
        fila[7] = ""
    # 3) 8 precios negativos (error de digitacion)
    for fila in random.sample(filas, 8):
        fila[12] = -abs(fila[12])
    random.shuffle(filas)

    salida = os.path.join(os.path.dirname(__file__), "..", "data", "ventas_raw.csv")
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["IdPedido", "Fecha", "IdCliente", "TipoCliente", "Region",
                    "Ciudad", "Canal", "Vendedor", "Categoria", "Subcategoria",
                    "Producto", "Cantidad", "PrecioUnitario", "Descuento",
                    "CostoUnitario", "Devuelto"])
        w.writerows(filas)

    print(f"OK: {len(filas):,} filas generadas -> {os.path.abspath(salida)}")


if __name__ == "__main__":
    main()
