import unittest

from sudoku_generator import SudokuGenerator


class SudokuGeneratorTests(unittest.TestCase):
    def test_puzzles_match_their_solutions_at_each_difficulty(self):
        expected_removed_cells = {
            "easy": range(30, 36),
            "medium": range(36, 46),
            "hard": range(46, 54),
            "expert": range(54, 59),
        }

        for difficulty, valid_counts in expected_removed_cells.items():
            with self.subTest(difficulty=difficulty):
                puzzle, solution = SudokuGenerator().generate_puzzle(difficulty)

                self.assertEqual(len(puzzle), 9)
                self.assertEqual(len(solution), 9)
                self.assertTrue(all(len(row) == 9 for row in puzzle + solution))
                self.assertTrue(
                    all(sorted(row) == list(range(1, 10)) for row in solution)
                )
                self.assertIn(
                    sum(value == 0 for row in puzzle for value in row),
                    valid_counts,
                )
                for row_index, row in enumerate(puzzle):
                    for column_index, value in enumerate(row):
                        if value:
                            self.assertEqual(
                                value, solution[row_index][column_index]
                            )


if __name__ == "__main__":
    unittest.main()
