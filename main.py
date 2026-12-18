"""
=========================================================
Digital Twin Based Cellular Network Planning Framework
Main Execution Module
=========================================================

Automatically executes MGO, GA, and PSO algorithms in a single run.
Generates CSV results, statistical comparison, and visualization plots.
"""

import sys
import os
import csv
import time
import argparse

from config import DEFAULT_LOCATION, WORLDPOP_RASTER
from network.population import PopulationModel
from network.traffic import TrafficModel
from network.radius import RadiusModel
from network.coverage import CoverageModel
from algorithms.fitness import FitnessFunction
from algorithms.mountain_gazelle_optimizer import MountainGazelleOptimizer
from algorithms.genetic_algorithm import GeneticAlgorithm
from algorithms.particle_swarm import ParticleSwarmOptimization
from visualization.tower_visualization import TowerVisualization
from visualization.convergence import ConvergencePlot
from visualization.combined_convergence import CombinedConvergence
from visualization.coverage_heatmap import CoverageHeatmap
from visualization.boxplots import BoxPlots
from evaluation.statistics import Statistics
from evaluation.significance_test import SignificanceTest
from visualization.comparison_plot import ComparisonPlot

# =====================================================
# LOCATION SELECTION (CLI Arg, Env Var, Interactive, or Fallback)
# =====================================================

parser = argparse.ArgumentParser(description="Digital Twin Cellular Network Planning Framework")
parser.add_argument("positional_location", nargs="*", help="Target location in India (e.g. Mumbai, Delhi, Indiranagar)")
parser.add_argument("-l", "--location", type=str, help="Target location in India")
args, _ = parser.parse_known_args()

if args.location and args.location.strip():
    location = args.location.strip()
elif args.positional_location:
    location = " ".join(args.positional_location).strip()
elif os.getenv("LOCATION"):
    location = os.getenv("LOCATION").strip()
else:
    try:
        user_loc = input("\nEnter location: ").strip()
        location = user_loc if user_loc else DEFAULT_LOCATION
    except (EOFError, KeyboardInterrupt):
        location = DEFAULT_LOCATION
    except Exception:
        location = DEFAULT_LOCATION

print(f"\n=====================================================")
print(f" Digital Twin Cellular Network Planning Framework")
print(f" Query Location: {location}")
print(f"=====================================================\n")

# =====================================================
# ENVIRONMENT CREATION
# =====================================================

city = PopulationModel(WORLDPOP_RASTER)
population = city.generate_population(location)

loc_name = location
if hasattr(city, "location_info") and city.location_info:
    loc_name = city.location_info.get("name", location)
    lat = city.location_info.get("latitude")
    lon = city.location_info.get("longitude")
    print(f"Resolved Location : {loc_name}")
    print(f"Coordinates       : Lat {lat}, Lon {lon}\n")

traffic_model = TrafficModel(population)
traffic_maps = traffic_model.generate()
peak_slot, _ = traffic_model.get_peak_traffic()

radius_model = RadiusModel(
    population,
    traffic_maps[peak_slot]
)

coverage = CoverageModel(
    population,
    traffic_maps[peak_slot]
)

fitness = FitnessFunction()

# =====================================================
# ALGORITHM EXECUTION (MGO, GA, PSO)
# =====================================================

algorithms = {
    "mgo": ("Mountain Gazelle Optimizer (MGO)", MountainGazelleOptimizer),
    "ga": ("Genetic Algorithm (GA)", GeneticAlgorithm),
    "pso": ("Particle Swarm Optimization (PSO)", ParticleSwarmOptimization)
}

NUM_RUNS = 50

os.makedirs("results", exist_ok=True)
os.makedirs("comparison_results", exist_ok=True)

all_histories = {}
best_solutions = {}
best_reports = {}
best_scores = {}

