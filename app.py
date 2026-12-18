"""
Digital Twin Cellular Network Planning Framework
Interactive Streamlit Web Application
"""

import os
import time
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from config import GRID_SIZE, RANDOM_SEED, WORLDPOP_RASTER
from network.location_loader import LocationLoader
from network.gis.raster_loader import RasterLoader
from network.gis.grid_generator import GridGenerator
from network.traffic import TrafficModel
from network.radius import RadiusModel
from network.coverage import CoverageModel
from algorithms.fitness import FitnessFunction
from algorithms.mountain_gazelle_optimizer import MountainGazelleOptimizer
from algorithms.genetic_algorithm import GeneticAlgorithm
from algorithms.particle_swarm import ParticleSwarmOptimization
from visualization.tower_map import TowerMap, grid_to_latlon, grid_radius_to_meters


st.set_page_config(
    page_title="Cellular Tower Placement Optimizer",
    page_icon="📡",
    layout="wide",
)

PRESETS = {
    "Custom Coordinates": None,
    "Anna Nagar, Chennai (13.0850, 80.2101)": (13.0850, 80.2101),
    "Kasavanahalli, Bengaluru (12.9081, 77.6763)": (12.9081, 77.6763),
    "Indiranagar, Bengaluru (12.9784, 77.6408)": (12.9784, 77.6408),
    "Marine Drive, Mumbai (18.9432, 72.8235)": (18.9432, 72.8235),
    "Connaught Place, Delhi (28.6315, 77.2167)": (28.6315, 77.2167),
}

ALGORITHMS = {
    "Mountain Gazelle Optimizer (MGO)": ("mgo", MountainGazelleOptimizer),
    "Genetic Algorithm (GA)": ("ga", GeneticAlgorithm),
    "Particle Swarm Optimization (PSO)": ("pso", ParticleSwarmOptimization),
}


@st.cache_resource
def get_raster_loader():
    raster_path = os.path.join(os.path.dirname(__file__), WORLDPOP_RASTER)
    return RasterLoader(raster_path)


def run_optimization(location_info, algo_selection, seed=RANDOM_SEED):
    random.seed(seed)
    np.random.seed(seed)

    raster_loader = get_raster_loader()
    cropped = raster_loader.crop(location_info["bounding_box"])
    population = GridGenerator.resize(cropped, GRID_SIZE)

    traffic_model = TrafficModel(population)
    traffic_maps = traffic_model.generate()
    peak_slot, _ = traffic_model.get_peak_traffic()

    radius_model = RadiusModel(population, traffic_maps[peak_slot])
    coverage_model = CoverageModel(population, traffic_maps[peak_slot])
    fitness_fn = FitnessFunction()

    if algo_selection == "Compare All (MGO, GA, PSO)":
        selected = list(ALGORITHMS.items())
    else:
        selected = [(algo_selection, ALGORITHMS[algo_selection])]

    outputs = {}
    for label, (key, OptimizerClass) in selected:
        random.seed(seed)
        np.random.seed(seed)
        t0 = time.time()
        optimizer = OptimizerClass(coverage_model, fitness_fn, radius_model)
        solution, score, history = optimizer.optimize()
        runtime = time.time() - t0
        report = coverage_model.evaluate(solution)
        outputs[label] = {
            "key": key,
            "towers": solution,
            "score": float(score),
            "history": history,
            "runtime": runtime,
            "report": report,
        }

    return {
        "location_info": location_info,
        "population": population,
        "peak_slot": peak_slot,
        "results": outputs,
    }


def build_tower_dataframe(towers, bounding_box):
    rows = []
    for idx, t in enumerate(towers, start=1):
        lat, lon = grid_to_latlon(t.row, t.col, bounding_box, grid_size=GRID_SIZE)
        radius_m = grid_radius_to_meters(t.radius, bounding_box, grid_size=GRID_SIZE)
        rows.append(
            {
                "Tower": f"T{idx}",
                "Type": t.tower_type,
                "Latitude": round(lat, 6),
                "Longitude": round(lon, 6),
                "Grid Row": t.row,
                "Grid Col": t.col,
                "Radius (cells)": round(float(t.radius), 2),
                "Radius (m)": round(radius_m, 1),
                "Load": round(float(t.current_load), 1),
                "Capacity": t.capacity,
                "Utilization (%)": round(float(t.utilization()), 2),
                "Power (W)": t.power,
                "Cost": t.cost,
            }
        )
    return pd.DataFrame(rows)


