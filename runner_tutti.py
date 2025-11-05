import subprocess
import statistics
from pathlib import Path
from tqdm import tqdm
import sys
from datetime import datetime

# Cartelle
cartella_punti = Path("mini_punti")
cartella_risultati = Path("fortune/mini_risultati") #oppure "naive/risultati"
cartella_risultati.mkdir(exist_ok=True)

start_file = "mini_punti/punti130.txt"
if len(sys.argv) > 1:
    start_file = Path(sys.argv[1]).name

# Lista dei file, ordinati
files = sorted(
    cartella_punti.glob("*.txt"),
    key=lambda f: int("".join(filter(str.isdigit, f.stem)) or 0)
)

# Taglia la lista a partire dal file richiesto
for i, f in enumerate(files):
    if f.name == start_file:
        files = files[i:]
        break

def elabora_file(f_in: Path, runs=20):
    print(f"[{datetime.now().strftime('%d-%m-%Y %H:%M:%S')}] {f_in.name}")

    numero = "".join(filter(str.isdigit, f_in.stem)) or f_in.stem
    out_name = cartella_risultati / f"risultati{numero}.txt"

    # Se esiste già, salto
    if out_name.exists():
        return f_in.name, out_name

    outputs = []
    for i in range(runs):
        result = subprocess.run(
            ["python3", "fortune/fortune_tutti.py", str(f_in)], #oppure "naive/naive.py"
            capture_output=True, text=True
        )
        value = float(result.stdout.strip())
        outputs.append(value)

    # Scrittura file di output
    with out_name.open("w") as f:
        f.write(f"Risultati per {f_in.name}:\n")
        f.writelines(f"{val}\n" for val in outputs)

        if outputs:
            f.write("\nStatistiche:\n")
            f.write(f"Minimo: {min(outputs)}\n")
            f.write(f"Massimo: {max(outputs)}\n")
            f.write(f"Media: {statistics.mean(outputs)}\n")

    return f_in.name, out_name

if __name__ == "__main__":
    for f in tqdm(files, desc="Elaborazione file"):
        file_input, file_output = elabora_file(f)
