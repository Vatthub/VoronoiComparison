# =============================================================================
# Algoritmo per il Diagramma di Voronoi
# -----------------------------------------------------------------------------
# Implementazione dell'approccio "ingenuo ordinato" basato sull'intersezione
# di semipiani.
# =============================================================================

import sys
import time
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from collections import defaultdict
from scipy.spatial import Delaunay

def read_points(filename):
    points = []
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if not line or "," not in line: continue
            x_str, y_str = line.split(",")
            try:
                x, y = float(x_str), float(y_str)
            except ValueError:
                continue
            points.append((x, y))
    return np.array(points, dtype=float)

# -----------------------------
# Mezzo-piano: a x + b y <= c
# -----------------------------
def halfplane(p1, p2):
    mid = (p1 + p2) / 2
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    a, b = dx, dy
    c = a * mid[0] + b * mid[1]
    if a * p1[0] + b * p1[1] > c:
        a, b, c = -a, -b, -c
    return (a, b, c)

# -----------------------------
# Clipping poligonale con un mezzo-piano
# -----------------------------
def clip_polygon(polygon, hp):
    a, b, c = hp
    new_poly = []
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        f1 = a * x1 + b * y1 - c
        f2 = a * x2 + b * y2 - c
        if f1 <= 0:
            new_poly.append((x1, y1))
        if f1 * f2 < 0:
            t = f1 / (f1 - f2)
            xi = x1 + t * (x2 - x1)
            yi = y1 + t * (y2 - y1)
            new_poly.append((xi, yi))
    return new_poly

# -----------------------------
# Voronoi Half-Plane "naïve ordinato"
# -----------------------------
def voronoi_halfplanes(points):
    points = np.unique(points, axis=0)
    n = len(points)
    bbox = [(0, 0), (100, 0), (100, 100), (0, 100)]
    regions = []
    for i in range(n):
        hps = []
        for j in range(n):
            if i == j: continue
            hp = halfplane(points[i], points[j])
            a, b, c = hp
            theta = math.atan2(b, a)
            hps.append((theta, hp))
        hps.sort(key=lambda x: x[0])
        poly = bbox.copy()
        for _, hp in hps:
            poly = clip_polygon(poly, hp)
            if not poly: break
        regions.append(poly)
    return regions
        
# =============================================================================
# FUNZIONI DI PLOT
# =============================================================================
# =============================================================================
# FIGURA 1: "VORONOI 15 SITI"
# =============================================================================
def plot_voronoi(points, regions, bbox=((0, 0), (100, 0), (100, 100), (0, 100))):
    """
    Funzione di utilità per visualizzare il diagramma di Voronoi con colori trasparenti.
    """
    plt.figure(figsize=(6, 6))
    colors = list(mcolors.TABLEAU_COLORS.values())  # palette di colori
    n_colors = len(colors)

    # Disegna i poligoni (celle Voronoi)
    for i, poly in enumerate(regions):
        if not poly:
            continue
        poly = list(poly) + [poly[0]]  # Chiudi il poligono
        xs, ys = zip(*poly)

        # Riempimento semitrasparente
        plt.fill(xs, ys, color=colors[i % n_colors], alpha=0.3, edgecolor="gray")

        # Bordo grigio
        plt.plot(xs, ys, color="gray")

    # Disegna i punti originali (siti)
    points = np.array(points)
    plt.scatter(points[:, 0], points[:, 1], c="black", s=20, zorder=5)

    # Disegna la bounding box
    bx = np.array(bbox)
    bx = np.vstack([bx, bx[0]])
    plt.plot(bx[:, 0], bx[:, 1], "b--", alpha=0.5)

    # Impostazioni del grafico
    plt.xlim(min(bx[:, 0]), max(bx[:, 0]))
    plt.ylim(min(bx[:, 1]), max(bx[:, 1]))
    plt.gca().set_aspect("equal")
    plt.show()
