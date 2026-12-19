"""Conciliación por pedido. Todos los cálculos usan pesos enteros."""

import pandas as pd

from .modelos import Lote


def conciliar(lote: Lote) -> dict:
    pedidos = pd.DataFrame(
        [(p.pedido, p.importe_cop) for p in lote.pedidos],
        columns=["pedido", "esperado_cop"],
    ).astype({"pedido": "string", "esperado_cop": "Int64"})
    pagos = pd.DataFrame(
        [(p.pedido, p.importe_cop) for p in lote.pagos],
        columns=["pedido", "recibido_cop"],
    ).astype({"pedido": "string", "recibido_cop": "Int64"})

    # Un pedido puede tener varios abonos. Agruparlos evita duplicar la venta.
    cobros = pagos.groupby("pedido", as_index=False)["recibido_cop"].sum()
    tabla = pedidos.merge(cobros, how="outer", on="pedido", validate="one_to_one")
    tabla = tabla.fillna({"esperado_cop": 0, "recibido_cop": 0})
    tabla["diferencia_cop"] = tabla["recibido_cop"] - tabla["esperado_cop"]

    tabla["estado"] = "cuadrado"
    tabla.loc[tabla.diferencia_cop < 0, "estado"] = "parcial"
    tabla.loc[tabla.diferencia_cop > 0, "estado"] = "exceso"
    # Un cero solo aparece si el ID falta en uno de los dos archivos.
    tabla.loc[tabla.recibido_cop == 0, "estado"] = "sin_pago"
    tabla.loc[tabla.esperado_cop == 0, "estado"] = "sin_pedido"

    return {
        "resumen": {
            "esperado_cop": int(tabla.esperado_cop.sum()),
            "recibido_cop": int(tabla.recibido_cop.sum()),
            "diferencia_cop": int(tabla.diferencia_cop.sum()),
            "por_revisar": int((tabla.estado != "cuadrado").sum()),
        },
        "detalle": tabla.sort_values("pedido").to_dict(orient="records"),
    }
