import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from schedule_common import (
    SLOT_MINUTES,
    load_agents,
    load_demand,
    monday_of,
    time_to_minutes,
)


def validate_schedule(
    schedule_path: Path,
    agents_path: Path,
    availability_path: Path,
    demand_path: Path,
) -> tuple[int, float, float]:
    # Load the roster limits and required staffing used by the checks below.
    agents = load_agents(agents_path)
    demand = load_demand(demand_path)
    availability = {}

    # Index availability by agent and date so each scheduled shift can be checked.
    with availability_path.open(newline="") as file:
        for row in csv.DictReader(file):
            key = (row["agent_id"], row["date"])
            if key in availability:
                raise ValueError(f"Duplicate availability row: {key}")
            availability[key] = (
                time_to_minutes(row["window_start"]),
                time_to_minutes(row["window_end"]),
            )

    coverage = Counter()
    shifts_per_day = set()
    slots_per_week = defaultdict(int)
    total_slots = 0
    total_cost = 0.0
    shift_count = 0

    with schedule_path.open(newline="") as file:
        for row in csv.DictReader(file):
            agent_id = row["agent_id"]
            date_text = row["date"]

            # A scheduled agent must exist in the roster.
            if agent_id not in agents:
                raise ValueError(f"Schedule references unknown agent: {agent_id}")

            # The task allows at most one continuous shift per agent per day.
            day_key = (agent_id, date_text)
            if day_key in shifts_per_day:
                raise ValueError(f"{agent_id} has multiple shifts on {date_text}")
            shifts_per_day.add(day_key)

            # Missing availability means the agent cannot work that date.
            if day_key not in availability:
                raise ValueError(f"{agent_id} is unavailable on {date_text}")
            window_start, window_end = availability[day_key]

            start = time_to_minutes(row["start"])
            end = time_to_minutes(row["end"])

            # Shifts must have positive duration and use half-hour boundaries.
            if end <= start or (end - start) % SLOT_MINUTES:
                raise ValueError(f"Invalid shift times for {agent_id} on {date_text}")

            # The whole shift must fit within that agent's available window.
            if start < window_start or end > window_end:
                raise ValueError(f"Shift falls outside availability for {agent_id} on {date_text}")

            slots = (end - start) // SLOT_MINUTES
            agent = agents[agent_id]

            # Check the roster's minimum and maximum shift lengths.
            if not agent.min_slots <= slots <= agent.max_slots:
                raise ValueError(f"Invalid shift length for {agent_id} on {date_text}")

            # Ensure the hours written in the CSV agree with its start and end.
            expected_hours = slots / 2
            if abs(float(row["hours"]) - expected_hours) > 1e-9:
                raise ValueError(f"Hours do not match shift times for {agent_id} on {date_text}")

            # Count this agent in every half-hour interval the shift covers.
            # The end time is exclusive: 09:00-10:00 covers 09:00 and 09:30.
            for minute in range(start, end, SLOT_MINUTES):
                interval = (date_text, minute)
                if interval not in demand or demand[interval] == 0:
                    raise ValueError(
                        f"Shift includes a closed or unknown interval: "
                        f"{date_text} {minute // 60:02d}:{minute % 60:02d}"
                    )
                coverage[interval] += 1

            # Aggregate weekly hours and cost using the roster's hourly rate.
            week = monday_of(date_text)
            slots_per_week[(agent_id, week)] += slots
            total_slots += slots
            total_cost += expected_hours * agent.hourly_cost
            shift_count += 1

    # Every interval must meet demand; this is a hard feasibility rule.
    understaffed = [
        (interval, required, coverage[interval])
        for interval, required in demand.items()
        if coverage[interval] < required
    ]
    if understaffed:
        interval, required, actual = understaffed[0]
        raise ValueError(
            f"{len(understaffed)} intervals are understaffed; "
            f"first: {interval}, {actual} scheduled, {required} required"
        )

    # Check each agent's total hours separately for each Monday-Sunday week.
    for (agent_id, week), slots in slots_per_week.items():
        if slots > agents[agent_id].weekly_cap_slots:
            raise ValueError(f"{agent_id} exceeds weekly cap for week of {week}")

    # Cost is reported as a metric; it does not determine whether the schedule is valid.
    return shift_count, total_slots / 2, total_cost


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    dataset_dir = project_dir / "dataset"
    parser = argparse.ArgumentParser(description="Check a schedule against the input rules.")
    parser.add_argument(
        "--schedule",
        type=Path,
        default=project_dir / "schedule.csv",
        help="Schedule CSV to validate (default: schedule.csv in the project folder)",
    )
    args = parser.parse_args()

    shift_count, total_hours, total_cost = validate_schedule(
        schedule_path=args.schedule,
        agents_path=dataset_dir / "agents.csv",
        availability_path=dataset_dir / "agent_availability.csv",
        demand_path=dataset_dir / "agents_needed.csv",
    )
    print(
        f"Schedule validation passed: {shift_count} shifts, "
        f"{total_hours:.1f} hours, estimated cost {total_cost:.2f}."
    )


if __name__ == "__main__":
    main()
