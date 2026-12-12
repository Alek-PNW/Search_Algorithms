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
        # h[i][j] = straight-line distance between any two cities (positive)
        self.h = [[0] * self.n for _ in range(self.n)]

    def set_Time(self, u, v, value):
        self.h[u][v] = value
        self.h[v][u] = value

    def load_Time(self, filename):
        # loads data from csv file with helper function to get a (source, dest, heuristic) tuple
        for source, dest, value in read_csv_matrix(filename):
            s = self.cities.index(source)
            d = self.cities.index(dest)
            valueTime = round(value * 0.24)
            self.set_Time(s, d, valueTime)

    def neighbors(self, v):
        #return all neighbors of city v.
        return [j for j in range(self.n) if self.g[v][j] is not None]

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

P_F = compute_P_F(P_W, P_F_given_W)
P_W_given_F = compute_P_W_given_F(P_W, P_F_given_W, P_F)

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