# =============================================================================
# FIGURA 2: "PROPRIETÀ DEL CERCHIO VUOTO"
# =============================================================================
def find_and_plot_empty_circle_zoom(points, regions, bbox=((0, 0), (100, 0), (100, 100)), vertex_index_to_plot=0):
    # --- 1. TROVA I VERTICI DI VORONOI ---
    vertex_counts = defaultdict(int)
    vertex_map = {}
    precision = 5
    for poly in regions:
        for v in poly:
            v_rounded = (round(v[0], precision), round(v[1], precision))
            vertex_counts[v_rounded] += 1
            if v_rounded not in vertex_map:
                vertex_map[v_rounded] = v
    voronoi_vertices = [vertex_map[v] for v, count in vertex_counts.items() if count >= 3]
    if not voronoi_vertices:
        print("Nessun vertice di Voronoi trovato.")
        return
    if vertex_index_to_plot >= len(voronoi_vertices):
        print(f"Indice del vertice non valido. Trovati {len(voronoi_vertices)} vertici. Uso l'indice 0.")
        vertex_index_to_plot = 0
    # --- 2. SELEZIONA UN VERTICE E TROVA I SITI GENERATORI ---
    v_center = np.array(voronoi_vertices[vertex_index_to_plot])
    distances = np.linalg.norm(points - v_center, axis=1)
    sorted_indices = np.argsort(distances)
    generating_sites_indices = sorted_indices[:3]
    generating_sites = points[generating_sites_indices]
    # --- 3. CALCOLA LE PROPRIETÀ DEL CERCHIO E VERIFICA ---
    radius = distances[generating_sites_indices[0]]
    # --- 4. PLOTTA LA FIGURA 2 (CON ZOOM E SFONDO MIGLIORATO) ---
    fig, ax = plt.subplots(figsize=(8, 8))
    # A) Disegna il diagramma di Voronoi completo come sfondo
    colors = list(mcolors.TABLEAU_COLORS.values())
    n_colors = len(colors)
    for i, poly in enumerate(regions):
        if not poly: continue
        poly_closed = list(poly) + [poly[0]]
        xs, ys = zip(*poly_closed)
        ax.fill(xs, ys, color=colors[i % n_colors], alpha=0.2, edgecolor="darkgray")
    ax.scatter(points[:, 0], points[:, 1], c='dimgray', s=15, alpha=0.8, label='Altri siti')
    # B) Sovrapponi gli elementi di interesse (colori vivaci)
    ax.scatter(generating_sites[:, 0], generating_sites[:, 1], c='blue', s=80, zorder=5, label='Siti generatori', edgecolor='black')
    ax.scatter(v_center[0], v_center[1], c='red', s=80, marker='X', zorder=6, label='Vertice di Voronoi', edgecolor='black')
    circle = plt.Circle((v_center[0], v_center[1]), radius, color='red', fill=True, alpha=0.25, zorder=4)
    circle_outline = plt.Circle((v_center[0], v_center[1]), radius, color='red', fill=False, linestyle='--', linewidth=2, zorder=4)
    ax.add_artist(circle)
    ax.add_artist(circle_outline)
    # C) Imposta lo ZOOM
    padding = radius * 0.3
    ax.set_xlim(v_center[0] - radius - padding, v_center[0] + radius + padding)
    ax.set_ylim(v_center[1] - radius - padding, v_center[1] + radius + padding)
    # D) Finalizza il grafico
    ax.set_aspect('equal')
    #ax.legend()
    plt.title(f"Proprietà del Cerchio Vuoto (Zoom su Vertice {vertex_index_to_plot})")
    plt.grid(True, linestyle=':', alpha=0.5)
    plt.show()
