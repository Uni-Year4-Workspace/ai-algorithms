import json
import sys
import time
import tracemalloc
from collections import defaultdict

DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu"]
SLOTS = 9


def slots(days=range(len(DAYS)), hours=range(SLOTS)):
    return {(d, h) for d in days for h in hours}


def person(role, days=range(len(DAYS)), hours=range(SLOTS)):
    return {"role": role, "available": slots(days, hours)}


def room(kind, days=range(len(DAYS)), hours=range(SLOTS)):
    return {"type": kind, "available": slots(days, hours)}


def make_problem(cohorts, staff, rooms, courses):
    sessions = []
    for code, cohort, doctor, lec, eng, prac in courses:
        sessions.append({"course": code, "kind": "lecture", "cohort": cohort,
                         "group": None, "instructor": doctor, "length": lec,
                         "room_type": "hall"})
        for g in range(1, cohorts[cohort] + 1):
            sessions.append({"course": code, "kind": "practical", "cohort": cohort,
                             "group": g, "instructor": eng, "length": prac,
                             "room_type": "lab"})
    return {"cohorts": cohorts, "staff": staff, "rooms": rooms, "sessions": sessions}


def student_resources(problem, s):
    if s["kind"] == "lecture":
        return [("group", s["cohort"], g)
                for g in range(1, problem["cohorts"][s["cohort"]] + 1)]
    return [("group", s["cohort"], s["group"])]


def initial_state(problem):
    return (None,) * len(problem["sessions"])


def is_goal(state):
    return all(a is not None for a in state)


def occupancy(problem, state):
    occ = defaultdict(set)
    for i, move in enumerate(state):
        if move is None:
            continue
        d, h, room_name = move
        s = problem["sessions"][i]
        resources = student_resources(problem, s) + [
            ("staff", s["instructor"]), ("room", room_name)]
        for k in range(s["length"]):
            t = (d, h + k)
            for r in resources:
                occ[r].add(t)
    return occ


def legal_moves(problem, state, occ, i):
    s = problem["sessions"][i]
    length = s["length"]
    student_res = student_resources(problem, s)
    staff_av = problem["staff"][s["instructor"]]["available"]
    staff_occ = occ[("staff", s["instructor"])]
    moves = []
    for room_name in sorted(problem["rooms"]):
        r = problem["rooms"][room_name]
        if r["type"] != s["room_type"]:
            continue
        room_av = r["available"]
        room_occ = occ[("room", room_name)]
        for d in range(len(DAYS)):
            for h in range(SLOTS - length + 1):
                for k in range(length):
                    t = (d, h + k)
                    if t not in room_av or t not in staff_av:
                        break
                    if t in room_occ or t in staff_occ:
                        break
                    if any(t in occ[x] for x in student_res):
                        break
                else:
                    moves.append((d, h, room_name))
    return moves


def apply_move(state, i, move):
    return state[:i] + (move,) + state[i + 1:]


def next_choice(problem, state, occ, remaining):
    best_i, best_moves = None, None
    for i in remaining:
        moves = legal_moves(problem, state, occ, i)
        if not moves:
            return None, None
        if best_moves is None or len(moves) < len(best_moves):
            best_i, best_moves = i, moves
            if len(moves) == 1:
                break
    return best_i, best_moves


def solve(problem):
    stats = {"nodes": 0, "tries": 0, "backtracks": 0}

    def dfs(state, remaining):
        if not remaining:
            return state
        stats["nodes"] += 1
        occ = occupancy(problem, state)
        i, moves = next_choice(problem, state, occ, remaining)
        if moves is None:
            stats["backtracks"] += 1
            return None
        rest = remaining - {i}
        for move in moves:
            stats["tries"] += 1
            result = dfs(apply_move(state, i, move), rest)
            if result is not None:
                return result
            stats["backtracks"] += 1
        return None

    state = dfs(initial_state(problem), set(range(len(problem["sessions"]))))
    return state, stats


