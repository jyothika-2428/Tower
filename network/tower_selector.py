"""
=========================================================
Adaptive Tower Type Selection
Digital Twin Cellular Network Planning Framework
=========================================================

Selects tower type dynamically using
real population and traffic demand.

Author : Jyothika Project
"""

import numpy as np


class TowerSelector:

    @staticmethod
    def select(
        population,
        traffic,
        population_grid,
        traffic_grid
    ):

        """
        Dynamic tower selection.

        Highest demand  -> Macro
        Medium demand   -> Micro
        Lowest demand   -> SmallCell
        """

        # Dynamic thresholds
        pop_high = np.percentile(population_grid, 65)
        pop_medium = np.percentile(population_grid, 35)

        traffic_high = np.percentile(traffic_grid, 65)
        traffic_medium = np.percentile(traffic_grid, 35)

        # High-density major hub
        if (
            population >= pop_high or
            traffic >= traffic_high
        ):
            return "Macro"

        # Medium-density region
        elif (
            population >= pop_medium or
            traffic >= traffic_medium
        ):
            return "Micro"

        # Low-density / localized infill region
        else:
            return "SmallCell"