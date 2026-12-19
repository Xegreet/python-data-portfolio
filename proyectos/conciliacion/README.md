# Order and payment reconciliation

A shop records **COP 39,500 in orders and COP 39,500 in payments**. Can the owner mark every order as paid? This Python exercise uses pandas to compare each order with its payments and flag the exceptions.

[Open the Spanish walkthrough in Colab](https://colab.research.google.com/github/Xegreet/python-data-portfolio/blob/main/proyectos/conciliacion/practica.ipynb) · [View notebook](practica.ipynb) · [Orders](ejemplo/pedidos.csv) · [Payments](ejemplo/pagos.csv) · [Tests](tests/test_conciliacion.py)

## What the sample reveals

| Order ID | Expected (COP) | Received (COP) | Difference (COP) | Finding |
| --- | ---: | ---: | ---: | --- |
| 001 | 12,000 | 12,000 | 0 | Two installments of 7,000 and 5,000 |
| 002 | 8,500 | 7,000 | −1,500 | Partial payment |
| 003 | 15,000 | 16,500 | +1,500 | Overpayment |
| 004 | 4,000 | 0 | −4,000 | No matching payment |
| 009 | 0 | 4,000 | +4,000 | Unknown order |
| **Total** | **39,500** | **39,500** | **0** | **4 IDs to review** |

The overpayment offsets the shortfall. The unidentified payment also happens to equal the unpaid order. A reviewer should check the payment reference before assigning that money to order 004.

The [analysis](analisis.py) groups payments before joining so two installments do not double the sale. A full outer join keeps IDs unique to either file. The report calculates received minus expected in whole pesos.

## Run from the repository root

Use Python 3.12. Create a virtual environment with `python -m venv .venv`. Activate it with `source .venv/bin/activate` on Linux or macOS, or `.venv\Scripts\Activate.ps1` in Windows PowerShell.

```bash
python -m pip install -r proyectos/conciliacion/requirements.txt
python -m proyectos.conciliacion
python -m unittest discover -s proyectos/conciliacion/tests -v
```

The [command](__main__.py) prints a JSON report with a summary and one row per ID. To repeat the process for another export, put both files in a directory and pass its path.

```bash
python -m proyectos.conciliacion --entrada proyectos/conciliacion/ejemplo --salida informe.json
```

The command replaces the specified JSON report after a successful run. A validation failure exits with status 2 and leaves the last valid report intact. The command runs once per invocation. Use synthetic data when sharing reports.

## Try the local API

```bash
python -m uvicorn proyectos.conciliacion.api:app --host 127.0.0.1 --port 8000
```

Open [the sample response](http://127.0.0.1:8000/demo) or [the interactive docs](http://127.0.0.1:8000/docs). In **POST /conciliar**, select **Try it out**, paste this example and select **Execute**.

```json
{
  "pedidos": [{"pedido": "001", "importe_cop": 12000}],
  "pagos": [
    {"pago": "P01", "pedido": "001", "importe_cop": 7000},
    {"pago": "P02", "pedido": "001", "importe_cop": 5000}
  ]
}
```

Expect HTTP 200 and zero exceptions. Change the second payment ID to `P01` and the API returns HTTP 422. The [API](api.py) and command share the same validation and calculation functions. The API is for local practice and has no authentication or persistent storage.

## Input rules

- [CSV files](archivos.py) use UTF-8, commas and the exact headers shown in the examples. Column order is flexible. Each table can contain up to 10,000 rows.
- [Identifiers](modelos.py) are case-sensitive strings of 1–40 characters. Use ASCII letters, digits, hyphens and underscores, beginning with a letter or digit. Leading zeros matter. Surrounding spaces are trimmed.
- Order IDs must be unique in orders. Payment IDs must be unique in payments. Separate payments can refer to the same order. Duplicate IDs stop the run so an ambiguous record cannot change the totals silently.
- Amounts range from 1 to 1,000,000,000,000 COP. Use digits in CSV and integers in JSON. Each order has one expected amount. Refunds, fees, exchange rates and fuzzy matching are outside the scope of this exercise.

## Practice

[El cuaderno en español](practica.ipynb) incluye datos de ejemplo, ejercicios y un verificador para tu propia función. El ejercicio usa una API simplificada en memoria. Para ver las validaciones completas, revisa [los modelos](modelos.py) y [las pruebas](tests/test_conciliacion.py).
