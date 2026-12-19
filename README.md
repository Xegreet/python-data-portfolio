# Python data portfolio

**How much did the shop sell through each channel?** This small Python project turns a messy order export into a revenue report. It also accounts for the rows left out of the total.

[Source](proyectos/ventas/reporte.py) · [Sample CSV](proyectos/ventas/ventas.csv) · [Tests](tests/test_reporte.py)

## Run the example

From the repository root, use Python 3.10+ with the standard library. The sample is synthetic and works offline.

```bash
python proyectos/ventas/reporte.py
python -m unittest discover -s tests -v
```

| Channel | Delivered orders | Revenue (COP) |
| --- | ---: | ---: |
| Web | 2 | 27,000 |
| Local | 1 | 8,500 |
| **Total** | **3** | **35,500** |

The web channel accounts for 76% of delivered revenue in this sample. Counting the repeated order `003` twice would inflate the total by COP 15,000. The six excluded rows include that duplicate, two undelivered orders, one missing amount and two invalid amounts.

## Try another export

```bash
python proyectos/ventas/reporte.py orders.csv
```

Use a UTF-8 comma-separated file with these four columns, in any order.

| Field | Meaning |
| --- | --- |
| `pedido` | One ID per order. Leading zeros matter. |
| `canal` | Sales channel. Spaces at the edges and differences in case are ignored. |
| `estado` | Only `Entregado` counts, regardless of case or surrounding spaces. |
| `importe_cop` | Positive whole Colombian pesos written as digits without separators. |

The report expects a snapshot with one row per order. It skips rows with missing or extra fields first. Of the remaining rows, identical orders count once. If two complete rows disagree on the same ID, the program stops and identifies the conflicting line. Resolve the discrepancy in the export before running it again.

For a quick check, change the second `003` amount to `15001` in a copy of the sample. The program should flag line 5. Refunds, order histories and multi-item invoices need different rules.

## Python fundamentals

[Triqui](proyectos/triqui/README.md) is a two-player terminal game. Its [tests](tests/test_triqui.py) play complete rounds through standard input and check invalid moves, a win and a draw.
