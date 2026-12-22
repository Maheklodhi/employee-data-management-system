"""Unit tests for the ASCII table formatter."""

import os
import sys
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.display import format_table


class FormatTableTests(unittest.TestCase):
    def test_alignment_and_separators(self):
        table = format_table(["name", "salary"],
                             [["Alice", Decimal("71000.00")],
                              ["Bob", Decimal("48000")]])
        lines = table.splitlines()
        self.assertEqual(lines[0], lines[2], lines[4])          # all +---+ separators
        self.assertEqual(len(set(len(l) for l in lines)), 1)   # uniform width
        self.assertIn("Alice", lines[3])
        self.assertIn("71000.00", lines[3])

    def test_none_cells_render_as_dash(self):
        table = format_table(["a", "b"], [[None, "x"]])
        self.assertIn("| - |", table)

    def test_single_column(self):
        table = format_table(["only"], [["wide-value"], ["s"]])
        self.assertEqual(table.count("+"), 6)  # top + mid + bottom, single column

    def test_empty_rows_still_renders_header(self):
        table = format_table(["x", "y"], [])
        self.assertIn("x", table)
        # top separator, header row, bottom separator (+ nothing else)
        self.assertEqual(len(table.splitlines()), 3)
        self.assertEqual(table.splitlines()[0], table.splitlines()[2])


if __name__ == "__main__":
    unittest.main()
