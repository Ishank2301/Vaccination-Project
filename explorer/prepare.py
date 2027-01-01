"""Extract the seven displayed query tables, without executing the notebook."""
import json
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import sys
from contextlib import closing
from tempfile import TemporaryDirectory

from bs4 import BeautifulSoup

root = Path(__file__).resolve().parent
schema = json.loads((root / "schema.json").read_text(encoding="utf8"))


def extract(cells):
    by_id = {}
    for cell in cells:
        key = cell.get("id")
        if key and key in by_id:
            raise ValueError(f"Duplicate notebook cell ID {key}")
        if key:
            by_id[key] = cell
    for number, key, title, headings, count in schema:
        if key not in by_id:
            raise ValueError(f"Missing cell {key} for {title}")
        matches = []
        for out in by_id[key].get("outputs", []):
            html = "".join(out.get("data", {}).get("text/html", []))
            for table in BeautifulSoup(html, "html.parser").select("table"):
                columns = [h.get_text(strip=True).replace("_", " ") for h in table.select("thead th")]
                if columns == ["", *headings] or columns == headings:
                    matches.append(table)
        if len(matches) != 1:
            raise ValueError(f"Expected one table in {key} with columns {headings}, got {len(matches)}")
        rows = [[c.get_text(strip=True) for c in tr.select("td")] for tr in matches[0].select("tbody tr")]
        if len(rows) != count or any(len(row) != len(headings) for row in rows):
            raise ValueError(f"Unexpected dimensions for {title}. Review schema.json before updating.")
        truncated = any(value.endswith(("...", "…")) for row in rows for value in row)
        yield number, title, headings, rows, truncated


def prepare(out, cells):
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out) as tmp:
        target = Path(tmp) / "reports.db"
        with closing(sqlite3.connect(target)) as db, db:
            db.executescript("""
                CREATE TABLE report(id INTEGER PRIMARY KEY, title TEXT, headings TEXT, truncated INTEGER);
                CREATE TABLE entry(report_id INTEGER, position INTEGER, cells TEXT, PRIMARY KEY(report_id, position));
            """)
            db.execute("CREATE TABLE source(revision TEXT)")
            digest = hashlib.sha256((root.parent / "docs/Global_Vaccination_Analytics.ipynb").read_bytes()).hexdigest()
            db.execute("INSERT INTO source VALUES(?)", (digest,))
            for number, title, cols, rows, short in extract(cells):
                db.execute("INSERT INTO report VALUES(?,?,?,?)", (number, title, json.dumps(cols), short))
                db.executemany("INSERT INTO entry VALUES(?,?,?)",
                               [(number, j, json.dumps(row)) for j, row in enumerate(rows)])
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Report integrity check failed")
        for name in ("main.py", "index.html", "requirements.txt", "vercel.json", "schema.json"):
            shutil.copy(root / name, out / name)
        os.replace(target, out / "reports.db")


if __name__ == "__main__":
    cells = json.loads((root.parent / "docs/Global_Vaccination_Analytics.ipynb").read_text(encoding="utf8"))["cells"]
    prepare(Path(sys.argv[1]), cells)
