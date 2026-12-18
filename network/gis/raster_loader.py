"""
=========================================================
Raster Loader
Digital Twin Cellular Network Planning Framework
=========================================================

Loads and crops the WorldPop raster.
"""

import numpy as np
import rasterio
from rasterio.windows import from_bounds


class RasterLoader:

    def __init__(self, raster_path):
        self.dataset = rasterio.open(raster_path)

    def crop(self, bounding_box):

        south, north, west, east = bounding_box

        window = from_bounds(
            west,
            south,
            east,
            north,
            transform=self.dataset.transform
        )

        data = self.dataset.read(1, window=window)

        data = np.nan_to_num(data)

        data[data < 0] = 0

        return data