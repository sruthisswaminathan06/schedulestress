from ortools.sat.python import cp_model


def solve_pickup_assignment(
    num_transitions: int,
    caregiver_windows: list[tuple[int, int]],
    transition_times: list[int],
    allow_backup: bool = False,
) -> dict:
    model = cp_model.CpModel()
    max_option = 2 if allow_backup else 1
    assignments = [model.NewIntVar(0, max_option, f"trans_{i}") for i in range(num_transitions)]

    for i in range(num_transitions):
        for j in range(i + 1, num_transitions):
            if abs(transition_times[i] - transition_times[j]) < 30:
                both_primary = model.NewBoolVar(f"both_prim_{i}_{j}")
                b_i = model.NewBoolVar(f"is_prim_{i}_{j}_a")
                b_j = model.NewBoolVar(f"is_prim_{i}_{j}_b")
                model.Add(assignments[i] == 0).OnlyEnforceIf(b_i)
                model.Add(assignments[i] != 0).OnlyEnforceIf(b_i.Not())
                model.Add(assignments[j] == 0).OnlyEnforceIf(b_j)
                model.Add(assignments[j] != 0).OnlyEnforceIf(b_j.Not())
                model.AddBoolAnd([b_i, b_j]).OnlyEnforceIf(both_primary)
                model.Add(both_primary == 0)

    model.Minimize(sum(assignments))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5.0
    status = solver.Solve(model)

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return {
            "feasible": True,
            "assignments": [solver.Value(v) for v in assignments],
            "objective": solver.ObjectiveValue(),
        }
    return {"feasible": False, "assignments": [], "objective": None}
