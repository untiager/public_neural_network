import unittest
import tempfile
import json
from src.utils import load_config


class TestsUtils(unittest.TestCase):
    def test_load_config_success(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
            f.write(json.dumps({"a": 1}))
            fname = f.name
        try:
            data = load_config(fname)
            self.assertIsInstance(data, dict)
            self.assertEqual(data, {"a": 1})
        finally:
            pass

    def test_load_config_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            load_config("/nonexistent/file/path.json")

    def test_load_config_invalid_json(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
            f.write("{ invalid json }")
            fname = f.name
        with self.assertRaises(Exception):
            load_config(fname)
