
# Formaliser's Gauntlet model for instance FG-8D86A0A702
# Solver: OR-Tools CP-SAT (CpModel / cp_model)
# Jobs J1..J18 assigned to packing lines M1..M6 (tiers 1..6), reconciling brief Sections A-H (Section G governs).
from ortools.sat.python import cp_model

INSTANCE = "FG-8D86A0A702"
JOBS = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J7', 'J8', 'J9', 'J10', 'J11', 'J12', 'J13', 'J14', 'J15', 'J16', 'J17', 'J18']
MACHINES = ['M1', 'M2', 'M3', 'M4', 'M5', 'M6']
COST = {'J1': {'M1': 9, 'M2': 10, 'M3': 8, 'M4': 1, 'M5': 12, 'M6': 13}, 'J2': {'M1': 9, 'M2': 10, 'M3': 13, 'M4': 1, 'M5': 13, 'M6': 11}, 'J3': {'M1': 11, 'M2': 2, 'M3': 8, 'M4': 9, 'M5': 13, 'M6': 12}, 'J4': {'M1': 1, 'M2': 7, 'M3': 12, 'M4': 12, 'M5': 11, 'M6': 12}, 'J5': {'M1': 11, 'M2': 9, 'M3': 9, 'M4': 1, 'M5': 8, 'M6': 10}, 'J6': {'M1': 10, 'M2': 7, 'M3': 9, 'M4': 8, 'M5': 2, 'M6': 9}, 'J7': {'M1': 9, 'M2': 7, 'M3': 2, 'M4': 12, 'M5': 12, 'M6': 9}, 'J8': {'M1': 7, 'M2': 11, 'M3': 13, 'M4': 1, 'M5': 7, 'M6': 10}, 'J9': {'M1': 10, 'M2': 9, 'M3': 13, 'M4': 1, 'M5': 12, 'M6': 2}, 'J10': {'M1': 8, 'M2': 13, 'M3': 3, 'M4': 10, 'M5': 10, 'M6': 7}, 'J11': {'M1': 13, 'M2': 8, 'M3': 13, 'M4': 7, 'M5': 9, 'M6': 2}, 'J12': {'M1': 1, 'M2': 12, 'M3': 10, 'M4': 11, 'M5': 12, 'M6': 13}, 'J13': {'M1': 2, 'M2': 12, 'M3': 13, 'M4': 10, 'M5': 7, 'M6': 11}, 'J14': {'M1': 9, 'M2': 12, 'M3': 2, 'M4': 7, 'M5': 7, 'M6': 13}, 'J15': {'M1': 10, 'M2': 13, 'M3': 10, 'M4': 10, 'M5': 1, 'M6': 8}, 'J16': {'M1': 7, 'M2': 1, 'M3': 9, 'M4': 8, 'M5': 13, 'M6': 7}, 'J17': {'M1': 9, 'M2': 1, 'M3': 13, 'M4': 8, 'M5': 12, 'M6': 13}, 'J18': {'M1': 8, 'M2': 11, 'M3': 9, 'M4': 8, 'M5': 2, 'M6': 12}}
ELIGIBLE = {'J1': ['M2', 'M4', 'M5', 'M6'], 'J2': ['M2', 'M4'], 'J3': ['M2', 'M5'], 'J4': ['M1', 'M2', 'M3'], 'J5': ['M2', 'M4'], 'J6': ['M1', 'M5', 'M6'], 'J7': ['M1', 'M3', 'M4'], 'J8': ['M2', 'M3', 'M4', 'M5'], 'J9': ['M4', 'M5', 'M6'], 'J10': ['M3', 'M5'], 'J11': ['M4', 'M6'], 'J12': ['M1', 'M3'], 'J13': ['M1', 'M6'], 'J14': ['M3', 'M4', 'M6'], 'J15': ['M3', 'M5'], 'J16': ['M2', 'M3'], 'J17': ['M2', 'M5'], 'J18': ['M3', 'M5', 'M6']}
CONFLICTS = [('J16', 'J2'), ('J16', 'J18'), ('J16', 'J8'), ('J11', 'J2'), ('J14', 'J16')]
PRECEDENCE = [('J17', 'J2'), ('J14', 'J2'), ('J4', 'J10'), ('J17', 'J8')]
TIER = {'M1': 1, 'M2': 2, 'M3': 3, 'M4': 4, 'M5': 5, 'M6': 6}
CAPACITY = 4
TARGET = 28

def solve():
    m = cp_model.CpModel()
    x = {(j, k): m.NewBoolVar(f"x_{j}_{k}") for j in JOBS for k in MACHINES}
    for j in JOBS:
        m.AddExactlyOne(x[j, k] for k in MACHINES)
        for k in MACHINES:
            if k not in ELIGIBLE[j]:
                m.Add(x[j, k] == 0)
    for k in MACHINES:
        m.Add(sum(x[j, k] for j in JOBS) <= CAPACITY)
    m.Add(sum(x[j, "M1"] for j in JOBS) == 3)  # Section E2 exact count
    for a, b in CONFLICTS:
        for k in MACHINES:
            m.Add(x[a, k] + x[b, k] <= 1)
    for a, b in PRECEDENCE:
        m.Add(sum(TIER[k] * x[a, k] for k in MACHINES) < sum(TIER[k] * x[b, k] for k in MACHINES))
    total = sum(COST[j][k] * x[j, k] for j in JOBS for k in MACHINES)
    m.Minimize(total)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 60
    st = s.Solve(m)
    assert st in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    assign = {j: next(k for k in MACHINES if s.Value(x[j, k])) for j in JOBS}
    return assign, int(s.ObjectiveValue()), int(s.BestObjectiveBound()), s.StatusName(st)

if __name__ == "__main__":
    a, obj, bound, status = solve()
    print("status", status, "objective", obj, "bound", bound)
    print(a)
    print("feasible", obj <= TARGET)
