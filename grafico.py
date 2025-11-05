import matplotlib.pyplot as plt
import numpy as np
import re
import glob

# =============================================================================
# Funzione di Utilità per l'Estrazione dei Dati (invariata)
# =============================================================================
def estrai_valori(percorso_pattern):
    if not glob.glob(percorso_pattern):
        print(f"Attenzione: Nessun file trovato per il pattern '{percorso_pattern}'")
        return {}, {}, {}, []
    medie, minimi, massimi, n_valori = {}, {}, {}, []
    files = glob.glob(percorso_pattern)
    files.sort(key=lambda f: int(re.search(r"(\d+)", f).group(1)))
    for filename in files:
        n_punti = int(re.search(r"(\d+)", filename).group(1))
        n_valori.append(n_punti)
        with open(filename, "r", encoding="utf-8") as f:
            contenuto = f.read()
            medie[n_punti] = float(re.search(r"Media:\s*([\d.]+)", contenuto, re.I).group(1))
            minimi[n_punti] = float(re.search(r"Minimo:\s*([\d.]+)", contenuto, re.I).group(1))
            massimi[n_punti] = float(re.search(r"Massimo:\s*([\d.]+)", contenuto, re.I).group(1))
    return medie, minimi, massimi, sorted(n_valori)

# --- Estrazione dati ---
percorso_dati = "diretto/risultati/risultati*.txt"
medie, y_min, y_max, x_values_list = estrai_valori(percorso_dati)

x_values = np.array(x_values_list)
y_values = np.array([medie[n] for n in x_values])
y_min_values = np.array([y_min[n] for n in x_values])
y_max_values = np.array([y_max[n] for n in x_values])

if x_values.size == 0: exit()

# --- Grafico principale ---
plt.figure(figsize=(9, 6))
ax = plt.gca()
plt.fill_between(x_values, y_min_values, y_max_values, color='grey', alpha=0.3, label='Intervallo di errore')
plt.plot(x_values, y_values, '-o', color='blue', label='Media tempi',
         markersize=6, markeredgecolor='black', markeredgewidth=0.8, linewidth=2)

# =============================================================================
# === METODO FINALE: Ancoraggio a un Punto di Riferimento ===
# =============================================================================

# 1. Scegli il tuo punto di ancoraggio (es. 1000, 2000, o il punto centrale)
punto_di_ancoraggio_n = 200 # Scelgo il punto mediano
tempo_di_riferimento = medie[punto_di_ancoraggio_n]
print(f"Punto di ancoraggio scelto: n = {punto_di_ancoraggio_n}, Tempo = {tempo_di_riferimento:.3f}s")

# 2. Definiamo le funzioni teoriche (senza costante)
def f_n(n): return n
def f_nlogn(n): return n * np.log2(n + 1e-9)
def f_n2(n): return n**2
def f_n2logn(n): return n**2 * np.log2(n + 1e-9)

funzioni_teoriche = {
    "O(n)": f_n,
    "O(n log n)": f_nlogn,
    "O(n²)": f_n2,
    "O(n² log n)": f_n2logn
}

# 3. Calcola la costante di scala per ogni curva e disegnala
n_smooth = np.linspace(x_values.min(), x_values.max(), 400)

for label, func in funzioni_teoriche.items():
    # Calcola la costante 'c' per far passare la curva dal punto di ancoraggio
    # c = y_riferimento / f(n_riferimento)
    valore_base_nel_punto = func(punto_di_ancoraggio_n)
    if valore_base_nel_punto > 0:
        c_scaled = tempo_di_riferimento / valore_base_nel_punto
        
        # Disegna la curva scalata
        plt.plot(n_smooth, c_scaled * func(n_smooth), '--', label=label)

# =============================================================================
# Impostazioni Finali
# =============================================================================
if "diretto" in percorso_dati:
    titolo_grafico = "Performance dell'Algoritmo Diretto"
elif "fortune" in percorso_dati:
    titolo_grafico = "Performance dell'Algoritmo di Fortune"
    plt.ylim(0, y_values.max() * 1.2) # Zoom per Fortune

plt.xlabel("Numero punti (n)", fontsize=12)
plt.ylabel("Tempo (s)", fontsize=12)
plt.title(titolo_grafico, fontsize=14)
plt.legend(loc="upper left", fontsize=10)
plt.grid(True, linestyle='--', alpha=0.6)
plt.tight_layout()
plt.show()