# =============================================================================
# FIGURA 3 VORONOI E DELAUNAY
# =============================================================================
def plot_duality_two_panels(points, regions):
    """
    Genera una figura a due pannelli per illustrare la dualità tra
    Delaunay e Voronoi in modo più chiaro.
    """
    try:
        tri = Delaunay(points)
    except Exception as e:
        print(f"Impossibile calcolare la triangolazione di Delaunay: {e}")
        return

    # Scegli un lato di Delaunay da evidenziare (es. il primo lato del primo triangolo)
    edge_indices = tri.simplices[0, :2]
    p1, p2 = points[edge_indices[0]], points[edge_indices[1]]

    # Crea la figura con due subplot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6), sharex=True, sharey=True)
    fig.suptitle("Dualità tra Triangolazione di Delaunay e Diagramma di Voronoi", fontsize=16)

    # --- PANNELLO 1: SOLO DELAUNAY ---
    ax1.set_title("1. Triangolazione di Delaunay")
    ax1.triplot(points[:, 0], points[:, 1], tri.simplices, color='blue', linewidth=1.0, alpha=0.3)
    ax1.scatter(points[:, 0], points[:, 1], c='black', s=20, zorder=5)
    ax1.plot([p1[0], p2[0]], [p1[1], p2[1]], color='red', linewidth=2.5, zorder=6, label='Lato di Delaunay')
    ax1.scatter([p1[0], p2[0]], [p1[1], p2[1]], c='red', s=50, zorder=6, edgecolor='black')

    # --- PANNELLO 2: DELAUNAY + VORONOI ---
    ax2.set_title("2. Sovrapposizione con Voronoi")
    
    # Disegna Delaunay come sfondo molto leggero
    ax2.triplot(points[:, 0], points[:, 1], tri.simplices, color='blue', linewidth=1.0, alpha=0.3)
    
    # Aggiungi il riempimento colorato per le regioni di Voronoi
    colors = list(mcolors.TABLEAU_COLORS.values())
    n_colors = len(colors)
    
    for i, poly in enumerate(regions): # Aggiunto enumerate per l'indice del colore
        if not poly: continue
        poly_closed = list(poly) + [poly[0]]
        xs, ys = zip(*poly_closed)
        # Usa ax2.fill() per colorare le regioni con trasparenza
        ax2.fill(xs, ys, color=colors[i % n_colors], alpha=0.2, edgecolor="gray", linewidth=1.2)
    # === FINE MODIFICHE ===

    # Disegna tutti i siti
    ax2.scatter(points[:, 0], points[:, 1], c='black', s=20, zorder=5)
    # Evidenzia di nuovo il lato e i vertici
    ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], color='red', linewidth=2.5, zorder=6)
    ax2.scatter([p1[0], p2[0]], [p1[1], p2[1]], c='red', s=50, zorder=6, edgecolor='black')
    # Calcola e disegna la bisettrice
    a, b, c = halfplane(p1, p2)
    x_vals = np.array([0, 100])
    if abs(b) > 1e-6:
        y_vals = (c - a * x_vals) / b
        ax2.plot(x_vals, y_vals, color='green', linestyle=':', linewidth=2.5, zorder=5, label='Bisettrice (Spigolo di Voronoi)')
    else:
        ax2.axvline(x=c/a, color='green', linestyle=':', linewidth=2.5, zorder=5, label='Bisettrice (Spigolo di Voronoi)')
    
    # --- IMPOSTAZIONI FINALI ---
    for ax in [ax1, ax2]:
        ax.set_aspect('equal')
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.grid(True, linestyle=':', alpha=0.4)
        ax.legend()

    plt.tight_layout(rect=[0, 0, 1, 0.96]) # Aggiusta per il suptitle
    plt.show()
