import csv
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model

from schedule_common import (
    Agent,
    CandidateShift,
    SLOT_MINUTES,
    format_time,
    monday_of,
)


def solve_schedule(
    shifts: list[CandidateShift],
    agents: dict[str, Agent],
    demand: dict[tuple[str, int], int],
    output_path: Path,
) -> list[CandidateShift]:
    model = cp_model.CpModel()

    # Each Boolean means whether that candidate shift is selected.
    choose_shift = [
        model.NewBoolVar(f"choose_shift_{index}")
        for index in range(len(shifts))
    ]

    shifts_per_agent_day = defaultdict(list)
    shifts_per_agent_week = defaultdict(list)
    covering_each_interval = defaultdict(list)

    for index, shift in enumerate(shifts):
        shifts_per_agent_day[(shift.agent_id, shift.date)].append(index)
        shifts_per_agent_week[
            (shift.agent_id, monday_of(shift.date))
        ].append(index)
        for minute in range(shift.start, shift.end, SLOT_MINUTES):
            covering_each_interval[(shift.date, minute)].append(index)

    # An agent can work at most one continuous shift on any date.
    for indexes in shifts_per_agent_day.values():
        model.Add(sum(choose_shift[index] for index in indexes) <= 1)

    # Total shift length in each Monday-Sunday week must stay under the agent's cap.
    for (agent_id, week), indexes in shifts_per_agent_week.items():
        model.Add(
            sum(
                ((shifts[index].end - shifts[index].start) // SLOT_MINUTES)
                * choose_shift[index]
                for index in indexes
            )
            <= agents[agent_id].weekly_cap_slots
        )

    # Staffing demand is a hard lower bound for every half-hour interval.
    for interval, required in demand.items():
        if required == 0:
            continue
        indexes = covering_each_interval.get(interval, [])
        if not indexes:
            raise ValueError(
                f"No candidate shift can cover required interval {interval}"
            )
        model.Add(sum(choose_shift[index] for index in indexes) >= required)

    # Rate in cents/hour * half-hour slots is 200 * shift cost in input units.
    # This common scale keeps coefficients integral without changing the optimum.
    model.Minimize(
        sum(
            round(agents[shift.agent_id].hourly_cost * 100)
            * ((shift.end - shift.start) // SLOT_MINUTES)
            * choose_shift[index]
            for index, shift in enumerate(shifts)
        )
    )

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 120
    solver.parameters.num_search_workers = 8
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log_path = output_path.with_name("solver.log")
    with log_path.open("w") as log_file:
        def write_solver_log(message: str) -> None:
            log_file.write(message.rstrip() + "\n")
            log_file.flush()

        solver.log_callback = write_solver_log
        status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(f"Solver did not find a schedule: {solver.StatusName(status)}")

    selected_shifts = [
        shift
        for index, shift in enumerate(shifts)
        if solver.Value(choose_shift[index])
    ]

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["agent_id", "date", "start", "end", "hours", "hourly_cost", "shift_cost"]
        )
        for shift in selected_shifts:
            hourly_cost = agents[shift.agent_id].hourly_cost
            hours = shift.hours
            writer.writerow(
                [
                    shift.agent_id,
                    shift.date,
                    format_time(shift.start),
                    format_time(shift.end),
                    f"{hours:g}",
                    f"{hourly_cost:.2f}",
                    f"{hours * hourly_cost:.2f}",
                ]
            )

    print(f"Solver status: {solver.StatusName(status)}")
    print(
        f"Objective cost: {solver.ObjectiveValue() / 200:,.2f}, "
        f"best lower bound: {solver.BestObjectiveBound() / 200:,.2f}"
    )
    print(f"Schedule written to {output_path}")
    return selected_shifts
