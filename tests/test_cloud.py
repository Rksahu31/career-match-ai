import io
import json
import os
import unittest
from unittest.mock import patch

from backend.llm import _generate_gemini
from backend.storage import PostgresConnection


class FakeResponse(io.BytesIO):
    pass


class CloudTests(unittest.TestCase):
    def test_gemini_generation_uses_server_side_key(self):
        body = {"candidates": [{"content": {"parts": [{"text": "Learn SQL next."}]}}]}
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}), patch(
            "urllib.request.urlopen", return_value=FakeResponse(json.dumps(body).encode())
        ) as request:
            self.assertEqual(_generate_gemini("What next?"), "Learn SQL next.")
            sent = request.call_args.args[0]
            self.assertEqual(sent.headers["X-goog-api-key"], "test-key")
            self.assertIn("What next?", sent.data.decode())

    def test_postgres_adapter_translates_insert(self):
        class FakeDb:
            def execute(self, sql, params=()):
                self.last = (sql, params)
                return self

        db = FakeDb()
        adapter = PostgresConnection(db)
        adapter.execute("INSERT INTO users(email,password_hash) VALUES (?,?)", ("a@b.c", "hash"))
        self.assertEqual(db.last[0], "INSERT INTO users(email,password_hash) VALUES (%s,%s) RETURNING id")
        adapter.execute("INSERT OR IGNORE INTO saved_jobs VALUES (?,?)", (1, "J001"))
        self.assertEqual(db.last[0], "INSERT INTO saved_jobs VALUES (%s,%s) ON CONFLICT DO NOTHING")
