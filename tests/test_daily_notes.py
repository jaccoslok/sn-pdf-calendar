import unittest
from collections import defaultdict
from datetime import date
from unittest.mock import MagicMock

from config import DEVICE_PROFILES
from generator import PlannerGenerator


class DailyNotesTests(unittest.TestCase):
    def test_daily_table_has_extra_rows_without_totals(self):
        for profile in DEVICE_PROFILES.values():
            with self.subTest(device=profile.key):
                canvas = MagicMock()
                planner = PlannerGenerator(canvas, profile, 2027, "monday")
                planner.daily_page(date(2027, 6, 1))

                labels = [call.args[2] for call in canvas.drawString.call_args_list]
                self.assertNotIn("Total Hours", labels)
                self.assertNotIn("Total AI Hours", labels)

                rectangles = [
                    call.args for call in canvas.rect.call_args_list
                    if call.args[0] == planner.margin
                    and call.args[2] == profile.width - 2 * planner.margin
                ]
                self.assertEqual(len(rectangles), 11)  # Header and ten rows.
                rows = rectangles[1:]
                for index, row in enumerate(rows):
                    self.assertAlmostEqual(row[3], rows[0][3])
                    if index:
                        self.assertAlmostEqual(row[1] + row[3], rows[index - 1][1])

    def test_notes_are_two_ruled_columns_within_page_margins(self):
        for profile in DEVICE_PROFILES.values():
            with self.subTest(device=profile.key):
                canvas = MagicMock()
                planner = PlannerGenerator(canvas, profile, 2027, "monday")
                planner.daily_page(date(2027, 6, 1))

                notes_y = next(
                    call.args[1] for call in canvas.drawString.call_args_list
                    if call.args[2] == "Notes"
                )
                rows = defaultdict(list)
                for call in canvas.line.call_args_list:
                    x1, y1, x2, y2 = call.args
                    if y1 == y2 and 50 < y1 < notes_y:
                        if x1 == planner.margin and x2 == profile.width - planner.margin:
                            continue  # Full-width black rule under "Notes".
                        rows[y1].append((x1, x2))

                self.assertGreaterEqual(len(rows), 2)
                for segments in rows.values():
                    self.assertEqual(len(segments), 2)
                    left, right = sorted(segments)
                    self.assertAlmostEqual(left[0], planner.margin)
                    self.assertAlmostEqual(right[1], profile.width - planner.margin)
                    self.assertGreater(right[0], left[1])
                    self.assertAlmostEqual(left[1] - left[0], right[1] - right[0])


if __name__ == "__main__":
    unittest.main()
