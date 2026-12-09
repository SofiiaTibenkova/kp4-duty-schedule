from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Doctor:
    id: int
    name: str


@dataclass(frozen=True)
class Shift:
    doctor: Doctor
    day: date
    is_night: bool
