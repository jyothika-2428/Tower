import pandas as pd
from scipy.stats import f_oneway, ttest_ind


class SignificanceTest:

    @staticmethod
    def analyze_metric(metric):

        print(f"\n{'='*60}")
        print(f"Metric : {metric}")
        print(f"{'='*60}")

        import os

        def safe_read(filepath, metric):
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                try:
                    df = pd.read_csv(filepath)
                    if metric in df.columns:
                        return df[metric]
                except Exception:
                    return None
            return None

        mgo = safe_read("results/mgo_results.csv", metric)
        ga = safe_read("results/ga_results.csv", metric)
        pso = safe_read("results/pso_results.csv", metric)

        if mgo is None or ga is None or pso is None:
            print(f"Skipping significance test for {metric}: one or more result files missing or empty.")
            return

        # ------------------------
        # ANOVA
        # ------------------------
        f_stat, p = f_oneway(mgo, ga, pso)

        print("\nOne-way ANOVA")
        print(f"F Statistic : {f_stat:.4f}")
        print(f"P Value     : {p:.6f}")

        if p < 0.05:
            print("Conclusion  : Significant difference exists.")
        else:
            print("Conclusion  : No significant difference.")

        # ------------------------
        # Pairwise t-tests
        # ------------------------
        print("\nPairwise t-tests")

        tests = [
            ("MGO", "GA", mgo, ga),
            ("MGO", "PSO", mgo, pso),
            ("GA", "PSO", ga, pso)
        ]

        for a, b, x, y in tests:

            t_stat, p = ttest_ind(x, y)

            print(f"\n{a} vs {b}")
            print(f"t Statistic : {t_stat:.4f}")
            print(f"P Value     : {p:.6f}")

            if p < 0.05:
                print("Result      : Significant")
            else:
                print("Result      : Not Significant")

    @staticmethod
    def compare():

        metrics = [
            "Fitness",
            "PopulationCoverage",
            "TrafficCoverage",
            "AreaCoverage",
            "Overlap",
            "CoverageHoles",
            "Runtime"
        ]

        print("\n\n========== STATISTICAL SIGNIFICANCE TEST ==========\n")

        for metric in metrics:
            SignificanceTest.analyze_metric(metric)