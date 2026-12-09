from datetime import date

from .models import Doctor, Shift


class ShiftRuleError(ValueError):
    """Призначення порушує правило графіка."""


class Schedule:
    def __init__(self) -> None:
        self._shifts: list[Shift] = []

    def assign(self, doctor: Doctor, day: date, is_night: bool) -> Shift:
        own = [s for s in self._shifts if s.doctor.id == doctor.id]
        if any(s.day == day for s in own):
            raise ShiftRuleError("Лікар уже має зміну на цю дату.")

        if is_night:
            # Перевіряємо всі нічні зміни, включно з новою,
            # незалежно від порядку їх призначення.
            nights = sorted([s.day for s in own if s.is_night] + [day])
            streak = 1
            for previous, current in zip(nights, nights[1:]):
                if (current - previous).days == 1:
                    streak += 1
                else:
                    streak = 1
                if streak > 2:
                    raise ShiftRuleError("Не більше двох нічних змін поспіль.")

        shift = Shift(doctor, day, is_night)
        self._shifts.append(shift)
        return shift

    def doctor_week(self, doctor: Doctor, week_start: date) -> tuple[Shift, ...]:
        return tuple(sorted(
            (s for s in self._shifts
             if s.doctor.id == doctor.id
             and 0 <= (s.day - week_start).days < 7),
            key=lambda s: s.day,
        ))

    def on_date(self, day: date) -> tuple[Shift, ...]:
        return tuple(sorted(
            (s for s in self._shifts if s.day == day),
            key=lambda s: s.doctor.id,
        ))