def check(problem, state):
    errors = []
    if state is None or not is_goal(state):
        return ["timetable is incomplete"]
    used_group, used_staff, used_room = {}, {}, {}
    for i, s in enumerate(problem["sessions"]):
        d, h, room_name = state[i]
        if problem["rooms"][room_name]["type"] != s["room_type"]:
            errors.append(f"{s['course']}: wrong room type {room_name}")
        if h + s["length"] > SLOTS:
            errors.append(f"{s['course']}: runs past the end of the day")
        for k in range(s["length"]):
            t = (d, h + k)
            if t not in problem["rooms"][room_name]["available"]:
                errors.append(f"{s['course']}: room {room_name} busy at {t}")
            if t not in problem["staff"][s["instructor"]]["available"]:
                errors.append(f"{s['course']}: {s['instructor']} not present at {t}")
            if (room_name, t) in used_room:
                errors.append(f"{s['course']}: room {room_name} double booked at {t}")
            used_room[(room_name, t)] = i
            if (s["instructor"], t) in used_staff:
                errors.append(f"{s['course']}: {s['instructor']} double booked at {t}")
            used_staff[(s["instructor"], t)] = i
            for r in student_resources(problem, s):
                if (r, t) in used_group:
                    errors.append(f"{s['course']}: student clash on {r} at {t}")
                used_group[(r, t)] = i
    return errors


def show(problem, state):
    for cohort, groups in problem["cohorts"].items():
        print(f"\n== {cohort}  ({groups} groups) ==")
        print(f"{'time':<7}" + "".join(f"{d:<32}" for d in DAYS))
        cells = defaultdict(list)
        for i, s in enumerate(problem["sessions"]):
            if s["cohort"] != cohort or state[i] is None:
                continue
            d, h, room_name = state[i]
            tag = "lec" if s["kind"] == "lecture" else f"g{s['group']}"
            text = f"{s['course']} {tag} {room_name} {s['instructor']}"
            for k in range(s["length"]):
                cells[(h + k, d)].append(text if k == 0 else "...")
        for h in range(SLOTS):
            height = max([len(cells[(h, d)]) for d in range(len(DAYS))] + [1])
            for line in range(height):
                row = (f"{8 + h}:30" if line == 0 else "").ljust(7)
                for d in range(len(DAYS)):
                    entries = cells[(h, d)]
                    row += f"{(entries[line] if line < len(entries) else ''):<32}"
                print(row)


def run(problem, title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)
    tracemalloc.start()
    t0 = time.perf_counter()
    state, stats = solve(problem)
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"sessions: {len(problem['sessions'])}   "
          f"time: {elapsed:.3f}s   peak memory: {peak / 1024:.0f} KB")
    print(f"search nodes: {stats['nodes']}   placements tried: {stats['tries']}   "
          f"backtracks: {stats['backtracks']}")

    if state is None:
        print("RESULT: no valid timetable exists (search space exhausted)")
        return
    errors = check(problem, state)
    print("RESULT: valid timetable found" if not errors
          else f"RESULT: INVALID ({len(errors)} violations)")
    for e in errors[:10]:
        print("  -", e)
    show(problem, state)


def case1():
    staff = {
        "Dr. Basel": person("doctor"),
        "Dr. Rana": person("doctor"),
        "Eng. Omar": person("engineer"),
        "Eng. Lina": person("engineer"),
    }
    rooms = {"H1": room("hall"), "H2": room("hall"),
             "L1": room("lab"), "L2": room("lab")}
    courses = [
        ("AI401 ML", "AI-4", "Dr. Basel", 2, "Eng. Omar", 2),
        ("AI402 CV", "AI-4", "Dr. Rana", 2, "Eng. Omar", 2),
        ("AI403 NLP", "AI-4", "Dr. Basel", 3, "Eng. Lina", 3),
        ("AI404 DL", "AI-4", "Dr. Rana", 2, "Eng. Lina", 2),
    ]
    return make_problem({"AI-4": 2}, staff, rooms, courses)


