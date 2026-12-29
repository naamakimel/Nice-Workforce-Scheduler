# Take-home: Workforce Scheduler

**Role:** Senior Data Scientist, NICE WFM
**Time budget:** 4–6 hours of work, one week elapsed
**Submission:** see end of document

---

## Context

You're working on a real WFM problem: deciding which agents work which half-hour intervals over a planning horizon. We've given you the inputs a scheduler in our world would actually receive, and a clear objective. Your job is to design and implement an algorithm that produces a good schedule.

This is **not** a modeling or analysis task. We are not asking you to forecast demand, train a model, or explore the data. We are asking you to build an algorithm.

## The task

Given a forecasted demand profile and a roster of agents with constraints, produce a schedule that **minimizes total paid hours while meeting the service-level rule**.

We expect you to use AI assistants (Claude, Copilot, ChatGPT, whatever you prefer). We're more interested in how you frame the problem, choose an approach, and evaluate your solution than in how you type code.

## Inputs

You'll find four files in the bundle:

- `agents_needed.csv` — for each half-hour interval over a 14-day horizon, the number of agents required to meet service level. **These numbers were derived upstream from a call-volume forecast plus Erlang/AHT assumptions. You do not need to redo that work — treat these as the demand input.** The contact center is closed when `agents_needed = 0` (operating hours are 07:00–23:00 weekdays, 08:00–23:00 weekends).
- `agents.csv` — the agent roster (45 agents). Columns: `agent_id`, `type` (FT/PT), `min_shift_hours`, `max_shift_hours`, `weekly_hours_cap`, `hourly_cost`.
- `agent_availability.csv` — for each (agent, date), the window during which the agent is available to work. Columns: `agent_id`, `date`, `window_start`, `window_end`. An agent's scheduled shift on a given date must lie entirely within their availability window for that date (or the agent must be unscheduled that date — absence from this file means the agent is unavailable that date).
- `raw_calls.csv` *(optional, for reference)* — the upstream call volumes and average handle times that produced `agents_needed.csv`. **You do not need to use this.** Solving the task only requires `agents_needed.csv` + the roster files.

## Output

Produce three artifacts:

1. **`schedule.csv`** — one row per (agent, interval) where the agent is scheduled to work. Or any equivalent format that unambiguously represents the schedule.
2. **Code** — repo or zipped folder. Any language, any libraries.
3. **`README.md`** (≤ 1 page) covering:
   - Your approach and why
   - Key tradeoffs you made
   - What you'd do with more time
   - Where AI helped and where you overrode or rejected its suggestions
   - Self-reported time spent

## Rules and constraints

- A schedule is feasible only if: every interval has at least the required number of agents on shift; every agent's assignment respects their availability, min/max shift length, weekly cap, and shift continuity (no split shifts); shifts are aligned to half-hour boundaries.
- The service-level rule for this task: **every half-hour interval must be fully staffed** (i.e., coverage ≥ demand). Treat this as a hard constraint.
- Objective: minimize total paid hours (sum of scheduled intervals × 0.5h, weighted by hourly cost).
- Use any solver, library, or technique you want.

## AI policy

- Use AI assistants freely.
- Keep brief notes on where AI was useful, where it was wrong, and where you chose differently. The README is where you tell us about this.
- We will not penalize AI-generated code. We will probe your understanding of it in the live session.

## What we evaluate

- **Framing:** Did you set up the problem cleanly? Did you choose an appropriate method (heuristic, ILP, local search, etc.) and justify it?
- **Correctness:** Is your schedule actually feasible? Did you verify it?
- **Code quality:** Is it readable, structured, and something you'd be willing to hand off?
- **Self-critique:** Does the README honestly call out weaknesses and tradeoffs?
- **AI fluency:** Can you describe what your tools did, where they failed, and what you changed?

We are **not** primarily scoring the absolute cost of your schedule. A simple, honest, well-explained solution beats an opaque, over-engineered one.

## Submission

Send a single archive (zip / git bundle / repo link) containing code, `schedule.csv`, and `README.md` to the recruiting contact at least 24 hours before the live session.

## Live session preview (90 min, separate)

So you know what to expect:

- **~30 min:** walk us through your code and decisions.
- **~45 min:** live extension. We'll introduce a new requirement on the spot and ask you to extend your solution, using AI freely. We're watching how you prompt, evaluate output, and decide what to keep or reject.
- **~15 min:** open Q&A — your questions for us.

Don't pre-build extensions. Come ready to think out loud.
