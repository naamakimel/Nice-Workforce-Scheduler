from pathlib import Path

from generate_shifts import (
    generate_shifts,
    write_candidate_shifts,
)
from schedule_common import load_agents, load_demand
from solve_schedule import solve_schedule
from validate_schedule import validate_schedule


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

    candidate_path = project_dir / "candidate_shifts.csv"
    write_candidate_shifts(shifts, candidate_path)
    print(f"Generated {len(shifts)} candidate shifts: {candidate_path}")

    output_path = project_dir / "schedule.csv"
    solve_schedule(
        shifts=shifts,
        agents=agents,
        demand=demand,
        output_path=output_path,
    )
    shift_count, total_hours, total_cost = validate_schedule(
        schedule_path=output_path,
        agents_path=dataset_dir / "agents.csv",
        availability_path=dataset_dir / "agent_availability.csv",
        demand_path=dataset_dir / "agents_needed.csv",
    )
    print(
        f"Independent validation passed: {shift_count} shifts, "
        f"{total_hours:.1f} hours, estimated cost {total_cost:.2f}."
    )


if __name__ == "__main__":
    main()
