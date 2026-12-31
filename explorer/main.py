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
    schema = json.loads((root / "schema.json").read_text(encoding="utf8"))
    with db() as conn:
        meta = conn.execute("""SELECT id,title,headings,(SELECT COUNT(*) FROM entry WHERE report_id=id)
                               FROM report ORDER BY id""").fetchall()
        total = conn.execute("SELECT COUNT(*) FROM entry").fetchone()[0]
    if ([(n,t,json.loads(c),k) for n,t,c,k in meta] != [(n,t,c,k) for n,key,t,c,k in schema]
            or sum(row[-1] for row in meta) != total):
        raise HTTPException(503, "Incomplete reports")
    return {"status": "ok", "reports": len(meta), "rows": total}


@app.on_event("startup")
def validate():
    health()


@app.get("/api/reports")
def reports():
    with db() as conn:
        return conn.execute("SELECT id, title FROM report ORDER BY id").fetchall()


@app.get("/api/reports/{number}")
def report(number: int, q: str = Query("", max_length=70)):
    with db() as conn:
        meta = conn.execute("SELECT headings,truncated FROM report WHERE id=?", (number,)).fetchone()
        if not meta:
            raise HTTPException(404, "Unknown report")
        data = conn.execute("SELECT cells FROM entry WHERE report_id=? ORDER BY position", (number,))
        needle = q.strip().casefold()
        rows = [row for row in (json.loads(item[0]) for item in data)
                if any(needle in value.casefold() for value in row)]
    return {"columns": json.loads(meta[0]), "rows": rows, "truncated": bool(meta[1])}
