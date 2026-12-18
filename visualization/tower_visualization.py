import os
import matplotlib.pyplot as plt
from matplotlib.patches import Circle


class TowerVisualization:

    @staticmethod
    def plot(
        population,
        towers,
        title="Tower Placement",
        filename=None,
        location=None
    ):

        plt.figure(figsize=(8, 8))

        img = plt.imshow(
            population,
            cmap="YlOrRd",
            origin="lower"
        )

        colors = {
            "Macro": "blue",
            "Micro": "green",
            "SmallCell": "cyan"
        }

        markers = {
            "Macro": "o",
            "Micro": "^",
            "SmallCell": "s"
        }

        for i, tower in enumerate(towers):

            plt.scatter(
                tower.col,
                tower.row,
                color=colors[tower.tower_type],
                marker=markers[tower.tower_type],
                s=140,
                edgecolors="black",
                zorder=3
            )

            circle = Circle(
                (tower.col, tower.row),
                tower.radius,
                fill=False,
                color=colors[tower.tower_type],
                linewidth=2
            )

            plt.gca().add_patch(circle)

            plt.text(
                tower.col + 0.15,
                tower.row + 0.15,
                f"T{i+1}",
                fontsize=9,
                fontweight="bold",
                color="black"
            )

        plt.colorbar(
            img,
            label="Population Density"
        )

        full_title = f"{title}\nArea: {location}" if location else title
        plt.title(full_title)

        plt.xlabel("Grid Column")
        plt.ylabel("Grid Row")

        plt.grid(alpha=0.3)

        if filename:

            os.makedirs("comparison_results", exist_ok=True)

            plt.savefig(
                f"comparison_results/{filename}",
                dpi=300,
                bbox_inches="tight"
            )

        plt.close()