# =============================================================================
# FIGURA 4: "CELLA COME INTERSEZIONE DI SEMIPIANI"
# =============================================================================
def plot_halfplane_intersection(points, site_index_to_plot=5):
    """
    Genera una figura a due pannelli per illustrare come una cella di Voronoi
    viene formata dall'intersezione di semipiani.
    
    Args:
        points (np.array): L'array di tutti i siti.
        site_index_to_plot (int): L'indice del sito su cui focalizzarsi.
    """
    if site_index_to_plot >= len(points):
        print(f"Indice del sito non valido. Uso l'indice 0.")
        site_index_to_plot = 0
        
    p_i = points[site_index_to_plot]
    other_sites = np.delete(points, site_index_to_plot, axis=0)
    
    # Crea la figura con due subplot affiancati
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    bbox = [(0, 0), (100, 0), (100, 100), (0, 100)]
    
    # --- PANNELLO 1: Un singolo semipiano ---
    p_j = other_sites[0]
    
    # Disegna i due siti
    ax1.scatter(p_i[0], p_i[1], c='red', s=50, zorder=5, label=f'Sito $p_i$')
    ax1.scatter(p_j[0], p_j[1], c='blue', s=50, zorder=5, label=f'Sito $p_j$')
    
    # Calcola e disegna la bisettrice
    a, b, c = halfplane(p_i, p_j)
    x_vals = np.array([bbox[0][0], bbox[2][0]])
    if abs(b) > 1e-6:
        y_vals = (c - a * x_vals) / b
        ax1.plot(x_vals, y_vals, 'k--', label='Bisettrice')
        # Colora il semipiano che contiene p_i
        ax1.fill_between(x_vals, y_vals, bbox[0][1] if b > 0 else bbox[2][1], color='red', alpha=0.2, label=f'Semipiano $H(p_i, p_j)$')
    else: # Linea verticale
        x_val = c / a
        ax1.axvline(x=x_val, color='k--', label='Bisettrice')
        if a > 0:
            ax1.axvspan(bbox[0][0], x_val, color='red', alpha=0.2, label=f'Semipiano $H(p_i, p_j)$')
        else:
            ax1.axvspan(x_val, bbox[2][0], color='red', alpha=0.2, label=f'Semipiano $H(p_i, p_j)$')
            
    # --- PANNELLO 2: Intersezione di tutti i semipiani ---
    ax2.scatter(p_i[0], p_i[1], c='red', s=50, zorder=5, label=f'Sito $p_i$')
    ax2.scatter(other_sites[:, 0], other_sites[:, 1], c='gray', s=20, zorder=4, label='Altri siti')
    
    # Disegna tutte le bisettrici e calcola l'intersezione
    poly = bbox.copy()
    for p_j_other in other_sites:
        hp = halfplane(p_i, p_j_other)
        a, b, c = hp
        
        # Disegna la linea della bisettrice
        if abs(b) > 1e-6:
            y_vals = (c - a * x_vals) / b
            ax2.plot(x_vals, y_vals, 'k:', linewidth=0.8, alpha=0.5)
        else:
            ax2.axvline(x=c/a, color='k', linestyle=':', linewidth=0.8, alpha=0.5)
        
        # Aggiorna il poligono clippando con il semipiano corrente
        poly = clip_polygon(poly, hp)

    # Disegna la cella finale risultante
    if poly:
        final_cell = np.array(poly)
        ax2.fill(final_cell[:, 0], final_cell[:, 1], color='orange', alpha=0.6, label=f'Cella finale $V(p_i)$', edgecolor='black')

    # Finalizza entrambi i grafici
    for ax in [ax1, ax2]:
        ax.set_aspect('equal')
        ax.set_xlim(bbox[0][0], bbox[2][0])
        ax.set_ylim(bbox[0][1], bbox[2][1])
        #ax.legend()
        ax.grid(True, linestyle=':', alpha=0.4)

    plt.tight_layout()
    plt.show()

# =============================================================================
# NUOVA FUNZIONE: ESEMPIO DETTAGLIATO COSTRUZIONE SINGOLA CELLA
# =============================================================================

def _setup_ax_for_steps(ax, title, points, site_colors, site_labels, x_lim, y_lim):
    """Funzione helper per impostare lo stile comune dei grafici passo-passo."""
    ax.set_title(title)
    for idx, p in enumerate(points):
        ax.scatter(p[0], p[1], color=site_colors[idx], s=50, zorder=10, 
                    label=site_labels[idx] if ax.get_legend() is None else "", edgecolor='black')
    ax.set_xlim(x_lim)
    ax.set_ylim(y_lim)
    ax.set_aspect('equal')
    ax.grid(True, linestyle=':', alpha=0.6)
    #ax.legend(loc='lower right') # Rimosso per un controllo più fine

