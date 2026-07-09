#!/usr/bin/env python3
import sys
import random

def generate_instance(output_file, m, n, u, disponibilidad):
    """
    Genera una instancia aleatoria para el modelo parte-2-2 (gen-2.py).
    
    Args:
        output_file: Ruta del fichero de salida
        m: Número de autobuses
        n: Número de franjas horarias
        u: Número de talleres
        disponibilidad: Fracción de plazas disponibles (0.0 a 1.0)
    """
    # Generar matriz o[i,j] de disponibilidad (n x u)
    # Control exacto de la congestión mediante disponibilidad
    total_plazas = n * u
    plazas_disp = int(total_plazas * disponibilidad)
    
    # Inicializar matriz con todos ceros (no disponible)
    o_matrix = [[0 for _ in range(u)] for _ in range(n)]
    
    # Seleccionar aleatoriamente 'plazas_disp' coordenadas y ponerlas en 1
    todas_coordenadas = [(i, j) for i in range(n) for j in range(u)]
    coordenadas_disponibles = random.sample(todas_coordenadas, plazas_disp)
    
    for i, j in coordenadas_disponibles:
        o_matrix[i][j] = 1
    
    # Generar matriz c[k,l] de costes para todos los pares únicos (k < l)
    c_dict = {}
    for k in range(1, m + 1):
        for l in range(k + 1, m + 1):
            # Generar coste aleatorio entre 20 y 200
            cost = random.randint(20, 200)
            c_dict[(k, l)] = cost
    
    # Escribir el fichero de salida
    try:
        with open(output_file, 'w') as f:
            # Línea 1: n m u
            f.write(f"{n} {m} {u}\n")
            
            # Siguientes n líneas: matriz o (n filas x u columnas)
            for row in o_matrix:
                f.write(" ".join(str(val) for val in row) + "\n")
            
            # Matriz c en formato disperso "k l coste"
            for (k, l), cost in sorted(c_dict.items()):
                f.write(f"{k} {l} {cost}\n")
            
            # Línea final: -1
            f.write("-1\n")
        
        # Calcular estadísticas
        total_slots = n * u
        available_slots = sum(sum(row) for row in o_matrix)
        availability_percent = (available_slots / total_slots * 100) if total_slots > 0 else 0
        num_pairs = len(c_dict)
        
        print(f"Instancia generada exitosamente en '{output_file}'")
        print(f"Parámetros: n={n} franjas, m={m} autobuses, u={u} talleres")
        print(f"Disponibilidad: {available_slots}/{total_slots} slots ({availability_percent:.1f}%)")
        print(f"Pares de autobuses con coste: {num_pairs}")
    
    except IOError as e:
        print(f"Error escribiendo el fichero '{output_file}': {e}")
        sys.exit(1)

def main():
    # Validar argumentos
    if len(sys.argv) != 6:
        script_name = sys.argv[0]
        print(f"Uso: python {script_name} <output_file> <m_autobuses> <n_franjas> <u_talleres> <disponibilidad>")
        print(f"Ejemplo: python {script_name} instancia2.in 10 5 3 0.6")
        print(f"  disponibilidad: fracción de plazas disponibles (0.0 a 1.0)")
        print(f"    0.5 = 50% disponible (muy congestionado)")
        print(f"    0.8 = 80% disponible (poco congestionado)")
        sys.exit(1)
    
    output_file = sys.argv[1]
    
    try:
        m = int(sys.argv[2])
        n = int(sys.argv[3])
        u = int(sys.argv[4])
        disponibilidad = float(sys.argv[5])
        
        if m <= 0 or n <= 0 or u <= 0:
            print("Error: m, n y u deben ser enteros positivos.")
            sys.exit(1)
        
        if not (0.0 <= disponibilidad <= 1.0):
            print("Error: disponibilidad debe estar entre 0.0 y 1.0.")
            sys.exit(1)
        
        # Advertencias útiles
        total_capacity = n * u
        if total_capacity < m:
            print(f"Advertencia: Capacidad máxima (n*u={total_capacity}) < autobuses (m={m}).")
            print(f"            Es probable que algunos autobuses no puedan ser asignados.")
        
        if m < 2:
            print("Advertencia: m < 2. No habrá pares de autobuses para el coste de coincidencias.")
    
    except ValueError:
        print("Error: m, n, u deben ser enteros válidos y disponibilidad debe ser un número decimal.")
        sys.exit(1)
    
    # Generar la instancia
    generate_instance(output_file, m, n, u, disponibilidad)

if __name__ == "__main__":
    main()
