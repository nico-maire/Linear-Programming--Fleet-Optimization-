
/* Modelo para la maximización de satisfacción de los pasajeros */

#========= PARÁMETROS DE TAMAÑO =========
param n, integer >= 0;  # Número total de franjas horarias
param m, integer >= 0;  # Número total de autobuses
param u, integer >= 0;  # Número total de talleres

#========= CONJUNTOS =========
set FRANJAS := 1..n;       # Conjunto de franjas horarias
set AUTOBUSES := 1..m;     # Conjunto de autobuses
set TALLERES := 1..u;      # Conjunto de talleres
# Conjunto de todos los pares únicos de autobuses para evitar duplicidad (k < l)
set PARES := {(k, l) in AUTOBUSES cross AUTOBUSES: k < l};

#========= PARÁMETROS DEL MODELO =========
param c{PARES} >= 0; # Coste de coincidencia si los autobuses (k,l) coinciden en una franja
param o{FRANJAS, TALLERES}, binary; # 1 si la franja i en el taller j está disponible, 0 si no

#========= VARIABLES DE DECISIÓN =========
var x{i in FRANJAS, j in TALLERES, k in AUTOBUSES}, binary; # 1 si bus k se asigna a franja i en taller j
var y{i in FRANJAS, (k,l) in PARES}, binary; # 1 si buses k y l coinciden en franja i

#========= FUNCIÓN OBJETIVO =========
# Minimizar el coste total de las coincidencias
minimize z:
    sum{i in FRANJAS, (k,l) in PARES} c[k,l] * y[i,k,l];

#========= RESTRICCIONES =========
# Cada autobús debe ser asignado exactamente una vez
s.t. AsignacionUnicaAutobus{k in AUTOBUSES}:
    sum{i in FRANJAS, j in TALLERES} x[i,j,k] = 1;

# Cada franja/taller solo puede ser usada si está disponible (capacidad 1)
s.t. CapacidadDisponibilidadFranja{i in FRANJAS, j in TALLERES}:
    sum{k in AUTOBUSES} x[i,j,k] <= o[i,j];

# Restricciones de linealización (y[i,k,l] = 1 si y solo si bus k y bus l están en franja i)
s.t. Vinculacion_1{i in FRANJAS, (k,l) in PARES}:
    y[i,k,l] <= sum{j in TALLERES} x[i,j,k];

s.t. Vinculacion_2{i in FRANJAS, (k,l) in PARES}:
    y[i,k,l] <= sum{j in TALLERES} x[i,j,l];

s.t. Vinculacion_3{i in FRANJAS, (k,l) in PARES}:
    y[i,k,l] >= (sum{j in TALLERES} x[i,j,k]) + (sum{j in TALLERES} x[i,j,l]) - 1;

end;