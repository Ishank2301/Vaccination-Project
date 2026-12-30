from contextlib import closing
import json
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

root = Path(__file__).parent
app = FastAPI()


def db():
    return closing(sqlite3.connect((root / "reports.db").resolve().as_uri() + "?mode=ro&immutable=1", uri=True))


@app.get("/")
def index():
    return FileResponse(root / "index.html")


@app.get("/api/health")
def health():
    with db() as conn:
        counts = conn.execute("SELECT count(DISTINCT report_id), count(*) FROM entry").fetchone()
    if counts[0] != 7:
        raise HTTPException(503, "Incomplete reports")
    return {"status": "ok", "reports": counts[0], "rows": counts[1]}


@app.get("/api/reports")
def reports():
    with db() as conn:
        return conn.execute("SELECT id, title FROM report ORDER BY id").fetchall()


@app.get("/api/reports/{number}")
def report(number: int, q: str = Query("", max_length=70)):
    with db() as conn:
        meta = conn.execute("SELECT headings FROM report WHERE id=?", (number,)).fetchone()
        if not meta:
            raise HTTPException(404, "Unknown report")
        data = conn.execute("""SELECT cells FROM entry WHERE report_id=? AND
            instr(lower(cells), lower(?)) > 0 ORDER BY position""", (number, q.strip())).fetchall()
    return {"columns": json.loads(meta[0]), "rows": [json.loads(row[0]) for row in data]}
