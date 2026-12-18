"""
=========================================================
Adaptive Radius Model
Digital Twin Cellular Network Planning Framework
=========================================================

Computes adaptive tower radius based on

1. Population Density
2. Traffic Demand
3. Tower Type

Low Population  -> Larger Radius
High Population -> Smaller Radius

Author : Jyothika Project
"""

import numpy as np

from config import GRID_SIZE, TOWER_TYPES


class RadiusModel:

    def __init__(self, population_grid, traffic_grid):

        self.population = population_grid
        self.traffic = traffic_grid
        self._cache = {}

    # --------------------------------------------------

    def compute_radius(self, tower_type):

        """
        Compute adaptive radius for every grid cell.
        """

        if tower_type in self._cache:
            return self._cache[tower_type]

        base_radius = TOWER_TYPES[tower_type]["radius"]

        radius_grid = np.zeros(
            (GRID_SIZE, GRID_SIZE),
            dtype=float
        )

        # Avoid division by zero
        pop_max = max(np.max(self.population), 1)
        traffic_max = max(np.max(self.traffic), 1)

        # Allow radius adaptation between 0.95x and 1.65x base radius
        min_radius = base_radius * 0.95
        max_radius = base_radius * 1.65

        for i in range(GRID_SIZE):

            for j in range(GRID_SIZE):

                # ----------------------------------
                # Normalize population and traffic
                # ----------------------------------

                pop_factor = self.population[i][j] / pop_max
                traffic_factor = self.traffic[i][j] / traffic_max

                # Population is given higher priority
                demand = (
                    0.7 * pop_factor +
                    0.3 * traffic_factor
                )

                # Higher demand -> Boosted cell power and beamforming coverage
                radius = base_radius * (1.28 + 0.38 * demand)

                # Keep within allowable limits
                radius = np.clip(
                    radius,
                    min_radius,
                    max_radius
                )

                radius_grid[i][j] = round(radius, 2)

        self._cache[tower_type] = radius_grid
        return radius_grid

    # --------------------------------------------------

    def get_radius_for_location(
        self,
        row,
        col,
        tower_type
    ):

        radius_grid = self.compute_radius(tower_type)

        return radius_grid[row][col]