"""Extract the seven displayed SQL results from the repository notebook."""
from pathlib import Path
import json
import sys
import sqlite3
import shutil

from bs4 import BeautifulSoup

root = Path(__file__).resolve().parent
cells = json.loads((root.parent / "docs/Global_Vaccination_Analytics.ipynb").read_text(encoding="utf8"))["cells"]
out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
with sqlite3.connect(out / "reports.db") as db:
    db.executescript("""
        DROP TABLE IF EXISTS report;
        DROP TABLE IF EXISTS entry;
        CREATE TABLE report(id INTEGER PRIMARY KEY, title TEXT, headings TEXT);
        CREATE TABLE entry(report_id INTEGER, position INTEGER, cells TEXT, PRIMARY KEY(report_id, position));
    """)
    for n, cell in enumerate(cells[118:125], 1):
        html = "".join(cell["outputs"][-1]["data"]["text/html"])
        soup = BeautifulSoup(html, "html.parser")
        title = cell["source"][0].split(":", 1)[1].strip()
        headings = [h.get_text(strip=True).replace("_", " ") for h in soup.select("thead th")][1:]
        rows = [[c.get_text(strip=True) for c in row.select("td")] for row in soup.select("tbody tr")]
        assert rows and all(len(row) == len(headings) for row in rows)
        db.execute("INSERT INTO report VALUES(?,?,?)", (n, title, json.dumps(headings)))
        db.executemany("INSERT INTO entry VALUES(?,?,?)", [(n, j, json.dumps(row)) for j, row in enumerate(rows)])
    assert db.execute("SELECT count(*) FROM report").fetchone()[0] == 7
    print(db.execute("SELECT count(*) FROM entry").fetchone()[0], "rows")
for name in ("main.py", "index.html", "requirements.txt", "vercel.json"):
    shutil.copy(root / name, out / name)
