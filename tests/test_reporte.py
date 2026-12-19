import unittest
from io import StringIO
from pathlib import Path

from proyectos.ventas.reporte import render, summarize

HEADER = "pedido,canal,estado,importe_cop\n"
SAMPLE = Path(__file__).resolve().parents[1] / "proyectos/ventas/ventas.csv"


class SalesTests(unittest.TestCase):
    def test_sample_reconciles_all_rows(self):
        with SAMPLE.open(encoding="utf-8", newline="") as source:
            report = summarize(source)
        self.assertEqual(report.revenue, {"web": 27000, "local": 8500})
        self.assertEqual(report.orders, {"web": 2, "local": 1})
        self.assertEqual(report.excluded, {
            "incomplete": 1, "invalid amount": 2, "duplicate": 1, "not delivered": 2
        })
        self.assertIn("Total | 3 | 35,500", render(report))

    def test_preserves_zero_padded_ids_and_normalizes_labels(self):
        report = summarize(StringIO(HEADER + "01, Web ,ENTREGADO,10\n1,web,entregado,12"))
        self.assertEqual(report.revenue, {"web": 22})

    def test_conflicting_duplicates_stop_report_in_both_orders(self):
        for a, b in [("Cancelado", "Entregado"), ("Entregado", "Cancelado")]:
            with self.assertRaisesRegex(ValueError, "line 3"):
                summarize(StringIO(HEADER + f"1,a,{a},10\n1,a,{b},10"))

    def test_invalid_amounts_do_not_become_sales(self):
        for amount in ("0", "-15", "1_000", "10.5", "NaN", "1e3"):
            with self.subTest(amount=amount):
                report = summarize(StringIO(HEADER + f"1,a,entregado,{amount}"))
                self.assertEqual(report.excluded, {"invalid amount": 1})
                self.assertFalse(report.orders)

    def test_incomplete_and_extra_fields(self):
        rows = "1,web,entregado\n2,web,entregado,1,000\n3, ,entregado,200"
        self.assertEqual(summarize(StringIO(HEADER + rows)).excluded, {"incomplete": 3})

    def test_invalid_headers(self):
        for header in ("", "pedido,canal", HEADER.strip() + ",canal"):
            with self.assertRaisesRegex(ValueError, "column"):
                summarize(StringIO(header))

    def test_no_orders(self):
        self.assertIn("Total | 0 | 0", render(summarize(StringIO(HEADER))))

    def test_reordered_columns(self):
        source = StringIO("canal,estado,importe_cop,pedido\nLocal,Entregado,500,9")
        self.assertEqual(summarize(source).revenue, {"local": 500})
