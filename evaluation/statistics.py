"""
=========================================================
Statistical Comparison
Digital Twin Cellular Network Planning Framework
=========================================================

Generates a statistical comparison of all optimization
algorithms based on their result CSV files.
"""

import os
import pandas as pd


class Statistics:

    @staticmethod
    def compare(location=None):

        algorithms = ["mgo", "ga", "pso"]

        comparison = []

        os.makedirs("results", exist_ok=True)

        for algo in algorithms:

            filename = f"results/{algo}_results.csv"

            if not os.path.exists(filename) or os.path.getsize(filename) == 0:
                print(f"Skipping {filename} (not found or empty)")
                continue

            try:
                df = pd.read_csv(filename)
            except Exception as e:
                print(f"Skipping {filename} (error reading file: {e})")
                continue

            loc_name = location
            if not loc_name and "Location" in df.columns and len(df["Location"]) > 0:
                loc_name = str(df["Location"].iloc[0])
            if not loc_name:
                loc_name = "N/A"

            summary = {

                "Area": loc_name,
                "Algorithm": algo.upper(),

                "Fitness Mean": df["Fitness"].mean(),
                "Fitness Std": df["Fitness"].std(),
                "Fitness Best": df["Fitness"].max(),
                "Fitness Worst": df["Fitness"].min(),
                "Fitness Median": df["Fitness"].median(),

                "Runtime Mean": df["Runtime"].mean(),
                "Runtime Std": df["Runtime"].std(),

                "Population Coverage (%) Mean": df["PopulationCoverage"].mean() if "PopulationCoverage" in df.columns else None,
                "Population Coverage (%) Std": df["PopulationCoverage"].std() if "PopulationCoverage" in df.columns else None,
                "Population Coverage (%) Best": df["PopulationCoverage"].max() if "PopulationCoverage" in df.columns else None,
                "Population Coverage (%) Worst": df["PopulationCoverage"].min() if "PopulationCoverage" in df.columns else None,

                "Covered Population Mean": df["CoveredPopulation"].mean() if "CoveredPopulation" in df.columns else None,
                "Total Population": df["TotalPopulation"].iloc[0] if "TotalPopulation" in df.columns else None,

                "Traffic Mean": df["TrafficCoverage"].mean() if "TrafficCoverage" in df.columns else None,
                "Traffic Std": df["TrafficCoverage"].std() if "TrafficCoverage" in df.columns else None,

                "Area Mean": df["AreaCoverage"].mean() if "AreaCoverage" in df.columns else None,
                "Area Std": df["AreaCoverage"].std() if "AreaCoverage" in df.columns else None,

                "Overlap Mean": df["Overlap"].mean() if "Overlap" in df.columns else None,
                "Overlap Std": df["Overlap"].std() if "Overlap" in df.columns else None,

                "Holes Mean": df["CoverageHoles"].mean() if "CoverageHoles" in df.columns else None,
                "Holes Std": df["CoverageHoles"].std() if "CoverageHoles" in df.columns else None

            }

            comparison.append(summary)

        if not comparison:

            print("No result files found.")
            return

        summary_df = pd.DataFrame(comparison)

        summary_df = summary_df.round(4)

        summary_df.to_csv(
            "results/statistical_summary.csv",
            index=False
        )

        summary_df.to_csv(
            "results/statistical_comparison.csv",
            index=False
        )

        # Dedicated Population Comparison Summary CSV
        pop_cols = [
            "Area",
            "Algorithm",
            "Population Coverage (%) Mean",
            "Population Coverage (%) Std",
            "Population Coverage (%) Best",
            "Population Coverage (%) Worst",
            "Covered Population Mean",
            "Total Population"
        ]
        available_pop_cols = [c for c in pop_cols if c in summary_df.columns]
        pop_summary_df = summary_df[available_pop_cols]
        pop_summary_df.to_csv(
            "results/population_comparison_summary.csv",
            index=False
        )

        print("\nStatistical comparison saved successfully.\n")

        print(
            "Summary File:",
            os.path.abspath(
                "results/statistical_summary.csv"
            )
        )
        print(
            "Population Summary File:",
            os.path.abspath(
                "results/population_comparison_summary.csv"
            )
        )

        print()

        print("=== POPULATION COVERAGE & COMPARISON SUMMARY ===")
        print(pop_summary_df.to_string(index=False))
        print()