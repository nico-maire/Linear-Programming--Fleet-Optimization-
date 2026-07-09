#!/usr/bin/env python3
import sys
import random

def generate_instance(output_file, m, n):
    """
    Genera una instancia aleatoria para el modelo parte-2-1 (gen-1.py).
    
    Args:
        output_file: Ruta del fichero de salida
        m: Número de autobuses
        n: Número de franjas disponibles
    """
    # Generar parámetros aleatorios
    kd = random.uniform(5.0, 20.0)
    kp = random.uniform(50.0, 150.0)
    
    # Generar distancias aleatorias (m valores)
    distancias = [random.randint(20, 500) for _ in range(m)]
    
    # Generar pasajeros aleatorios (m valores)
    pasajeros = [random.randint(5, 50) for _ in range(m)]
    
    # Escribir el fichero de salida
    try:
        with open(output_file, 'w') as f:
            # Línea 1: n m
            f.write(f"{n} {m}\n")
            
            # Línea 2: kd kp
            f.write(f"{kd:.2f} {kp:.2f}\n")
            
            # Siguientes m líneas: distancias (una por línea)
            for d in distancias:
                f.write(f"{d}\n")
            
            # Siguientes m líneas: pasajeros (una por línea)
            for p in pasajeros:
                f.write(f"{p}\n")
        
        print(f"Instancia generada exitosamente en '{output_file}'")
        print(f"Parámetros: n={n}, m={m}, kd={kd:.2f}, kp={kp:.2f}")
    
    except IOError as e:
        print(f"Error escribiendo el fichero '{output_file}': {e}")
        sys.exit(1)

def main():
    # Validar argumentos
    if len(sys.argv) != 4:
        script_name = sys.argv[0]
        print(f"Uso: python {script_name} <output_file> <m_autobuses> <n_franjas>")
        print(f"Ejemplo: python {script_name} instancia.in 10 5")
        sys.exit(1)
    
    output_file = sys.argv[1]
    
    try:
        m = int(sys.argv[2])
        n = int(sys.argv[3])
        
        if m <= 0 or n <= 0:
            print("Error: m y n deben ser enteros positivos.")
            sys.exit(1)
        
        if n > m:
            print(f"Advertencia: n={n} > m={m}. Todos los autobuses podrán ser asignados.")
    
    except ValueError:
        print("Error: m y n deben ser números enteros válidos.")
        sys.exit(1)
    
    # Generar la instancia
    generate_instance(output_file, m, n)

if __name__ == "__main__":
    main()
