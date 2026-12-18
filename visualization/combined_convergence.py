import os
import matplotlib.pyplot as plt


class CombinedConvergence:

    @staticmethod
    def plot(histories, location=None):

        plt.figure(figsize=(8, 5))

        for name, history in histories.items():

            plt.plot(
                history,
                linewidth=2,
                label=name.upper()
            )

        title = "Convergence Comparison"
        if location:
            title += f"\nArea: {location}"
        plt.title(title)

        plt.xlabel("Iteration")
        plt.ylabel("Best Fitness")

        plt.grid(True)

        plt.legend()

        os.makedirs(
            "comparison_results",
            exist_ok=True
        )

        plt.savefig(
            "comparison_results/convergence_comparison.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close()