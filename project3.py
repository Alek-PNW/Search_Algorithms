import csv
from pathlib import Path

CITIES = [
    "Phoenix", "Los Angeles", "Denver", "Boise", "Wichita",
    "Bozeman", "Omaha", "Las Vegas", "Albuquerque", "Fargo",
    "Oklahoma City", "Portland", "Sioux Falls", "Dallas",
    "Salt Lake City", "Seattle", "Jackson",
]
NUM_FLIGHTS = 5

def read_csv_matrix(filename):
    #Read a CSV laid out as a matrix (city names across the top and downthe left side).
    #Returns a list of (source, destination, value) tuples for every non-empty cell.
    # in project one, this section was repeated twice for g(n) and h(n) so now its a function
    cells = []
    with open(filename, encoding="utf-8") as file:
        reader = csv.reader(file)
        header = [city.strip() for city in next(reader)[1:]] #first row

        for row in reader:
            source = row[0].strip()
            #source is first column of each row (city name)
            if not source: #empty cell
                continue
            for column in range(1, len(row)):
                # step through columns
                value = row[column].strip()
                if value:
                    cells.append((source, header[column - 1], float(value)))
    return cells

class Graph:
    def __init__(self, cities):
        #graph constructor, initializes matrices to empty
        self.cities = cities
        self.n = len(cities)
        # h[i][j] = flight time (minutes), dist[i][j] = distance
        self.h = [[0] * self.n for _ in range(self.n)]
        self.dist = [[0.0] * self.n for _ in range(self.n)]

    def set_Time(self, u, v, value):
        self.h[u][v] = value
        self.h[v][u] = value

    def set_Distance(self, u, v, value):
        self.dist[u][v] = value
        self.dist[v][u] = value

    def load_Time(self, filename):
        # loads data from csv file with helper function to get a (source, dest, heuristic) tuple
        for source, dest, value in read_csv_matrix(filename):
            s = self.cities.index(source)
            d = self.cities.index(dest)
            valueTime = round(value * 0.24)
            self.set_Time(s, d, valueTime)
            self.set_Distance(s, d, value)

    def neighbors(self, v):
        #return all neighbors of city v.
        return [j for j in range(self.n) if self.h[v][j] > 0]

def DFS5(graph, start=0, target=None, visited=None, path=None, times=None):
    """Depth-first search that simulates a path of NUM_FLIGHTS (5) flights
    using the flight time matrix `graph.h`.

    Returns (city_path, flight_times, total_time), or None if no valid path exists.
    """
    if start in graph.cities:
        start = graph.cities.index(start)
    if target in graph.cities:
        target = graph.cities.index(target)

    if visited is None:
        visited = [False] * graph.n
    if path is None:
        path = []
    if times is None:
        times = []

    visited[start] = True
    path.append(start)

    # Base case: 5 flight time values collected
    if len(times) == NUM_FLIGHTS:
        if target is None or start == target:
            city_path = [graph.cities[i] for i in path]
            return city_path, [round(t) for t in times], round(sum(times))
        visited[start] = False
        path.pop()
        return None

    for next_city in range(graph.n):
        flight_time = graph.h[start][next_city]
        if flight_time > 0 and not visited[next_city]:
            # Avoid visiting the target early before all 5 flights are taken
            if target is not None and next_city == target and len(times) + 1 < NUM_FLIGHTS:
                continue

            times.append(flight_time)
            result = DFS5(graph, next_city, target, visited, path, times)
            if result is not None:
                return result
            times.pop()

    visited[start] = False
    path.pop()
    return None
    
weather = ["Sunny", "Cloudy", "Rainy", "Snowy", "Hail"]
P_W = [0.4, 0.25, 0.2, 0.1, 0.05]
P_F_given_W = [
    [0.70, 0.20, 0.05, 0.03, 0.02],
    [0.15, 0.60, 0.20, 0.03, 0.02],
    [0.05, 0.15, 0.65, 0.10, 0.05],
    [0.02, 0.05, 0.13, 0.70, 0.10],
    [0.02, 0.03, 0.15, 0.10, 0.70]
]
delay = [0, 10, 30, 60, 120]


def compute_P_F(p_w, p_f_given_w):
    """Law of total probability: P(F = f) = sum_w P(W = w) * P(F = f | W = w)."""
    num_forecasts = len(p_f_given_w[0])
    return [
        sum(p_w[w] * p_f_given_w[w][f] for w in range(len(p_w)))
        for f in range(num_forecasts)
    ]


def compute_P_W_given_F(p_w, p_f_given_w, p_f=None):
    """Bayes' rule: returns 5x5 table where row f is P(W = w | F = f)."""
    if p_f is None:
        p_f = compute_P_F(p_w, p_f_given_w)
    num_weathers = len(p_w)
    num_forecasts = len(p_f)
    return [
        [
            (p_w[w] * p_f_given_w[w][f]) / p_f[f]
            for w in range(num_weathers)
        ]
        for f in range(num_forecasts)
    ]

