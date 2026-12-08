
import requests
import time


class LocationService:

    def __init__(self):

        self.search_url = "https://nominatim.openstreetmap.org/search"
        self.reverse_url = "https://nominatim.openstreetmap.org/reverse"

        self.headers = {
            "User-Agent": "TaxiBookingSystem/1.0"
        }

        self.last_request_time = 0

    # ---------------------------------
    # RESPECT NOMINATIM RATE LIMIT
    # ---------------------------------

    def wait_before_request(self):

        elapsed = time.time() - self.last_request_time

        if elapsed < 1:
            time.sleep(1 - elapsed)

        self.last_request_time = time.time()

    # ---------------------------------
    # SEARCH LOCATION BY NAME
    # ---------------------------------

    def search_location(self, search_text):

        if not search_text.strip():
            return []

        params = {
            "q": search_text,
            "format": "jsonv2",
            "limit": 5,
            "addressdetails": 1
        }

        try:

            self.wait_before_request()

            response = requests.get(
                self.search_url,
                params=params,
                headers=self.headers,
                timeout=15
            )

            response.raise_for_status()

            results = response.json()

            locations = []

            for result in results:

                location = {
                    "display_name": result["display_name"],
                    "latitude": float(result["lat"]),
                    "longitude": float(result["lon"])
                }

                locations.append(location)

            return locations

        except requests.RequestException as error:

            print("Location search error:", error)
            return []

        except (KeyError, ValueError) as error:

            print("Invalid location data:", error)
            return []

    # ---------------------------------
    # REVERSE GEOCODING
    # COORDINATES TO READABLE ADDRESS
    # ---------------------------------

    def reverse_geocode(self, latitude, longitude):

        params = {
            "lat": latitude,
            "lon": longitude,
            "format": "jsonv2",
            "addressdetails": 1
        }

        try:

            self.wait_before_request()

            response = requests.get(
                self.reverse_url,
                params=params,
                headers=self.headers,
                timeout=15
            )

            response.raise_for_status()

            result = response.json()

            address = result.get("display_name")

            if address:
                return address

            return None

        except requests.RequestException as error:

            print("Reverse geocoding error:", error)
            return None

        except (KeyError, ValueError) as error:

            print("Invalid address data:", error)
            return None
