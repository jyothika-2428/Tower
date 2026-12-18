"""
=========================================================
Comparison Plot
Compares MGO, GA and PSO
=========================================================
"""

import pandas as pd
import matplotlib.pyplot as plt
import os


class ComparisonPlot:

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
            print("Skipping comparison plot: one or more result files missing or empty.")
            return

        loc_title = location
        if not loc_title and "Location" in mgo.columns and len(mgo["Location"]) > 0:
            loc_title = str(mgo["Location"].iloc[0])

        def make_title(base_title):
            return f"{base_title}\nArea: {loc_title}" if loc_title else base_title

        os.makedirs("comparison_results", exist_ok=True)

        # -----------------------------------------
        # Fitness Comparison
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        plt.boxplot(
            [
                mgo["Fitness"],
                ga["Fitness"],
                pso["Fitness"]
            ],
            labels=["MGO","GA","PSO"]
        )

        plt.title(make_title("Fitness Comparison"))
        plt.ylabel("Fitness")
        plt.grid(True)

        plt.savefig(
            "comparison_results/fitness_comparison.png"
        )

        plt.close()

        # -----------------------------------------
        # Runtime Comparison
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        runtime = [

            mgo["Runtime"].mean(),

            ga["Runtime"].mean(),

            pso["Runtime"].mean()

        ]

        plt.bar(

            ["MGO","GA","PSO"],

            runtime

        )

        plt.ylabel("Seconds")

        plt.title(make_title("Average Runtime"))

        plt.grid(True)

        plt.savefig(
            "comparison_results/runtime_comparison.png"
        )

        plt.close()

        # -----------------------------------------
        # Population Coverage (%)
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        algos = ["MGO", "GA", "PSO"]
        population = [
            mgo["PopulationCoverage"].mean(),
            ga["PopulationCoverage"].mean(),
            pso["PopulationCoverage"].mean()
        ]

        bars = plt.bar(
            algos,
            population,
            color=['#2ca02c', '#1f77b4', '#ff7f0e']
        )

        for bar in bars:
            height = bar.get_height()
            plt.text(
                bar.get_x() + bar.get_width() / 2.0,
                height + 0.5,
                f"{height:.2f}%",
                ha='center',
                va='bottom',
                fontweight='bold'
            )

        plt.ylabel("Population Coverage (%)")
        plt.title(make_title("Population Coverage Percentage Comparison"))
        plt.ylim(0, 110)
        plt.grid(True, linestyle='--', alpha=0.5)

        plt.savefig(
            "comparison_results/population_coverage.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close()

        # -----------------------------------------
        # Traffic Coverage
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        traffic = [

            mgo["TrafficCoverage"].mean(),

            ga["TrafficCoverage"].mean(),

            pso["TrafficCoverage"].mean()

        ]

        plt.bar(

            ["MGO","GA","PSO"],

            traffic

        )

        plt.ylabel("Coverage (%)")

        plt.title(make_title("Traffic Coverage"))

        plt.grid(True)

        plt.savefig(
            "comparison_results/traffic_coverage.png"
        )

        plt.close()

        # -----------------------------------------
        # Area Coverage
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        area = [

            mgo["AreaCoverage"].mean(),

            ga["AreaCoverage"].mean(),

            pso["AreaCoverage"].mean()

        ]

        plt.bar(

            ["MGO","GA","PSO"],

            area

        )

        plt.ylabel("Coverage (%)")

        plt.title(make_title("Area Coverage"))

        plt.grid(True)

        plt.savefig(
            "comparison_results/area_coverage.png"
        )

        plt.close()

        # -----------------------------------------
        # Overlap
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        overlap = [

            mgo["Overlap"].mean(),

            ga["Overlap"].mean(),

            pso["Overlap"].mean()

        ]

        plt.bar(

            ["MGO","GA","PSO"],

            overlap

        )

        plt.ylabel("Overlap (%)")

        plt.title(make_title("Coverage Overlap"))

        plt.grid(True)

        plt.savefig(
            "comparison_results/overlap.png"
        )

        plt.close()

        # -----------------------------------------
        # Coverage Holes
        # -----------------------------------------

        plt.figure(figsize=(8,5))

        holes = [

            mgo["CoverageHoles"].mean(),

            ga["CoverageHoles"].mean(),

            pso["CoverageHoles"].mean()

        ]

        plt.bar(

            ["MGO","GA","PSO"],

            holes

        )

        plt.ylabel("Cells")

        plt.title(make_title("Coverage Holes"))

        plt.grid(True)

        plt.savefig(
            "comparison_results/coverage_holes.png"
        )

        plt.close()

        # -----------------------------------------
        # Covered vs Uncovered Population Comparison
        # -----------------------------------------

        if "CoveredPopulation" in mgo.columns and "TotalPopulation" in mgo.columns:
            plt.figure(figsize=(8, 5))

            total_pop = mgo["TotalPopulation"].iloc[0]
            mgo_cov = mgo["CoveredPopulation"].mean()
            ga_cov = ga["CoveredPopulation"].mean()
            pso_cov = pso["CoveredPopulation"].mean()

            covered_list = [mgo_cov, ga_cov, pso_cov]
            uncovered_list = [total_pop - mgo_cov, total_pop - ga_cov, total_pop - pso_cov]

            x = ["MGO", "GA", "PSO"]

            plt.bar(x, covered_list, label="Covered Population", color="#2ca02c")
            plt.bar(x, uncovered_list, bottom=covered_list, label="Uncovered Population", color="#d62728", alpha=0.7)

            for i, (cov, unc) in enumerate(zip(covered_list, uncovered_list)):
                pct = (cov / total_pop) * 100
                plt.text(i, cov / 2, f"{cov:.0f}\n({pct:.1f}%)", ha="center", va="center", color="white", fontweight="bold")

            plt.ylabel("Population Count")
            plt.title(make_title("Population Coverage Comparison (Covered vs Uncovered)"))
            plt.legend(loc="lower right")
            plt.grid(True, linestyle="--", alpha=0.5)

            plt.savefig(
                "comparison_results/population_comparison.png",
                dpi=300,
                bbox_inches="tight"
            )

            plt.close()

        print("\nComparison plots saved successfully!")