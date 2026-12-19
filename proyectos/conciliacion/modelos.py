"""Reglas compartidas por la API y la carga de archivos."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Identificador = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$")
]
# El límite por fila y el de filas mantienen las sumas dentro de int64.
Pesos = Annotated[int, Field(strict=True, gt=0, le=10**12)]
MAX_FILAS = 10_000


class Pedido(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido: Identificador
    importe_cop: Pesos


class Pago(Pedido):
    pago: Identificador


class Lote(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedidos: list[Pedido] = Field(max_length=MAX_FILAS)
    pagos: list[Pago] = Field(max_length=MAX_FILAS)

    @model_validator(mode="after")
    def validar_ids(self):
        if len({p.pedido for p in self.pedidos}) != len(self.pedidos):
            raise ValueError("Hay un ID de pedido repetido en pedidos.")
        if len({p.pago for p in self.pagos}) != len(self.pagos):
            raise ValueError("Hay un ID de pago repetido en pagos.")
        return self
