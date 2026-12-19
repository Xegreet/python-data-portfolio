"""Leer CSV de encabezados conocidos sin convertir identificadores a números."""

import csv
from pathlib import Path

from .modelos import MAX_FILAS, Lote, Pago, Pedido

EJEMPLO = Path(__file__).with_name("ejemplo")


def leer_csv(ruta: Path, modelo: type[Pedido]) -> list[dict]:
    filas = []
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, strict=True)
        if sorted(lector.fieldnames or []) != sorted(modelo.model_fields):
            raise ValueError(f"{ruta.name} requiere las columnas {', '.join(modelo.model_fields)}")
        for fila in lector:
            if len(filas) >= MAX_FILAS:
                raise ValueError(f"{ruta.name} excede {MAX_FILAS} filas")
            if None in fila or None in fila.values():
                raise ValueError(f"{ruta.name}, línea {lector.line_num} incompleta o con campos extra")
            importe = fila["importe_cop"].strip()
            if not (importe.isascii() and importe.isdecimal()):
                raise ValueError(f"{ruta.name}, línea {lector.line_num} requiere pesos enteros")
            fila["importe_cop"] = int(importe)
            filas.append(fila)
    return filas


def cargar(carpeta: Path = EJEMPLO) -> Lote:
    return Lote(
        pedidos=leer_csv(carpeta / "pedidos.csv", Pedido),
        pagos=leer_csv(carpeta / "pagos.csv", Pago),
    )
