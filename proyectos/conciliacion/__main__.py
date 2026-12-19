"""Genera un informe JSON a partir de pedidos.csv y pagos.csv."""

import argparse
import csv
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from .analisis import conciliar
from .archivos import EJEMPLO, cargar


def guardar(texto: str, destino: Path) -> None:
    if destino.suffix.lower() != ".json":
        raise ValueError("El archivo de salida debe terminar en .json")
    # Solo reemplazar el informe anterior cuando el nuevo ya esté completo.
    archivo = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=destino.parent, delete=False
    )
    temporal = Path(archivo.name)
    try:
        with archivo:
            archivo.write(texto)
        temporal.replace(destino)
    finally:
        temporal.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=EJEMPLO, help="Carpeta con ambos CSV")
    parser.add_argument("--salida", type=Path, help="Informe .json que se reemplazará")
    args = parser.parse_args()
    try:
        informe = conciliar(cargar(args.entrada))
        texto = json.dumps(informe, indent=2, ensure_ascii=False) + "\n"
        if args.salida:
            guardar(texto, args.salida)
        else:
            print(texto, end="")
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