def plot_grid_layout(population, towers, title):
    fig, ax = plt.subplots(figsize=(6, 5.5))
    img = ax.imshow(population, cmap="YlOrRd", origin="upper")
    colors = {"Macro": "#1d4ed8", "Micro": "#15803d", "SmallCell": "#d97706"}
    markers = {"Macro": "o", "Micro": "^", "SmallCell": "s"}

    for idx, tower in enumerate(towers, start=1):
        color = colors.get(tower.tower_type, "blue")
        marker = markers.get(tower.tower_type, "o")
        ax.scatter(
            tower.col,
            tower.row,
            color=color,
            marker=marker,
            s=130,
            edgecolors="black",
            zorder=3,
            label=tower.tower_type if tower.tower_type not in [t.tower_type for t in towers[: idx - 1]] else "",
        )
        circle = Circle(
            (tower.col, tower.row),
            tower.radius,
            fill=False,
            color=color,
            linewidth=2,
        )
        ax.add_patch(circle)
        ax.text(
            tower.col + 0.15,
            tower.row - 0.15,
            f"T{idx}",
            fontsize=9,
            fontweight="bold",
            color="black",
        )

    fig.colorbar(img, ax=ax, label="Population Density")
    ax.set_title(title)
    ax.set_xlabel("Grid Column (West -> East)")
    ax.set_ylabel("Grid Row (North -> South)")
    ax.grid(alpha=0.25)
    if towers:
        ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    return fig


def plot_convergence(results_dict):
    fig, ax = plt.subplots(figsize=(6, 5.5))
    for label, res in results_dict.items():
        ax.plot(res["history"], linewidth=2, label=f"{label} (best={res['score']:.4f})")
    ax.set_title("Fitness Convergence")
    ax.set_xlabel("Iteration")
    ax.set_ylabel("Fitness Score")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


# =========================================================
# UI LAYOUT
# =========================================================

st.title("📡 Digital Twin Cellular Tower Placement Optimizer")
st.caption(
    "Enter any geographic coordinates in India (or search a place name) to compute "
    "population-aware optimal cellular tower placements using MGO, GA, or PSO."
)

with st.sidebar:
    st.header("Target Area & Settings")

    input_mode = st.radio(
        "Location Input Mode",
        ["Coordinates (Lat, Lon)", "Location Name (India)"],
        index=0,
    )

    if input_mode == "Coordinates (Lat, Lon)":
        preset_name = st.selectbox(
            "Quick Presets",
            list(PRESETS.keys()),
            index=1,
        )
        preset_coords = PRESETS[preset_name]
        default_lat = preset_coords[0] if preset_coords else 13.0850
        default_lon = preset_coords[1] if preset_coords else 80.2101

        col_lat, col_lon = st.columns(2)
        with col_lat:
            lat_input = st.number_input(
                "Latitude",
                min_value=6.75,
                max_value=35.50,
                value=float(default_lat),
                step=0.005,
                format="%.5f",
            )
        with col_lon:
            lon_input = st.number_input(
                "Longitude",
                min_value=68.20,
                max_value=97.39,
                value=float(default_lon),
                step=0.005,
                format="%.5f",
            )

        span_km = st.slider(
            "Study Area Span (approx. km)",
            min_value=1.5,
            max_value=10.0,
            value=2.8,
            step=0.5,
            help="Width and height of the square area centered on the given coordinates.",
        )
        span_deg = span_km / 111.32
    else:
        location_query = st.text_input(
            "Place Name in India",
            value="Anna Nagar, Chennai, Tamil Nadu",
            help="Examples: Mumbai, Indiranagar Bangalore, Connaught Place Delhi",
        )

    algo_selection = st.selectbox(
        "Optimization Algorithm",
        list(ALGORITHMS.keys()) + ["Compare All (MGO, GA, PSO)"],
        index=0,
    )

    run_clicked = st.button("🚀 Optimize Tower Placement", type="primary", width="stretch")

# Auto-run once on initial page load so visitors immediately see a working example
if "opt_state" not in st.session_state:
    st.session_state["opt_state"] = None
    st.session_state["error_msg"] = None
    run_clicked = True

