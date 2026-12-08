
import requests


class RouteService:

    def __init__(self):

        self.base_url = (
            "https://router.project-osrm.org/route/v1/driving"
        )

    def calculate_route(
        self,
        pickup_latitude,
        pickup_longitude,
        destination_latitude,
        destination_longitude
    ):

        # OSRM requires longitude first, then latitude.
        coordinates = (
            f"{pickup_longitude},{pickup_latitude};"
            f"{destination_longitude},{destination_latitude}"
        )

        url = f"{self.base_url}/{coordinates}"

        params = {
            "overview": "full",
            "geometries": "geojson"
        }

        try:

            response = requests.get(
                url,
                params=params,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()

            if data.get("code") != "Ok":
                return None

            route = data["routes"][0]

            # Convert metres into kilometres.
            distance_km = route["distance"] / 1000

            # Convert seconds into minutes.
            duration_minutes = route["duration"] / 60

            # Retrieve route coordinates for map display.
            route_coordinates = route["geometry"]["coordinates"]

            return {
                "distance_km": round(distance_km, 2),
                "duration_minutes": round(duration_minutes),
                "route_coordinates": route_coordinates
            }

        except requests.RequestException as error:

            print("Route calculation error:", error)
            return None

        except (KeyError, IndexError, ValueError) as error:

            print("Invalid route data:", error)
            return None
