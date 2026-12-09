from datetime import date

from duty_schedule.models import Doctor, Shift
from duty_schedule.schedule import Schedule, ShiftRuleError


def describe(shift: Shift) -> str:
    kind = "нічна" if shift.is_night else "денна"
    return f"{shift.day:%d.%m.%Y} | {shift.doctor.name} | {kind}"


def main() -> None:
    schedule = Schedule()
    koval = Doctor(1, "Коваль О.")
    bondar = Doctor(2, "Бондар І.")
    start = date(2026, 12, 7)

    print("1. Призначення змін")
    for doctor, day, is_night in (
        (koval, start, True),
        (koval, date(2026, 12, 8), True),
        (koval, date(2026, 12, 10), False),
        (bondar, date(2026, 12, 8), False),
    ):
        print("Призначено:", describe(schedule.assign(doctor, day, is_night)))

    try:
        schedule.assign(koval, date(2026, 12, 9), True)
    except ShiftRuleError as error:
        print("Відхилено 09.12.2026:", error)

    print("\n2. Графік Коваля О. на 07–13.12.2026")
    for shift in schedule.doctor_week(koval, start):
        print(describe(shift))

    print("\n3. Хто чергує 08.12.2026")
    for shift in schedule.on_date(date(2026, 12, 8)):
        print(describe(shift))


if __name__ == "__main__":
    main()
