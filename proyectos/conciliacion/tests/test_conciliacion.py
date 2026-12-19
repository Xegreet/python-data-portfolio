import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import httpx
from pydantic import ValidationError

from proyectos.conciliacion.analisis import conciliar
from proyectos.conciliacion.api import app
from proyectos.conciliacion.archivos import cargar
from proyectos.conciliacion.modelos import Lote, Pedido

RAIZ = Path(__file__).resolve().parents[3]


class ConciliacionTests(unittest.TestCase):
    def test_totales_iguales_con_cuatro_alertas(self):
        salida = conciliar(cargar())
        self.assertEqual(salida["resumen"], {
            "esperado_cop": 39500, "recibido_cop": 39500,
            "diferencia_cop": 0, "por_revisar": 4,
        })
        filas = [(x["pedido"], x["estado"], x["diferencia_cop"]) for x in salida["detalle"]]
        self.assertEqual(filas, [
            ("001", "cuadrado", 0), ("002", "parcial", -1500),
            ("003", "exceso", 1500), ("004", "sin_pago", -4000),
            ("009", "sin_pedido", 4000),
        ])

    def test_dos_abonos_no_duplican_la_venta(self):
        lote = cargar()
        fila = conciliar(Lote(pedidos=lote.pedidos[:1], pagos=lote.pagos[:2]))["detalle"][0]
        self.assertEqual(fila["esperado_cop"], 12000)
        self.assertEqual(fila["recibido_cop"], 12000)

    def test_ids_con_ceros_y_espacios(self):
        lote = Lote(pedidos=[{"pedido": " 01 ", "importe_cop": 5}],
                    pagos=[{"pedido": "1", "pago": "P", "importe_cop": 5}])
        self.assertEqual([x["pedido"] for x in conciliar(lote)["detalle"]], ["01", "1"])

    def test_duplicados_se_rechazan(self):
        for tabla in ("pedidos", "pagos"):
            datos = cargar().model_dump()
            datos[tabla].append(datos[tabla][0])
            with self.subTest(tabla=tabla), self.assertRaises(ValidationError):
                Lote(**datos)

    def test_pesos_enteros_positivos(self):
        for valor in (0, -1, True, 2.5, "15", 10**12 + 1):
            with self.subTest(valor=valor), self.assertRaises(ValidationError):
                Pedido(pedido="01", importe_cop=valor)

    def test_sin_movimientos(self):
        informe = conciliar(Lote(pedidos=[], pagos=[]))
        self.assertEqual(informe["detalle"], [])
        self.assertFalse(any(informe["resumen"].values()))

    def test_una_tabla_vacia(self):
        lote = cargar()
        for tabla, estado in (("pedidos", "sin_pago"), ("pagos", "sin_pedido")):
            datos = {"pedidos": [], "pagos": []}
            datos[tabla] = getattr(lote, tabla)
            filas = conciliar(Lote(**datos))["detalle"]
            self.assertEqual({fila["estado"] for fila in filas}, {estado})

    def test_reordenar_no_cambia_el_resultado(self):
        lote = cargar()
        inverso = Lote(pedidos=lote.pedidos[::-1], pagos=lote.pagos[::-1])
        self.assertEqual(conciliar(lote), conciliar(inverso))


class ArchivosTests(unittest.TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name)
        self.pedidos = self.carpeta / "pedidos.csv"
        self.pedidos.write_text("importe_cop,pedido\n7,001\n", encoding="utf-8-sig")
        (self.carpeta / "pagos.csv").write_text("pago,pedido,importe_cop\nP,001,7\n", encoding="utf-8")

    def test_csv_con_bom_y_columnas_en_otro_orden(self):
        self.assertEqual(cargar(self.carpeta).pedidos[0].pedido, "001")

    def test_csv_invalido(self):
        for texto in ("pedido,pedido", "pedido,importe_cop\n001,2.5",
                      "pedido,importe_cop\n001,1,5", "pedido,importe_cop\n001"):
            self.pedidos.write_text(texto, encoding="utf-8")
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                cargar(self.carpeta)

    def test_cli_conserva_el_ultimo_informe_si_hay_error(self):
        salida = self.carpeta / "informe.json"
        comando = [sys.executable, "-m", "proyectos.conciliacion",
                   "--entrada", str(self.carpeta), "--salida", str(salida)]
        subprocess.run(comando, cwd=RAIZ, check=True, timeout=30)
        original = salida.read_bytes()
        self.assertEqual(json.loads(original)["resumen"]["recibido_cop"], 7)
        self.pedidos.write_text("pedido,importe_cop\n001,0", encoding="utf-8")
        fallo = subprocess.run(comando, cwd=RAIZ, capture_output=True, timeout=30)
        self.assertEqual(fallo.returncode, 2)
        self.assertEqual(salida.read_bytes(), original)


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.cliente = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        )
        self.addAsyncCleanup(self.cliente.aclose)

    async def test_demo_y_post_coinciden(self):
        demo = await self.cliente.get("/demo")
        respuesta = await self.cliente.post("/conciliar", json=cargar().model_dump())
        self.assertEqual(demo.status_code, 200)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(demo.json(), respuesta.json())
        self.assertEqual(respuesta.json(), conciliar(cargar()))

    async def test_pago_repetido_devuelve_422(self):
        datos = cargar().model_dump()
        datos["pagos"].append(datos["pagos"][0])
        respuesta = await self.cliente.post("/conciliar", json=datos)
        self.assertEqual(respuesta.status_code, 422)

    async def test_campo_desconocido_devuelve_422(self):
        respuesta = await self.cliente.post("/conciliar", json={"pedidos": [], "pagos": [], "x": 1})
        self.assertEqual(respuesta.status_code, 422)
