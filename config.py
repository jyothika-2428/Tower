"""
=========================================================
Configuration File
Digital Twin Based Cellular Network Planning
=========================================================
"""

# =========================================================
# RANDOM SEED
# =========================================================

RANDOM_SEED = 42


# =========================================================
# MAP SETTINGS
# =========================================================

GRID_SIZE = 12

# Default target location in India if none is specified via CLI or environment variables.
# Can be any city, district, neighborhood, or landmark in India.
# Examples: "Mumbai", "Delhi", "Kolkata", "Chennai", "Hyderabad", "Jaipur", "Indiranagar Bangalore"
DEFAULT_LOCATION = "Anna Nagar, Chennai, Tamil Nadu"


# =========================================================
# WORLDPOP DATASET
# =========================================================
# Population values are obtained from the WorldPop raster.
# The synthetic population parameters used previously are
# no longer required.

WORLDPOP_RASTER = "data/worldpop/india_population.tif"


# =========================================================
# FITNESS PENALTIES
# =========================================================

SPACING_PENALTY = 0.50
TYPE_PENALTY = 0.15
HOLE_PENALTY = 0.15


# =========================================================
# TRAFFIC MODEL
# =========================================================

TIME_SLOTS = [
    "Morning",
    "Afternoon",
    "Evening",
    "Night"
]

TRAFFIC_VARIATION = {
    "Morning": 1.20,
    "Afternoon": 1.00,
    "Evening": 1.35,
    "Night": 0.60
}


# =========================================================
# TOWER TYPES
# =========================================================

TOWER_TYPES = {

    "Macro": {

        "radius": 3.5,
        "capacity": 500,
        "cost": 100,
        "power": 1000

    },

    "Micro": {

        "radius": 2.2,
        "capacity": 200,
        "cost": 45,
        "power": 450

    },

    "SmallCell": {

        "radius": 1.2,
        "capacity": 80,
        "cost": 18,
        "power": 120

    }

}


# =========================================================
# OPTIMIZATION SETTINGS
# =========================================================

NUM_TOWERS = 5

MAX_ITERATIONS = 150

POPULATION_SIZE = 30


# =========================================================
# FITNESS WEIGHTS
# =========================================================

WEIGHTS = {

    "population": 0.30,
    "traffic": 0.22,
    "area": 0.13,

    "overlap": 0.25,
    "load": 0.10,

    "energy": 0.00,
    "latency": 0.00,
    "recovery": 0.00

}


# =========================================================
# ENERGY SETTINGS
# =========================================================

ENABLE_SLEEP_MODE = True

ENERGY_WEIGHT = 0.05


# =========================================================
# LOAD BALANCING
# =========================================================

LOAD_BALANCING_WEIGHT = 0.10

MAX_LOAD = 0.85


# =========================================================
# QoS
# =========================================================

QOS_THRESHOLD = 0.80

MAX_LATENCY = 100


# =========================================================
# FAILURE RECOVERY
# =========================================================

FAILURE_PROBABILITY = 0.05

RECOVERY_RADIUS_MULTIPLIER = 1.25


# =========================================================
# VISUALIZATION
# =========================================================

FIGURE_SIZE = (10, 10)

SHOW_GRID = True

SHOW_LABELS = True

HEATMAP_ALPHA = 0.75


# =========================================================
# REPORTING
# =========================================================

SAVE_RESULTS = True

SAVE_PLOTS = True

RESULTS_FOLDER = "results/"