import math


class Constraints:

    @staticmethod
    def spacing_penalty(
        towers,
        minimum_distance=4
    ):
        """
        Penalize towers that are too close.
        Stronger penalty for closer towers.
        """

        penalty = 0.0

        for i in range(len(towers)):

            for j in range(i + 1, len(towers)):

                dx = towers[i].row - towers[j].row
                dy = towers[i].col - towers[j].col

                distance = math.sqrt(dx**2 + dy**2)

                if distance < minimum_distance:

                    ratio = (minimum_distance - distance) / minimum_distance

                    # Stronger nonlinear penalty
                    penalty += ratio ** 2

        return penalty