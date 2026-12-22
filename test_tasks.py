"""Small regression suite. The demo exercises the real HTTP client separately."""
import io
import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from books import fetch_books, store_books
from scores import fetch_scores, plot_scores
from users import import_users

ROOT = Path(__file__).resolve().parent
URL = "https://example.org/data"


def response(data):
    return io.BytesIO(json.dumps(data).encode())


class DataTasks(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.db = self.root / "test.db"

    def query(self, sql):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute(sql).fetchall()

    def test_book_update_preserves_other_works_with_same_title(self):
        rows = [("a", "Collected Poems", "A", 1950),
                ("b", "Collected Poems", "B", 1970)]
        store_books(rows, self.db)
        store_books([("a", "Collected Poems", "A", 1951)], self.db)
        self.assertEqual(self.query("SELECT year FROM books ORDER BY work_id"),
                         [(1951,), (1970,)])

    def test_book_coauthors_and_missing_year(self):
        data = {"docs": [{"key": "a", "title": "Dawn", "author_name": ["A", "B"]}]}
        with patch("books.urlopen", return_value=response(data)):
            rows = fetch_books(URL)
        self.assertEqual(store_books(rows, self.db), [("Dawn", "A, B", None)])

    def test_missing_key_is_rejected(self):
        data = {"docs": [{"title": "No identifier"}]}
        with patch("books.urlopen", return_value=response(data)):
            with self.assertRaises(ValueError):
                fetch_books(URL)

    def test_empty_duplicate_and_invalid_scores(self):
        good = {"student": "Dev", "score": 82}
        cases = [[], [good, good], [None]]
        cases += [[{"student": "Dev", "score": s}]
                  for s in (-1, 101, True, None, "92", float("nan"))]
        for rows in cases:
            with self.subTest(rows=rows), patch("scores.urlopen", return_value=response(rows)):
                with self.assertRaises(ValueError):
                    fetch_scores(URL)

    def test_zero_counts_and_chart_is_written(self):
        data = [{"student": "A", "score": 0}, {"student": "B", "score": 100}]
        chart = self.root / "scores.png"
        with patch("scores.urlopen", return_value=response(data)):
            results = fetch_scores(URL)
        self.assertEqual(plot_scores(results, chart), 50.0)
        self.assertTrue(chart.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_csv_rerun_and_quoted_comma(self):
        source = ROOT / "sample/users.csv"
        import_users(source, self.db)
        import_users(source, self.db)
        self.assertEqual(self.query("SELECT name, email FROM users ORDER BY email"),
                         [("Asha R.", "asha@example.org"), ("Shah, Dev", "dev@example.org")])

    def test_csv_rollback_on_late_failure(self):
        import_users(ROOT / "sample/users.csv", self.db)
        before = self.query("SELECT * FROM users ORDER BY id")
        source = self.root / "bad.csv"
        source.write_text("name,email\nChanged,asha@example.org\nNew,new@example.org\nBad,\n",
                          encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "line 4"):
            import_users(source, self.db)
        self.assertEqual(self.query("SELECT * FROM users ORDER BY id"), before)


if __name__ == "__main__":
    unittest.main()
