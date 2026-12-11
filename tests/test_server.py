import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server


class StorageTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "data.json"
        patcher = patch.object(server, "DATA_FILE", str(self.path))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_missing_data_returns_defaults(self):
        self.assertEqual(server.load_data(), {"professors": [], "profile": ""})

    def test_unicode_round_trip(self):
        data = {"professors": [{"name": "نمونه"}], "profile": "test"}
        server.save_data(data)
        self.assertEqual(server.load_data(), data)
        self.assertFalse(Path(str(self.path) + ".tmp").exists())

    def test_invalid_json_returns_defaults(self):
        self.path.write_text("invalid json", encoding="utf-8")
        self.assertEqual(server.load_data(), {"professors": [], "profile": ""})

    def test_missing_fields_are_filled(self):
        self.path.write_text("{}", encoding="utf-8")
        self.assertEqual(server.load_data(), {"professors": [], "profile": ""})


class MessageTests(unittest.TestCase):
    def test_unicode_text_and_attachment(self):
        raw = b"example attachment"
        msg = server.build_message(
            "sender@example.invalid", "recipient@example.invalid",
            "Example", "سلام", [{"name": "sample.txt", "data": base64.b64encode(raw).decode()}]
        )
        self.assertEqual(msg["Subject"], "Example")
        parts = msg.get_payload()
        self.assertEqual(parts[0].get_payload(decode=True).decode("utf-8"), "سلام")
        self.assertEqual(parts[1].get_filename(), "sample.txt")
        self.assertEqual(parts[1].get_payload(decode=True), raw)

    def test_missing_subject_has_default(self):
        msg = server.build_message(
            "sender@example.invalid", "recipient@example.invalid", "", "", []
        )
        self.assertEqual(msg["Subject"], "(no subject)")


if __name__ == "__main__":
    unittest.main()