for key, (algo_name, OptimizerClass) in algorithms.items():

    print(f"\n---> Executing {algo_name} ({NUM_RUNS} Runs)...")

    optimizer = OptimizerClass(
        coverage,
        fitness,
        radius_model
    )

    csv_path = f"results/{key}_results.csv"
    with open(csv_path, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "Location",
            "Run",
            "Fitness",
            "Runtime",
            "PopulationCoverage",
            "CoveredPopulation",
            "TotalPopulation",
            "TrafficCoverage",
            "AreaCoverage",
            "Overlap",
            "CoverageHoles"
        ])

        run_best_solution = None
        run_best_score = float("-inf")
        run_best_history = None

        for run in range(NUM_RUNS):
            start_time = time.time()
            solution, score, history = optimizer.optimize()
            runtime = time.time() - start_time

            report = coverage.evaluate(solution)

            if score > run_best_score:
                run_best_score = score
                run_best_solution = solution
                run_best_history = history

            writer.writerow([
                loc_name,
                run + 1,
                score,
                runtime,
                report["population_coverage"],
                report["covered_population"],
                report["total_population"],
                report["traffic_coverage"],
                report["area_coverage"],
                report["overlap"],
                report["coverage_holes"]
            ])
            csv_file.flush()

            print(
                f"  Run {run + 1:02d}/{NUM_RUNS:02d} | "
                f"Fitness = {score:.4f} | "
                f"Pop Cov = {report['population_coverage']:6.2f}% | "
                f"Runtime = {runtime:.2f}s"
            )

    all_histories[key] = run_best_history
    best_solutions[key] = run_best_solution
    best_scores[key] = run_best_score
    best_reports[key] = coverage.evaluate(run_best_solution)

    # Per-algorithm Plots
    ConvergencePlot.plot(
        run_best_history,
        algorithm_name=key.upper(),
        filename=f"{key}_convergence.png",
        location=loc_name
    )

    TowerVisualization.plot(
        population,
        run_best_solution,
        title=f"{key.upper()} Tower Placement Layout",
        filename=f"{key}_tower_layout.png",
        location=loc_name
    )

    CoverageHeatmap.plot(
        population,
        run_best_solution,
        title=f"{key.upper()} Coverage Heatmap",
        filename=f"{key}_coverage_heatmap.png",
        location=loc_name
    )

# =====================================================
# STATISTICAL ANALYSIS & COMPARISON PLOTS
# =====================================================

print("\n=====================================================")
print(" Generating Statistical Summary and Comparison Plots")
print("=====================================================\n")

Statistics.compare(location=loc_name)
ComparisonPlot.plot(location=loc_name)
CombinedConvergence.plot(all_histories, location=loc_name)
BoxPlots.plot(location=loc_name)
SignificanceTest.compare()

# =====================================================
# FINAL SUMMARY REPORT
# =====================================================

print("\n==========================================================================")
print("                       IEEE DEMONSTRATION SUMMARY                         ")
print("==========================================================================")
print(f"Target Location : {location}\n")
print(f"{'Metric':<28} {'MGO (Proposed)':<18} {'GA (Baseline)':<18} {'PSO (Baseline)':<18}")
print("-" * 78)
print(f"{'Fitness Score':<28} {best_scores['mgo']:<18.4f} {best_scores['ga']:<18.4f} {best_scores['pso']:<18.4f}")
print(f"{'Population Coverage (%)':<28} {best_reports['mgo']['population_coverage']:<18.2f} {best_reports['ga']['population_coverage']:<18.2f} {best_reports['pso']['population_coverage']:<18.2f}")
print(f"{'Covered Population':<28} {best_reports['mgo']['covered_population']:<18.2f} {best_reports['ga']['covered_population']:<18.2f} {best_reports['pso']['covered_population']:<18.2f}")
print(f"{'Total Grid Population':<28} {best_reports['mgo']['total_population']:<18.2f} {best_reports['ga']['total_population']:<18.2f} {best_reports['pso']['total_population']:<18.2f}")
print(f"{'Traffic Coverage (%)':<28} {best_reports['mgo']['traffic_coverage']:<18.2f} {best_reports['ga']['traffic_coverage']:<18.2f} {best_reports['pso']['traffic_coverage']:<18.2f}")
print(f"{'Area Coverage (%)':<28} {best_reports['mgo']['area_coverage']:<18.2f} {best_reports['ga']['area_coverage']:<18.2f} {best_reports['pso']['area_coverage']:<18.2f}")
print(f"{'Coverage Overlap (%)':<28} {best_reports['mgo']['overlap']:<18.2f} {best_reports['ga']['overlap']:<18.2f} {best_reports['pso']['overlap']:<18.2f}")
print(f"{'Coverage Holes (Cells)':<28} {best_reports['mgo']['coverage_holes']:<18d} {best_reports['ga']['coverage_holes']:<18d} {best_reports['pso']['coverage_holes']:<18d}")
print("==========================================================================\n")
print("All result CSVs, statistical summaries, and comparison graphs saved.")