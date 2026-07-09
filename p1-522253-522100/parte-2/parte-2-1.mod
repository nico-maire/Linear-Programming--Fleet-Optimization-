/* Modelo general para la minimización del impacto de averías */

#========= CONJUNTOS =========
set BUSES;

#========= PARÁMETROS =========
param n, integer >= 0;      # Número de franjas disponibles en el taller
param kd, >= 0;             # Coste por kilómetro
param kp, >= 0;             # Penalización por pasajero
param d{BUSES}, >= 0;       # Distancia del autobús i al taller
param p{BUSES}, >= 0;       # Pasajeros del autobús i

#========= VARIABLES DE DECISIÓN =========
var x{BUSES}, binary;       # x[i] = 1 si el autobús i es asignado, 0 si no

#========= FUNCIÓN OBJETIVO =========
# Minimizar el coste total, que es la suma de:
# - Coste de distancia para los autobuses asignados (x[i]=1)
# - Penalización por pasajeros para los no asignados (1-x[i]=1)
minimize z:
    sum{i in BUSES} (kd * d[i] * x[i] + kp * p[i] * (1 - x[i]));

#========= RESTRICCIONES =========
# El número de autobuses asignados no puede superar el número de franjas
s.t. CapacidadTaller:
    sum{i in BUSES} x[i] <= n;

/* Opcional: para ver los resultados si ejecutas glpsol manualmente 
printf "\nSolucion:\n";
printf "Costo Total Optimo = %g\n", CostoTotal;
for {i in BUSES} {
    if (x[i] > 0.5) {
        printf "Autobus %s asignado\n", i;
    } else {
        printf "Autobus %s NO asignado\n", i;
    }
}
printf "\n";

*/
end;