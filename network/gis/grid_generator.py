"""
=========================================================
Grid Generator
=========================================================

Converts any population raster into a fixed GRID_SIZE × GRID_SIZE.
"""

import numpy as np


class GridGenerator:

    @staticmethod
    def resize(data, grid_size):

        rows, cols = data.shape

        population_grid = np.zeros(
            (grid_size, grid_size),
            dtype=float
        )

        for i in range(grid_size):

            for j in range(grid_size):

                r = int(i * rows / grid_size)
                c = int(j * cols / grid_size)

                population_grid[i, j] = data[r, c]

        return population_grid