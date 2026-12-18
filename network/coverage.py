"""
=========================================================
Coverage Evaluation Module
Digital Twin Cellular Network Planning Framework
=========================================================

Evaluates

1. Population Coverage
2. Traffic Coverage
3. Area Coverage
4. Coverage Overlap
5. Coverage Holes
6. Tower Utilization

Author : Jyothika Project
"""

import numpy as np

from config import GRID_SIZE


class CoverageModel:

    def __init__(
        self,
        population_grid,
        traffic_grid
    ):

        self.population = population_grid
        self.traffic = traffic_grid

    # --------------------------------------------------

    def evaluate(self, towers):

        """
        Evaluate network coverage.
        """

        covered = np.zeros(
            (GRID_SIZE, GRID_SIZE),
            dtype=bool
        )

        overlap = np.zeros(
            (GRID_SIZE, GRID_SIZE),
            dtype=int
        )

        total_population = np.sum(self.population)
        total_traffic = np.sum(self.traffic)

        covered_population = 0
        covered_traffic = 0

        tower_loads = []

        # ---------------------------------------------

        grid_i, grid_j = np.ogrid[:GRID_SIZE, :GRID_SIZE]

        for tower in towers:

            row = tower.row
            col = tower.col
            radius = tower.radius

            mask = ((grid_i - row) ** 2 + (grid_j - col) ** 2) <= (radius ** 2)

            overlap += mask.astype(int)
            load = np.sum(self.traffic[mask])

            tower.current_load = int(load)
            tower_loads.append(int(load))

        covered = overlap > 0
        covered_population = float(np.sum(self.population[covered]))
        covered_traffic = float(np.sum(self.traffic[covered]))

        # ---------------------------------------------

        area_cells = GRID_SIZE * GRID_SIZE

        covered_cells = int(np.sum(covered))
        overlap_cells = int(np.sum(overlap > 1))
        uncovered_cells = area_cells - covered_cells

        # Prevent divide-by-zero

        if total_population == 0:
            population_coverage = 0
        else:
            population_coverage = round(
                covered_population / total_population * 100,
                2
            )

        if total_traffic == 0:
            traffic_coverage = 0
        else:
            traffic_coverage = round(
                covered_traffic / total_traffic * 100,
                2
            )

        area_coverage = round(
            covered_cells / area_cells * 100,
            2
        )

        overlap_percentage = round(
            overlap_cells / area_cells * 100,
            2
        )

        # ---------------------------------------------

        return {

            "population_coverage":
                population_coverage,

            "covered_population":
                round(covered_population, 2),

            "total_population":
                round(float(total_population), 2),

            "uncovered_population":
                round(float(total_population - covered_population), 2),

            "traffic_coverage":
                traffic_coverage,

            "area_coverage":
                area_coverage,

            "overlap":
                overlap_percentage,

            "coverage_holes":
                uncovered_cells,

            "tower_loads":
                tower_loads,

            "covered_grid":
                covered,

            "overlap_grid":
                overlap,

            "towers":
                towers
        }