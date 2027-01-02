import unittest
from pathlib import Path
import sys

from reportlab.pdfbase.pdfmetrics import stringWidth

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from layouts import fit_text


class FitTextTests(unittest.TestCase):
    def test_returns_text_unchanged_when_it_fits(self):
        text = "Short title"
        width = stringWidth(text, "Helvetica", 9) + 5
        self.assertEqual(fit_text(text, "Helvetica", 9, width), text)

    def test_returns_text_unchanged_when_it_exactly_fits(self):
        text = "Exact fit"
        width = stringWidth(text, "Helvetica", 9)
        self.assertEqual(fit_text(text, "Helvetica", 9, width), text)

    def test_truncates_and_appends_ellipsis_when_too_long(self):
        text = "A very long planner section title that will not fit"
        width = 60
        result = fit_text(text, "Helvetica", 9, width)
        self.assertTrue(result.endswith("..."))
        self.assertLess(len(result), len(text))
        self.assertLessEqual(stringWidth(result, "Helvetica", 9), width)

    def test_truncated_prefix_is_preserved(self):
        text = "Client meeting notes"
        width = stringWidth("Client meet...", "Helvetica", 9)
        result = fit_text(text, "Helvetica", 9, width)
        self.assertTrue(result.startswith("Client meet"))
        self.assertTrue(result.endswith("..."))

    def test_short_text_still_gets_ellipsis_when_it_cannot_fit(self):
        # Loop guard keeps at least two characters, so tiny texts still get "...".
        text = "Hi"
        result = fit_text(text, "Helvetica", 9, 1)
        self.assertEqual(result, "Hi...")

    def test_minimum_length_is_two_characters(self):
        result = fit_text("X", "Helvetica", 9, 1)
        self.assertEqual(result, "X...")


if __name__ == "__main__":
    unittest.main()