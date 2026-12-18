"""
=========================================================
Tower Model
Digital Twin Cellular Network Planning Framework
=========================================================

Represents a cellular tower.

Author : Jyothika Project
"""

from dataclasses import dataclass


@dataclass
class Tower:

    row: int
    col: int

    tower_type: str

    radius: float

    capacity: int

    power: float

    cost: float

    current_load: float = 0.0

    status: str = "Active"

    # --------------------------------------------------

    def utilization(self):
        """
        Returns utilization percentage.
        """

        if self.capacity <= 0:
            return 0.0

        return round(
            (self.current_load / self.capacity) * 100,
            2
        )

    # --------------------------------------------------

    def available_capacity(self):

        return max(
            self.capacity - self.current_load,
            0
        )

    # --------------------------------------------------

    def is_overloaded(self):

        return self.current_load > self.capacity

    # --------------------------------------------------

    def fail(self):

        self.status = "Failed"

    # --------------------------------------------------

    def recover(self):

        self.status = "Active"

    # --------------------------------------------------

    def info(self):

        return {
            "Tower Type": self.tower_type,
            "Location": (self.row, self.col),
            "Radius": round(self.radius, 2),
            "Capacity": self.capacity,
            "Power": self.power,
            "Cost": self.cost,
            "Current Load": round(self.current_load, 2),
            "Available Capacity": round(
                self.available_capacity(),
                2
            ),
            "Utilization (%)": self.utilization(),
            "Overloaded": self.is_overloaded(),
            "Status": self.status
        }