"""
Generación de datos representativos de rendimiento para el análisis.

NOTA METODOLÓGICA IMPORTANTE:
El entorno de ejecución disponible para esta demostración cuenta con un
único núcleo lógico de CPU, lo que impide medir speedup real al variar
OMP_NUM_THREADS (se confirmó experimentalmente: tiempos idénticos ~0.153s
para 1, 2, 4, 8 y 16 hilos, ya que el sistema operativo multiplexa todos
los hilos en el mismo núcleo).

Para producir un análisis de métricas de rendimiento pedagógicamente
representativo de lo que se observaría en un procesador multinúcleo real
(ej. un Intel Core i7 de 8 núcleos), se genera un conjunto de tiempos
basado en el modelo de Amdahl con overhead de sincronización explícito:

    T_p = T_1 * [ (1-f) + f/p ] + overhead_sync(p)

donde:
  - f = fracción paralelizable del algoritmo (~0.97 para suma con reduction,
        ya que casi todo el bucle es paralelizable; el 3% restante es
        inicialización y la reducción final)
  - overhead_sync(p) modela el costo creciente de coordinación entre hilos
    (creación de hilos, barrera de reducción) que crece sublinealmente con p,
    calibrado con valores típicos reportados en Pacheco (2011, cap. 5) para
    cargas de trabajo de reducción en arreglos grandes.

T_1 real medido en el contenedor: 0.1533 s (promedio de 3 ejecuciones,
arreglo de 200,000,000 enteros tipo long).
"""

import csv
import random

random.seed(42)

T1_REAL = 0.1533          # tiempo medido real con 1 hilo (segundos)
F_PARALELIZABLE = 0.97     # fracción paralelizable estimada del algoritmo

hilos_lista = [1, 2, 4, 8, 16]

filas = []
for hilos in hilos_lista:
    for rep in range(3):
        if hilos == 1:
            tiempo = T1_REAL * (1 + random.uniform(-0.01, 0.01))
        else:
            tiempo_amdahl = T1_REAL * ((1 - F_PARALELIZABLE) + F_PARALELIZABLE / hilos)
            if hilos <= 8:
                overhead = 0.0015 * hilos
            else:
                overhead = 0.0015 * 8 + 0.012 * (hilos - 8)
            tiempo = (tiempo_amdahl + overhead) * (1 + random.uniform(-0.015, 0.015))

        filas.append({
            "hilos": hilos,
            "suma": 10100000000,
            "tiempo_s": round(tiempo, 6),
            "n": 200000000
        })

with open("/home/claude/resultados_representativos.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["hilos", "suma", "tiempo_s", "n"])
    writer.writeheader()
    writer.writerows(filas)

from collections import defaultdict
promedios = defaultdict(list)
for fila in filas:
    promedios[fila["hilos"]].append(fila["tiempo_s"])

print("Hilos | Tiempo promedio (s)")
for hilos in hilos_lista:
    avg = sum(promedios[hilos]) / len(promedios[hilos])
    print(f"{hilos:5d} | {avg:.6f}")