if run_clicked:
    st.session_state["error_msg"] = None
    try:
        if input_mode == "Coordinates (Lat, Lon)":
            label = preset_name if PRESETS.get(preset_name) == (round(lat_input, 4), round(lon_input, 4)) else None
            loc_info = LocationLoader.from_coordinates(
                lat_input,
                lon_input,
                span_deg=span_deg,
                name=label,
            )
        else:
            loc_info = LocationLoader.get_location(location_query)

        with st.spinner("Loading WorldPop population raster and optimizing tower placement..."):
            st.session_state["opt_state"] = run_optimization(loc_info, algo_selection)
    except Exception as exc:
        st.session_state["error_msg"] = str(exc)

if st.session_state.get("error_msg"):
    st.error(st.session_state["error_msg"])

state = st.session_state.get("opt_state")
if state:
    loc_info = state["location_info"]
    bbox = loc_info["bounding_box"]
    results = state["results"]

    st.subheader(f"📍 {loc_info['name']}")
    st.caption(
        f"Center: `{loc_info['latitude']:.5f}, {loc_info['longitude']:.5f}` | "
        f"Bounds: Lat `[{bbox[0]:.4f}, {bbox[1]:.4f}]`, Lon `[{bbox[2]:.4f}, {bbox[3]:.4f}]` | "
        f"Peak Traffic Slot: `{state['peak_slot']}`"
    )

    if len(results) > 1:
        selected_algo_label = st.selectbox(
            "Select Algorithm Result to Inspect on Map & Table",
            list(results.keys()),
            index=0,
        )
    else:
        selected_algo_label = next(iter(results.keys()))

    active = results[selected_algo_label]
    report = active["report"]
    towers = active["towers"]

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Population Coverage", f"{report['population_coverage']:.2f}%")
    m2.metric("Traffic Coverage", f"{report['traffic_coverage']:.2f}%")
    m3.metric("Area Coverage", f"{report['area_coverage']:.2f}%")
    m4.metric("Overlap", f"{report['overlap']:.2f}%")
    m5.metric("Coverage Holes", f"{report['coverage_holes']} cells")
    m6.metric("Fitness / Time", f"{active['score']:.4f}", f"{active['runtime']:.2f}s")

    tab_map, tab_table, tab_charts = st.tabs(
        ["🗺️ Interactive Tower Map", "📋 Tower Coordinates & Specs", "📊 Density & Convergence"]
    )

    with tab_map:
        st.markdown(
            "**Legend:** 🔵 `Macro` (High capacity, wide radius) · "
            "🟢 `Micro` (Medium capacity) · 🟠 `SmallCell` (Localized hotspot)"
        )
        fmap = TowerMap.build(
            bounding_box=bbox,
            towers=towers,
            population_grid=state["population"],
            center=(loc_info["latitude"], loc_info["longitude"]),
        )
        st_folium(fmap, width=None, height=540, returned_objects=[])

    with tab_table:
        df = build_tower_dataframe(towers, bbox)
        st.dataframe(df, width="stretch", hide_index=True)

        total_cost = float(df["Cost"].sum()) if not df.empty else 0.0
        total_power = float(df["Power (W)"].sum()) if not df.empty else 0.0
        st.info(
            f"**Network Totals ({selected_algo_label}):** "
            f"{len(df)} towers | Total Cost: `{total_cost:.0f}` | Total Power: `{total_power:.0f} W`"
        )

        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Tower Placements (CSV)",
            data=csv_bytes,
            file_name=f"tower_placements_{active['key']}.csv",
            mime="text/csv",
        )

        if len(results) > 1:
            st.markdown("#### Algorithm Comparison Summary")
            comp_rows = []
            for label, res in results.items():
                r = res["report"]
                comp_rows.append(
                    {
                        "Algorithm": label,
                        "Fitness": round(res["score"], 4),
                        "Population Coverage (%)": r["population_coverage"],
                        "Traffic Coverage (%)": r["traffic_coverage"],
                        "Area Coverage (%)": r["area_coverage"],
                        "Overlap (%)": r["overlap"],
                        "Coverage Holes": r["coverage_holes"],
                        "Runtime (s)": round(res["runtime"], 2),
                    }
                )
            st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True)

    with tab_charts:
        c1, c2 = st.columns(2)
        with c1:
            fig_layout = plot_grid_layout(
                state["population"],
                towers,
                f"{selected_algo_label} — Population Grid & Tower Layout",
            )
            st.pyplot(fig_layout)
            plt.close(fig_layout)
        with c2:
            fig_conv = plot_convergence(results)
            st.pyplot(fig_conv)
            plt.close(fig_conv)