# Mission 3 - calculate the expected delay for each forecast
def calculate_expected_delays(p_w_given_f, delays, weather):
    expected_delays = {}

    for f in range(len(weather)):
        expected_delay = 0

        # multiply each weather probability by its delay
        for w in range(len(delays)):
            probability = p_w_given_f[f][w]
            expected_delay += probability * delays[w]

        expected_delays[weather[f]] = expected_delay

    return expected_delays


# Mission 4 - calculate the expected time of a flight
def calculate_expected_flight_time(duration, forecast, expected_delays):
    expected_time = duration + expected_delays[forecast]

    return expected_time

def mission_4_expected_times(
    flights,
    p_w_given,
    delays=None,
    weather=None,
    trip_forecasts=None,
):

    """Compute expected times, late risk, and Day 3 forecast sensitivity."""
    weather_labels = weather or ["Sunny", "Cloudy", "Rainy", "Snowy", "Hail"]
    delays = delays or [0, 10, 30, 60, 120]
    trip_forecasts = trip_forecasts or [
        "Cloudy", "Hail", "Sunny", "Rainy", "Snowy"
    ]

    exp_delay_by_forecast = calculate_expected_delays(
        p_w_given, delays, weather_labels
    )

    normalized_flights = []
    for leg in flights:
        if isinstance(leg, dict):
            normalized_flights.append({
                "origin": leg["origin"],
                "destination": leg["destination"],
                "duration": float(leg["duration"]),
                "distance": float(leg.get("distance", 0.0)),
            })
        else:
            origin, destination, duration, distance = leg
            normalized_flights.append({
                "origin": origin,
                "destination": destination,
                "duration": float(duration),
                "distance": float(distance),
            })

    hail_idx = weather_labels.index("Hail")
    day_results = []
    accumulation = []
    total_expected_time = 0.0
    total_scheduled_time = 0.0
    total_distance = 0.0
    most_risky_day = None
    visited_cities = [normalized_flights[0]["origin"]] if normalized_flights else []

    for day_idx, (leg, fc) in enumerate(zip(normalized_flights, trip_forecasts), start=1):
        fc_idx = weather_labels.index(fc)
        exp_delay = exp_delay_by_forecast[fc]
        exp_time = calculate_expected_flight_time(
            leg["duration"], fc, exp_delay_by_forecast
        )
        p_late = p_w_given[fc_idx][hail_idx]

        total_expected_time += exp_time
        total_scheduled_time += leg["duration"]
        total_distance += leg["distance"]
        visited_cities.append(leg["destination"])

        day_info = {
            "day": day_idx,
            "origin": leg["origin"],
            "destination": leg["destination"],
            "forecast": fc,
            "distance": leg["distance"],
            "duration": leg["duration"],
            "expected_delay": exp_delay,
            "expected_time": exp_time,
            "p_late": p_late,
        }
        day_results.append(day_info)
        accumulation.append({
            "day": day_idx,
            "cities_so_far": list(visited_cities),
            "cumulative_distance": total_distance,
            "cumulative_scheduled_time": total_scheduled_time,
            "cumulative_expected_time": total_expected_time,
        })

        if most_risky_day is None or p_late > most_risky_day["p_late"]:
            most_risky_day = day_info

        day3_duration = normalized_flights[2]["duration"]
    day3_sensitivity = []

    for f_idx, f_name in enumerate(weather_labels):
        day3_sensitivity.append({
            "forecast": f_name,
            "baseline": f_name == "Sunny",
            "p_late": p_w_given[f_idx][hail_idx],
            "expected_delay": exp_delay_by_forecast[f_name],
            "expected_time": calculate_expected_flight_time(
                day3_duration, f_name, exp_delay_by_forecast
            ),
        })

    return {
        "expected_delays_by_forecast": exp_delay_by_forecast,
        "days": day_results,
        "most_risky_day": most_risky_day,
        "total_expected_time": total_expected_time,
        "total_scheduled_time": total_scheduled_time,
        "total_distance": total_distance,
        "day3_sensitivity": day3_sensitivity,
        "accumulation": accumulation,
    }


P_F = compute_P_F(P_W, P_F_given_W)
P_W_given_F = compute_P_W_given_F(P_W, P_F_given_W, P_F)


def build_trip_flights(graph, city_path, flight_times):
    flights = []
    for i in range(len(flight_times)):
        origin = city_path[i]
        destination = city_path[i + 1]
        u = graph.cities.index(origin)
        v = graph.cities.index(destination)
        flights.append({
            "origin": origin,
            "destination": destination,
            "duration": flight_times[i],
            "distance": graph.dist[u][v],
        })
    return flights


