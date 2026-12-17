import unittest
from datetime import datetime, timedelta, timezone

from collector.publish_window import publication_window


class PublicationWindowTests(unittest.TestCase):
    def test_each_day_in_december(self):
        for year in (2026, 2027, 2032):
            for day in range(1, 32):
                self.assertEqual(
                    publication_window(datetime(year, 12, day, 12, tzinfo=timezone.utc)),
                    {"publish": "true", "year": str(year), "day": f"{year}-12-{day:02d}"},
                )

    def test_every_offseason_day_is_frozen(self):
        day = datetime(2028, 1, 1, tzinfo=timezone.utc)
        while day.month != 12:
            self.assertEqual(publication_window(day), {"publish": "false"})
            self.assertEqual(publication_window(day, "2028"), {"publish": "false"})
            day += timedelta(days=1)

    def test_utc_boundary_and_requested_year(self):
        est = timezone(timedelta(hours=-5))
        now = datetime(2026, 12, 31, 18, 59, tzinfo=est)
        self.assertEqual(publication_window(now, "2026")["day"], "2026-12-31")
        self.assertEqual(publication_window(now + timedelta(minutes=1)), {"publish": "false"})
        with self.assertRaises(ValueError):
            publication_window(now, "2025")
