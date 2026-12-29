# Take-home dataset

Generated for the WFM scheduling take-home. Horizon: 14 days starting Monday 2026-07-06.

## Files

### `agents_needed.csv`
Half-hourly demand. `agents_needed = 0` means the center is closed.
- `timestamp` (ISO, half-hour start)
- `agents_needed` (integer)

### `agents.csv`
The roster — 45 agents (28 FT + 17 PT).
- `agent_id` (e.g., `A001`)
- `type` — `FT` or `PT`
- `min_shift_hours`, `max_shift_hours` — bounds for a single shift on a given day
- `weekly_hours_cap` — max scheduled hours in any 7-day window (Mon–Sun)
- `hourly_cost` — currency-per-hour the agent costs

### `agent_availability.csv`
For each (agent, date), the window during which the agent could work.
- `agent_id`
- `date` (ISO date)
- `window_start`, `window_end` (HH:MM)

An agent's assigned shift on a given date must lie entirely inside their availability window for that date. **If an (agent, date) row is missing, the agent is unavailable on that date.**

### `raw_calls.csv` (optional / reference only)
The upstream call volume + AHT used to derive `agents_needed.csv`. Not required for the task.
- `timestamp`, `calls`, `avg_handle_time_sec`

## Operating context

- Operating hours: 07:00–23:00 weekdays, 08:00–23:00 weekends
- Single channel, single skill
- Half-hour interval granularity
- Shifts: contiguous (no split shifts), aligned to 30-min boundaries
- A planted event: there is one demand surge baked into the data — finding and handling it is part of the task

## Sanity numbers

- Peak interval demand: 19 agents
- Mean demand during open hours: ~8.8 agents
- Total demand: ~1937 agent-hours over the horizon
- Total available agent-hours (constraint-bounded): ~2920
