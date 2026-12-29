"""Exercise qstat -T formatting with synthetic job data."""

import unittest
from datetime import datetime
from unittest.mock import patch

from qscache import qscache


class EstimatedStartTimeTest(unittest.TestCase):
    def assert_start_time(self, now, start, default, wide):
        with patch.object(qscache, "DT_NOW", now):
            for mode, expected in (("default", default), ("wide", wide)):
                with self.subTest(mode=mode, start=start):
                    job = {"estimated": {"start_time": start.strftime("%c")}}
                    result = qscache.altair_dict(job, process_start=mode)
                    self.assertEqual(result["estimated"]["start_time"], expected)

    def test_same_day_of_different_month(self):
        start = datetime(2026, 9, 15, 12)
        self.assert_start_time(datetime(2026, 8, 15), start,
                               start.strftime("%b"), start.strftime("%a %b %d %H:%M"))

    def test_week_boundary_across_new_year(self):
        now = datetime(2026, 12, 29, 18)
        soon = datetime(2027, 1, 4, 10)
        later = datetime(2027, 1, 5, 10)
        self.assert_start_time(now, soon, soon.strftime("%a")[:2] + " 10",
                               soon.strftime("%a %H:%M"))
        self.assert_start_time(now, later, "2027", later.strftime("%c"))

    def test_today_and_past(self):
        now = datetime(2026, 12, 29, 18)
        self.assert_start_time(now, now.replace(hour=17), "--", "--")
        self.assert_start_time(now, now, "--", "--")
        self.assert_start_time(now, now.replace(hour=19), "19:00", "Today 19:00")
