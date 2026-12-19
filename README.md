# Python data portfolio

## Can matching totals hide unpaid orders?

**Four exceptions in a balanced daily report.** In this fictional shop, both orders and payments total COP 39,500. An order-level comparison reveals a partial payment, an overpayment, an unpaid order and a payment with no matching order.

[**Explore the reconciliation project**](proyectos/conciliacion/README.md) · [Run the Spanish walkthrough in Colab](https://colab.research.google.com/github/Xegreet/python-data-portfolio/blob/main/proyectos/conciliacion/practica.ipynb)

| Start here | What to inspect |
| --- | --- |
| [pandas analysis](proyectos/conciliacion/analisis.py) | Group installments and preserve unmatched IDs with a full outer join. |
| [Command-line automation](proyectos/conciliacion/__main__.py) | Turn two CSV exports into a repeatable JSON report. |
| [FastAPI](proyectos/conciliacion/api.py) | Run the sample or submit a batch to a local endpoint. |
| [14 reconciliation tests](proyectos/conciliacion/tests/test_conciliacion.py) | Check duplicates, empty inputs, failed exports and HTTP responses. |

Use the [setup instructions](proyectos/conciliacion/README.md) for this project. The examples below work with the standard library alone.

## Sales by channel

**How much did the shop sell through each channel?** This small Python project turns a messy order export into a revenue report. It also accounts for the rows left out of the total.

[Source](proyectos/ventas/reporte.py) · [Sample CSV](proyectos/ventas/ventas.csv) · [Tests](tests/test_reporte.py)

### Run the sales example

For this sales report and the Triqui tests, use Python 3.10+ with the standard library from the repository root. The sample is synthetic and works offline.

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

### Try another sales export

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
