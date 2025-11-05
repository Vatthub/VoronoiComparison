import os
import re
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

# -----------------------------
# Funzione per leggere le statistiche da una directory (invariata)
# -----------------------------
def leggi_risultati_da_dir(cartella):
    risultati = []
    pattern_numero = re.compile(r"(\d+)")
    file_list = sorted(os.listdir(cartella), key=lambda x: int(pattern_numero.search(x).group()))
    for fname in file_list:
        if not fname.endswith(".txt"): continue
        n_punti = int(pattern_numero.search(fname).group())
        media = minimo = massimo = None
        with open(os.path.join(cartella, fname), "r") as f:
            for line in f:
                if line.startswith("Media:"): media = float(line.split(":")[1].strip())
                elif line.startswith("Minimo:"): minimo = float(line.split(":")[1].strip())
                elif line.startswith("Massimo:"): massimo = float(line.split(":")[1].strip())
        if all(v is not None for v in [media, minimo, massimo]):
            risultati.append((n_punti, media, minimo, massimo))
    return risultati

# -----------------------------
# Funzioni teoriche per il Curve Fitting (invariate)
# -----------------------------
def func_nlogn(n, c):
    return c * n * np.log2(n + 1e-9)

def func_n2logn(n, c):
    return c * (n**2) * np.log2(n + 1e-9)

# =============================================================================
# NUOVA SEZIONE: Funzioni di Plot dedicate
# =============================================================================

def plot_comparativo_semilog(ax, n_f, mean_f, min_f, max_f, n_n, mean_n, min_n, max_n, ref_nlogn, ref_n2logn, n_smooth):
    """Genera il grafico comparativo con scala Y logaritmica."""
    # --- Dati Sperimentali ---
    ax.errorbar(n_f, mean_f, yerr=[mean_f - min_f, max_f - mean_f],
                 fmt='o-', markersize=4, markeredgewidth=0.8, capsize=4, linewidth=1,
                 label='Misurato - Fortune O(n log n)')
    ax.errorbar(n_n, mean_n, yerr=[mean_n - min_n, max_n - mean_n],
                 fmt='X-', markersize=4, markeredgewidth=0.8, capsize=4, linewidth=1,
                 label='Misurato - Diretto O(n² log n)')

    # --- Curve Teoriche ---
    ax.plot(n_smooth, ref_nlogn, '--', color='cyan', alpha=0.9, lw=2, label=r'Teorico - $\Theta(n \log n)$')
    ax.plot(n_smooth, ref_n2logn, '--', color='salmon', alpha=0.9, lw=2, label=r'Teorico - $\Theta(n^2 \log n)$')

    # --- Impostazioni del Grafico ---
    ax.set_yscale('log') # <-- SCALA LOGARITMICA
    ax.set_xlabel("Numero di punti (n)")
    ax.set_ylabel("Tempo medio di esecuzione (s) [Scala Logaritmica]")
    ax.set_title("Confronto Performance (Scala Semi-Logaritmica)")
    ax.grid(True, which="both", ls="--", alpha=0.4)
    ax.legend()

def plot_comparativo_lineare(ax, n_f, mean_f, min_f, max_f, n_n, mean_n, min_n, max_n, ref_nlogn, ref_n2logn, n_smooth):
    """Genera il grafico comparativo con scala Y lineare."""
    # --- Dati Sperimentali ---
    # NOTA: La curva di Fortune sarà schiacciata sull'asse x a causa della scala lineare
    ax.errorbar(n_f, mean_f, yerr=[mean_f - min_f, max_f - mean_f],
                 fmt='o-', markersize=4, markeredgewidth=0.8, capsize=4, linewidth=1,
                 label='Misurato - Fortune O(n log n)')
    ax.errorbar(n_n, mean_n, yerr=[mean_n - min_n, max_n - mean_n],
                 fmt='X-', markersize=4, markeredgewidth=0.8, capsize=4, linewidth=1,
                 label='Misurato - Diretto O(n² log n)')

    # --- Curve Teoriche ---
    ax.plot(n_smooth, ref_nlogn, '--', color='cyan', alpha=0.9, lw=2, label=r'Teorico - O(n log n)')
    ax.plot(n_smooth, ref_n2logn, '--', color='salmon', alpha=0.9, lw=2, label=r'Teorico - O(n² log n)')

    # --- Impostazioni del Grafico ---
    # NESSUNA ax.set_yscale('log') <-- SCALA LINEARE
    ax.set_xlabel("Numero punti (n)")
    ax.set_ylabel("Tempo (s)")
    ax.set_title("Confronto Performance Algoritmi di Voronoi")
    ax.grid(True, which="both", ls="--", alpha=0.4)
    ax.legend()

# =============================================================================
# Blocco Principale di Esecuzione
# =============================================================================
if __name__ == "__main__":
    # -----------------------------
    # Impostazione delle Directory e Lettura Dati
    # -----------------------------
    dir_fortune = "fortune/risultati"
    dir_diretto = "diretto/risultati"
    dati_fortune = leggi_risultati_da_dir(dir_fortune)
    dati_diretto = leggi_risultati_da_dir(dir_diretto)

    n_f, mean_f, min_f, max_f = np.array(dati_fortune).T
    n_n, mean_n, min_n, max_n = np.array(dati_diretto).T

    # -----------------------------
    # Calcolo delle Curve Teoriche con Curve Fitting
    # -----------------------------
    popt_f, _ = curve_fit(func_nlogn, n_f, mean_f)
    popt_n, _ = curve_fit(func_n2logn, n_n, mean_n)

    c_fortune = popt_f[0]
    c_naive = popt_n[0]
    print(f"Costante di proporzionalità trovata per Fortune (O(n log n)): c = {c_fortune:.10f}")
    print(f"Costante di proporzionalità trovata per Diretto (O(n^2 log n)): c = {c_naive:.10f}")

    n_smooth = np.linspace(min(n_f), max(n_f), 500)
    ref_nlogn  = func_nlogn(n_smooth, c_fortune)
    ref_n2logn = func_n2logn(n_smooth, c_naive)

    # -----------------------------
    # Creazione dei Grafici
    # -----------------------------
    # Grafico 1: Scala Semi-Logaritmica
    fig1, ax1 = plt.subplots(figsize=(12, 8))
    plot_comparativo_semilog(ax1, n_f, mean_f, min_f, max_f, n_n, mean_n, min_n, max_n, ref_nlogn, ref_n2logn, n_smooth)
    plt.tight_layout()

    # Grafico 2: Scala Lineare
    fig2, ax2 = plt.subplots(figsize=(12, 8))
    plot_comparativo_lineare(ax2, n_f, mean_f, min_f, max_f, n_n, mean_n, min_n, max_n, ref_nlogn, ref_n2logn, n_smooth)
    plt.tight_layout()
    
    # Mostra entrambi i grafici
    plt.show()