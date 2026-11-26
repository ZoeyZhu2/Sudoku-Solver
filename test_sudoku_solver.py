"""Tests for sudoku_solver.py. Run from the project folder with: python3 -m unittest -v"""
import random
import unittest

import sudoku_solver as s

SAMPLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]
SAMPLE_SOLUTION_ROW0 = [5, 3, 4, 6, 7, 8, 9, 1, 2]


def copy(board):
    return [row[:] for row in board]


def all_cells_candidates(values):
    """Candidate dict where every cell holds a copy of `values`."""
    return {(r, c): set(values) for r in range(9) for c in range(9)}


def punch_holes(solution, count, rng):
    """Remove `count` cells from a solved board while keeping a unique solution."""
    board = copy(solution)
    cells = [(r, c) for r in range(9) for c in range(9)]
    rng.shuffle(cells)
    removed = 0
    for r, c in cells:
        if removed == count:
            break
        old = board[r][c]
        board[r][c] = 0
        if s.has_unique_solution(board):
            removed += 1
        else:
            board[r][c] = old
    return board


class TestSolve(unittest.TestCase):
    def test_sample_is_solved(self):
        board, steps, solved = s.solve(SAMPLE)
        self.assertTrue(solved)
        self.assertTrue(s.check(board))
        self.assertEqual(board[0], SAMPLE_SOLUTION_ROW0)
        self.assertGreater(len(steps), 0)

    def test_solve_keeps_given_clues_and_input_untouched(self):
        original = copy(SAMPLE)
        board, _, _ = s.solve(SAMPLE)
        self.assertEqual(SAMPLE, original)
        for r in range(9):
            for c in range(9):
                if original[r][c]:
                    self.assertEqual(board[r][c], original[r][c])

    def test_always_returns_three_values_even_when_stuck(self):
        empty = [[0] * 9 for _ in range(9)]
        result = s.solve(empty)
        self.assertEqual(len(result), 3)
        board, steps, solved = result
        self.assertFalse(solved)
        self.assertEqual(len(board), 9)

    def test_never_returns_a_wrong_solution(self):
        rng = random.Random(11)
        for _ in range(15):
            solution = s.generate_solved_board()
            puzzle = punch_holes(solution, 48, rng)
            board, _, solved = s.solve(puzzle)
            if solved:
                self.assertEqual(board, solution)

    def test_no_empty_steps_recorded(self):
        rng = random.Random(5)
        for _ in range(10):
            puzzle = punch_holes(s.generate_solved_board(), 48, rng)
            _, steps, _ = s.solve(puzzle)
            for cells, value, strategy, discarded in steps:
                if value == 0:
                    self.assertTrue(discarded, f"{strategy} step discarded nothing")


class TestCheckers(unittest.TestCase):
    def test_check_accepts_solved_board(self):
        board, _, _ = s.solve(SAMPLE)
        self.assertTrue(s.check(board))

    def test_check_rejects_incomplete_or_duplicate(self):
        self.assertFalse(s.check(SAMPLE))
        board, _, _ = s.solve(SAMPLE)
        board[0][0], board[0][1] = board[0][1], board[0][0]  # row stays valid, cols/boxes break
        self.assertFalse(s.check(board))

    def test_is_valid(self):
        self.assertFalse(s.is_valid(SAMPLE, 0, 2, 5))  # 5 already in row 0
        self.assertFalse(s.is_valid(SAMPLE, 0, 2, 6))  # 6 already in box 0 at (1,0)
        self.assertTrue(s.is_valid(SAMPLE, 0, 2, 4))


class TestCountSolutions(unittest.TestCase):
    def test_unique_puzzle(self):
        self.assertEqual(s.count_solutions(copy(SAMPLE)), 1)

    def test_empty_board_stops_at_two(self):
        self.assertEqual(s.count_solutions([[0] * 9 for _ in range(9)]), 2)

    def test_full_board(self):
        self.assertEqual(s.count_solutions(s.generate_solved_board()), 1)

    def test_dead_end_has_no_solutions(self):
        board = [[0] * 9 for _ in range(9)]
        board[0] = [1, 2, 3, 4, 5, 6, 7, 8, 0]
        board[1][8] = 9  # (0,8) needs a 9 but column 8 already has one
        self.assertEqual(s.count_solutions(board), 0)

    def test_does_not_modify_board(self):
        board = copy(SAMPLE)
        s.count_solutions(board)
        self.assertEqual(board, SAMPLE)


