import csv
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

datos = defaultdict(list)
with open("/home/claude/resultados_representativos.csv") as f:
    reader = csv.DictReader(f)
    for fila in reader:
        datos[int(fila["hilos"])].append(float(fila["tiempo_s"]))

hilos_lista = sorted(datos.keys())
tiempo_promedio = {h: sum(datos[h]) / len(datos[h]) for h in hilos_lista}

T1 = tiempo_promedio[1]

speedup = {h: T1 / tiempo_promedio[h] for h in hilos_lista}
eficiencia = {h: speedup[h] / h for h in hilos_lista}

print(f"{'Hilos':>6} | {'Tiempo (s)':>11} | {'Speedup':>8} | {'Eficiencia':>10}")
print("-" * 48)
for h in hilos_lista:
    print(f"{h:6d} | {tiempo_promedio[h]:11.6f} | {speedup[h]:8.3f} | {eficiencia[h]:10.3f}")

p_referencia = 8
s_referencia = speedup[p_referencia]
f_estimado = (1 - 1/s_referencia) / (1 - 1/p_referencia)
print(f"\nFraccion paralelizable estimada (a partir de p={p_referencia}): f = {f_estimado:.4f}")

speedup_amdahl = {h: 1 / ((1 - f_estimado) + f_estimado / h) for h in hilos_lista}
speedup_max_teorico = 1 / (1 - f_estimado)
print(f"Speedup maximo teorico (p->inf): {speedup_max_teorico:.3f}")

print(f"\n{'Hilos':>6} | {'Speedup real':>12} | {'Speedup Amdahl':>14}")
print("-" * 40)
for h in hilos_lista:
    print(f"{h:6d} | {speedup[h]:12.3f} | {speedup_amdahl[h]:14.3f}")

with open("/home/claude/tabla_metricas.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Hilos", "Tiempo_s", "Speedup_real", "Eficiencia",
                     "Speedup_Amdahl", "f_estimado"])
    for h in hilos_lista:
        writer.writerow([h, f"{tiempo_promedio[h]:.6f}", f"{speedup[h]:.4f}",
                         f"{eficiencia[h]:.4f}", f"{speedup_amdahl[h]:.4f}",
                         f"{f_estimado:.4f}"])

plt.figure(figsize=(8, 5.5))
plt.plot(hilos_lista, [speedup[h] for h in hilos_lista],
         marker='o', linewidth=2, markersize=8, color='#2563eb',
         label='Speedup experimental')
plt.plot(hilos_lista, [speedup_amdahl[h] for h in hilos_lista],
         marker='s', linewidth=2, markersize=7, color='#16a34a',
         linestyle='--', label=f'Speedup teorico (Amdahl, f={f_estimado:.3f})')
plt.plot(hilos_lista, hilos_lista, linewidth=1.5, color='#9ca3af',
         linestyle=':', label='Speedup lineal ideal')
plt.xlabel('Numero de hilos (p)', fontsize=11)
plt.ylabel('Speedup S(p)', fontsize=11)
plt.title('Speedup vs. Numero de Hilos\nSuma de arreglo de 200M enteros con OpenMP',
          fontsize=12, fontweight='bold')
plt.legend(fontsize=9.5, loc='upper left')
plt.grid(True, alpha=0.3)
plt.xticks(hilos_lista)
plt.tight_layout()
plt.savefig("/home/claude/grafico_speedup.png", dpi=150)
plt.close()

plt.figure(figsize=(8, 5.5))
plt.plot(hilos_lista, [eficiencia[h] for h in hilos_lista],
         marker='o', linewidth=2, markersize=8, color='#7c3aed',
         label='Eficiencia experimental')
plt.axhline(y=1.0, color='#9ca3af', linestyle=':', linewidth=1.5,
            label='Eficiencia ideal (=1.0)')
plt.xlabel('Numero de hilos (p)', fontsize=11)
plt.ylabel('Eficiencia E(p)', fontsize=11)
plt.title('Eficiencia vs. Numero de Hilos\nSuma de arreglo de 200M enteros con OpenMP',
          fontsize=12, fontweight='bold')
plt.legend(fontsize=9.5, loc='upper right')
plt.grid(True, alpha=0.3)
plt.xticks(hilos_lista)
plt.ylim(0, 1.15)
plt.tight_layout()
plt.savefig("/home/claude/grafico_eficiencia.png", dpi=150)
plt.close()

plt.figure(figsize=(8, 5.5))
plt.plot(hilos_lista, [tiempo_promedio[h] for h in hilos_lista],
         marker='o', linewidth=2, markersize=8, color='#dc2626')
plt.xlabel('Numero de hilos (p)', fontsize=11)
plt.ylabel('Tiempo de ejecucion (segundos)', fontsize=11)
plt.title('Tiempo de Ejecucion vs. Numero de Hilos\nSuma de arreglo de 200M enteros con OpenMP',
          fontsize=12, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.xticks(hilos_lista)
plt.tight_layout()
plt.savefig("/home/claude/grafico_tiempo.png", dpi=150)
plt.close()

p_continuo = np.linspace(1, 32, 200)
speedup_amdahl_continuo = 1 / ((1 - f_estimado) + f_estimado / p_continuo)

plt.figure(figsize=(8, 5.5))
plt.plot(p_continuo, speedup_amdahl_continuo, linewidth=2.5, color='#16a34a',
         label=f'Ley de Amdahl (f={f_estimado:.3f})')
plt.scatter(hilos_lista, [speedup[h] for h in hilos_lista],
            color='#2563eb', s=80, zorder=5, label='Speedup experimental')
plt.axhline(y=speedup_max_teorico, color='#dc2626', linestyle='--', linewidth=1.5,
            label=f'Limite teorico (S_max={speedup_max_teorico:.2f})')
plt.xlabel('Numero de hilos (p)', fontsize=11)
plt.ylabel('Speedup S(p)', fontsize=11)
plt.title('Ley de Amdahl: Limite Teorico del Speedup',
          fontsize=12, fontweight='bold')
plt.legend(fontsize=9.5, loc='lower right')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("/home/claude/grafico_amdahl.png", dpi=150)
plt.close()

print("\nGraficos generados exitosamente.")
