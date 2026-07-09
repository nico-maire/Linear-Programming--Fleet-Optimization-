#!/usr/bin/env python3
import sys
import subprocess
import os
import re
import time

from solver_utils import *

def open_file(input_file_path: str):
    try:
        with open(input_file_path, 'r') as f:
            lines = f.readlines()
        
        # Filtrar líneas vacías o de comentarios
        data_lines = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                data_lines.append(line)

        # Procesar las líneas de datos
        line_idx = 0
        
        # Línea 1: n m
        n_m_line = data_lines[line_idx].split()
        n = int(n_m_line[0])
        m = int(n_m_line[1])
        line_idx += 1
        
        # Línea 2: kd kp (como floats)
        kd_kp_line = data_lines[line_idx].split()
        kd = float(kd_kp_line[0])
        kp = float(kd_kp_line[1])
        line_idx += 1
        
        # Siguientes 'm' líneas: distances
        distances = []
        for i in range(m):
            distances.append(int(data_lines[line_idx + i]))
        line_idx += m
        
        # Siguientes 'm' líneas: passengers
        passengers = []
        for i in range(m):
            passengers.append(int(data_lines[line_idx + i]))
        line_idx += m

        if len(distances) != m or len(passengers) != m:
            print(f"Error: El número de autobuses m={m} no coincide con los datos de distancia/pasajeros.")
            sys.exit(1)

        return {
            'n': n,
            'm': m,
            'kd': kd,
            'kp': kp,
            'distances': distances,
            'passengers': passengers,
        }

    except (FileNotFoundError, IndexError, ValueError, TypeError) as e:
        print(f"Error procesando el fichero de entrada '{input_file_path}': {e}", file=sys.stderr)
        sys.exit(1)

def create_file(dat_file_path: str ,data: dict):
    try:
        with open(dat_file_path, 'w') as f:
            f.write("# Fichero de datos generado por gen-1.py\n\n")
            
            # Definir el conjunto de autobuses (índices 1 a m)
            f.write(f"set BUSES := {' '.join(map(str, range(1, data['m'] + 1)))};\n\n")

            # Escribir los parámetros escalares
            f.write(f"param n := {data['n']};\n")
            f.write(f"param kd := {data['kd']};\n")
            f.write(f"param kp := {data['kp']};\n\n")
            
            # Escribir los parámetros vectoriales (distancias y pasajeros)
            f.write("param d :=\n")
            for i, d_val in enumerate(data['distances'], 1):
                f.write(f"  {i} {d_val}\n")
            f.write(";\n\n")

            f.write("param p :=\n")
            for i, p_val in enumerate(data['passengers'], 1):
                f.write(f"  {i} {p_val}\n")
            f.write(";\n")
            
            f.write("\nend;\n")

    except IOError as e:
        print(f"Error escribiendo el fichero de datos '{dat_file_path}': {e}")
        sys.exit(1)

