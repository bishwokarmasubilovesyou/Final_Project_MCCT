
class FareCalculator:

    def __init__(self):

        # Example taxi fare rates in Nepalese Rupees (NPR).
        self.base_fare = 50
        self.per_km_rate = 35

    def calculate_fare(self, distance_km):

        if distance_km < 0:
            raise ValueError("Distance cannot be negative.")

        # Calculate fare using journey distance.
        total_fare = (
            self.base_fare +
            (distance_km * self.per_km_rate)
        )

        return round(total_fare, 2)


if __name__ == "__main__":

    calculator = FareCalculator()

    distance = 10

    fare = calculator.calculate_fare(distance)

    print("Journey distance:", distance, "km")
    print("Estimated fare: NPR", fare)
