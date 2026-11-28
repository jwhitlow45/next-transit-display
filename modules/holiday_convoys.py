"""The departure convoy for each holiday and season, chosen by date, see ENABLE_HOLIDAY_CONVOYS

Days without a theme drive the convoy DEPARTURE_ANIMATION_SPRITES configures.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable

_MONDAY, _FRIDAY, _SUNDAY = 0, 4, 6

# the first day of the Lunar New Year, which follows the moon so has no simple rule. The theme skips years past the
# end of this table
_LUNAR_NEW_YEAR_BY_YEAR = {
    2026: date(2026, 2, 17),
    2027: date(2027, 2, 6),
    2028: date(2028, 1, 26),
    2029: date(2029, 2, 13),
    2030: date(2030, 2, 3),
    2031: date(2031, 1, 23),
    2032: date(2032, 2, 11),
    2033: date(2033, 1, 31),
    2034: date(2034, 2, 19),
    2035: date(2035, 2, 8),
    2036: date(2036, 1, 28),
    2037: date(2037, 2, 15),
    2038: date(2038, 2, 4),
    2039: date(2039, 1, 24),
    2040: date(2040, 2, 12),
}


@dataclass(frozen=True)
class HolidayTheme:
    name: str
    # leading sprite first, as in DEPARTURE_ANIMATION_SPRITES
    sprite_names: tuple[str, ...]
    # the first and last day it runs around a year's holiday, or None in a year it doesn't run
    dates: Callable[[int], tuple[date, date] | None]


def _nth_weekday(year: int, month: int, weekday: int, n: int):
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _weekend_of(day: date):
    """The weekend a fixed-date holiday runs: the Friday to Sunday it falls in, the Saturday to Monday when it is a
    Monday, and from the Saturday before when it falls Tuesday to Thursday"""
    weekday = day.weekday()
    if weekday == _MONDAY:
        return day - timedelta(days=2), day
    if weekday >= _FRIDAY:
        return day - timedelta(days=weekday - _FRIDAY), day + timedelta(days=_SUNDAY - weekday)
    return day - timedelta(days=weekday + 2), day


def easter(year: int):
    """Easter Sunday in the Gregorian calendar, by the anonymous Gregorian algorithm (Meeus, Jones, Butcher), whose
    single letter names it keeps"""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 22 * l) // 451
    month, day_index = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day_index + 1)


def _new_years(year: int):
    # from New Year's Eve, which falls in the year before, through New Year's Day's weekend
    return date(year - 1, 12, 31), _weekend_of(date(year, 1, 1))[1]


def _lunar_new_year(year: int):
    lunar_new_year = _LUNAR_NEW_YEAR_BY_YEAR.get(year)
    return _weekend_of(lunar_new_year) if lunar_new_year is not None else None


def _easter(year: int):
    easter_sunday = easter(year)
    return easter_sunday - timedelta(days=2), easter_sunday


def _independence_day(year: int):
    fourth = date(year, 7, 4)
    first, last = _weekend_of(fourth)
    # Pride has all of June, so a midweek Fourth's weekend starts on July 1 rather than the Saturday before
    first = max(first, date(year, 7, 1))
    # a Sunday Fourth is observed on the Monday, so the weekend runs through the day off
    return first, (last + timedelta(days=1) if fourth.weekday() == _SUNDAY else last)


# overlapping themes give way to the shortest, so a holiday weekend wins over its month. Equally short ones give
# way to the one listed first
HOLIDAY_THEMES = (
    HolidayTheme("New Year's", ("FIREWORK", "GOLD_ROCKET", "CORK", "PARTY_BUS"), _new_years),
    HolidayTheme(
        "MLK weekend",
        ("DOVE", "DOVE_DOWN", "DOVE_UP", "DOVE_DOWN"),
        lambda year: _weekend_of(_nth_weekday(year, 1, _MONDAY, 3)),
    ),
    HolidayTheme("Lunar New Year", ("LANTERN", "DRAGON", "LANTERN"), _lunar_new_year),
    HolidayTheme(
        "Valentine's Day", ("CUPID_ARROW", "LOVE_TRAIN", "ROSE", "HEART"), lambda year: _weekend_of(date(year, 2, 14))
    ),
    HolidayTheme(
        "St. Patrick's Day",
        ("SHAMROCK", "LEPRECHAUN", "GOLD_COIN", "GOLD_COIN_EDGE"),
        lambda year: _weekend_of(date(year, 3, 17)),
    ),
    HolidayTheme(
        "April Fools' Day",
        ("UPSIDE_DOWN_BUS", "UPSIDE_DOWN_STREETCAR", "UPSIDE_DOWN_SUBWAY_CAR"),
        lambda year: (date(year, 4, 1), date(year, 4, 1)),
    ),
    HolidayTheme("Easter", ("BUNNY", "EGG", "CHICK", "EGG"), _easter),
    HolidayTheme("Independence Day", ("FIREWORK_USA", "ROCKET", "EAGLE", "ROCKET"), _independence_day),
    HolidayTheme(
        "Labor Day",
        ("DUMP_TRUCK", "CEMENT_MIXER", "EXCAVATOR"),
        lambda year: _weekend_of(_nth_weekday(year, 9, _MONDAY, 1)),
    ),
    # San Francisco's Fleet Week air show, which has fallen on Indigenous Peoples' Day weekend every recent year
    HolidayTheme(
        "Fleet Week",
        ("BLUE_ANGEL", "BLUE_ANGEL", "BLUE_ANGEL", "NAVY_SHIP"),
        lambda year: _weekend_of(_nth_weekday(year, 10, _MONDAY, 2)),
    ),
    HolidayTheme(
        "Christmas", ("RUDOLPH", "REINDEER", "SLEIGH", "GIFT"), lambda year: (date(year, 12, 1), date(year, 12, 30))
    ),
    HolidayTheme(
        "Snowboarding",
        ("SNOWFLAKE", "SNOWBOARDER", "SNOWBOARDER", "SNOWMAN"),
        lambda year: (date(year, 1, 1), date(year, 1, 31)),
    ),
    HolidayTheme(
        "Pride", ("PRIDE_FLAG", "RAINBOW_BUS", "RAINBOW_STREETCAR"), lambda year: (date(year, 6, 1), date(year, 6, 30))
    ),
    HolidayTheme(
        "Halloween",
        ("BAT", "HEARSE", "PUMPKIN_COACH", "GHOST_BUS"),
        lambda year: (date(year, 10, 1), date(year, 10, 31)),
    ),
    HolidayTheme(
        "Thanksgiving",
        ("AUTUMN_LEAF", "TURKEY", "MAYFLOWER", "PUMPKIN_PIE"),
        lambda year: (date(year, 11, 1), date(year, 11, 30)),
    ),
)


def holiday_theme_on(day: date) -> HolidayTheme | None:
    """The theme running on day, or None on a day without one"""
    running = []
    for order, theme in enumerate(HOLIDAY_THEMES):
        # a theme can start in the year before its holiday, as New Year's does
        for year in (day.year, day.year + 1):
            dates = theme.dates(year)
            if dates is not None and dates[0] <= day <= dates[1]:
                running.append((dates[1] - dates[0], order, theme))
    return min(running, key=lambda candidate: candidate[:2])[2] if running else None
