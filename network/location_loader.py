import re
import requests


class LocationLoader:

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    INDIA_RASTER_BOUNDS = {
        "south": 6.750000309000001,
        "north": 35.5083335273,
        "west": 68.19166567390003,
        "east": 97.39166555710004,
    }

    @staticmethod
    def from_coordinates(latitude, longitude, span_deg=0.025, name=None):
        lat = float(latitude)
        lon = float(longitude)
        span = max(0.01, float(span_deg))

        bounds = LocationLoader.INDIA_RASTER_BOUNDS
        if not (bounds["south"] <= lat <= bounds["north"] and bounds["west"] <= lon <= bounds["east"]):
            raise ValueError(
                f"Coordinates ({lat:.4f}, {lon:.4f}) are outside the India population dataset bounds "
                f"(Lat {bounds['south']:.2f} to {bounds['north']:.2f}, "
                f"Lon {bounds['west']:.2f} to {bounds['east']:.2f})."
            )

        south = max(bounds["south"], lat - span / 2)
        north = min(bounds["north"], lat + span / 2)
        west = max(bounds["west"], lon - span / 2)
        east = min(bounds["east"], lon + span / 2)

        return {
            "name": name or f"Coordinates ({lat:.4f}, {lon:.4f})",
            "latitude": lat,
            "longitude": lon,
            "bounding_box": [south, north, west, east],
            "geojson": None,
        }

    @staticmethod
    def _parse_coordinate_string(text):
        match = re.fullmatch(
            r"\s*([-+]?\d+(?:\.\d+)?)\s*[,;\s]\s*([-+]?\d+(?:\.\d+)?)\s*",
            text,
        )
        if not match:
            return None
        return float(match.group(1)), float(match.group(2))

    @staticmethod
    def get_location(location_name):
        location_name = location_name.strip()
        if not location_name:
            raise ValueError("Location name cannot be empty.")

        coords = LocationLoader._parse_coordinate_string(location_name)
        if coords is not None:
            return LocationLoader.from_coordinates(coords[0], coords[1])

        params = {
            "q": location_name,
            "format": "jsonv2",
            "limit": 1,
            "polygon_geojson": 1
        }

        headers = {
            "User-Agent": "TowerOptimization/1.0"
        }

        try:
            response = requests.get(
                LocationLoader.NOMINATIM_URL,
                params=params,
                headers=headers,
                timeout=20
            )
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            data = []

        if not data and "india" not in location_name.lower():
            # Fallback search with ', India' appended
            params["q"] = f"{location_name}, India"
            try:
                response = requests.get(
                    LocationLoader.NOMINATIM_URL,
                    params=params,
                    headers=headers,
                    timeout=20
                )
                response.raise_for_status()
                data = response.json()
            except Exception:
                data = []

        if not data:
            raise ValueError(
                f"Location '{location_name}' not found on OpenStreetMap.\n"
                f"Please specify a valid location in India, for example:\n"
                f"  - Cities: 'Mumbai', 'Delhi', 'Kolkata', 'Chennai', 'Hyderabad', 'Jaipur', 'Kochi'\n"
                f"  - Neighborhoods / Suburbs: 'Indiranagar Bangalore', 'HSR Layout', 'Connaught Place Delhi', 'Marine Drive Mumbai'\n"
            )

        place = data[0]
        south, north, west, east = list(map(float, place["boundingbox"]))
        lat = float(place["lat"])
        lon = float(place["lon"])

        # Ensure a minimum geographic bounding box span (~3km x 3km) around specific places or landmarks
        min_span = 0.025  # ~2.8 km span
        if (north - south) < min_span:
            south = lat - min_span / 2
            north = lat + min_span / 2
        if (east - west) < min_span:
            west = lon - min_span / 2
            east = lon + min_span / 2

        return {
            "name": place["display_name"],
            "latitude": lat,
            "longitude": lon,
            "bounding_box": [south, north, west, east],
            "geojson": place.get("geojson")
        }