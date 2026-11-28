import unittest
from datetime import date, timedelta

from modules.holiday_convoys import HOLIDAY_THEMES, _weekend_of, easter, holiday_theme_on
from modules.sprites import SPRITES_BY_NAME


def _theme_name(day: date):
    theme = holiday_theme_on(day)
    return theme.name if theme is not None else None


def _runs(first: date, last: date):
    """Each stretch of days from first to last showing one theme, as (first day, last day, theme name)"""
    runs: list[tuple[date, date, str | None]] = []
    day = first
    while day <= last:
        name = _theme_name(day)
        if runs and runs[-1][2] == name:
            runs[-1] = (runs[-1][0], day, name)
        else:
            runs.append((day, day, name))
        day += timedelta(days=1)
    return runs


class ScheduleTest(unittest.TestCase):
    def test_the_approved_schedule_from_thanksgiving_2026_through_2027(self):
        self.assertEqual(
            _runs(date(2026, 11, 27), date(2027, 12, 31)),
            [
                (date(2026, 11, 27), date(2026, 11, 30), "Thanksgiving"),
                (date(2026, 12, 1), date(2026, 12, 30), "Christmas"),
                (date(2026, 12, 31), date(2027, 1, 3), "New Year's"),
                (date(2027, 1, 4), date(2027, 1, 15), "Snowboarding"),
                (date(2027, 1, 16), date(2027, 1, 18), "MLK weekend"),
                (date(2027, 1, 19), date(2027, 1, 31), "Snowboarding"),
                (date(2027, 2, 1), date(2027, 2, 4), None),
                (date(2027, 2, 5), date(2027, 2, 7), "Lunar New Year"),
                (date(2027, 2, 8), date(2027, 2, 11), None),
                (date(2027, 2, 12), date(2027, 2, 14), "Valentine's Day"),
                (date(2027, 2, 15), date(2027, 3, 12), None),
                (date(2027, 3, 13), date(2027, 3, 17), "St. Patrick's Day"),
                (date(2027, 3, 18), date(2027, 3, 25), None),
                (date(2027, 3, 26), date(2027, 3, 28), "Easter"),
                (date(2027, 3, 29), date(2027, 3, 31), None),
                (date(2027, 4, 1), date(2027, 4, 1), "April Fools' Day"),
                (date(2027, 4, 2), date(2027, 5, 31), None),
                (date(2027, 6, 1), date(2027, 6, 30), "Pride"),
                (date(2027, 7, 1), date(2027, 7, 1), None),
                (date(2027, 7, 2), date(2027, 7, 5), "Independence Day"),
                (date(2027, 7, 6), date(2027, 9, 3), None),
                (date(2027, 9, 4), date(2027, 9, 6), "Labor Day"),
                (date(2027, 9, 7), date(2027, 9, 30), None),
                (date(2027, 10, 1), date(2027, 10, 8), "Halloween"),
                (date(2027, 10, 9), date(2027, 10, 11), "Fleet Week"),
                (date(2027, 10, 12), date(2027, 10, 31), "Halloween"),
                (date(2027, 11, 1), date(2027, 11, 30), "Thanksgiving"),
                (date(2027, 12, 1), date(2027, 12, 30), "Christmas"),
                (date(2027, 12, 31), date(2027, 12, 31), "New Year's"),
            ],
        )

    def test_a_shorter_theme_wins_where_two_overlap(self):
        # 2029's Easter Sunday is April Fools' Day, and its Lunar New Year falls the Tuesday before Valentine's Day
        self.assertEqual(_theme_name(date(2029, 3, 31)), "Easter")
        self.assertEqual(_theme_name(date(2029, 4, 1)), "April Fools' Day")
        self.assertEqual(
            _runs(date(2029, 2, 10), date(2029, 2, 14)),
            [
                (date(2029, 2, 10), date(2029, 2, 13), "Lunar New Year"),
                (date(2029, 2, 14), date(2029, 2, 14), "Valentine's Day"),
            ],
        )

    def test_new_years_runs_from_new_years_eve_through_new_years_day_weekend(self):
        # 2028 starts on a Saturday, 2030 on a Tuesday
        self.assertEqual(
            _runs(date(2027, 12, 31), date(2028, 1, 3))[0], (date(2027, 12, 31), date(2028, 1, 2), "New Year's")
        )
        self.assertEqual(
            _runs(date(2029, 12, 31), date(2030, 1, 2))[0], (date(2029, 12, 31), date(2030, 1, 1), "New Year's")
        )

    def test_a_saturday_fourth_runs_its_weekend_and_a_sunday_fourth_the_monday_off_too(self):
        self.assertEqual(
            _runs(date(2026, 7, 2), date(2026, 7, 6))[1], (date(2026, 7, 3), date(2026, 7, 5), "Independence Day")
        )
        self.assertEqual(
            _runs(date(2027, 7, 1), date(2027, 7, 6))[1], (date(2027, 7, 2), date(2027, 7, 5), "Independence Day")
        )

    def test_a_midweek_fourth_leaves_june_to_pride(self):
        # 2030's Fourth is a Thursday, so its weekend would start on Saturday, June 29
        self.assertEqual(
            _runs(date(2030, 6, 28), date(2030, 7, 5)),
            [
                (date(2030, 6, 28), date(2030, 6, 30), "Pride"),
                (date(2030, 7, 1), date(2030, 7, 4), "Independence Day"),
                (date(2030, 7, 5), date(2030, 7, 5), None),
            ],
        )

    def test_equally_long_themes_go_to_the_one_listed_first(self):
        # 2037's Lunar New Year and Valentine's Day share Friday, February 13 to Sunday the 15th
        self.assertEqual(
            _runs(date(2037, 2, 13), date(2037, 2, 15)), [(date(2037, 2, 13), date(2037, 2, 15), "Lunar New Year")]
        )

    def test_lunar_new_year_skips_years_past_its_table(self):
        self.assertEqual(_theme_name(date(2040, 2, 12)), "Lunar New Year")
        self.assertNotIn("Lunar New Year", {name for *_, name in _runs(date(2041, 1, 1), date(2041, 2, 28))})

    def test_every_theme_drives_sprites_that_exist(self):
        for theme in HOLIDAY_THEMES:
            with self.subTest(theme.name):
                self.assertTrue(1 <= len(theme.sprite_names) <= 6)
                self.assertTrue(all(sprite_name in SPRITES_BY_NAME for sprite_name in theme.sprite_names))


