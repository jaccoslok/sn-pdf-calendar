import calendar
import unittest
from datetime import date, timedelta
from unittest.mock import MagicMock, patch

from config import DEVICE_PROFILES
from generator import PlannerGenerator, day_id, month_id, outline_week_id, year_id


class OutlineTests(unittest.TestCase):
    def test_weeks_and_days_are_nested_under_their_months(self):
        for year in (2027, 2028):
            for week_start in ("monday", "sunday"):
                with self.subTest(year=year, week_start=week_start):
                    canvas = MagicMock()
                    planner = PlannerGenerator(canvas, DEVICE_PROFILES["manta"], year, week_start)
                    with patch.object(planner, "year_page"), \
                         patch.object(planner, "month_page"), \
                         patch.object(planner, "week_page"), \
                         patch.object(planner, "daily_page"):
                        planner.generate()

                    entries = canvas.addOutlineEntry.call_args_list
                    self.assertEqual(entries[0].args[1], year_id(year))
                    self.assertEqual(entries[0].kwargs["level"], 0)
                    months = {}
                    current_month = None
                    current_week = None
                    for entry in entries[1:]:
                        key = entry.args[1]
                        level = entry.kwargs["level"]
                        if level == 1:
                            current_month = len(months) + 1
                            self.assertEqual(key, month_id(date(year, current_month, 1)))
                            months[current_month] = {}
                        elif level == 2:
                            self.assertIsNotNone(current_month)
                            current_week = key
                            self.assertNotIn(key, months[current_month])
                            months[current_month][key] = []
                        else:
                            self.assertEqual(level, 3)
                            self.assertIsNotNone(current_week)
                            months[current_month][current_week].append(key)

                    self.assertEqual(len(months), 12)
                    for month, weeks in months.items():
                        expected_days = [
                            day_id(date(year, month, day))
                            for day in range(1, calendar.monthrange(year, month)[1] + 1)
                        ]
                        self.assertEqual([day for days in weeks.values() for day in days], expected_days)
                        for day in range(1, len(expected_days) + 1):
                            d = date(year, month, day)
                            offset = d.weekday() if week_start == "monday" else (d.weekday() + 1) % 7
                            start = d - timedelta(days=offset)
                            self.assertIn(day_id(d), weeks[outline_week_id(start, year, month)])

                    june_30 = date(year, 6, 30)
                    offset = june_30.weekday() if week_start == "monday" else (june_30.weekday() + 1) % 7
                    start = june_30 - timedelta(days=offset)
                    if start.month != (start + timedelta(days=6)).month:
                        self.assertIn(outline_week_id(start, year, 6), months[6])
                        self.assertIn(outline_week_id(start, year, 7), months[7])
                    self.assertEqual(
                        {"week-" + key.split("-week-", 1)[1]
                         for weeks in months.values() for key in weeks},
                        planner.week_starts,
                    )


if __name__ == "__main__":
    unittest.main()
