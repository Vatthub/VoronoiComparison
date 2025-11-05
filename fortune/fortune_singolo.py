from foronoi import Voronoi, Polygon, Visualizer, Point, VoronoiObserver
from foronoi.graph import HalfEdge, Vertex
from foronoi.visualization import Presets
import time

def leggi_punti_da_file(nome_file):
    punti = []
    with open(nome_file, "r") as f:
        for riga in f:
            x_str, y_str = riga.strip().split(",")
            punti.append((float(x_str), float(y_str)))
    return punti

# Define some points (a.k.a sites or cell points)
points = leggi_punti_da_file("punti/punti3.txt")

# Define a bounding box / polygon
polygon = Polygon([
    (10, 10), (0, 10), (10, 0), (0, 0)
])

start = time.perf_counter()

# Initialize the algorithm
v = Voronoi(polygon)

v.attach_observer(VoronoiObserver())

# Create the Voronoi diagram
v.create_diagram(points=points)

end = time.perf_counter()

# Visualize the Voronoi diagram
Visualizer(v) \
    .plot_sites(show_labels=False) \
    .plot_edges(show_labels=False) \
    .show() 

print(end - start)