class TestValidationAndInput(unittest.TestCase):
    def test_has_unique_solution(self):
        self.assertTrue(s.has_unique_solution(SAMPLE))
        self.assertFalse(s.has_unique_solution([[0] * 9 for _ in range(9)]))  # many solutions
        dup = copy(SAMPLE)
        dup[0][2] = 5  # duplicate 5 in row 0
        self.assertFalse(s.has_unique_solution(dup))

    def test_validate_board_gives_specific_reasons(self):
        s.validate_board(SAMPLE)  # no error
        dup = copy(SAMPLE)
        dup[0][2] = 5
        with self.assertRaisesRegex(ValueError, "repeated"):
            s.validate_board(dup)
        with self.assertRaisesRegex(ValueError, "more than one"):
            s.validate_board([[0] * 9 for _ in range(9)])
        dead = [[0] * 9 for _ in range(9)]
        dead[0] = [1, 2, 3, 4, 5, 6, 7, 8, 0]
        dead[1][8] = 9
        with self.assertRaisesRegex(ValueError, "no solution"):
            s.validate_board(dead)

    def test_input_board(self):
        text = "".join(str(v) for row in SAMPLE for v in row)
        self.assertEqual(s.input_board(text), SAMPLE)
        with self.assertRaises(ValueError):
            s.input_board(text[:-1])
        with self.assertRaises(ValueError):
            s.input_board("x" + text[1:])
        with self.assertRaises(ValueError):
            s.input_board("0" * 81)


class TestGenerateBoard(unittest.TestCase):
    def test_each_difficulty(self):
        for difficulty, empties in s.DIFFICULTY_CELLS_TO_REMOVE.items():
            board = s.generate_board(difficulty)
            self.assertEqual(sum(row.count(0) for row in board), empties, difficulty)
            self.assertTrue(s.has_unique_solution(board), difficulty)
            self.assertTrue(s.solve(board)[2], f"{difficulty} puzzle needs guessing")

    def test_unknown_difficulty_raises(self):
        with self.assertRaises(ValueError):
            s.generate_board("bogus")