def run_simulation(start_city=0):
    folder = Path(__file__).resolve().parent
    g = Graph(CITIES)
    g.load_Time(folder / "CS362_Project_Data(heuristics).csv")
    result = DFS5(g, start=start_city)

    if result is None:
        print("No 5-flight path found.")
        return

    city_path, flight_times, total_time = result
    labels = ["A", "C1", "C2", "C3", "C4", "C5"]
    print("Trip Route:", " -> ".join(
        f"{label}:{city}" for label, city in zip(labels, city_path)
    ))
    print("Flight times (min):", flight_times)
    print("Total scheduled flight time:", total_time, "min")

    flights = build_trip_flights(g, city_path, flight_times)
    sim = mission_4_expected_times(
        flights, P_W_given_F, delay, weather
    )

    print("\n3. Expected Delay E[Delay | F = f]:")
    for forecast in weather:
        expected_delay = sim["expected_delays_by_forecast"][forecast]
        print(f"  E[Delay | F = {forecast:<6}] = {expected_delay:6.2f} min")

    print("\n4. 5-Day Flight Expected Times & Late Risk:")
    header = (
        f"{'Day':<3} | {'Route':<30} | {'Forecast':<8} | "
        f"{'Dist':>7} | {'Travel':>7} | {'E[Delay]':>8} | "
        f"{'E[Time]':>8} | {'P(late)':>8}"
    )
    print(header)
    print("-" * len(header))
    for day in sim["days"]:
        route = f"{day['origin']} -> {day['destination']}"
        print(
            f"{day['day']:<3} | {route:<30} | {day['forecast']:<8} | "
            f"{day['distance']:7.2f} | {day['duration']:7.2f} | "
            f"{day['expected_delay']:8.2f} | {day['expected_time']:8.2f} | "
            f"{day['p_late']:8.6f}"
        )

    risky = sim["most_risky_day"]
    print(
        f"\nMost risky day: Day {risky['day']} "
        f"({risky['origin']} -> {risky['destination']}, "
        f"Forecast = {risky['forecast']}, P(late) = {risky['p_late']:.6f})"
    )
    print(f"Total distance: {sim['total_distance']:.2f}")
    print(f"Total scheduled time: {sim['total_scheduled_time']:.2f} min")
    print(f"Total expected flight time: {sim['total_expected_time']:.2f} min")

    day3 = sim["days"][2]
    print(f"\n5. Day 3 Forecast Sensitivity "
          f"({day3['origin']} -> {day3['destination']}):")
    header = (
        f"{'Forecast':<18} | {'P(late)':>10} | "
        f"{'E[Delay]':>10} | {'Expected Time':>13}"
    )
    print(header)
    print("-" * len(header))
    for row in sim["day3_sensitivity"]:
        label = f"{row['forecast']} (baseline)" if row["baseline"] else row["forecast"]
        print(
            f"{label:<18} | {row['p_late']:10.6f} | "
            f"{row['expected_delay']:10.2f} | {row['expected_time']:13.2f}"
        )
    # explain how changing the forecast affects the posterior
    print("\nChanging the forecast changes the posterior probabilities of actual weather through Bayes' rule.")
    print("A Sunny forecast has the lowest probability of actual Hail, while a Hail forecast has the highest.")
    print("As the probability of severe weather increases, the expected delay and expected flight time increase across these five forecasts.")

    print("\n6. Accumulated Cities, Distance, and Travel Time:")
    header = (
        f"{'Day':<3} | {'Cum. Dist':>9} | {'Cum. Travel':>11} | "
        f"{'Cum. Exp Time':>13} | Cities"
    )
    print(header)
    print("-" * len(header))
    for accumulation in sim["accumulation"]:
        cities = " -> ".join(accumulation["cities_so_far"])
        print(
            f"{accumulation['day']:<3} | "
            f"{accumulation['cumulative_distance']:9.2f} | "
            f"{accumulation['cumulative_scheduled_time']:11.2f} | "
            f"{accumulation['cumulative_expected_time']:13.2f} | {cities}"
        )


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    g = Graph(CITIES)
    g.load_Time(folder / "CS362_Project_Data(heuristics).csv")
    result = DFS5(g)

    if result is not None:
        city_path, flight_times, total_time = result
        print("Simulated 5-flight DFS path:", " -> ".join(city_path))
        print("Flight times (5 values):", flight_times)
        print("Total flight time:", total_time, "minutes")
    else:
        print("No 5-flight path found.")

    print("\n1. Law of total probability P(F = f):")
    for i in range(len(weather)):
        print(f"  P(F = {weather[i]:<6}) = {P_F[i]:.4f}")
    print(f"  Sum = {sum(P_F):.6f}")

    print("\n2. Bayes' Rule P(W | F = f):")
    header = "F \\ W   | " + " | ".join(f"{w:>8}" for w in weather) + " |      Sum"
    print(header)
    print("-" * len(header))
    for f_idx in range(len(weather)):
        row = P_W_given_F[f_idx]
        row_str = " | ".join(f"{val:8.6f}" for val in row)
        print(f"{weather[f_idx]:<7} | {row_str} | {sum(row):8.6f}")

    run_simulation()
