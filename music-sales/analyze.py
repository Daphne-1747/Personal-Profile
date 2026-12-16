"""Run the SQLite case study in memory. Python 3.10+, standard library only."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    """Validate one owner/date per invoice and convert prices to integer cents."""
    invoices = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), 2):
            customer, invoice, genre = (row[k].strip() for k in ("CustomerID", "InvoiceID", "Genre"))
            raw = row["InvoiceDate"].split()[0]
            day = datetime.strptime(raw, "%m/%d/%Y").date() if "/" in raw else date.fromisoformat(raw[:10])
            amount = Decimal(row["Sales"])
            if not all((customer, invoice, genre)) or amount <= 0 or amount * 100 % 1:
                raise ValueError(f"Invalid key or sale on line {n}")
            if {"UnitPrice", "Quantity"} <= row.keys():
                if amount != Decimal(row["Quantity"]) * Decimal(row["UnitPrice"]):
                    raise ValueError(f"Price mismatch on line {n}")
            if invoices.setdefault(invoice, (customer, day)) != (customer, day):
                raise ValueError(f"Inconsistent invoice on line {n}")
            yield customer, invoice, day.isoformat(), genre, int(amount * 100)


def analyze(lines):
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE sales(customer TEXT, invoice TEXT, day TEXT, genre TEXT, cents INTEGER)")
        db.executemany("INSERT INTO sales VALUES (?,?,?,?,?)", lines)
        db.executescript((HERE / "analysis.sql").read_text(encoding="utf-8"))

        def rows(query):
            return [dict(row) for row in db.execute(query)]

        result = {
            "summary": rows("""SELECT COUNT(*) AS lines, COUNT(DISTINCT customer) AS customers,
                         COUNT(DISTINCT invoice) AS orders, SUM(cents) AS cents,
                         (SELECT COUNT(*) FROM orders WHERE genres > 1) AS mixed,
                         COUNT(DISTINCT CASE WHEN genre='Rock' THEN invoice END) AS rock,
                         MIN(day) AS first_day, MAX(day) AS last_day FROM sales""")[0],
            "frequency": rows("SELECT frequency, COUNT(*) AS customers FROM rfm GROUP BY frequency ORDER BY frequency"),
            "segments": rows("SELECT * FROM segments ORDER BY days_limit, high DESC, overdue"),
            "pairs": rows("SELECT * FROM rock_pairs ORDER BY joint_n DESC, genre LIMIT 3"),
            "genres": rows("SELECT genre, SUM(cents) AS cents FROM sales GROUP BY genre ORDER BY cents DESC, genre"),
            "months": rows("SELECT substr(day,1,7) AS month, SUM(cents) AS cents FROM sales GROUP BY 1 ORDER BY 1"),
        }
    return result


def validate(data):
    s = data["summary"]
    for key in ("months", "genres"):
        if sum(row["cents"] for row in data[key]) != s["cents"]:
            raise ValueError(f"Totals disagree in {key}")
    for limit in (90, 168, 270):
        cells = [row for row in data["segments"] if row["days_limit"] == limit]
        for key in ("customers", "orders", "cents"):
            if sum(row[key] for row in cells) != s[key]:
                raise ValueError(f"Totals disagree at {limit} days for {key}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, help="Local class CSV, kept private")
    args = parser.parse_args()
    snapshot = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    validate(snapshot)
    if args.source:
        computed = analyze(load(args.source))
        validate(computed)
        if computed != snapshot:
            raise SystemExit("Results differ from the published snapshot.")
        print("Recomputed all aggregates from the source file.")
    print("Reconciled monthly, genre and segment totals.", snapshot["summary"])
