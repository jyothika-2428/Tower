import os
import sys
import csv
import time

# Ensure project root is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import WORLDPOP_RASTER, DEFAULT_LOCATION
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
from evaluation.significance_test import SignificanceTest
from evaluation.statistics import Statistics
from visualization.comparison_plot import ComparisonPlot

NUM_RUNS = 50

os.makedirs("results", exist_ok=True)
os.makedirs("comparison_results", exist_ok=True)

import argparse

# -------------------------------------------------
# Location Selection (CLI Arg, Env Var, Interactive, or Fallback)
# -------------------------------------------------

parser = argparse.ArgumentParser(description="Tower Optimization Experiment Runner")
parser.add_argument("positional_location", nargs="*", help="Target location in India (e.g. Mumbai, Delhi)")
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

print(f"Target Location Query: {location}")

# -------------------------------------------------
# Create Environment
# -------------------------------------------------

city = PopulationModel(WORLDPOP_RASTER)
population = city.generate_population(location)

if hasattr(city, "location_info") and city.location_info:
    loc_name = city.location_info.get("name", location)
    lat = city.location_info.get("latitude")
    lon = city.location_info.get("longitude")
    print(f"Resolved Location    : {loc_name}")
    print(f"Coordinates          : Lat {lat}, Lon {lon}\n")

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

# -------------------------------------------------
# Algorithms
# -------------------------------------------------

algorithms = {
    "mgo": MountainGazelleOptimizer,
    "ga": GeneticAlgorithm,
    "pso": ParticleSwarmOptimization
}

# -------------------------------------------------
# Run Experiments
# -------------------------------------------------
all_histories = {}

for name, Optimizer in algorithms.items():

    print(f"\nRunning {name.upper()}...\n")

    optimizer = Optimizer(
        coverage,
        fitness,
        radius_model
    )

    csv_file = open(
        f"results/{name}_results.csv",
        "w",
        newline=""
    )

    writer = csv.writer(csv_file)

    # CSV Header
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
    best_solution = None
    best_score = float("-inf")
    best_history = None

    loc_name = location
    if hasattr(city, "location_info") and city.location_info:
        loc_name = city.location_info.get("name", location)

    for run in range(NUM_RUNS):

        start = time.time()

        solution, score, history = optimizer.optimize()

        runtime = time.time() - start

        report = coverage.evaluate(solution)
        if score > best_score:
            best_score = score
            best_solution = solution
            best_history = history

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
            f"{name.upper()} | Run {run + 1:02d} | "
            f"Fitness = {score:.4f} | "
            f"Pop Cov = {report['population_coverage']:6.2f}% | "
            f"Runtime = {runtime:.2f} sec"
        )

    csv_file.close()

    all_histories[name] = best_history

    ConvergencePlot.plot(
        best_history,
        algorithm_name=name.upper(),
        filename=f"{name}_convergence.png",
        location=loc_name
    )

    TowerVisualization.plot(
        population,
        best_solution,
        title=f"{name.upper()} Tower Placement",
        filename=f"{name}_tower_layout.png",
        location=loc_name
    )

    CoverageHeatmap.plot(
        population,
        best_solution,
        title=f"{name.upper()} Coverage Heatmap",
        filename=f"{name}_coverage_heatmap.png",
        location=loc_name
    )

print("\nAll experiments completed successfully!")

Statistics.compare(location=loc_name)
ComparisonPlot.plot(location=loc_name)
CombinedConvergence.plot(all_histories, location=loc_name)
BoxPlots.plot(location=loc_name)
SignificanceTest.compare()