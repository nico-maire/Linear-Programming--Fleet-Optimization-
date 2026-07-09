#!/usr/bin/env python3
import subprocess
import os
import re
import csv
import sys

try:
    import pandas as pd
    import matplotlib.pyplot as plt
except ImportError as e:
    print(f"Error: Falta una dependencia necesaria: {e}")
    print("Instala las dependencias con: pip install pandas matplotlib")
    sys.exit(1)

# Rutas organizadas para los tests
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # parte-2/ (directorio actual)
TEST_RESULTS_DIR = os.path.join(BASE_DIR, 'test-results')  # parte-2/test-results/
MODELO1_DIR = os.path.join(TEST_RESULTS_DIR, 'modelo-1')
MODELO2_DIR = os.path.join(TEST_RESULTS_DIR, 'modelo-2')
TEMP_DIR = os.path.join(TEST_RESULTS_DIR, 'temp')

# Asegurar que los directorios existen
os.makedirs(MODELO1_DIR, exist_ok=True)
os.makedirs(MODELO2_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

def extraer_resultados(output_str):
    """
    Extrae el valor óptimo y el tiempo de ejecución de la salida del solver.
    
    Args:
        output_str: String con la salida del programa gen-*.py
    
    Returns:
        tuple: (optimo, tiempo) o ("Error", "Error") si no se encuentran
    """
    try:
        # Regex para el valor óptimo
        optimo_match = re.search(r"Valor óptimo de la función objetivo: ([\d\.\-e\+]+)", output_str)
        optimo = float(optimo_match.group(1)) if optimo_match else "Error"
        
        # Regex para el tiempo de ejecución
        tiempo_match = re.search(r"Tiempo de ejecución del solver: ([\d\.]+) segundos", output_str)
        tiempo = float(tiempo_match.group(1)) if tiempo_match else "Error"
        
        return optimo, tiempo
    
    except (AttributeError, ValueError) as e:
        print(f"  ⚠ Error parseando resultados: {e}")
        return "Error", "Error"

def ejecutar_experimento_modelo1(rango_m, n_fijo, csv_path='resultados-1.csv'):
    """
    Ejecuta experimentos para el Modelo 1 (minimización de impacto de averías).
    
    Args:
        rango_m: Lista de valores de m (número de autobuses) a probar
        n_fijo: Valor fijo de n (número de franjas)
        csv_path: Ruta del fichero CSV de salida (relativa a MODELO1_DIR)
    """
    print("=" * 60)
    print("EXPERIMENTOS - MODELO 1: Minimización de impacto de averías")
    print("=" * 60)
    
    # Rutas completas para archivos temporales y de salida
    temp_in = os.path.join(TEMP_DIR, 'temp-1.in')
    temp_dat = os.path.join(TEMP_DIR, 'temp-1.dat')
    csv_full_path = os.path.join(MODELO1_DIR, csv_path)
    
    print(f"📁 Salida: {csv_full_path}")
    
    # Crear/sobrescribir el CSV con cabeceras
    with open(csv_full_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['m', 'n', 'optimo', 'tiempo'])
    
    # Iterar sobre cada valor de m
    for m in rango_m:
        print(f"\n► Ejecutando Modelo 1 (m={m}, n={n_fijo})...")
        
        try:
            # Paso 1: Generar instancia aleatoria
            generador_path = os.path.join(BASE_DIR, 'generador-1.py')
            gen_result = subprocess.run(
                ['python', generador_path, temp_in, str(m), str(n_fijo)],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if gen_result.returncode != 0:
                print(f"  ✗ Error generando instancia: {gen_result.stderr}")
                with open(csv_full_path, 'a', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow([m, n_fijo, "GenError", "GenError"])
                continue
            
            # Paso 2: Ejecutar solver
            solver_path = os.path.join(BASE_DIR, 'gen-1.py')
            solver_result = subprocess.run(
                ['python', solver_path, temp_in, temp_dat],
                capture_output=True,
                text=True,
                timeout=300  # Timeout de 5 minutos
            )
            
            # Verificar si el solver falló (problema infeasible o error)
            if solver_result.returncode != 0:
                print(f"  ✗ Error: El solver falló (probable INFEASIBLE)")
                print(f"     Stderr: {solver_result.stderr[:200]}")  # Mostrar primeros 200 caracteres
                with open(csv_full_path, 'a', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow([m, n_fijo, "Infeasible", "Infeasible"])
                continue
            
            # Paso 3: Extraer resultados (solo si el solver tuvo éxito)
            optimo, tiempo = extraer_resultados(solver_result.stdout)
            print(f"  ✓ Óptimo: {optimo}, Tiempo: {tiempo}s")
            
            # Paso 4: Guardar en CSV
            with open(csv_full_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([m, n_fijo, optimo, tiempo])
        
        except subprocess.TimeoutExpired:
            print(f"  ⏱ Timeout (>5 min)")
            with open(csv_full_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([m, n_fijo, "Timeout", "Timeout"])
        
        except Exception as e:
            print(f"  ✗ Error inesperado: {e}")
            with open(csv_full_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([m, n_fijo, "Error", "Error"])
    
    print(f"\n✓ Resultados guardados en '{csv_full_path}'")

def ejecutar_experimento_modelo2(m_fijo, n_fijo, u_fijo, rango_disponibilidad, csv_path='resultados-2.csv'):
    """
    Ejecuta experimentos para el Modelo 2 (test de estrés por congestión).
    
    Args:
        m_fijo: Número fijo de autobuses (mayor que plazas totales)
        n_fijo: Valor fijo de n (número de franjas)
        u_fijo: Valor fijo de u (número de talleres)
        rango_disponibilidad: Lista de valores de disponibilidad a probar (0.0 a 1.0)
        csv_path: Ruta del fichero CSV de salida (relativa a MODELO2_DIR)
    """
    print("\n" + "=" * 60)
    print("EXPERIMENTOS - MODELO 2: Test de estrés (congestión)")
    print("=" * 60)
    
    # Rutas completas para archivos temporales y de salida
    temp_in = os.path.join(TEMP_DIR, 'temp-2.in')
    temp_dat = os.path.join(TEMP_DIR, 'temp-2.dat')
    csv_full_path = os.path.join(MODELO2_DIR, csv_path)
    
    plazas_totales = n_fijo * u_fijo
    print(f"Parámetros: m={m_fijo} autobuses, {plazas_totales} plazas totales (n={n_fijo}, u={u_fijo})")
    print(f"📁 Salida: {csv_full_path}")
    
    # Crear/sobrescribir el CSV con cabeceras
    with open(csv_full_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['m', 'n', 'u', 'disponibilidad', 'plazas_totales', 'plazas_disp', 'optimo', 'tiempo'])
    
    # Iterar sobre cada valor de disponibilidad
    for disponibilidad in rango_disponibilidad:
        plazas_disp = int(plazas_totales * disponibilidad)
        print(f"\n► Ejecutando Modelo 2 (disponibilidad={disponibilidad:.2f}, {plazas_disp}/{plazas_totales} plazas)...")
        
        try:
            # Paso 1: Generar instancia aleatoria
            generador_path = os.path.join(BASE_DIR, 'generador-2.py')
            gen_result = subprocess.run(
                ['python', generador_path, temp_in, str(m_fijo), str(n_fijo), str(u_fijo), str(disponibilidad)],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if gen_result.returncode != 0:
                print(f"  ✗ Error generando instancia: {gen_result.stderr}")
                with open(csv_full_path, 'a', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow([m_fijo, n_fijo, u_fijo, disponibilidad, plazas_totales, plazas_disp, "GenError", "GenError"])
                continue
            
            # Paso 2: Ejecutar solver
            solver_path = os.path.join(BASE_DIR, 'gen-2.py')
            solver_result = subprocess.run(
                ['python', solver_path, temp_in, temp_dat],
                capture_output=True,
                text=True,
                timeout=300  # Timeout de 5 minutos
            )
            
            # Verificar si el solver falló (problema infeasible o error)
            if solver_result.returncode != 0:
                print(f"  ✗ Error: El solver falló (probable INFEASIBLE)")
                print(f"     Stderr: {solver_result.stderr[:200]}")  # Mostrar primeros 200 caracteres
                with open(csv_full_path, 'a', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow([m_fijo, n_fijo, u_fijo, disponibilidad, plazas_totales, plazas_disp, "Infeasible", "Infeasible"])
                continue
            
            # Paso 3: Extraer resultados (solo si el solver tuvo éxito)
            optimo, tiempo = extraer_resultados(solver_result.stdout)
            print(f"  ✓ Óptimo: {optimo}, Tiempo: {tiempo}s")
            
            # Paso 4: Guardar en CSV
            with open(csv_full_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([m_fijo, n_fijo, u_fijo, disponibilidad, plazas_totales, plazas_disp, optimo, tiempo])
        
        except subprocess.TimeoutExpired:
            print(f"  ⏱ Timeout (>5 min)")
            with open(csv_full_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([m_fijo, n_fijo, u_fijo, disponibilidad, plazas_totales, plazas_disp, "Timeout", "Timeout"])
        
        except Exception as e:
            print(f"  ✗ Error inesperado: {e}")
            with open(csv_full_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([m_fijo, n_fijo, u_fijo, disponibilidad, plazas_totales, plazas_disp, "Error", "Error"])
    
    print(f"\n✓ Resultados guardados en '{csv_full_path}'")

def crear_grafica(csv_path, png_path, x_col, y_col, title, xlabel=None, ylabel=None):
    """
    Crea una gráfica de líneas a partir de un CSV.
    
    Args:
        csv_path: Ruta del fichero CSV con los datos
        png_path: Ruta donde guardar la imagen PNG
        x_col: Nombre de la columna para el eje X
        y_col: Nombre de la columna para el eje Y
        title: Título de la gráfica
        xlabel: Etiqueta del eje X (opcional)
        ylabel: Etiqueta del eje Y (opcional)
    """
    try:
        # Leer el CSV
        df = pd.read_csv(csv_path)
        
        # Filtrar filas con errores o timeouts
        df_clean = df[pd.to_numeric(df[y_col], errors='coerce').notna()]
        
        if df_clean.empty:
            print(f"⚠ Advertencia: No hay datos válidos en '{csv_path}' para graficar.")
            return
        
        # Convertir a numérico
        df_clean[x_col] = pd.to_numeric(df_clean[x_col])
        df_clean[y_col] = pd.to_numeric(df_clean[y_col])
        
        # Crear la gráfica
        plt.figure(figsize=(10, 6))
        plt.plot(df_clean[x_col], df_clean[y_col], marker='o', linewidth=2, markersize=8)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.xlabel(xlabel or x_col, fontsize=12)
        plt.ylabel(ylabel or y_col, fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Guardar y cerrar
        plt.savefig(png_path, dpi=300)
        plt.close()
        
        print(f"✓ Gráfica guardada en '{png_path}'")
    
    except Exception as e:
        print(f"✗ Error creando gráfica '{png_path}': {e}")

def ejecutar_menu_modelo1():
    """
    Menú interactivo para el Modelo 1.
    """
    print("\n" + "-" * 60)
    print("CONFIGURACIÓN: MODELO 1")
    print("-" * 60)
    
    # Pedir parámetros
    n_input = input("Número de franjas (n) [default: 10]: ").strip()
    n_fijo = int(n_input) if n_input else 10
    
    print("\nValores de 'm' (número de autobuses) a probar:")
    print("  1. Rango pequeño: [5, 10, 20, 30, 50]")
    print("  2. Rango grande: [10, 50, 100, 200, 500, 1000]")
    print("  3. Personalizado")
    
    opcion_m = input("Elige (1-3): ").strip()
    
    if opcion_m == "1":
        m_tests = [5, 10, 20, 30, 50]
    elif opcion_m == "2":
        m_tests = [10, 50, 100, 200, 500, 1000]
    elif opcion_m == "3":
        m_input = input("Introduce valores separados por comas (ej: 5,10,20): ")
        m_tests = [int(x.strip()) for x in m_input.split(',')]
    else:
        print("⚠ Opción no válida. Usando default [5, 10, 20, 30, 50]")
        m_tests = [5, 10, 20, 30, 50]
    
    csv_name = input("\nNombre del CSV de salida [resultados-1.csv]: ").strip()
    csv_name = csv_name or 'resultados-1.csv'
    
    print(f"\n✓ Configuración: n={n_fijo}, m={m_tests}")
    print(f"✓ Salida: {csv_name}")
    confirmar = input("¿Continuar? (s/n): ").strip().lower()
    
    if confirmar != 's':
        print("Operación cancelada.")
        return
    
    # Ejecutar experimento
    ejecutar_experimento_modelo1(m_tests, n_fijo, csv_path=csv_name)
    
    # Crear gráficas (todas en MODELO1_DIR)
    png_base = csv_name.replace('.csv', '')
    csv_full_path = os.path.join(MODELO1_DIR, csv_name)
    png_tiempo = os.path.join(MODELO1_DIR, f'{png_base}-tiempo.png')
    png_optimo = os.path.join(MODELO1_DIR, f'{png_base}-optimo.png')
    
    crear_grafica(
        csv_full_path,
        png_tiempo,
        'm',
        'tiempo',
        f'Modelo 1: Tiempo de ejecución vs. Número de autobuses (n={n_fijo})',
        xlabel='Número de autobuses (m)',
        ylabel='Tiempo (segundos)'
    )
    crear_grafica(
        csv_full_path,
        png_optimo,
        'm',
        'optimo',
        f'Modelo 1: Valor óptimo vs. Número de autobuses (n={n_fijo})',
        xlabel='Número de autobuses (m)',
        ylabel='Valor óptimo'
    )

def ejecutar_menu_modelo2():
    """
    Menú interactivo para el Modelo 2.
    """
    print("\n" + "-" * 60)
    print("CONFIGURACIÓN: MODELO 2")
    print("-" * 60)
    
    # Pedir parámetros
    m_input = input("Número de autobuses (m) [default: 15]: ").strip()
    m_fijo = int(m_input) if m_input else 15
    
    n_input = input("Número de franjas (n) [default: 5]: ").strip()
    n_fijo = int(n_input) if n_input else 5
    
    u_input = input("Número de talleres (u) [default: 3]: ").strip()
    u_fijo = int(u_input) if u_input else 3
    
    plazas_totales = n_fijo * u_fijo
    print(f"\n📊 Plazas totales: {plazas_totales} (n={n_fijo} × u={u_fijo})")
    
    if m_fijo > plazas_totales:
        print(f"⚠ ADVERTENCIA: m={m_fijo} > {plazas_totales} plazas")
        print("   → Habrá casos INFEASIBLE con baja disponibilidad")
    elif m_fijo == plazas_totales:
        print(f"⚙ Congestión LÍMITE: m={m_fijo} = {plazas_totales} plazas")
        print("   → Cuidado: disponibilidad=1.0 puede tardar MUCHO")
    
    print("\nRango de disponibilidad:")
    print("  1. Fino (5%-100%, pasos de 5%): [0.05, 0.10, ..., 1.0]")
    print("  2. Grueso (10%-100%, pasos de 10%): [0.1, 0.2, ..., 1.0]")
    print("  3. Personalizado")
    
    opcion_disp = input("Elige (1-3): ").strip()
    
    if opcion_disp == "1":
        rango_disp = [i / 20.0 for i in range(1, 21)]
    elif opcion_disp == "2":
        rango_disp = [i / 10.0 for i in range(1, 11)]
    elif opcion_disp == "3":
        disp_input = input("Introduce valores separados por comas (ej: 0.5,0.75,1.0): ")
        rango_disp = [float(x.strip()) for x in disp_input.split(',')]
    else:
        print("⚠ Opción no válida. Usando default [0.05 ... 1.0]")
        rango_disp = [i / 20.0 for i in range(1, 21)]
    
    csv_name = input("\nNombre del CSV de salida [resultados-2.csv]: ").strip()
    csv_name = csv_name or 'resultados-2.csv'
    
    print(f"\n✓ Configuración: m={m_fijo}, n={n_fijo}, u={u_fijo}")
    print(f"✓ Disponibilidad: {len(rango_disp)} valores de {min(rango_disp):.2f} a {max(rango_disp):.2f}")
    print(f"✓ Salida: {csv_name}")
    
    confirmar = input("¿Continuar? (s/n): ").strip().lower()
    
    if confirmar != 's':
        print("Operación cancelada.")
        return
    
    # Ejecutar experimento
    ejecutar_experimento_modelo2(m_fijo, n_fijo, u_fijo, rango_disp, csv_path=csv_name)
    
    # Crear gráficas (todas en MODELO2_DIR)
    png_base = csv_name.replace('.csv', '')
    csv_full_path = os.path.join(MODELO2_DIR, csv_name)
    png_optimo = os.path.join(MODELO2_DIR, f'{png_base}-optimo.png')
    png_tiempo = os.path.join(MODELO2_DIR, f'{png_base}-tiempo.png')
    
    crear_grafica(
        csv_full_path,
        png_optimo,
        'disponibilidad',
        'optimo',
        f'Modelo 2: Valor óptimo vs. Disponibilidad (m={m_fijo}, n={n_fijo}, u={u_fijo})',
        xlabel='Disponibilidad (fracción de plazas)',
        ylabel='Valor óptimo (coste de coincidencias)'
    )
    crear_grafica(
        csv_full_path,
        png_tiempo,
        'disponibilidad',
        'tiempo',
        f'Modelo 2: Tiempo de ejecución vs. Disponibilidad (m={m_fijo}, n={n_fijo}, u={u_fijo})',
        xlabel='Disponibilidad (fracción de plazas)',
        ylabel='Tiempo (segundos)'
    )

def main():
    """
    Función principal con menú interactivo.
    """
    print("\n" + "=" * 60)
    print("SISTEMA DE EXPERIMENTACIÓN AUTOMÁTICA")
    print("=" * 60)
    
    while True:
        print("\n¿Qué experimento quieres ejecutar?")
        print("  1. Modelo 1 (Minimización de averías) - Variar 'm'")
        print("  2. Modelo 2 (Maximización de satisfacción) - Variar 'disponibilidad'")
        print("  3. Ambos experimentos")
        print("  0. Salir")
        
        opcion = input("\nElige una opción (0-3): ").strip()
        
        if opcion == "0":
            print("\n¡Hasta luego!")
            break
        
        elif opcion == "1":
            ejecutar_menu_modelo1()
        
        elif opcion == "2":
            ejecutar_menu_modelo2()
        
        elif opcion == "3":
            ejecutar_menu_modelo1()
            ejecutar_menu_modelo2()
        
        else:
            print("⚠ Opción no válida. Por favor elige 0, 1, 2 o 3.")
    
    # Limpiar archivos temporales (DESACTIVADO para inspección)
    # for temp_file in ['temp-1.in', 'temp-1.dat', 'temp-2.in', 'temp-2.dat']:
    #     if os.path.exists(temp_file):
    #         os.remove(temp_file)
    
    print("\n" + "=" * 60)
    print("✓ SISTEMA CERRADO")
    print("=" * 60)

if __name__ == "__main__":
    main()
