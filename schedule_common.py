import csv
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


SLOT_MINUTES = 30


@dataclass(frozen=True)
class Agent:
    min_slots: int
    max_slots: int
    weekly_cap_slots: int
    hourly_cost: float


@dataclass(frozen=True)
class CandidateShift:
    agent_id: str
    date: str
    start: int
    end: int
    hours: float
    cost: float


def hours_to_slots(value: str) -> int:
    slots = float(value) * 2
    if not slots.is_integer():
        raise ValueError(f"Shift length must use half-hour increments: {value}")
    return int(slots)


def time_to_minutes(value: str) -> int:
    hour, minute = map(int, value.split(":"))
    minutes = hour * 60 + minute
    if minute not in (0, 30):
        raise ValueError(f"Time must be aligned to a half-hour: {value}")
    return minutes


def format_time(minutes: int) -> str:
    if minutes == 24 * 60:
        return "24:00"
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def monday_of(date_text: str) -> str:
    day = date.fromisoformat(date_text)
    monday = day - timedelta(days=day.weekday())
    return monday.isoformat()


def load_agents(path: Path) -> dict[str, Agent]:
    agents = {}
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            agent_id = row["agent_id"]
            if agent_id in agents:
                raise ValueError(f"Duplicate agent in roster: {agent_id}")
            agents[agent_id] = Agent(
                min_slots=hours_to_slots(row["min_shift_hours"]),
                max_slots=hours_to_slots(row["max_shift_hours"]),
                weekly_cap_slots=hours_to_slots(row["weekly_hours_cap"]),
                hourly_cost=float(row["hourly_cost"]),
            )
    return agents


def load_demand(path: Path) -> dict[tuple[str, int], int]:
    demand = {}
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            timestamp = row["timestamp"]
            date_text, time_text = timestamp.split("T")
            minute = time_to_minutes(time_text[:5])
            key = (date_text, minute)
            if key in demand:
                raise ValueError(f"Duplicate demand interval: {timestamp}")
            demand[key] = int(row["agents_needed"])

    dates = {date_text for date_text, _ in demand}
    expected_minutes = set(range(0, 24 * 60, SLOT_MINUTES))
    for date_text in dates:
        actual_minutes = {
            minute for day, minute in demand if day == date_text
        }
        if actual_minutes != expected_minutes:
            raise ValueError(f"Demand data is incomplete for {date_text}")

    return demand
