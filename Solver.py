from collections import deque
from typing import Callable, List, Tuple, Any
from CSP import CSP
from utils import adjacent_constraint, find_legal_moves

FAILURE = []


class Solver(object):

    def __init__(self, csp: CSP, domain_heuristics: bool = False, variable_heuristics: bool = False,
                 AC_3: bool = False) -> None:
        """
        Initializes a Solver object.

        Args:
            csp (CSP): The Constraint Satisfaction Problem to be solved.
            domain_heuristics (bool, optional): Flag indicating whether to use domain heuristics. Defaults to False.
            variable_heuristics (bool, optional): Flag indicating whether to use variable heuristics. Defaults to False.
            AC_3 (bool, optional): Flag indicating whether to use the AC-3 algorithm. Defaults to False.
        """
        self.domain_heuristic = domain_heuristics
        self.variable_heuristic = variable_heuristics
        self.AC_3 = AC_3
        self.csp = csp

    def backtrack_solver(self) -> List[Tuple[str, str]]:
        """
        Backtracking algorithm to solve the constraint satisfaction problem (CSP).

        Returns:
            List[Tuple[str, str]]: A list of variable-value assignments that satisfy all constraints.
        """
        if self.csp.is_complete():
            return [(var, self.csp.assignments[var]) for var in self.csp.variables.keys()]
        variable = self.select_unassigned_variable()
        for val in self.ordered_domain_value(variable):
            if self.csp.is_consistent(variable, val):
                removed = []
                self.csp.assign(variable, val)
                if self.AC_3:
                    removed = self.apply_AC3(variable)
                result = self.backtrack_solver()
                if result != FAILURE:
                    return result

                self.csp.unassign(removed, variable)
        return FAILURE

    def select_unassigned_variable(self) -> str:
        """
        Selects an unassigned variable using the MRV heuristic.

        Returns:
            str: The selected unassigned variable.
        """
        if self.variable_heuristic:
            return self.MRV()
        return self.csp.unassigned_var[0]

    def ordered_domain_value(self, variable: str) -> List[str]:
        """
        Returns a list of domain values for the given variable in a specific order.

        Args:
            variable (str): The name of the variable.

        Returns:
            List[str]: A list of domain values for the variable in a specific order.
        """
        # Function implementation goes here
        if self.domain_heuristic:
            return self.LCV(variable)
        return self.csp.variables[variable]

    def arc_reduce(self, x, y, consistent) -> list[tuple[Any, Any]]:
        removed_values = []

        if y in self.csp.unassigned_var and x in self.csp.variables:
            for value_x in self.csp.variables[x][:]:
                if not any(consistent(value_x, value_y) for value_y in self.csp.variables[y]):
                    self.csp.variables[x].remove(value_x)
                    removed_values.append((x, value_x))

        elif y not in self.csp.unassigned_var and x in self.csp.variables \
                and self.csp.assignments[y] in self.csp.variables[x]:
            self.csp.variables[x].remove(self.csp.assignments[y])
            removed_values.append((x, self.csp.assignments[y]))

        return removed_values

    def apply_AC3(self, variable) -> List[Tuple[str, str]]:
        arcs = [(neighbor, variable) for neighbor in self.csp.neighbors[variable]]
        queue = deque(arcs)
        res = []

        while queue:
            (x, y) = queue.popleft()

            revised = self.arc_reduce(x, y, adjacent_constraint)
            if revised:
                neighbors = [(neighbor, x) for neighbor in self.csp.neighbors[x] if neighbor != y]
                queue.extend(neighbors)
                res.extend(revised)

        return res

    def MRV(self) -> str:
        """
        Selects the variable with the Minimum Remaining Values (MRV) heuristic.

        Returns:
            str: The variable with the fewest remaining values.
        """
        best_variable = None
        min_domain = float("inf")

        for variable in self.csp.unassigned_var:
            domain_length = len(find_legal_moves(variable, self.csp))
            if domain_length < min_domain:
                min_domain = domain_length
                best_variable = variable
        return best_variable

    def LCV(self, variable: str) -> List[str]:
        """
        Orders the values of a variable based on the Least Constraining Value (LCV) heuristic.

        Args:
            variable (str): The variable for which to order the values.

        Returns:
            List[str]: A list of values sorted based on the number of constraints they impose.
        """
        new_domain = find_legal_moves(variable, self.csp)

        def count_constraints(value):
            count = 0
            for neighbor in self.csp.neighbors[variable]:
                if neighbor in self.csp.unassigned_var and value in self.csp.variables[neighbor]:
                    count += 1
            return count

        sorted_domain = sorted(new_domain, key=count_constraints)
        return sorted_domain
