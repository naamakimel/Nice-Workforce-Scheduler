import csv
from pathlib import Path

from schedule_common import (
    Agent,
    CandidateShift,
    SLOT_MINUTES,
    format_time,
    load_agents,
    load_demand,
    time_to_minutes,
)


def generate_shifts(
    agents: dict[str, Agent],
    availability_path: Path,
    demand: dict[tuple[str, int], int],
) -> list[CandidateShift]:
    shifts = []

    with availability_path.open(newline="") as file:
        for row in csv.DictReader(file):
            agent_id = row["agent_id"]
            if agent_id not in agents:
                raise ValueError(f"Availability references unknown agent: {agent_id}")

            agent = agents[agent_id]
            date = row["date"]
            window_start = time_to_minutes(row["window_start"])
            window_end = time_to_minutes(row["window_end"])

            if window_end <= window_start:
                raise ValueError(f"Invalid availability window for {agent_id} on {date}")

            for start in range(window_start, window_end, SLOT_MINUTES):
                for length in range(agent.min_slots, agent.max_slots + 1):
                    end = start + length * SLOT_MINUTES
                    if end > window_end:
                        break

                    interval_starts = range(start, end, SLOT_MINUTES)
                    if all(demand[(date, minute)] > 0 for minute in interval_starts):
                        hours = length / 2
                        shifts.append(
                            CandidateShift(
                                agent_id=agent_id,
                                date=date,
                                start=start,
                                end=end,
                                hours=hours,
                                cost=hours * agent.hourly_cost,
                            )
                        )

    return sorted(shifts, key=lambda s: (s.date, s.agent_id, s.start, s.end))


def write_candidate_shifts(shifts: list[CandidateShift], output_path: Path) -> None:
    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["agent_id", "date", "start", "end", "hours", "cost"])
        for shift in shifts:
            writer.writerow(
                [
                    shift.agent_id,
                    shift.date,
                    format_time(shift.start),
                    format_time(shift.end),
                    f"{shift.hours:g}",
                    f"{shift.cost:.2f}",
                ]
            )


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    dataset_dir = project_dir / "dataset"

    agents = load_agents(dataset_dir / "agents.csv")
    demand = load_demand(dataset_dir / "agents_needed.csv")
    shifts = generate_shifts(
        agents=agents,
        availability_path=dataset_dir / "agent_availability.csv",
        demand=demand,
    )

    output_path = project_dir / "candidate_shifts.csv"
    write_candidate_shifts(shifts, output_path)
    print(f"Generated {len(shifts)} candidate shifts: {output_path}")


if __name__ == "__main__":
    main()