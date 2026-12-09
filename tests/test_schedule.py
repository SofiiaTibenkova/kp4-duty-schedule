from datetime import date, timedelta

import pytest

from duty_schedule.models import Doctor, Shift
from duty_schedule.schedule import Schedule, ShiftRuleError


START = date(2026, 12, 7)
KOVAL = Doctor(1, "Коваль О.")
BONDAR = Doctor(2, "Бондар І.")


def test_assign_shift():
    schedule = Schedule()
    shift = schedule.assign(KOVAL, START, False)
    assert shift == Shift(KOVAL, START, False)
    assert schedule.on_date(START) == (shift,)


def test_doctor_week_filters_and_sorts():
    schedule = Schedule()
    last = schedule.assign(KOVAL, START + timedelta(days=6), True)
    first = schedule.assign(KOVAL, START, False)
    schedule.assign(KOVAL, START - timedelta(days=1), False)
    schedule.assign(KOVAL, START + timedelta(days=7), False)
    schedule.assign(BONDAR, START, False)
    assert schedule.doctor_week(KOVAL, START) == (first, last)


def test_on_date_returns_all_doctors_only_on_date():
    schedule = Schedule()
    second = schedule.assign(BONDAR, START, True)
    first = schedule.assign(KOVAL, START, False)
    schedule.assign(KOVAL, START + timedelta(days=1), False)
    assert schedule.on_date(START) == (first, second)


def test_two_consecutive_nights_are_allowed():
    schedule = Schedule()
    first = schedule.assign(KOVAL, START, True)
    second = schedule.assign(KOVAL, START + timedelta(days=1), True)
    assert schedule.doctor_week(KOVAL, START) == (first, second)


@pytest.mark.parametrize("offsets", [(0, 1, 2), (0, 2, 1), (2, 1, 0)])
def test_third_consecutive_night_is_rejected(offsets):
    schedule = Schedule()
    for offset in offsets[:2]:
        schedule.assign(KOVAL, START + timedelta(days=offset), True)
    before = schedule.doctor_week(KOVAL, START)
    rejected = START + timedelta(days=offsets[2])
    with pytest.raises(ShiftRuleError, match="Не більше двох нічних змін поспіль"):
        schedule.assign(KOVAL, rejected, True)
    assert schedule.doctor_week(KOVAL, START) == before
    assert schedule.on_date(rejected) == ()


def test_day_shift_breaks_night_streak():
    schedule = Schedule()
    shifts = tuple(schedule.assign(KOVAL, START + timedelta(days=i), night)
                   for i, night in enumerate((True, True, False, True, True)))
    assert schedule.doctor_week(KOVAL, START) == shifts


def test_free_day_breaks_night_streak():
    schedule = Schedule()
    shifts = tuple(schedule.assign(KOVAL, START + timedelta(days=i), True)
                   for i in (0, 1, 3, 4))
    assert schedule.doctor_week(KOVAL, START) == shifts


def test_night_limit_is_independent_for_each_doctor():
    schedule = Schedule()
    schedule.assign(KOVAL, START, True)
    schedule.assign(KOVAL, START + timedelta(days=1), True)
    shift = schedule.assign(BONDAR, START + timedelta(days=2), True)
    assert schedule.on_date(START + timedelta(days=2)) == (shift,)


def test_duplicate_date_is_rejected_for_same_doctor_id():
    schedule = Schedule()
    first = schedule.assign(KOVAL, START, False)
    with pytest.raises(ShiftRuleError, match="уже має зміну"):
        schedule.assign(Doctor(1, "Коваль О."), START, True)
    assert schedule.on_date(START) == (first,)


def test_empty_queries():
    schedule = Schedule()
    assert schedule.doctor_week(KOVAL, START) == ()
    assert schedule.on_date(START) == ()


def test_night_streak_across_week_boundary():
    schedule = Schedule()
    schedule.assign(KOVAL, START - timedelta(days=2), True)
    schedule.assign(KOVAL, START - timedelta(days=1), True)
    with pytest.raises(ShiftRuleError, match="Не більше двох нічних змін поспіль"):
        schedule.assign(KOVAL, START, True)
    assert schedule.doctor_week(KOVAL, START) == ()
