# AI Algorithms Project — University Timetabling

Weekly timetable generator for 4th & 5th year students (AI, Software Engineering, Networks).

| Task | Algorithm | Status |
|---|---|---|
| Task 1 — Valid timetable | DFS + backtracking | Done |
| Task 2 — Best timetable | Uniform Cost Search | Planned |
| Task 3 — Faster methods | Research + heuristic method | Planned |

---

## Requirements

| Item | Version |
|---|---|
| Python | 3.14 (developed with 3.14.6) |
| matplotlib | 3.11.2 (used only for plots) |

Everything else is the Python standard library.

```bash
source .venv/bin/activate        # or call .venv/bin/python directly
pip install matplotlib           # already installed in .venv
```

## Running

```bash
.venv/bin/python task1.py                    # all test cases (static order)
.venv/bin/python task1.py 4                  # only case 4
.venv/bin/python task1.py case.json          # a custom problem (format below)
.venv/bin/python task1.py --order mrv        # pick sessions by fewest legal moves
```

Flags: `--order static` (default, longest sessions first) or `--order mrv` (most constrained session first; same solutions, slower on these cases because every node scans all remaining sessions).

The console prints the schedule of every cohort, the constraint check result, and the run statistics.

## Outputs

`outputs/` is **gitignored**, so it does not exist after a fresh clone — run the program once to generate it. Each run recreates:

| File | Content |
|---|---|
| `outputs/task1_timetables.pdf` | One timetable page per cohort per feasible case |
| `outputs/task1_performance.png` | Execution time, peak memory and search nodes per case |

---

## Task 1 — `task1.py`

**State-space model**
- **State:** immutable tuple — `None` (unscheduled) or `(day, hour, room)` per session.
- **Initial state:** all `None`.
- **Goal:** no `None` left.
- **Transitions:** `legal_moves(...)` → placements satisfying all hard constraints; `apply_move(...)` → successor state.
- **Constraints:** no student-group / staff / room overlap, correct room type, staff presence and room availability windows.
- **Search:** DFS + backtracking over states, fixed longest-first session order by default (`--order mrv` switches to most-constrained-first), dead-end pruning when a session has no legal move.
- **Pre-check:** `precheck(...)` compares required hours against staff presence, room capacity and the length of the week before searching; impossible instances are reported with the exact reason instead of being searched blindly.
- **Validation:** `check(...)` independently verifies every hard constraint from scratch; `self_test(...)` corrupts a valid timetable (wrong room type, student overlap) to prove the checker actually catches violations.
- **Metrics:** nodes, placements tried, backtracks, max recursion depth, move evaluations, ordering time, wall time and peak memory (`tracemalloc`).
- **Display:** per-cohort grid of days × hours with course, lecture/group, room and instructor; the same grid is written to the PDF.

**Problem data**
- Sun–Thu, 8:30–17:30, 1-hour slots (9 slots/day).
- Each course: 1 lecture for the whole cohort (hall) + 1 practical per group (lab), 2–3 hours each.
- Lectures occupy all groups of a cohort; practicals occupy only their own group.

**Test cases**

| # | Case | Sessions | Time | Memory | Nodes | Backtracks | Result |
|---|---|---|---|---|---|---|---|
| 1 | Year 4, AI only | 12 | 0.01 s | 129 KB | 12 | 0 | Valid |
| 2 | Year 4, AI + SE | 21 | 0.02 s | 306 KB | 21 | 0 | Valid |
| 3 | Year 4, all 3 specializations + restrictions | 30 | 0.03 s | 448 KB | 30 | 0 | Valid |
| 4 | Full years 4 + 5 (3 groups in AI-4) | 76 | 0.09 s | 2630 KB | 76 | 0 | Valid |
| 5 | Impossible (engineer under-available) | 6 | 0.00 s | — | 0 | — | Pre-check: needs 8 h, present only 2 h |

With `--order mrv`, cases 1–4 still solve with 0 backtracks, but case 4 takes about 2.6 s because ~98% of the time goes into scanning candidate moves at every node (2,926 move evaluations vs 76).

## Custom JSON format

All fields optional except `type`, `cohorts` and `courses`.

```json
{
  "cohorts": {"AI-4": 2},
  "staff": {"Dr. Basel": {"role": "doctor", "days": [0,1,2,3,4], "hours": [0,9]}},
  "rooms": {"H1": {"type": "hall"}, "L1": {"type": "lab"}},
  "courses": [{"code": "AI401 ML", "cohort": "AI-4", "doctor": "Dr. Basel",
               "lecture": 2, "engineer": "Eng. Omar", "practical": 2}]
}
```

- `days`: `0=Sun … 4=Thu`
- `hours`: `[start, end)` slot indices, `0=8:30 … 8=16:30`
- `cohorts`: cohort → number of practical groups
