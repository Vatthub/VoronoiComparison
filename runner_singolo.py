import subprocess
import statistics

outputs = []

# Esegui il programma 20 volte
for i in range(20):
    result = subprocess.run(
        ["python3", "fortune/fortune_singolo.py"], 
        capture_output=True, text=True
    )
    
    value = float(result.stdout.strip())
    outputs.append(value)

# Salva tutti i risultati su file
with open("fortune/risultati/risultati1500.txt", "w") as f:
    f.write("Risultati delle esecuzioni:\n")
    for val in outputs:
        f.write(f"{val}\n")
    
    if outputs:  # Evita divisioni per zero
        f.write("\nStatistiche:\n")
        f.write(f"Minimo: {min(outputs)}\n")
        f.write(f"Massimo: {max(outputs)}\n")
        f.write(f"Media: {statistics.mean(outputs)}\n")