def case2():
    staff = {
        "Dr. Basel": person("doctor"),
        "Dr. Rana": person("doctor"),
        "Dr. Samer": person("doctor"),
        "Dr. Hala": person("doctor"),
        "Eng. Omar": person("engineer"),
        "Eng. Lina": person("engineer"),
        "Eng. Tarek": person("engineer"),
    }
    rooms = {"H1": room("hall"), "H2": room("hall"),
             "L1": room("lab"), "L2": room("lab"), "L3": room("lab")}
    courses = [
        ("AI401 ML", "AI-4", "Dr. Basel", 2, "Eng. Omar", 2),
        ("AI402 CV", "AI-4", "Dr. Rana", 2, "Eng. Omar", 2),
        ("AI403 NLP", "AI-4", "Dr. Basel", 3, "Eng. Lina", 3),
        ("AI404 DL", "AI-4", "Dr. Rana", 2, "Eng. Lina", 2),
        ("SE401 Arch", "SE-4", "Dr. Samer", 2, "Eng. Tarek", 2),
        ("SE402 DB", "SE-4", "Dr. Hala", 3, "Eng. Tarek", 3),
        ("SE403 Web", "SE-4", "Dr. Samer", 2, "Eng. Lina", 2),
    ]
    return make_problem({"AI-4": 2, "SE-4": 2}, staff, rooms, courses)


def case3():
    staff = {
        "Dr. Basel": person("doctor"),
        "Dr. Rana": person("doctor"),
        "Dr. Samer": person("doctor"),
        "Dr. Hala": person("doctor"),
        "Dr. Fadi": person("doctor", days=[0, 2, 3]),
        "Dr. Maya": person("doctor"),
        "Eng. Omar": person("engineer"),
        "Eng. Lina": person("engineer"),
        "Eng. Tarek": person("engineer"),
        "Eng. Rami": person("engineer", days=[1, 2, 3, 4]),
    }
    rooms = {
        "H1": room("hall"), "H2": room("hall"),
        "H3": room("hall", days=[0, 2, 3, 4]),
        "L1": room("lab"), "L2": room("lab"),
        "L3": room("lab", days=[1, 2, 3, 4]),
    }
    courses = [
        ("AI401 ML", "AI-4", "Dr. Basel", 2, "Eng. Omar", 2),
        ("AI402 CV", "AI-4", "Dr. Rana", 2, "Eng. Omar", 2),
        ("AI403 NLP", "AI-4", "Dr. Basel", 3, "Eng. Lina", 3),
        ("AI404 DL", "AI-4", "Dr. Rana", 2, "Eng. Lina", 2),
        ("SE401 Arch", "SE-4", "Dr. Samer", 2, "Eng. Tarek", 2),
        ("SE402 DB", "SE-4", "Dr. Hala", 3, "Eng. Tarek", 3),
        ("SE403 Web", "SE-4", "Dr. Samer", 2, "Eng. Lina", 2),
        ("NW401 Security", "NW-4", "Dr. Fadi", 3, "Eng. Rami", 3),
        ("NW402 Wireless", "NW-4", "Dr. Maya", 2, "Eng. Rami", 2),
        ("NW403 Admin", "NW-4", "Dr. Fadi", 2, "Eng. Tarek", 2),
    ]
    return make_problem({"AI-4": 2, "SE-4": 2, "NW-4": 2}, staff, rooms, courses)


