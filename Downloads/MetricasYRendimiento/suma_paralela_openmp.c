/* ================================================================
   suma_paralela_openmp.c
   Análisis de Métricas de Rendimiento en Programación Paralela
   Suma de un arreglo grande de enteros usando OpenMP

   Programación Paralela y Distribuida — UNIBE
   Semana 6: Métricas de Rendimiento (Speedup, Eficiencia, Amdahl)

   Compilar : gcc -fopenmp -O2 -o suma_paralela_openmp suma_paralela_openmp.c
   Ejecutar : ./suma_paralela_openmp <cantidad_hilos>
              OMP_NUM_THREADS controla el número de hilos usados
   ================================================================ */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <omp.h>

#define TAMANO_ARREGLO 200000000   /* 200 millones de enteros */

int main(int argc, char *argv[])
{
    int cantidadHilos = 1;
    if (argc > 1) {
        cantidadHilos = atoi(argv[1]);
    }
    omp_set_num_threads(cantidadHilos);

    /* ── Reservar e inicializar el arreglo ───────────────────── */
    long *arregloNumeros = (long *) malloc(sizeof(long) * TAMANO_ARREGLO);
    if (arregloNumeros == NULL) {
        fprintf(stderr, "Error: no se pudo reservar memoria.\n");
        return EXIT_FAILURE;
    }

    long indice;
    #pragma omp parallel for
    for (indice = 0; indice < TAMANO_ARREGLO; indice++) {
        arregloNumeros[indice] = (indice % 100) + 1;  /* valores 1..100 */
    }

    /* ── Suma paralela con reducción (#pragma omp parallel for reduction) ── */
    long sumaTotal = 0;
    double tiempoInicio = omp_get_wtime();

    #pragma omp parallel for reduction(+:sumaTotal)
    for (indice = 0; indice < TAMANO_ARREGLO; indice++) {
        sumaTotal += arregloNumeros[indice];
    }

    double tiempoFin = omp_get_wtime();
    double tiempoTranscurrido = tiempoFin - tiempoInicio;

    /* Salida en formato CSV para automatizar la recolección de métricas */
    printf("%d,%ld,%.6f,%ld\n", cantidadHilos, sumaTotal, tiempoTranscurrido, (long)TAMANO_ARREGLO);

    free(arregloNumeros);
    return EXIT_SUCCESS;
}