# =============================================================================
# NUOVA FUNZIONE AGGIUNTA per il plot finale
# =============================================================================
def plot_final_voronoi_diagram(points, regions, site_colors, site_labels, x_lim, y_lim, filename):
    """
    Disegna e salva l'immagine del diagramma di Voronoi completo.
    """
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_title("Diagramma di Voronoi Completato")

    # Disegna le regioni di Voronoi
    for i, poly in enumerate(regions):
        if poly:
            poly_closed = np.array(poly + [poly[0]])
            ax.fill(poly_closed[:, 0], poly_closed[:, 1], color=site_colors[i], alpha=0.3, edgecolor="gray")

    # Disegna i punti
    for i, p in enumerate(points):
        ax.scatter(p[0], p[1], color=site_colors[i], s=50, zorder=10, label=site_labels[i], edgecolor='black')

    ax.set_xlim(x_lim)
    ax.set_ylim(y_lim)
    ax.set_aspect('equal')
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.legend(loc='lower right')
    
    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"Immagine finale salvata come '{filename}'")

# =============================================================================
# FUNZIONE MODIFICATA: ESEMPIO DETTAGLIATO CON SFONDO CUMULATIVO E PLOT FINALE
# =============================================================================

def plot_single_cell_construction_with_context(points):
    """
    Genera una sequenza di immagini che mostrano la costruzione passo-passo
    di OGNI cella e, alla fine, il diagramma completo.
    """
    bbox = [(0, 0), (10, 0), (10, 10), (0, 10)]
    x_lim, y_lim = (-1, 11), (-1, 11)
    
    # Colori e etichette per i punti
    site_colors = ['red', 'green', 'purple']
    site_labels = [r'$p_1=(2,8)$', r'$p_2=(5,6)$', r'$p_3=(8,9)$']
    
    # Calcola in anticipo tutte le regioni finali
    final_regions = [None] * len(points)
    for i in range(len(points)):
        p_i_calc = points[i]
        other_sites_calc = np.delete(points, i, axis=0)
        poly_calc = bbox.copy()
        for p_j_calc in other_sites_calc:
            hp_calc = halfplane(p_i_calc, p_j_calc)
            poly_calc = clip_polygon(poly_calc, hp_calc)
        final_regions[i] = poly_calc

    # Lista per conservare le regioni già completate e disegnarle come sfondo
    completed_regions_indices = []
    
    # --- Ciclo principale su ogni sito da processare ---
    for site_index_to_plot in range(len(points)):
        p_i = points[site_index_to_plot]
        other_sites = np.delete(points, site_index_to_plot, axis=0)
        
        # 1. Calcola e ordina i semipiani per il sito corrente
        hps = []
        for p_j in other_sites:
            hp = halfplane(p_i, p_j)
            a, b, _ = hp
            theta = math.atan2(b, a)
            hps.append((theta, hp, p_j))
        hps.sort(key=lambda x: x[0])
        
        # 2. Inizio: mostra il bounding box e lo sfondo delle celle precedenti
        fig, ax = plt.subplots(figsize=(7, 7))
        _setup_ax_for_steps(ax, f"Costruzione Cella {site_index_to_plot+1} - Passo 0: Bounding Box",
                            points, site_colors, site_labels, x_lim, y_lim)
        
        # Disegna le celle già completate come sfondo
        for idx in completed_regions_indices:
            r = final_regions[idx]
            if r:
                ax.fill(np.array(r + [r[0]])[:,0], np.array(r + [r[0]])[:,1], color=site_colors[idx], alpha=0.15)

        bbox_poly = np.array(bbox + [bbox[0]])
        ax.fill(bbox_poly[:, 0], bbox_poly[:, 1], color=site_colors[site_index_to_plot], alpha=0.2, label="Poligono corrente")
        ax.legend(loc='lower right')
        plt.savefig(f"immagini/dettaglio_cella_{site_index_to_plot}_step_0.png", dpi=150)
        plt.close(fig)

        # 3. Ciclo di clipping per la cella corrente
        poly = bbox.copy()
        for k, (theta, hp, p_j) in enumerate(hps):
            fig, ax = plt.subplots(figsize=(7, 7))
            p_j_idx = np.where((points == p_j).all(axis=1))[0][0]
            p_j_label = site_labels[p_j_idx]
            _setup_ax_for_steps(ax, f"Cella {site_index_to_plot+1} - Passo {k+1}: Applico semipiano di {p_j_label}",
                                points, site_colors, site_labels, x_lim, y_lim)

            # Disegna lo sfondo
            for idx in completed_regions_indices:
                r = final_regions[idx]
                if r: ax.fill(np.array(r + [r[0]])[:,0], np.array(r + [r[0]])[:,1], color=site_colors[idx], alpha=0.15)
            
            if poly:
                ax.fill(np.array(poly + [poly[0]])[:,0], np.array(poly + [poly[0]])[:,1], color=site_colors[site_index_to_plot], alpha=0.3, label="Poligono corrente")

            # Disegna la bisettrice e il semipiano da escludere
            a, b, c = hp
            x_plot = np.array(x_lim)
            if abs(b) > 1e-6:
                y_plot = (c - a * x_plot) / b
                ax.plot(x_plot, y_plot, 'k--', label=f"Bisettrice con {p_j_label}")
                # Area da mantenere
                ax.fill_between(x_plot, y_plot, y_lim[0] if a*p_i[0]+b*p_i[1]-c <= 0 and b > 0 else y_lim[1], color='gray', alpha=0.1)
            else:
                x_val = c / a
                ax.axvline(x=x_val, color='k--', label=f"Bisettrice con {p_j_label}")
                if a * p_i[0] <= c: ax.axvspan(x_lim[0], x_val, color='gray', alpha=0.1)
                else: ax.axvspan(x_val, x_lim[1], color='gray', alpha=0.1)

            ax.legend(loc='lower right')
            plt.savefig(f"immagini/dettaglio_cella_{site_index_to_plot}_step_{k+1}_before.png", dpi=150)
            plt.close(fig)
            
            poly = clip_polygon(poly, hp)
        
        # Alla fine del ciclo di clipping, aggiungi l'indice della regione completata alla lista
        completed_regions_indices.append(site_index_to_plot)

    print(f"Immagini dettagliate e cumulative generate.")
    
    # --- MODIFICA: Aggiunta la chiamata alla funzione per il plot finale ---
    plot_final_voronoi_diagram(points, final_regions, site_colors, site_labels, x_lim, y_lim, 
                               filename="immagini/dettaglio_finale.png")

