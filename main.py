import argparse
import random
import time
from enum import Enum

from CSP import CSP
from Solver import Solver
from graphics import draw, get_color_names
from map_generator import generate_borders_by_continent
from utils import adjacent_constraint


class Continent(Enum):
    asia = "Asia"
    africa = "Africa"
    america = "America"
    europe = "Europe"

    def __str__(self):
        return self.value


min_colors = 4


def main():
    """
    Main function to solve the map coloring problem using CSP.

    The function takes command-line arguments to customize the solving process.

    Command-line arguments:
    - -m, --map: Specify the map to solve the coloring problem on. Must be one of [Asia, Africa, America, Europe].
    - -lcv, --lcv: Enable least constraint value (LCV) as an order-type optimizer.
    - -mrv, --mrv: Enable minimum remaining values (MRV) as an order-type optimizer.
    - -ac3, --arc-consistency: Enable arc consistency as a mechanism to eliminate the domain of variables achieving an optimized solution.
    - -ND, --Neighborhood-distance: The value determines the threshold for neighboring regions' similarity in color, with a default of 1 ensuring adjacent regions have distinct colors; increasing it, for instance to 2, extends this dissimilarity to the neighbors of neighbors.
    """
    start = time.time()

    parser = argparse.ArgumentParser(
        prog="Map Coloring",
        description="Utilizing CSP to solve map coloring problem",
    )

    parser.add_argument(
        "-m",
        "--map",
        type=Continent,
        choices=list(Continent),
        help="Map must be: [Asia, Africa, America, Europe]",
    )
    parser.add_argument(
        "-lcv",
        "--lcv",
        action="store_true",
        help="Enable least constraint value (LCV) as a order-type optimizer"
    )
    parser.add_argument(
        "-mrv",
        "--mrv",
        action="store_true",
        help="Enable minimum remaining values (MRV) as a order-type optimizer"
    )
    parser.add_argument(
        "-ac3",
        "--arc-consistency",
        action="store_true",
        help="Enable arc consistency as a mechanism to eliminate the domain of variables achieving an optimized solution"
    )
    parser.add_argument(
        "-ND",
        "--Neighborhood-distance",
        type=int,
        default=1,
        help="The value determines the threshold for neighboring regions' similarity in color, with a default of 1 ensuring adjacent regions have distinct colors; increasing it, for instance to 2, extends this dissimilarity to the neighbors of neighbors."
    )

    args = parser.parse_args()
    csp = CSP()

    borders = generate_borders_by_continent(str(args.map))
    global min_colors

    def find_neighborhoods(depth, region, neighborhoods):
        if 1 == depth:
            return neighborhoods

        new_neighborhoods = neighborhoods.copy()
        for neighborhood in neighborhoods:
            if neighborhood in csp.variables:
                for ngh in borders[neighborhood]:
                    if ngh != region and ngh not in neighborhoods:
                        new_neighborhoods.append(ngh)
        return find_neighborhoods(depth - 1, region, new_neighborhoods)

    color = random.sample(get_color_names(min_colors), min_colors)
    for region in borders:
        csp.add_variable(region, color)
        csp.unassigned_var.append(region)
    for region, neighbors in borders.items():
        for neighbor in find_neighborhoods(args.Neighborhood_distance, region, neighbors):
            csp.neighbors[region].append(neighbor)
            csp.add_constraint(adjacent_constraint, [region, neighbor])
    solver = Solver(csp, domain_heuristics=args.lcv, variable_heuristics=args.mrv, AC_3=args.arc_consistency)

    result = solver.backtrack_solver()
    res = {country: color for country, color in result}
    assignments_number = csp.assignments_number
    end = time.time()
    print(end - start)
    if res:
        draw(solution=res, continent=str(args.map), assignments_number=assignments_number)
        print(assignments_number)

    else:
        print(f"No solution found for {min_colors} colors")
        min_colors += 1
        main()


if __name__ == '__main__':
    main()
