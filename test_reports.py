import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fastapi import HTTPException
from explorer import main, prepare


class Reports(unittest.TestCase):
    def test_report_snapshot(self):
        cells = json.loads(Path("docs/Global_Vaccination_Analytics.ipynb").read_text(encoding="utf8"))["cells"]
        with TemporaryDirectory() as tmp, patch.object(main, "root", Path(tmp)):
            release = Path(tmp)
            prepare.prepare(release, cells[::-1])
            self.assertEqual(main.health()["rows"], 84)
            self.assertEqual(main.report(2, "[")["rows"], [])
            self.assertTrue(main.report(2, "")["truncated"])
            self.assertTrue(main.report(7, "nIuE")["rows"])
            selected = next(c for c in cells if c.get("id")==prepare.schema[0][1])
            for bad in [cells + [selected], [c for c in cells if c != selected]]:
                with self.assertRaises(ValueError):
                    prepare.prepare(release, bad)
                self.assertEqual(main.health()["rows"], 84)
            with closing(sqlite3.connect(release / "reports.db")) as db, db:
                db.execute("DELETE FROM entry WHERE report_id=1")
            with self.assertRaises(HTTPException):
                main.validate()