# -----------------------------
# Blocco di esecuzione principale
# -----------------------------
if __name__ == "__main__":
    
    # Modalità di esecuzione: 'benchmark', 'visual_all' o 'visual_detail'
    # Cambia questa variabile per decidere cosa fare
    MODO = 'visual_detail' 
    
    if MODO == 'benchmark':
        # --- MODALITA' BENCHMARK (per il runner) ---
        if len(sys.argv) < 2:
            print("Errore: Fornire il nome del file di punti come argomento.", file=sys.stderr)
            sys.exit(1)
        filename = sys.argv[1]
        try:
            points = read_points(filename)
            start_time = time.perf_counter()
            regions = voronoi_halfplanes(points)
            end_time = time.perf_counter()
            print(f"{end_time - start_time:.10f}")
        except FileNotFoundError:
            print(f"Errore: File '{filename}' non trovato.", file=sys.stderr)
            sys.exit(1)

    elif MODO == 'visual_detail':
        print("Genero le immagini dettagliate e cumulative...")
        import os
        if not os.path.exists('immagini'):
            os.makedirs('immagini')
        
        punti_esempio = np.array([[2, 8], [5, 6], [8, 9]])
        plot_single_cell_construction_with_context(punti_esempio)

    else: # MODO == 'visual_all'
        # --- MODALITA' VISUALIZZAZIONE INTERATTIVA ---
        if len(sys.argv) < 2:
            filename = 'punti/punti15.txt' # File di default per la visualizzazione
        else:
            filename = sys.argv[1]
        
        print(f"Eseguo in modalità visualizzazione su '{filename}'...")
        points = read_points(filename)
        regions = voronoi_halfplanes(points)
        
        # Decommenta la figura che vuoi visualizzare
        plot_voronoi(points, regions)
        # find_and_plot_empty_circle_zoom(points, regions)
        # plot_duality_two_panels(points, regions)
        # plot_halfplane_intersection(points)