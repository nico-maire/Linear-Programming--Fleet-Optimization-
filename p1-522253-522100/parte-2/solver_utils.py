import sys
import subprocess
import os
import re

def parse_arguments():
    """
    Valida y parsea los argumentos de la línea de comandos.
    """
    if len(sys.argv) != 3:
        script_name = os.path.basename(sys.argv[0])
        print(f"Uso: ./{script_name} <fichero_entrada> <fichero_salida_dat>")
        sys.exit(1)
    return sys.argv[1], sys.argv[2]

def glpk_run(model_path, data_path, solution_temp_file):
    """
    Ejecuta GLPK con el modelo y los datos proporcionados.
    """
    try:
        command = [
            "glpsol",
            "--model", model_path,
            "--data", data_path,
            "--output", solution_temp_file
        ]
        result = subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')
        
        with open(solution_temp_file, 'r', encoding='utf-8') as f:
            solution_content = f.read()
            
        return result.stdout, solution_content

    except FileNotFoundError:
        print("Error: 'glpsol' no encontrado. Asegúrate de que GLPK está instalado y en el PATH.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print("Error durante la ejecución de GLPK:")
        print(e.stderr)
        sys.exit(1)
    finally:
        if os.path.exists(solution_temp_file):
            os.remove(solution_temp_file)


def parse_glpk_summary(solver_stdout, solution_content, objective_name):
    """
    Extrae la información común de la salida de GLPK.

    Args:
        solver_stdout (str): La salida estándar de glpsol.
        solution_content (str): El contenido del fichero de solución.
        objective_name (str): El nombre de la función objetivo en el .mod.

    Returns:
        dict: Un diccionario con el valor óptimo, número de variables y restricciones.
    """
    try:
        # Extraer valor óptimo del fichero de solución
        obj_regex = rf"Objective:.*?{objective_name}.*?= ([\d\.\-e\+]+)"
        obj_match = re.search(obj_regex, solution_content, re.IGNORECASE)
        opt_value = float(obj_match.group(1))

        # Extraer estadísticas del stdout
        stats_match = re.search(r"Problem:.*?(\d+) rows, (\d+) columns", solver_stdout)
        num_constraints = int(stats_match.group(1))
        num_variables = int(stats_match.group(2))
        
        return {
            "value": opt_value,
            "vars": num_variables,
            "constraints": num_constraints
        }
    except (AttributeError, IndexError):
        return { "value": "No encontrado", "vars": "?", "constraints": "?" }