class TestStrategies(unittest.TestCase):
    """Each strategy on a hand-built candidate grid."""

    def blank(self):
        return [[0] * 9 for _ in range(9)]

    def test_box_line_reduction_column_with_three_cells(self):
        # 7 appears in column 0 only in rows 0-2 (all box 0), so it leaves the rest of box 0
        candidates = all_cells_candidates({1, 7})
        for r in range(3, 9):
            candidates[(r, 0)].discard(7)
        steps = []
        s.box_line_reduction(self.blank(), candidates, steps)
        for r in range(3):
            for c in (1, 2):
                self.assertNotIn(7, candidates[(r, c)])
            self.assertIn(7, candidates[(r, 0)])

    def test_naked_pair_in_box_with_filled_cells(self):
        # a pair in a box where the other cells are already filled (not in candidates).
        # Note: the old `(r, c in candidates)` typo was behavior-neutral, so this can't catch it.
        candidates = {(0, 0): {1, 2}, (0, 1): {1, 2}, (0, 2): {1, 2, 3}}
        steps = []
        s.naked_pairs(self.blank(), candidates, steps)
        self.assertEqual(candidates[(0, 2)], {3})
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0][2], "naked pair")

    def test_naked_pair_not_repeated_once_applied(self):
        candidates = {(0, 0): {1, 2}, (0, 1): {1, 2}, (0, 2): {1, 2, 3}}
        steps = []
        s.naked_pairs(self.blank(), candidates, steps)
        before = len(steps)
        s.naked_pairs(self.blank(), candidates, steps)
        self.assertEqual(len(steps), before)

    def test_hidden_pair_discards_only_the_extras(self):
        # 1 and 2 only fit in (0,0) and (0,1); the other values there must go
        candidates = {
            (0, 0): {1, 2, 3},
            (0, 1): {1, 2, 4},
            (0, 2): {5, 6},
        }
        for c in range(3, 9):
            candidates[(0, c)] = {3, 4, 5, 6, 7, 8}
        steps = []
        s.hidden_pairs(self.blank(), candidates, steps)
        self.assertEqual(candidates[(0, 0)], {1, 2})
        self.assertEqual(candidates[(0, 1)], {1, 2})
        discarded = sorted(tuple(d) for d in steps[0][3])
        self.assertEqual(discarded, [(0, 0, 3), (0, 1, 4)])  # never lists 1 or 2

    def test_hidden_pair_not_repeated_once_applied(self):
        candidates = {(0, 0): {1, 2, 3}, (0, 1): {1, 2, 4}, (0, 2): {5, 6}}
        for c in range(3, 9):
            candidates[(0, c)] = {3, 4, 5, 6, 7, 8}
        steps = []
        s.hidden_pairs(self.blank(), candidates, steps)
        before = len(steps)
        s.hidden_pairs(self.blank(), candidates, steps)
        self.assertEqual(len(steps), before)

    def hidden_triple_row(self, extra_three=False):
        # 1, 2, 3 only fit in (0,0), (0,3), (0,6); the far cell (0,8) takes other digits.
        # The triple cells sit in different boxes so only the row unit can fire.
        # 4, 5, 6 each fit in a single cell, so no other triple exists in this grid.
        candidates = {
            (0, 0): {1, 2, 4},
            (0, 3): {2, 3, 5},
            (0, 6): {1, 3, 6},
            (0, 8): {7, 8, 9} | ({3} if extra_three else set()),
        }
        return candidates

    def test_hidden_triple(self):
        candidates = self.hidden_triple_row()
        steps = []
        s.hidden_triples(self.blank(), candidates, steps)
        self.assertEqual(candidates[(0, 0)], {1, 2})
        self.assertEqual(candidates[(0, 3)], {2, 3})
        self.assertEqual(candidates[(0, 6)], {1, 3})
        self.assertEqual(steps[0][2], "hidden triple")
        self.assertEqual(sorted(tuple(d) for d in steps[0][3]), [(0, 0, 4), (0, 3, 5), (0, 6, 6)])

    def test_hidden_triple_needs_exactly_three_cells(self):
        candidates = self.hidden_triple_row(extra_three=True)  # 3 also fits in (0,8): four cells
        before = {k: set(v) for k, v in candidates.items()}
        steps = []
        s.hidden_triples(self.blank(), candidates, steps)
        self.assertEqual(candidates, before)
        self.assertEqual(steps, [])

    def test_hidden_triple_not_repeated_once_applied(self):
        candidates = self.hidden_triple_row()
        steps = []
        s.hidden_triples(self.blank(), candidates, steps)
        before = len(steps)
        s.hidden_triples(self.blank(), candidates, steps)
        self.assertEqual(len(steps), before)

    def test_x_wing_by_rows_and_by_columns(self):
        for by_row in (True, False):
            def cell(a, b):
                return (a, b) if by_row else (b, a)
            candidates = all_cells_candidates({1, 7})
            for line in (1, 5):          # 7 only in cross positions 2 and 6 of these two lines
                for x in range(9):
                    if x not in (2, 6):
                        candidates[cell(line, x)].discard(7)
            steps = []
            s.x_wing(self.blank(), candidates, steps)
            self.assertEqual(steps[0][2], "x-wing")
            self.assertEqual(len(steps[0][3]), 14)  # 7 other lines x 2 positions
            for line in range(9):
                if line not in (1, 5):
                    for x in (2, 6):
                        self.assertNotIn(7, candidates[cell(line, x)])

    def test_skyscraper_by_rows_and_by_columns(self):
        for by_row in (True, False):
            def cell(a, b):
                return (a, b) if by_row else (b, a)
            candidates = all_cells_candidates({1, 7})
            # 7 has two cells in line 1 (positions 2 and 4) and in line 5 (positions 2 and 5): base 2, ends 4 and 5
            for line, keep in ((1, (2, 4)), (5, (2, 5))):
                for x in range(9):
                    if x not in keep:
                        candidates[cell(line, x)].discard(7)
            steps = []
            s.skyscraper(self.blank(), candidates, steps)
            self.assertEqual(steps[0][2], "skyscraper")
            expected = {cell(3, 4), cell(4, 4), cell(0, 5), cell(2, 5)}  # see both roof ends
            self.assertEqual({(r, c) for r, c, v in steps[0][3]}, expected)
            for target in expected:
                self.assertNotIn(7, candidates[target])
            self.assertIn(7, candidates[cell(3, 5)])  # sees only one end
            self.assertIn(7, candidates[cell(1, 2)])  # the base keeps its 7

    def test_skyscraper_needs_exactly_one_shared_base(self):
        # two cells each in the same two columns is an X-wing, not a skyscraper
        candidates = all_cells_candidates({1, 7})
        for line in (1, 5):
            for x in range(9):
                if x not in (2, 4):
                    candidates[(line, x)].discard(7)
        steps = []
        s.skyscraper(self.blank(), candidates, steps)
        self.assertEqual(steps, [])

    def seven_cells(self, cells):
        return {cell: {7} for cell in cells}  # a single digit, so only one coloring runs

    def test_simple_coloring_wrap(self):
        # chain (0,0)-(5,0)-(5,4)-(1,4)-(1,1) alternates colors: (0,0),(5,4),(1,1) vs (5,0),(1,4).
        # (0,0) and (1,1) share box 0 (which has a third 7 at (2,2), so it is not a link), so that color is false.
        chain = [(0, 0), (5, 0), (5, 4), (1, 4), (1, 1)]
        candidates = self.seven_cells(chain + [(2, 2)])
        steps = []
        s.simple_coloring(self.blank(), candidates, steps)
        for cell in [(0, 0), (5, 4), (1, 1)]:
            self.assertNotIn(7, candidates[cell])
        for cell in [(5, 0), (1, 4), (2, 2)]:
            self.assertIn(7, candidates[cell])
        self.assertEqual(steps[0][2], "simple coloring")
        self.assertEqual(sorted(tuple(d) for d in steps[0][3]), [(0, 0, 7), (1, 1, 7), (5, 4, 7)])

    def test_simple_coloring_trap(self):
        # chain (0,0)-(5,0)-(5,4)-(1,4). (1,1) sees (0,0) (box 0) and (1,4) (row 1), which have opposite colors.
        # Extra 7s at (2,2) and (1,8) keep box 0 and row 1 from becoming links themselves.
        chain = [(0, 0), (5, 0), (5, 4), (1, 4)]
        candidates = self.seven_cells(chain + [(1, 1), (2, 2), (1, 8)])
        steps = []
        s.simple_coloring(self.blank(), candidates, steps)
        self.assertNotIn(7, candidates[(1, 1)])
        for cell in chain + [(2, 2), (1, 8)]:
            self.assertIn(7, candidates[cell])
        self.assertEqual([tuple(d) for d in steps[0][3]], [(1, 1, 7)])

    def test_simple_coloring_does_nothing_without_a_contradiction(self):
        chain = [(0, 0), (5, 0), (5, 4), (1, 4)]
        candidates = self.seven_cells(chain)
        before = {k: set(v) for k, v in candidates.items()}
        steps = []
        s.simple_coloring(self.blank(), candidates, steps)
        self.assertEqual(candidates, before)
        self.assertEqual(steps, [])

    def test_swordfish(self):
        candidates = all_cells_candidates({1, 2, 7})
        for r in (0, 3, 6):
            for c in range(9):
                if c not in (1, 4, 7):
                    candidates[(r, c)].discard(7)
        steps = []
        s.swordfish(self.blank(), candidates, steps)
        self.assertEqual(steps[0][2], "swordfish")
        self.assertEqual(len(steps[0][3]), 18)  # 6 other rows x 3 columns

    def test_jellyfish(self):
        # 7 sits only in columns 1, 3, 5, 8 across rows 0, 2, 5, 7, so it leaves those columns elsewhere
        candidates = all_cells_candidates({1, 2, 7})
        for r in (0, 2, 5, 7):
            for c in range(9):
                if c not in (1, 3, 5, 8):
                    candidates[(r, c)].discard(7)
        steps = []
        s.jellyfish(self.blank(), candidates, steps)
        self.assertEqual(steps[0][2], "jellyfish")
        self.assertEqual(len(steps[0][3]), 20)  # 5 other rows x 4 columns
        for r in (1, 3, 4, 6, 8):
            for c in (1, 3, 5, 8):
                self.assertNotIn(7, candidates[(r, c)])

    def test_xyz_wing(self):
        # pivot {1,2,3}; wings {1,3} (same row) and {2,3} (same box). 3 leaves cells that see all three.
        candidates = {
            (0, 0): {1, 2, 3},
            (0, 3): {1, 3},
            (1, 1): {2, 3},
            (0, 1): {3, 4},   # sees pivot, both wings -> loses 3
            (0, 2): {3, 5},   # sees pivot, both wings -> loses 3
            (5, 3): {3, 9},   # sees only one wing -> keeps 3
            (1, 5): {3, 8},   # sees both wings but not the pivot -> keeps 3
        }
        steps = []
        s.xyz_wing(self.blank(), candidates, steps)
        self.assertEqual(candidates[(0, 1)], {4})
        self.assertEqual(candidates[(0, 2)], {5})
        self.assertEqual(candidates[(5, 3)], {3, 9})
        self.assertEqual(candidates[(1, 5)], {3, 8})
        self.assertEqual(steps[0][2], "xyz-wing")
        self.assertEqual(sorted(tuple(d) for d in steps[0][3]), [(0, 1, 3), (0, 2, 3)])

    def test_xyz_wing_needs_the_wings_to_cover_the_pivot(self):
        # wings {1,3} and {1,3} share two digits, so there is no single common digit Z
        candidates = {(0, 0): {1, 2, 3}, (0, 3): {1, 3}, (1, 1): {1, 3}, (0, 1): {3, 4}}
        before = {k: set(v) for k, v in candidates.items()}
        steps = []
        s.xyz_wing(self.blank(), candidates, steps)
        self.assertEqual(candidates, before)
        self.assertEqual(steps, [])

    def test_xy_wing(self):
        # pivot {1,2}, wings {1,3} (same row) and {2,3} (same column); 3 leaves the cell that sees both wings
        candidates = {
            (0, 0): {1, 2},
            (0, 3): {1, 3},
            (3, 0): {2, 3},
            (3, 3): {3, 4},
        }
        steps = []
        s.xy_wing(self.blank(), candidates, steps)
        self.assertEqual(candidates[(3, 3)], {4})
        self.assertEqual(steps[0][2], "xy-wing")


if __name__ == "__main__":
    unittest.main()