class WeekendOfTest(unittest.TestCase):
    def test_each_weekday(self):
        # the week of Monday, March 15, 2027
        expected = {
            date(2027, 3, 15): (date(2027, 3, 13), date(2027, 3, 15)),  # Monday: Saturday to Monday
            date(2027, 3, 16): (date(2027, 3, 13), date(2027, 3, 16)),  # Tuesday: from the Saturday before
            date(2027, 3, 17): (date(2027, 3, 13), date(2027, 3, 17)),  # Wednesday
            date(2027, 3, 18): (date(2027, 3, 13), date(2027, 3, 18)),  # Thursday
            date(2027, 3, 19): (date(2027, 3, 19), date(2027, 3, 21)),  # Friday: Friday to Sunday
            date(2027, 3, 20): (date(2027, 3, 19), date(2027, 3, 21)),  # Saturday
            date(2027, 3, 21): (date(2027, 3, 19), date(2027, 3, 21)),  # Sunday
        }
        for day, weekend in expected.items():
            with self.subTest(day.strftime("%A")):
                self.assertEqual(_weekend_of(day), weekend)


class EasterTest(unittest.TestCase):
    def test_known_easter_sundays(self):
        for easter_sunday in (
            date(2024, 3, 31),
            date(2025, 4, 20),
            date(2026, 4, 5),
            date(2027, 3, 28),
            date(2028, 4, 16),
            date(2029, 4, 1),
            date(2038, 4, 25),  # the latest it can fall
            date(2285, 3, 22),  # the earliest
        ):
            with self.subTest(easter_sunday.year):
                self.assertEqual(easter(easter_sunday.year), easter_sunday)


if __name__ == "__main__":
    unittest.main()
