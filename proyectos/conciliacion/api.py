"""API local para probar los mismos cálculos que usa la terminal."""

from fastapi import FastAPI

from .analisis import conciliar
from .archivos import cargar
from .modelos import Lote

app = FastAPI(title="Conciliación de pedidos", version="1.0.0")


@app.get("/demo")
def demo():
    """Ejecuta el ejemplo incluido en el repositorio."""
    return conciliar(cargar())


@app.post("/conciliar")
def analizar(lote: Lote):
    """Compara los pagos con los pedidos recibidos en JSON."""
    return conciliar(lote)
