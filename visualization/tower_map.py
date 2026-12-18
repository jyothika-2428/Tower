"""
Interactive Folium Map Generator for Cellular Tower Placement.
Maps grid coordinates and coverage radii back to geographic latitude/longitude.
"""

import math
import folium
import numpy as np

from config import GRID_SIZE


TOWER_STYLE = {
    "Macro": {"color": "#1d4ed8", "fill": "#3b82f6", "icon": "signal"},
    "Micro": {"color": "#15803d", "fill": "#22c55e", "icon": "wifi"},
    "SmallCell": {"color": "#b45309", "fill": "#f59e0b", "icon": "broadcast-tower"},
}


def grid_to_latlon(row, col, bounding_box, grid_size=GRID_SIZE):
    """Convert a (row, col) grid cell index into geographic (latitude, longitude)."""
    south, north, west, east = bounding_box
    lat = north - ((row + 0.5) / grid_size) * (north - south)
    lon = west + ((col + 0.5) / grid_size) * (east - west)
    return float(lat), float(lon)


def grid_radius_to_meters(radius_cells, bounding_box, grid_size=GRID_SIZE):
    """Convert coverage radius in grid units into approximate meters."""
    south, north, west, east = bounding_box
    mid_lat = (south + north) / 2.0
    lat_cell_m = ((north - south) / grid_size) * 111_320.0
    lon_cell_m = ((east - west) / grid_size) * 111_320.0 * math.cos(math.radians(mid_lat))
    avg_cell_m = (lat_cell_m + lon_cell_m) / 2.0
    return float(radius_cells * avg_cell_m)


class TowerMap:

    @staticmethod
    def build(
        bounding_box,
        towers,
        population_grid=None,
        center=None,
        grid_size=GRID_SIZE,
    ):
        """Build an interactive Folium map with tower markers, coverage circles, and population grid."""
        south, north, west, east = bounding_box
        center_lat, center_lon = center if center else ((south + north) / 2.0, (west + east) / 2.0)

        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=14,
            tiles="OpenStreetMap",
            control_scale=True,
        )

        # Study area bounding box
        folium.Rectangle(
            bounds=[[south, west], [north, east]],
            color="#334155",
            weight=2,
            dash_array="6",
            fill=False,
            tooltip="Target Study Area",
        ).add_to(m)

        # Optional population density grid layer
        if population_grid is not None:
            pop_group = folium.FeatureGroup(name="Population Density Grid", show=True)
            max_pop = max(float(np.max(population_grid)), 1.0)
            lat_step = (north - south) / grid_size
            lon_step = (east - west) / grid_size

            for r in range(grid_size):
                for c in range(grid_size):
                    val = float(population_grid[r, c])
                    intensity = val / max_pop
                    if intensity <= 0.01:
                        continue
                    cell_north = north - r * lat_step
                    cell_south = north - (r + 1) * lat_step
                    cell_west = west + c * lon_step
                    cell_east = west + (c + 1) * lon_step
                    folium.Rectangle(
                        bounds=[[cell_south, cell_west], [cell_north, cell_east]],
                        color=None,
                        fill=True,
                        fill_color="#ef4444" if intensity > 0.65 else ("#f97316" if intensity > 0.3 else "#facc15"),
                        fill_opacity=0.12 + 0.38 * intensity,
                        tooltip=f"Cell ({r}, {c}) | Pop: {val:.1f}",
                    ).add_to(pop_group)
            pop_group.add_to(m)

        # Tower markers and coverage circles
        tower_group = folium.FeatureGroup(name="Optimized Towers & Coverage", show=True)

        for idx, tower in enumerate(towers, start=1):
            t_lat, t_lon = grid_to_latlon(tower.row, tower.col, bounding_box, grid_size=grid_size)
            radius_m = grid_radius_to_meters(tower.radius, bounding_box, grid_size=grid_size)
            style = TOWER_STYLE.get(
                tower.tower_type,
                {"color": "#0f766e", "fill": "#14b8a6", "icon": "signal"},
            )

            folium.Circle(
                location=[t_lat, t_lon],
                radius=radius_m,
                color=style["color"],
                weight=2,
                fill=True,
                fill_color=style["fill"],
                fill_opacity=0.18,
                tooltip=f"T{idx} ({tower.tower_type}) — Radius: {radius_m:.0f} m",
            ).add_to(tower_group)

            popup_html = (
                f"<div style='font-family: sans-serif; min-width: 190px;'>"
                f"<b>Tower T{idx} — {tower.tower_type}</b><br>"
                f"<hr style='margin: 4px 0;'>"
                f"<b>Latitude:</b> {t_lat:.6f}<br>"
                f"<b>Longitude:</b> {t_lon:.6f}<br>"
                f"<b>Grid Cell:</b> ({tower.row}, {tower.col})<br>"
                f"<b>Radius:</b> {tower.radius:.2f} cells (~{radius_m:.0f} m)<br>"
                f"<b>Load / Capacity:</b> {tower.current_load:.0f} / {tower.capacity} "
                f"({tower.utilization():.1f}%)<br>"
                f"<b>Power:</b> {tower.power} W | <b>Cost:</b> {tower.cost}"
                f"</div>"
            )

            folium.Marker(
                location=[t_lat, t_lon],
                popup=folium.Popup(popup_html, max_width=260),
                tooltip=f"T{idx}: {tower.tower_type} ({t_lat:.4f}, {t_lon:.4f})",
                icon=folium.Icon(color="blue" if tower.tower_type == "Macro" else ("green" if tower.tower_type == "Micro" else "orange"), icon="signal", prefix="glyphicon"),
            ).add_to(tower_group)

        tower_group.add_to(m)
        folium.LayerControl(collapsed=False).add_to(m)
        m.fit_bounds([[south, west], [north, east]])
        return m

