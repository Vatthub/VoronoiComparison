# fortune.py
import sys
import time
from foronoi import Voronoi, Polygon

def leggi_punti_da_file(nome_file):
    punti = []
    with open(nome_file, "r") as f:
        for riga in f:
            x_str, y_str = riga.strip().split(",")
            punti.append((float(x_str), float(y_str)))
    return punti

nome_file = sys.argv[1] if len(sys.argv) > 1 else "punti/punti100.txt"
points = leggi_punti_da_file(nome_file)

polygon = Polygon([
    (100, 100), (0, 100), (100, 0), (0, 0)
])

start = time.perf_counter()

v = Voronoi(polygon)
v.create_diagram(points=points)

end = time.perf_counter()

print(end - start)