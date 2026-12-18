import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


class BoxPlots:

    @staticmethod
    def plot(location=None):

        def safe_read(filepath):
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                try:
                    return pd.read_csv(filepath)
                except Exception:
                    return None
            return None

        mgo = safe_read("results/mgo_results.csv")
        ga = safe_read("results/ga_results.csv")
        pso = safe_read("results/pso_results.csv")

        if mgo is None or ga is None or pso is None:
            print("Skipping boxplots: one or more result files missing or empty.")
            return

        loc_title = location
        if not loc_title and "Location" in mgo.columns and len(mgo["Location"]) > 0:
            loc_title = str(mgo["Location"].iloc[0])

        metrics = {
            "Fitness": "fitness_boxplot.png",
            "Runtime": "runtime_boxplot.png",
            "PopulationCoverage": "population_boxplot.png"
        }

        os.makedirs("comparison_results", exist_ok=True)

        for metric, filename in metrics.items():

            plt.figure(figsize=(6,5))

            plt.boxplot(
                [
                    mgo[metric],
                    ga[metric],
                    pso[metric]
                ],
                tick_labels=["MGO","GA","PSO"]
            )

            title_text = metric.replace("PopulationCoverage", "Population Coverage")
            title = f"{title_text} Distribution"
            if loc_title:
                title += f"\nArea: {loc_title}"
            plt.title(title)
            if metric == "PopulationCoverage":
                plt.ylabel("Coverage (%)")
            elif metric == "Runtime":
                plt.ylabel("Seconds")
            elif metric == "Fitness":
                plt.ylabel("Fitness Score")

            plt.grid(alpha=0.3)

            plt.savefig(
                f"comparison_results/{filename}",
                dpi=300,
                bbox_inches="tight"
            )

            plt.close()