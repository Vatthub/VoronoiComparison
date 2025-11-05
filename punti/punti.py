import random
import os

# Lista dei numeri di punti
#n_valori = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1500, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]
n_valori = [10, 20, 30, 40, 50, 60, 70, 80, 90, 110, 120, 130, 140, 150, 160, 170, 180, 190]
# Cartella di destinazione
cartella = "mini_punti"
os.makedirs(cartella, exist_ok=True)

# Funzione per generare file di punti
for n in n_valori:
    file_path = os.path.join(cartella, f"punti{n}.txt")

    # Controllo se esiste già
    if os.path.exists(file_path):
        continue

    # Creazione del file
    with open(file_path, "w") as f:
        for _ in range(n):
            x = round(random.uniform(0, 100), 2)
            y = round(random.uniform(0, 100), 2)
            f.write(f"{x},{y}\n")