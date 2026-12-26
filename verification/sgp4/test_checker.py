"""Tests of the checker itself. A checker that cannot fail proves nothing.

    python3 -m unittest test_checker -v        (from verification/sgp4, standard library only)
"""
import copy
import math
import unittest

import make_heldout
import verify_sgp4 as v


def official(name):
    path = next(p for n, p, _ in v.REFS if n == name)
    return v.reference(path)


class TheOfficialFiles(unittest.TestCase):
    """The five traps, asserted against the vendored files so the README cannot drift."""

    def test_20413_is_listed_twice_with_the_same_elements(self):
        pairs = [(a, b) for a, b in make_heldout.official_pairs() if a[2:7] == "20413"]
        self.assertEqual(len(pairs), 2)
        self.assertEqual(pairs[0][0], pairs[1][0])
        self.assertEqual(pairs[0][1][:69], pairs[1][1][:69])
        self.assertNotEqual(pairs[0][1][69:], pairs[1][1][69:])

    def test_the_files_split_by_mode_and_only_23599_shows_it(self):
        fortran, matlab, java = (official(n)[0] for n in ("Fortran", "MATLAB", "Java"))
        self.assertTrue(v.compare(fortran, matlab)["ok"])
        split = v.compare(fortran, java)
        self.assertEqual(len(split["problems"]), 1)
        self.assertIn("satellite 23599", split["problems"][0])
        a, b = (dict((s, r) for s, r, _ in blocks)["23599"] for blocks in (fortran, java))
        apart = [t for t in a if max(abs(a[t][j] - b[t][j]) for j in range(3)) > v.TOL_R]
        self.assertEqual((len(apart), min(apart), max(apart)), (16, 420.0, 720.0))
        self.assertAlmostEqual(split["maxPositionKm"], 0.960, places=3)

    def test_matlab_ends_with_24_repeated_rows_of_08195(self):
        blocks, trailing, _ = official("MATLAB")
        self.assertEqual([len(b[1]) for b in trailing], [24])
        twin = next(b for b in blocks if b[0] == "8195")[1]
        self.assertTrue(all(twin[t] == state for t, state in trailing[0][1].items()))

    def test_33334_is_a_copy_of_the_previous_satellite_in_every_file(self):
        for name, path, _ in v.REFS:
            raw = dict((s, r) for s, r, _ in v.parse(path))
            self.assertEqual(raw["33334"][0.0], list(raw["33333"].values())[-1], name)
            self.assertEqual(official(name)[2], ["33334"], name)


    def test_four_official_element_sets_are_malformed(self):
        wrong, blank = [], []
        for one, two in make_heldout.official_pairs():
            wrong += [line[2:7] for line in (one, two) if line[68:69] != make_heldout.checksum(line)
                      and one[62].isdigit()]
            if not one[62].isdigit():
                blank.append(one[2:7])
        self.assertEqual(wrong, ["33333", "33333", "33334", "33335", "33335"])
        self.assertEqual(blank, ["11801"])

    def test_the_repair_touches_nothing_that_is_computed_with(self):
        for (a, b), (one, two) in zip(make_heldout.official_pairs(), make_heldout.strict_pairs()):
            self.assertEqual((a[:62], a[63:68], b[:68], b[69:]), (one[:62], one[63:68], two[:68], two[69:]))
            self.assertEqual((one[68], two[68]), (make_heldout.checksum(one), make_heldout.checksum(two)))


class TheCheckerFails(unittest.TestCase):
    """Start from a perfect answer, damage it, and require a failure."""

    def setUp(self):
        self.good = copy.deepcopy(official("Java")[0])

    def verdict(self, blocks=None, mode="improved"):
        return all(r["ok"] for r in v.check(blocks or self.good, mode).values())

    def test_a_perfect_answer_passes(self):
        self.assertTrue(self.verdict())

    def change(self, value, column):
        states = self.good[0][1]
        row = list(states[0.0])
        row[column] = value(row[column])
        states[0.0] = tuple(row)

    def test_two_centimetres(self):
        self.change(lambda x: x + 2e-5, 0)
        self.assertFalse(self.verdict())

    def test_two_hundredths_of_a_millimetre_per_second(self):
        self.change(lambda x: x + 2e-8, 3)
        self.assertFalse(self.verdict())

    def test_nan_in_any_column(self):
        for column in range(6):
            with self.subTest(column=column):
                self.setUp()
                self.change(lambda x: math.nan, column)
                self.assertFalse(self.verdict())

    def test_a_missing_row_and_an_extra_row(self):
        self.good[3][1].popitem()
        self.assertFalse(self.verdict())
        self.setUp()
        self.good[3][1][99999.0] = (0.0,) * 6
        self.assertFalse(self.verdict())

    def test_a_missing_case_and_two_swapped_cases(self):
        self.assertFalse(self.verdict(self.good[:-1]))
        self.good[4], self.good[5] = self.good[5], self.good[4]
        self.assertFalse(self.verdict())

    def test_a_state_for_the_case_that_fails_at_epoch(self):
        case = next(b for b in self.good if b[0] == "33334")
        case[1][0.0] = (1.0,) * 6
        self.assertFalse(self.verdict())

    def test_the_wrong_mode(self):
        self.assertFalse(self.verdict(mode="afspc"))

    def test_an_empty_answer(self):
        self.assertFalse(self.verdict([("", {}, [])]))


class HeldOutCases(unittest.TestCase):
    def test_reproducible_from_the_seed_and_different_between_seeds(self):
        self.assertEqual(make_heldout.heldout("a"), make_heldout.heldout("a"))
        self.assertNotEqual(make_heldout.heldout("a"), make_heldout.heldout("b"))

    def test_every_line_is_a_valid_element_set(self):
        lines = make_heldout.heldout("format").splitlines()
        self.assertEqual(len(lines), 2 * v.CASES)
        for line in lines:
            self.assertEqual(line[68], make_heldout.checksum(line))
        for (_, two), ours in zip(make_heldout.official_pairs(), lines[1::2]):
            for start, end in ((0, 17), (25, 34), (42, 43), (51, 68)):
                self.assertEqual(two[start:end], ours[start:end])


if __name__ == "__main__":
    unittest.main()
