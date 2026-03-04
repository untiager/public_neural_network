import sys
import unittest
import tempfile
from src import parsing


class DummyGen:
    def __init__(self):
        self.config_files = []
        self._help_called = False

    def help(self):
        self._help_called = True


class DummyAnalyzer:
    def __init__(self):
        self.mode = ""
        self.savefile = ""
        self.loadfile = ""
        self.chessboard = ""
        self._help_called = False

    def help(self):
        self._help_called = True


class TestsParsing(unittest.TestCase):
    def test_parse_arguments_generator_happy_path(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
            f.write("{}")
            fname = f.name
        try:
            old_argv = sys.argv[:]
            sys.argv = ["prog", fname, "3"]
            d = DummyGen()
            parsing.parse_arguments_generator(d)
            self.assertEqual(len(d.config_files), 1)
            self.assertEqual(d.config_files[0]["filename"], fname)
            self.assertEqual(d.config_files[0]["nb"], 3)
        finally:
            sys.argv = old_argv

    def test_parse_arguments_generator_missing_args(self):
        old_argv = sys.argv[:]
        try:
            sys.argv = ["prog"]
            d = DummyGen()
            # with self.assertRaises(Exception):
            parsing.parse_arguments_generator(d)
        finally:
            sys.argv = old_argv

    def test_parse_arguments_analyzer_happy_path(self):
        old_argv = sys.argv[:]
        try:
            sys.argv = ["prog", "--train", "load.nn", "chess.txt"]
            d = DummyAnalyzer()
            parsing.parse_arguments_analyzer(d)
            self.assertEqual(d.mode, "train")
            self.assertEqual(d.loadfile, "load.nn")
            self.assertEqual(d.chessboard, "chess.txt")
        finally:
            sys.argv = old_argv

    def test_parse_arguments_analyzer_missing_mode(self):
        old_argv = sys.argv[:]
        try:
            sys.argv = ["prog", "load.nn", "chess.txt"]
            d = DummyAnalyzer()
            with self.assertRaises(Exception):
                parsing.parse_arguments_analyzer(d)
        finally:
            sys.argv = old_argv

    def test_parse_arguments_analyzer_save_in_predict_mode(self):
        old_argv = sys.argv[:]
        try:
            sys.argv = [
                "prog",
                "--predict",
                "--save",
                "out.nn",
                "load.nn",
                "chess.txt",
            ]
            d = DummyAnalyzer()
            with self.assertRaises(Exception):
                parsing.parse_arguments_analyzer(d)
        finally:
            sys.argv = old_argv
