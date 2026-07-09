#!/usr/bin/env python3
import sys
import subprocess
import os
import re
import time

from solver_utils import *

def open_file(input_file_path: str):
    """
    Lee y parsea el fichero de entrada para el modelo parte-2-2.
    
    Formato esperado:
    - Línea 1: n m u (número de franjas, autobuses y talleres)
    - Siguientes n líneas: matriz o[i,j] de disponibilidad (n filas × u columnas)
    - Siguientes líneas: matriz c en formato disperso "k l coste" (termina con -1)
    """
    try:
        with open(input_file_path, 'r') as f:
            lines = f.readlines()
        
        # Línea 1: n m u
        first_line = lines[0].strip().split()
        n = int(first_line[0])  # Número de franjas
        m = int(first_line[1])  # Número de autobuses
        u = int(first_line[2])  # Número de talleres
        
        # Siguientes n líneas: matriz o[i,j] de disponibilidad
        o_matrix = []
        for i in range(1, n + 1):
            row = [int(x) for x in lines[i].strip().split()]
            if len(row) != u:
                print(f"Error: La fila {i} de la matriz 'o' tiene {len(row)} elementos, pero se esperaban {u}.")
                sys.exit(1)
            o_matrix.append(row)
        
        # Resto de líneas: matriz c en formato disperso "k l coste"
        c_dict = {}
        line_idx = n + 1
        while line_idx < len(lines):
            line = lines[line_idx].strip()
            if not line:  # Ignorar líneas vacías
                line_idx += 1
                continue
            
            parts = line.split()
            if len(parts) == 0:
                line_idx += 1
                continue
            
            # Si encontramos -1, terminamos
            if parts[0] == '-1':
                break
            
            if len(parts) != 3:
                print(f"Error: Formato incorrecto en la línea {line_idx + 1} de la matriz 'c': '{line}'")
                sys.exit(1)
            
            k = int(parts[0])
            l = int(parts[1])
            cost = int(parts[2])
            
            # Validar que k < l (según la definición de PARES)
            if k >= l:
                print(f"Error: El par ({k},{l}) no cumple k < l. Verifica el fichero de entrada.")
                sys.exit(1)
            
            c_dict[(k, l)] = cost
            line_idx += 1
        
        return {
            'n': n,
            'm': m,
            'u': u,
            'o': o_matrix,
            'c': c_dict
        }
    
    except (FileNotFoundError, IndexError, ValueError) as e:
        print(f"Error procesando el fichero de entrada '{input_file_path}': {e}")
        sys.exit(1)

def create_file(dat_file_path: str, data: dict):
    """
    Crea el fichero .dat para el modelo parte-2-2.mod.
    """
    try:
        with open(dat_file_path, 'w') as f:
            f.write("# Fichero de datos generado por gen-2.py\n\n")
            
            # Escribir los parámetros escalares
            f.write(f"param n := {data['n']};\n")
            f.write(f"param m := {data['m']};\n")
            f.write(f"param u := {data['u']};\n\n")
            
            # Escribir la matriz o[i,j] de disponibilidad
            f.write("param o :\n")
            # Encabezado con los índices de talleres
            f.write("    " + " ".join(str(j) for j in range(1, data['u'] + 1)) + " :=\n")
            # Filas con índice de franja
            for i, row in enumerate(data['o'], 1):
                f.write(f"  {i} " + " ".join(str(val) for val in row) + "\n")
            f.write(";\n\n")
            
            # Escribir la matriz c[k,l] de costes (formato disperso)
            f.write("param c :=\n")
            for (k, l), cost in sorted(data['c'].items()):
                f.write(f"  {k} {l} {cost}\n")
            f.write(";\n")
            
            f.write("\nend;\n")
    
    except IOError as e:
        print(f"Error escribiendo el fichero de datos '{dat_file_path}': {e}")
        sys.exit(1)