def case4():
    staff = {
        "Dr. Basel": person("doctor", days=[0, 2, 3], hours=range(5)),
        "Dr. Rana": person("doctor"),
        "Dr. Samer": person("doctor"),
        "Dr. Hala": person("doctor"),
        "Dr. Fadi": person("doctor", days=[0, 2, 3]),
        "Dr. Maya": person("doctor"),
        "Dr. Nour": person("doctor"),
        "Dr. Ziad": person("doctor"),
        "Dr. Layla": person("doctor"),
        "Eng. Omar": person("engineer", days=[1, 2, 3]),
        "Eng. Lina": person("engineer"),
        "Eng. Tarek": person("engineer"),
        "Eng. Rami": person("engineer", days=[1, 2, 3, 4]),
        "Eng. Salma": person("engineer"),
        "Eng. Kareem": person("engineer"),
    }
    rooms = {
        "H1": room("hall"), "H2": room("hall", days=[0, 1, 2, 4]),
        "H3": room("hall"),
        "L1": room("lab"), "L2": room("lab"), "L3": room("lab"),
        "L4": room("lab", days=[1, 2, 3]),
    }
    courses = [
        ("AI401 ML", "AI-4", "Dr. Basel", 2, "Eng. Omar", 2),
        ("AI402 CV", "AI-4", "Dr. Rana", 2, "Eng. Omar", 2),
        ("AI403 NLP", "AI-4", "Dr. Basel", 3, "Eng. Lina", 3),
        ("AI404 DL", "AI-4", "Dr. Rana", 2, "Eng. Lina", 2),
        ("SE401 Arch", "SE-4", "Dr. Samer", 2, "Eng. Tarek", 2),
        ("SE402 DB", "SE-4", "Dr. Hala", 3, "Eng. Tarek", 3),
        ("SE403 Web", "SE-4", "Dr. Samer", 2, "Eng. Lina", 2),
        ("SE404 Testing", "SE-4", "Dr. Layla", 2, "Eng. Kareem", 2),
        ("NW401 Security", "NW-4", "Dr. Fadi", 3, "Eng. Rami", 3),
        ("NW402 Wireless", "NW-4", "Dr. Maya", 2, "Eng. Rami", 2),
        ("NW403 Admin", "NW-4", "Dr. Fadi", 2, "Eng. Tarek", 2),
        ("NW404 Forensics", "NW-4", "Dr. Nour", 2, "Eng. Kareem", 2),
        ("AI501 Adv ML", "AI-5", "Dr. Nour", 3, "Eng. Salma", 3),
        ("AI502 Robotics", "AI-5", "Dr. Ziad", 2, "Eng. Kareem", 2),
        ("AI503 Data Mining", "AI-5", "Dr. Layla", 2, "Eng. Salma", 2),
        ("AI504 Gen AI", "AI-5", "Dr. Nour", 2, "Eng. Kareem", 2),
        ("SE501 DevOps", "SE-5", "Dr. Samer", 3, "Eng. Tarek", 3),
        ("SE502 Mobile", "SE-5", "Dr. Hala", 2, "Eng. Salma", 2),
        ("SE503 Cloud", "SE-5", "Dr. Ziad", 2, "Eng. Tarek", 2),
        ("SE504 Testing", "SE-5", "Dr. Layla", 2, "Eng. Kareem", 2),
        ("NW501 SDN", "NW-5", "Dr. Fadi", 2, "Eng. Rami", 2),
        ("NW502 IoT", "NW-5", "Dr. Maya", 3, "Eng. Salma", 3),
        ("NW503 Cyber", "NW-5", "Dr. Nour", 2, "Eng. Rami", 2),
        ("NW504 Cloud Sec", "NW-5", "Dr. Fadi", 2, "Eng. Kareem", 2),
    ]
    return make_problem({"AI-4": 3, "SE-4": 2, "NW-4": 2,
                         "AI-5": 2, "SE-5": 2, "NW-5": 2}, staff, rooms, courses)


def case5():
    staff = {
        "Dr. Basel": person("doctor"),
        "Eng. Omar": person("engineer", days=[1], hours=range(2)),
    }
    rooms = {"H1": room("hall"), "L1": room("lab")}
    courses = [
        ("AI401 ML", "AI-4", "Dr. Basel", 2, "Eng. Omar", 2),
        ("AI402 CV", "AI-4", "Dr. Basel", 2, "Eng. Omar", 2),
    ]
    return make_problem({"AI-4": 2}, staff, rooms, courses)


CASES = [("Case 1: year 4, AI only", case1),
         ("Case 2: year 4, AI + SE", case2),
         ("Case 3: year 4, all specializations + restrictions", case3),
         ("Case 4: full timetable (years 4 and 5)", case4),
         ("Case 5: impossible case", case5)]


def load_json(path):
    with open(path) as f:
        data = json.load(f)

    def hours_of(v):
        return range(*v["hours"]) if "hours" in v else range(SLOTS)

    staff = {n: person(v.get("role", "doctor"),
                       v.get("days", range(len(DAYS))),
                       hours_of(v))
             for n, v in data["staff"].items()}
    rooms = {n: room(v["type"],
                     v.get("days", range(len(DAYS))),
                     hours_of(v))
             for n, v in data["rooms"].items()}
    courses = [(c["code"], c["cohort"], c["doctor"], c["lecture"],
                c["engineer"], c["practical"]) for c in data["courses"]]
    return make_problem(data["cohorts"], staff, rooms, courses)


def main():
    args = sys.argv[1:]
    if args and args[0].endswith(".json"):
        run(load_json(args[0]), f"Custom problem: {args[0]}")
    elif args:
        title, builder = CASES[int(args[0]) - 1]
        run(builder(), title)
    else:
        for title, builder in CASES:
            run(builder(), title)


if __name__ == "__main__":
    main()
