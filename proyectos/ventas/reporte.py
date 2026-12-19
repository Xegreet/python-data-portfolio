"""Summarize delivered orders from a single CSV snapshot."""

import argparse
import csv
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import TextIO

COLUMNS = ("pedido", "canal", "estado", "importe_cop")


@dataclass
class Report:
    revenue: Counter[str] = field(default_factory=Counter)
    orders: Counter[str] = field(default_factory=Counter)
    excluded: Counter[str] = field(default_factory=Counter)


def summarize(source: TextIO) -> Report:
    rows = csv.DictReader(source, strict=True)
    if not rows.fieldnames or sorted(rows.fieldnames) != sorted(COLUMNS):
        raise ValueError(f"Expected one of each column: {', '.join(COLUMNS)}")

    report = Report()
    seen = {}
    for row in rows:
        if None in row or any(not value or not value.strip() for value in row.values()):
            report.excluded["incomplete"] += 1
            continue

        order_id = row["pedido"].strip()
        channel = row["canal"].strip().casefold()
        status = row["estado"].strip().casefold()
        amount = row["importe_cop"].strip()
        record = (channel, status, amount)
        if order_id in seen:
            if seen[order_id] != record:
                raise ValueError(f"Conflicting order at CSV line {rows.line_num}")
            report.excluded["duplicate"] += 1
            continue

        seen[order_id] = record
        if status != "entregado":
            report.excluded["not delivered"] += 1
        elif not (amount.isascii() and amount.isdecimal() and int(amount) > 0):
            report.excluded["invalid amount"] += 1
        else:
            report.revenue[channel] += int(amount)
            report.orders[channel] += 1
    return report


def render(report: Report) -> str:
    lines = ["Channel | Orders | Revenue (COP)"]
    for channel, revenue in report.revenue.most_common():
        lines.append(f"{channel} | {report.orders[channel]} | {revenue:,}")
    lines.append(f"Total | {sum(report.orders.values())} | {sum(report.revenue.values()):,}")
    lines.append(f"Excluded rows: {sum(report.excluded.values())}")
    for reason, count in sorted(report.excluded.items()):
        lines.append(f"  {reason}: {count}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=Path(__file__).with_name("ventas.csv"))
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as source:
            print(render(summarize(source)))
    except (OSError, csv.Error, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
