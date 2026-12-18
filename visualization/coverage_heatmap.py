import os
import numpy as np
import matplotlib.pyplot as plt


class CoverageHeatmap:

    @staticmethod
    def plot(population, towers, title="Coverage Heatmap", filename=None, location=None):

        rows, cols = population.shape

        coverage_map = np.zeros((rows, cols))

        # Count how many towers cover each cell
        for tower in towers:

            for r in range(rows):
                for c in range(cols):

                    distance = np.sqrt(
                        (r - tower.row) ** 2 +
                        (c - tower.col) ** 2
                    )

                    if distance <= tower.radius:
                        coverage_map[r][c] += 1

        plt.figure(figsize=(8, 8))

        plt.imshow(
            coverage_map,
            cmap="RdYlGn_r",
            origin="lower"
        )

        plt.colorbar(label="Number of Towers Covering Cell")

        full_title = f"{title}\nArea: {location}" if location else title
        plt.title(full_title)

        plt.xlabel("Grid Column")
        plt.ylabel("Grid Row")

        # Draw tower locations
        for tower in towers:

            plt.scatter(
                tower.col,
                tower.row,
                c="black",
                s=90,
                edgecolors="white"
            )

        if filename:

            os.makedirs(
                "comparison_results",
                exist_ok=True
            )

            plt.savefig(
                f"comparison_results/{filename}",
                dpi=300,
                bbox_inches="tight"
            )

        plt.close()