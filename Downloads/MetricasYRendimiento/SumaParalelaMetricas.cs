// ================================================================
//  SumaParalelaMetricas.cs
//  Análisis de Métricas de Rendimiento — Suma de arreglo grande
//  con Parallel.For (equivalente a #pragma omp parallel for reduction)
//
//  Mide tiempo de ejecución variando el número de hilos para
//  calcular Speedup, Eficiencia y comparar con la Ley de Amdahl.
//
//  Programación Paralela y Distribuida — UNIBE
//  Semana 6: Métricas de Rendimiento
// ================================================================

using System;
using System.Diagnostics;
using System.Threading.Tasks;

class SumaParalelaMetricas
{
    const long TAMANO_ARREGLO = 200_000_000; // 200 millones de enteros

    // ─────────────────────────────────────────────────────────────
    //  Suma paralela con reducción local por hilo
    //  Equivalente directo a: #pragma omp parallel for reduction(+:suma)
    // ─────────────────────────────────────────────────────────────
    static long SumaParalela(long[] arregloNumeros, int cantidadHilos)
    {
        object candadoReduccion = new object();
        long sumaTotal = 0;

        var opciones = new ParallelOptions { MaxDegreeOfParallelism = cantidadHilos };

        Parallel.For(
            0, arregloNumeros.Length,
            opciones,
            () => 0L,                                    // acumulador local
            (indice, estado, acumuladorLocal) =>
                acumuladorLocal + arregloNumeros[indice], // suma sin lock
            acumuladorLocal =>
            {
                lock (candadoReduccion) { sumaTotal += acumuladorLocal; } // merge
            }
        );

        return sumaTotal;
    }

    // ─────────────────────────────────────────────────────────────
    //  MAIN — ejecuta el benchmark para distintas cantidades de hilos
    // ─────────────────────────────────────────────────────────────
    public static void Main(string[] args)
    {
        Console.WriteLine("╔══════════════════════════════════════════════════════════╗");
        Console.WriteLine("║  Análisis de Métricas de Rendimiento — Suma Paralela     ║");
        Console.WriteLine("║  Programación Paralela y Distribuida — UNIBE             ║");
        Console.WriteLine("╚══════════════════════════════════════════════════════════╝");

        Console.WriteLine($"\n  Tamaño del arreglo: {TAMANO_ARREGLO:N0} elementos");
        Console.WriteLine($"  Núcleos lógicos disponibles: {Environment.ProcessorCount}\n");

        // ── Inicializar el arreglo una sola vez ──────────────────────
        Console.WriteLine("  Inicializando arreglo...");
        long[] arregloNumeros = new long[TAMANO_ARREGLO];
        Parallel.For(0, TAMANO_ARREGLO, i => arregloNumeros[i] = (i % 100) + 1);
        Console.WriteLine("  Arreglo listo.\n");

        int[] cantidadesHilos = { 1, 2, 4, 8, 16 };
        const int REPETICIONES = 3;

        double tiempoBase = 0; // T1, se fija en la primera iteración (1 hilo)

        Console.WriteLine($"  {"Hilos",6} | {"Tiempo prom (s)",16} | {"Speedup",9} | {"Eficiencia",10}");
        Console.WriteLine("  " + new string('-', 52));

        foreach (int hilos in cantidadesHilos)
        {
            double tiempoTotal = 0;
            long sumaVerificacion = 0;

            for (int repeticion = 0; repeticion < REPETICIONES; repeticion++)
            {
                var cronometro = Stopwatch.StartNew();
                sumaVerificacion = SumaParalela(arregloNumeros, hilos);
                cronometro.Stop();
                tiempoTotal += cronometro.Elapsed.TotalSeconds;
            }

            double tiempoPromedio = tiempoTotal / REPETICIONES;

            if (hilos == 1)
                tiempoBase = tiempoPromedio; // T1 de referencia

            double speedup    = tiempoBase / tiempoPromedio;
            double eficiencia = speedup / hilos;

            Console.WriteLine($"  {hilos,6} | {tiempoPromedio,16:F6} | {speedup,9:F3} | {eficiencia,10:F3}");
        }

        Console.WriteLine("\n  Nota: en hardware con núcleos físicos limitados, el speedup");
        Console.WriteLine("  se estabiliza o decrece al superar dicho número (sobre-suscripción).");
        Console.WriteLine("\n  ✓ Benchmark completado.");
    }
}