def read_solution(solution_file_path: str, result):
    """
    Lee y parsea la solución del solver GLPK para el modelo parte-2-2.
    
    Args:
        solution_file_path: Ruta al fichero de solución (no se usa, mantenido por compatibilidad)
        result: Tupla (stdout, solution_content) de glpk_run
    
    Returns:
        dict: Diccionario con opt_value, num_constraints, num_variables y assignments
    """
    # 'result' es la tupla (stdout, solution_content) de glpk_run
    stdout_text = result[0]  # Esto estará vacío, pero lo mantenemos por consistencia
    solution_text = result[1]  # Usamos el contenido que ya nos pasa glpk_run
    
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
                print("Esto significa que no hay suficientes plazas disponibles para asignar todos los autobuses.")
                print(f"Patrón detectado: {pattern}")
                sys.exit(1)
        
        # Extraer el valor óptimo de solution_text
        obj_value_match = re.search(r"Objective:.*?z.*?= ([\d\.\-e\+]+)", solution_text, re.IGNORECASE)
        
        if not obj_value_match:
            # No se encontró valor óptimo - el problema probablemente es infeasible
            # Buscar el status en la salida
            status_match = re.search(r"Status:\s+(.+)", solution_text)
            if status_match:
                status = status_match.group(1).strip()
                print(f"ERROR: No se encontró solución óptima. Status de GLPK: {status}")
            else:
                print("ERROR: No se encontró solución óptima ni status en la salida de GLPK")
            print("\n--- Inicio de la salida de GLPK (primeros 500 caracteres) ---")
            print(solution_text[:500])
            print("--- Fin de la salida ---\n")
            sys.exit(1)
        
        opt_value = float(obj_value_match.group(1))
        
        # Extraer número de variables y restricciones de solution_text
        # Buscamos "Rows" y "Columns" en solution_text (result[1]), que es donde está todo el log.
        rows_match = re.search(r"Rows:\s+(\d+)", solution_text)
        cols_match = re.search(r"Columns:\s+(\d+)", solution_text)
        
        num_constraints = int(rows_match.group(1)) if rows_match else "?"
        num_variables = int(cols_match.group(1)) if cols_match else "?"
        
        # Extraer los valores de las variables x[i,j,k] que sean 1
        assignments = []
        # El formato es "x[i,j,k]" con espacios, seguido de "*" (básica) y el valor 1
        for match in re.finditer(r"x\[(\d+),(\d+),(\d+)\]\s+\*\s+1", solution_text):
            franja = int(match.group(1))
            taller = int(match.group(2))
            autobus = int(match.group(3))
            assignments.append((autobus, taller, franja))
        
        return {
            'opt_value': opt_value,
            'num_constraints': num_constraints,
            'num_variables': num_variables,
            'assignments': assignments,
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
    """
    Muestra los resultados de la optimización de forma clara.
    """
    print(f"Valor óptimo de la función objetivo: {solution['opt_value']:.2f}")
    print(f"Tiempo de ejecución del solver: {elapsed_time:.4f} segundos")
    print(f"Variables de decisión: {solution['num_variables']}, Restricciones totales: {solution['num_constraints']}")
    print("-" * 50)
    
    if solution['assignments']:
        print("Asignaciones óptimas:")
        # Ordenar por autobús para mayor claridad
        for autobus, taller, franja in sorted(solution['assignments']):
            print(f"  Autobús {autobus} -> Taller {taller}, Franja {franja}")
    else:
        print("No se encontraron asignaciones en la solución.")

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
    model_file_path = os.path.join(script_dir, "parte-2-2.mod")
    solution_file_path = os.path.join(script_dir, "solution_temp.txt")  # Fichero temporal para la salida del solver
    
    # 2. Leer y parsear el fichero de entrada
    data = open_file(input_file_path)
    
    # 3. Generar el fichero de datos (.dat)
    create_file(dat_file_path, data)
    
    # 4. Invocar el solver GLPK
    start_time = time.time()
    glpk_result = glpk_run(model_file_path, dat_file_path, solution_file_path)
    elapsed_time = time.time() - start_time
    
    # 5. Leer y parsear el fichero de solución
    solution_parsed = read_solution(solution_file_path, glpk_result)
    
    # 6. Mostrar la solución por pantalla en el formato requerido
    print_results(solution_parsed, elapsed_time)

if __name__ == "__main__":
    main()
