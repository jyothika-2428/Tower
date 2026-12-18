import os
import matplotlib.pyplot as plt


class ConvergencePlot:

    @staticmethod
    def plot(
        history,
        algorithm_name="Optimizer",
        filename=None,
        location=None
    ):

        plt.figure(figsize=(8, 5))

        plt.plot(
            history,
            linewidth=2
        )

        title = f"{algorithm_name} Convergence"
        if location:
            title += f"\nArea: {location}"
        plt.title(title)

        plt.xlabel("Iteration")
        plt.ylabel("Best Fitness")

        plt.grid(True)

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