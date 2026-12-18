from collections import Counter


class TypeConstraint:

    @staticmethod
    def penalty(towers):

        counts = Counter(
            tower.tower_type
            for tower in towers
        )

        penalty = 0.0

        # Prefer at most 2 Macro towers
        if counts["Macro"] > 2:
            penalty += 0.20 * (counts["Macro"] - 2)

        # Require at least one Micro tower
        if counts["Micro"] == 0:
            penalty += 0.30

        # Require at least one SmallCell tower
        if counts["SmallCell"] == 0:
            penalty += 0.30

        return penalty