def read_solution(solution_file_path: str, result):
    # 'result' es la tupla (stdout, solution_content) de glpk_run
    stdout_text = result[0] # Esto estará vacío, pero lo mantenemos por consistencia
    solution_text = result[1] # Usamos el contenido que ya nos pasa glpk_run

    try:
        # Verificar si el problema es infeasible (buscar múltiples patrones)
        infeasible_patterns = [
            "PROBLEM HAS NO PRIMAL FEASIBLE SOLUTION",
            "PROBLEM HAS NO FEASIBLE SOLUTION",
            "LP HAS NO PRIMAL FEASIBLE SOLUTION",
            "NO FEASIBLE SOLUTION",
            "INFEASIBLE",
            "INTEGER INFEASIBLE",
            "Status:     INTEGER UNDEFINED",
            "LP relaxation is infeasible"
        ]
        
        for pattern in infeasible_patterns:
            if pattern in solution_text.upper():
                print("ERROR: El problema es INFEASIBLE (no hay solución factible)")
                print("Esto puede ocurrir si los parámetros del problema son incompatibles.")
                print(f"Patrón detectado: {pattern}")
                sys.exit(1)
        
        # Extraer el valor óptimo de solution_text
        obj_value_match = re.search(r"Objective:.*?z.*?= (\d+\.?\d*)", solution_text, re.IGNORECASE)
        opt_value = float(obj_value_match.group(1)) if obj_value_match else "No encontrado"

        # Extraer número de variables y restricciones de solution_text
        # Buscamos "Rows" y "Columns" en solution_text (result[1]), que es donde está todo el log.
        rows_match = re.search(r"Rows:\s+(\d+)", solution_text)
        cols_match = re.search(r"Columns:\s+(\d+)", solution_text)
        
        num_constraints = int(rows_match.group(1)) if rows_match else "?"
        num_variables = int(cols_match.group(1)) if cols_match else "?"

        # Extraer los valores de las variables x de solution_text
        assignments = {}
        # El formato es "x[i]" con espacios, seguido de "*" (básica) y el valor
        for match in re.finditer(r"x\[(\d+)\]\s+\*\s+(\d)", solution_text):
            bus_id = int(match.group(1))
            is_assigned = int(match.group(2))
            assignments[bus_id] = is_assigned

        return {
            'opt_value':opt_value,
            'num_constraints':num_constraints,
            'num_variables':num_variables,
            'assignments':assignments,
        }
    except (AttributeError, ValueError) as e:
        # Dejamos un try/except por si falla el 're.search' (ej. si no hay solución)
        print(f"Error parseando la salida del solver: {e}")
        print("--- Contenido de la solución (stdout) ---")
        print(stdout_text)
        print("--- Contenido de la solución (solution_text) ---")
        print(solution_text)
        sys.exit(1)

def print_results(solution, elapsed_time):
    print(f"Valor óptimo de la función objetivo: {solution['opt_value']:.2f}")
    print(f"Tiempo de ejecución del solver: {elapsed_time:.4f} segundos")
    print(f"Variables de decisión: {solution['num_variables']}, Restricciones totales: {solution['num_constraints']}")
    print("-" * 30)
    
    assigned_buses = [bus for bus, assigned in solution['assignments'].items() if assigned == 1]
    unassigned_buses = [bus for bus, assigned in solution['assignments'].items() if assigned == 0]

    print("Autobuses asignados a una franja horaria:")
    if assigned_buses:
        print(', '.join(map(str, sorted(assigned_buses))))
    else:
        print("Ninguno")

    print("\nAutobuses que se quedan sin asignar:")
    if unassigned_buses:
        print(', '.join(map(str, sorted(unassigned_buses))))
    else:
        print("Ninguno")

def main():
    # 1. Validar y leer argumentos de entrada
    input_file_path, dat_file_path = parse_arguments()
    
    # Directorio base y carpeta de test-results
    script_dir = os.path.dirname(os.path.abspath(__file__))
    test_temp_dir = os.path.join(script_dir, 'test-results', 'temp')
    
    # Asegurar que test-results/temp existe
    os.makedirs(test_temp_dir, exist_ok=True)
    
    # Si las rutas son relativas (sin / o \), ajustarlas a test-results/temp/
    if not os.path.isabs(input_file_path) and '/' not in input_file_path and '\\' not in input_file_path:
        input_file_path = os.path.join(test_temp_dir, input_file_path)
    
    if not os.path.isabs(dat_file_path) and '/' not in dat_file_path and '\\' not in dat_file_path:
        dat_file_path = os.path.join(test_temp_dir, dat_file_path)
    
    # Nombres de los ficheros fijos (en el directorio del script)
    model_file_path = os.path.join(script_dir, "parte-2-1.mod")
    solution_file_path = os.path.join(script_dir, "solution_temp.txt")  # Fichero temporal para la salida del solver

    # 2.Leer y parsear el fichero de entrada
    data = open_file(input_file_path)

    # 3.Generar el fichero de datos (.dat)
    create_file(dat_file_path, data)

    # 4.Invocar el solver GLPK
    start_time = time.time()
    glpk_result = glpk_run(model_file_path, dat_file_path, solution_file_path)
    elapsed_time = time.time() - start_time

    # 5.Leer y parsear el fichero de solución
    solution_parsed = read_solution(solution_file_path, glpk_result)

    # 6.Mostrar la solución por pantalla en el formato requerido
    print_results(solution_parsed, elapsed_time)

if __name__ == "__main__":
    main()