# AI Algorithms Project — University Timetabling

Weekly timetable generator for 4th & 5th year students (AI, Software Engineering, Networks).

| Task | Algorithm | Status |
|---|---|---|
| Task 1 — Valid timetable | DFS + backtracking | Done |
| Task 2 — Best timetable | Uniform Cost Search | Planned |
| Task 3 — Faster methods | Research + heuristic method | Planned |

---

## Task 1 — `task1.py`

**State-space model**
- **State:** immutable tuple — `None` (unscheduled) or `(day, hour, room)` per session.
- **Initial state:** all `None`.
- **Goal:** no `None` left.
- **Transitions:** `legal_moves(...)` → placements satisfying all hard constraints; `apply_move(...)` → successor state.
- **Constraints:** no student-group / staff / room overlap, correct room type, staff presence and room availability windows.
- **Search:** DFS + backtracking with MRV (most constrained session first) and dead-end pruning.
- **Validation:** `check(...)` independently verifies every hard constraint from scratch.
- **Display:** per-cohort grid of days × hours with course, lecture/group, room and instructor.

**Problem data**
- Sun–Thu, 8:30–17:30, 1-hour slots (9 slots/day).
- Each course: 1 lecture for the whole cohort (hall) + 1 practical per group (lab), 2–3 hours each.
- Lectures occupy all groups of a cohort; practicals occupy only their own group.

**Test cases**

| # | Case | Sessions | Time | Memory | Nodes | Backtracks | Result |
|---|---|---|---|---|---|---|---|
| 1 | Year 4, AI only | 12 | 0.07 s | 131 KB | 12 | 0 | Valid |
| 2 | Year 4, AI + SE | 21 | 0.20 s | 274 KB | 21 | 0 | Valid |
| 3 | Year 4, all 3 specializations + restrictions | 30 | 0.34 s | 517 KB | 30 | 0 | Valid |
| 4 | Full years 4 + 5 (3 groups in AI-4) | 76 | 2.39 s | 2639 KB | 76 | 0 | Valid |
| 5 | Impossible (engineer under-available) | 6 | 0.00 s | 6 KB | 2 | 2 | Detected impossible |

**Usage**

```bash
.venv/bin/python task1.py            # run all cases
.venv/bin/python task1.py 4          # run one case
.venv/bin/python task1.py case.json  # run a custom problem
```

**Custom JSON format** (all fields optional except `type`/`cohorts`/`courses`)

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
- Dependencies: Python standard library only.
