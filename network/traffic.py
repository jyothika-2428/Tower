"""
=========================================================
Traffic Model
Digital Twin Cellular Network Planning Framework
=========================================================

Generates dynamic traffic demand based on

1. Real Population Density
2. Time of Day

Author : Jyothika Project
"""

import numpy as np

from config import (
    GRID_SIZE,
    RANDOM_SEED,
    TRAFFIC_VARIATION
)

np.random.seed(RANDOM_SEED)


# ==========================================================
# TRAFFIC MODEL
# ==========================================================

class TrafficModel:

    def __init__(self, population_grid):

        self.population = population_grid
        self.traffic_maps = {}

        # Dynamic thresholds based on the current location
        self.high_density = np.percentile(
            self.population,
            75
        )

        self.medium_density = np.percentile(
            self.population,
            50
        )

    # ------------------------------------------------------

    def generate(self):

        """
        Generate traffic maps for all time slots.
        """

        for slot in TRAFFIC_VARIATION.keys():

            traffic = np.zeros(
                (GRID_SIZE, GRID_SIZE),
                dtype=int
            )

            for i in range(GRID_SIZE):

                for j in range(GRID_SIZE):

                    population = self.population[i][j]

                    # ----------------------------------
                    # Dynamic traffic factor
                    # ----------------------------------

                    if population >= self.high_density:

                        base_factor = 1.4

                    elif population >= self.medium_density:

                        base_factor = 1.2

                    else:

                        base_factor = 0.8

                    # ----------------------------------
                    # Time-of-day variation
                    # ----------------------------------

                    time_factor = TRAFFIC_VARIATION[slot]

                    variation = np.random.uniform(
                        0.90,
                        1.10
                    )

                    demand = (

                        population
                        * base_factor
                        * time_factor
                        * variation
                        * 0.12

                    )

                    traffic[i][j] = int(demand)

            self.traffic_maps[slot] = traffic

        return self.traffic_maps

    # ------------------------------------------------------

    def get_peak_traffic(self):

        peak_slot = None
        peak_value = -1

        for slot, grid in self.traffic_maps.items():

            total = np.sum(grid)

            if total > peak_value:

                peak_value = total
                peak_slot = slot

        return peak_slot, peak_value

    # ------------------------------------------------------

    def get_statistics(self):

        stats = {}

        for slot, grid in self.traffic_maps.items():

            stats[slot] = {

                "Total Traffic":
                    int(np.sum(grid)),

                "Average":
                    round(float(np.mean(grid)), 2),

                "Maximum":
                    int(np.max(grid))

            }

        return stats

    # ------------------------------------------------------

    def print_statistics(self):

        print("\n========== TRAFFIC STATISTICS ==========\n")

        stats = self.get_statistics()

        for slot in stats:

            print(slot)
            print(stats[slot])
            print()

    # ------------------------------------------------------

    def get_traffic(self, slot):

        return self.traffic_maps[slot]


# ==========================================================
# TEST
# ==========================================================

if __name__ == "__main__":

    from network.population import PopulationModel

    city = PopulationModel(
        "data/worldpop/india_population.tif"
    )

    location = input("Enter location: ")

    population = city.generate_population(location)

    traffic = TrafficModel(population)

    traffic.generate()

    traffic.print_statistics()

    peak_slot, peak_value = traffic.get_peak_traffic()

    print(f"\nPeak Traffic Period : {peak_slot}")
    print(f"Peak Traffic Value  : {peak_value}")