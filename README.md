# Workforce Scheduler

## Approach

- This is constrained optimization: satisfy the hard rules and minimize wage cost. I considered greedy and local search, then chose CP-SAT to select shifts jointly and prove optimality.
- Run `python run_scheduler.py` to generate shifts, solve, and check `schedule.csv`. Candidate generation, solving, shared helpers, and validation are separated in the code.

## Model

- For each candidate shift, $x_{i,d,s}=1$ if agent $i$ works shift $s$ on date $d$, otherwise 0.
- Candidate generation creates continuous shifts fitting availability, length limits, half-hour boundaries, and open intervals.
- The solver enforces at most one shift per agent per day, weekly hours caps, and coverage at or above demand in every open half-hour.

The objective is to minimize total wage cost:

$$
\min \sum_{i,d,s} x_{i,d,s}\,\mathrm{Duration}(s)\,\mathrm{HourlyCost}(i)
$$

- Costs are scaled by a common factor to give CP-SAT integer coefficients; this preserves which schedule is cheapest.

## Assumptions and key tradeoffs

- Coverage is hard: no open interval may be understaffed. Continuous shifts with minimum lengths can create extra coverage and paid hours.
- I interpret "no split shifts" as at most one continuous shift per agent per day.
- There is one skill group, so any agent can cover demand; availability, cost, and weekly limits vary by agent. I treat scheduled time as paid and productive, and zero demand as closed.
- Breaks, rest periods, preferences, and workload fairness are not modeled because the inputs do not specify them; cost is the sole objective.

## Results

- The 4,888-candidate model reported `OPTIMAL` in about 28 seconds on my machine. With a 120-second limit, slower runs may return `FEASIBLE` (a valid schedule without a proof of optimality).
- The cost-optimal schedule has 311 shifts, 2,074.5 paid hours, and a cost of 52,863.80 input currency units. The separate validator passed.
- The July 14 morning surge is handled by the same coverage rule; no special case is used.

## Next Steps

- Add input and edge-case tests, better infeasibility diagnostics, and any additional workforce rules. The validator checks the saved schedule but reuses shared input loaders.

## Where AI helped and where I made my own decisions

- AI helped me understand CP-SAT and draft code; I chose it after comparing it with greedy and local search.
- I separated candidate generation, solving, shared helpers, and a standalone validator, and checked the saved schedule rather than trusting solver status alone.
- AI suggested `Decimal` for costs. I kept floats for reporting and integer coefficients for CP-SAT; with cent-level input this was a modest implementation choice, not a correction of a major error.

## Self-reported time

**Time spent:** 4h
