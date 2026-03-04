import unittest
from src.fen_parser import fen_to_input


""" class TestFenParser(unittest.TestCase):
    def test_minimal_empty_board(self):
        fen = "8/8/8/8/8/8/8/8 w - - 0 1"
        arr = fen_to_input(fen)
        self.assertTrue(hasattr(arr, "shape"))
        self.assertEqual(arr.shape, (1, 69))
        first64 = arr[0, :64].tolist()
        self.assertTrue(all(x == 0 for x in first64))
        self.assertEqual(arr[0, 64], 0)

    def test_maximal_data_with_ep_and_moves(self):
        fen = "8/8/8/8/8/8/8/8 b KQkq e4 10 20"
        arr = fen_to_input(fen, maximal_data=True)
        self.assertEqual(arr.shape, (1, 79))
        self.assertEqual(int(arr[0, 64]), 1)
        self.assertEqual(arr[0, 65:69].tolist(), [1, 1, 1, 1])
        self.assertEqual(int(arr[0, 69 + 4]), 1)
        self.assertEqual(int(arr[0, 77]), 10)
        self.assertEqual(int(arr[0, 78]), 20)

    def test_invalid_parts_count(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8 w - -")

    def test_invalid_row_count(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8 w - - 0 1")

    def test_invalid_character_in_board(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8x w - - 0 1")

    def test_invalid_turn(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8 x - - 0 1")

    def test_invalid_castling(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8 w ABC - 0 1")

    def test_invalid_ep_format_when_maximal(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8 w - e4x 0 1", maximal_data=True)

    def test_invalid_halfmove_when_maximal(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8 w - - x 1", maximal_data=True)

    def test_invalid_fullmove_when_maximal(self):
        with self.assertRaises(ValueError):
            fen_to_input("8/8/8/8/8/8/8/8 w - - 0 x", maximal_data=True)
 """
