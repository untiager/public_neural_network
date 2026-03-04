import sys
import unittest
from io import StringIO
from src import help


class TestsHelp(unittest.TestCase):
    def test_help_generator_exits_and_prints(self):
        saved_stderr = sys.stderr
        try:
            sys.stderr = StringIO()
            with self.assertRaises(SystemExit) as cm:
                help.help_generator()
            self.assertEqual(cm.exception.code, 0)
            output = sys.stderr.getvalue()
            self.assertIn("USAGE", output)
            self.assertIn("my_torch_generator", output)
        finally:
            sys.stderr = saved_stderr

    def test_help_analyzer_exits_and_prints(self):
        saved_stderr = sys.stderr
        try:
            sys.stderr = StringIO()
            with self.assertRaises(SystemExit) as cm:
                help.help_analyzer()
            self.assertEqual(cm.exception.code, 0)
            output = sys.stderr.getvalue()
            self.assertIn("USAGE", output)
            self.assertIn("my_torch_analyzer", output)
            self.assertIn("--train", output)
            self.assertIn("--predict", output)
        finally:
            sys.stderr = saved_stderr
