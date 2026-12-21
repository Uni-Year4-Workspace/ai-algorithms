# Task 1: Build a Valid Timetable (DFS with Backtracking)

**Goal:** Starting from an empty timetable, build a weekly timetable for 4th and 5th year students (AI, Software Engineering, Networks) that satisfies all hard constraints. Quality and preferences don't matter yet.

**Problem data**
- Days: Sunday to Thursday, 8:30 AM to 5:30 PM, in 1-hour slots
- Each session lasts 2 or 3 consecutive hours
- Each course has one theory lecture per week (whole cohort, in a lecture hall) and practical sessions per group (in a lab)
- Only the number of practical groups per course matters, not student counts
- No capacity limits on halls or labs

**Hard constraints (never violate)**
1. No time conflict for the same students (two lectures, a lecture and a practical of their cohort, or two practicals of the same group). Different groups sharing no students may run at the same time.
2. No time conflict for the same doctor or engineer.
3. A hall or lab can't host two sessions at once.
4. Lectures go in lecture halls, practicals in labs.
5. Respect the mandatory presence times of doctors and engineers.
6. Respect the availability of halls and labs (they may be busy with other years).

**What to do**
1. **Model it as state-space search:** empty timetable as the initial state, partial timetables as states (scheduled and remaining sessions), a complete valid timetable as the goal, and transitions that only allow moves satisfying the hard constraints.
2. **Input and display:** let the program read problem data and constraints and check them automatically, and show the result clearly (days, times, courses, staff, places).
3. **Test cases of increasing difficulty:** start with one specialization in year 4, then add specializations, courses, groups and constraints up to the full 4th and 5th year timetable. Include one impossible case with conflicting constraints to check the algorithm detects it.
4. **Implement DFS with backtracking:** build incrementally, check constraints at every step, and undo choices that lead to a dead end. *(Bonus: explain why you don't need to store all visited states, only the current choices.)*
5. **Analyze performance:** measure execution time, memory, and number of generated states for each test case.

**Report:** explain how your representation and algorithm choice affected memory use and performance.

**Deadline:** starts Sunday 27-12

---

# Task 2: Find the Best Timetable (Uniform Cost Search)

**Goal:** Many valid timetables may exist, but some are better. Use UCS (Dijkstra-style) to find the valid timetable with the lowest total cost.

**Idea:** Each step adds one session to the partial timetable and has a cost that reflects the quality of the choice. The total cost is the sum of the step costs. Hard constraints are still checked before accepting any step.

**Soft constraints you can use in the cost function**
- Group a doctor's or engineer's lectures in one day
- Keep the same place for consecutive sessions of the same instructor
- Minimize gaps between students' lectures and practicals
- Minimize attendance days for students and staff
- Avoid late hours
- Balance sessions across the week
- Keep a course's practicals on the same or nearby days
- Give an extra day off where possible
- Respect instructor preferences (for example, Dr. Basel prefers mornings, Eng. Omar prefers Monday)

**What to do**
1. Reuse your state representation, transitions and constraint checking from Task 1.
2. Design a cost function based on quality criteria you choose.
3. Implement UCS (always expand the lowest cumulative cost state first).
4. Run it on the same test cases as Task 1.
5. Display the result with the same display mechanism, adding cost information.
6. Compare UCS performance with Task 1 in a table.

**Deadline:** starts Sunday 3-1

---

# Task 3: Alternative Methods and Research

**Goal:** UCS is too slow and memory-hungry for a problem this size. Research other algorithms or strategies that reach a good timetable using less time and memory, ideally without exploring many states.

**What to do**
1. Write a short, simple research paper explaining the methods and how each is used for timetabling, with the main advantages, disadvantages, and suitability for this problem.
2. Base it on real sources you read yourself, cite the source for each piece of information where it appears, and include a reference list at the end.

**Bonus:** Implement one suitable method and compare it with UCS on the same test cases (correctness, quality, execution time, memory, number of states). Discuss the improvements and trade-offs.

**Deadline:** starts Sunday 3-1 (together with Task 2)
