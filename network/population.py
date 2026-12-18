"""
=========================================================
Population Model
Digital Twin Cellular Network Planning Framework
=========================================================

Loads real population data from WorldPop.
"""

import numpy as np

from config import GRID_SIZE

from network.location_loader import LocationLoader
from network.gis.raster_loader import RasterLoader
from network.gis.grid_generator import GridGenerator


class PopulationModel:

    def __init__(self, raster_path):

        self.grid_size = GRID_SIZE
        self.raster_loader = RasterLoader(raster_path)

        self.population = None
        self.land_use = None

    # ------------------------------------------------------

    def generate_population(self, location):

        info = LocationLoader.get_location(location)
        return self._generate_from_info(info)

    def generate_population_from_coordinates(self, latitude, longitude, span_deg=0.025, name=None):

        info = LocationLoader.from_coordinates(
            latitude,
            longitude,
            span_deg=span_deg,
            name=name,
        )
        return self._generate_from_info(info)

    def _generate_from_info(self, info):

        self.location_info = info

        raster = self.raster_loader.crop(
            info["bounding_box"]
        )

        self.population = GridGenerator.resize(
            raster,
            self.grid_size
        )

        return self.population

    # ------------------------------------------------------

    def get_statistics(self):

        if self.population is None:
            return {}

        return {

            "Total Population":
                int(np.sum(self.population)),

            "Average Density":
                round(float(np.mean(self.population)), 2),

            "Maximum Density":
                float(np.max(self.population)),

            "Minimum Density":
                float(np.min(self.population))
        }

# ==========================================================
# TEST
# ==========================================================

if __name__ == "__main__":

    city = PopulationModel(
        "data/worldpop/india_population.tif"
    )

    location = input("Enter location: ")

    population = city.generate_population(location)

    print(population)

    print()

    print(city.get_statistics())