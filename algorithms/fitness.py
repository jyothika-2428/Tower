"""
=========================================================
Fitness Function
Digital Twin Cellular Network Planning Framework
=========================================================

Computes overall fitness by considering

1. Population Coverage
2. Traffic Coverage
3. Area Coverage
4. Coverage Overlap
5. Coverage Holes
6. Tower Load Balance
7. Tower Spacing
8. Tower Type Constraints

Author : Jyothika Project
"""

import numpy as np

from algorithms.constraints import Constraints
from algorithms.type_constraint import TypeConstraint

from config import (
    WEIGHTS,
    SPACING_PENALTY,
    TYPE_PENALTY,
    HOLE_PENALTY,
    GRID_SIZE
)


class FitnessFunction:

    def __init__(self):

        pass

    # --------------------------------------------------

    def load_imbalance(self, tower_loads):

        """
        Computes normalized load imbalance.
        Lower value is better.
        """

        if len(tower_loads) <= 1:
            return 0.0

        mean_load = np.mean(tower_loads)

        if mean_load == 0:
            return 0.0

        std_load = np.std(tower_loads)

        return float(std_load / mean_load)

    # --------------------------------------------------

    def compute(self, coverage):

        # --------------------------------------------------
        # Normalize coverage metrics
        # --------------------------------------------------

        population = coverage["population_coverage"] / 100.0
        traffic = coverage["traffic_coverage"] / 100.0
        area = coverage["area_coverage"] / 100.0
        overlap = coverage["overlap"] / 100.0

        holes = (
            coverage["coverage_holes"]
            / (GRID_SIZE * GRID_SIZE)
        )

        # --------------------------------------------------
        # Constraint penalties
        # --------------------------------------------------

        spacing_penalty = Constraints.spacing_penalty(
            coverage["towers"]
        )

        type_penalty = TypeConstraint.penalty(
            coverage["towers"]
        )

        imbalance = self.load_imbalance(
            coverage["tower_loads"]
        )

        # --------------------------------------------------
        # Multi-objective Fitness
        # --------------------------------------------------

        fitness = (

            WEIGHTS["population"] * population +

            WEIGHTS["traffic"] * traffic +

            WEIGHTS["area"] * area -

            WEIGHTS["overlap"] * overlap -

            WEIGHTS["load"] * imbalance -

            SPACING_PENALTY * spacing_penalty -

            TYPE_PENALTY * type_penalty -

            HOLE_PENALTY * holes

        )

        # --------------------------------------------------
        # Clamp to non-negative
        # --------------------------------------------------

        return max(0.0, round(fitness, 6))