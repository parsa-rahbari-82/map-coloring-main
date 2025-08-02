def adjacent_constraint(r1, r2):
    return r1 != r2


def find_legal_moves(variable, csp):
    return [val for val in csp.variables[variable]
            if all(val != csp.assignments.get(neighbor)
                   for neighbor in csp.neighbors[variable])]
