#import "../../typst/lib.typ": *

= Análisis de resultados

A continuación, se presenta el análisis de los resultados obtenidos para cada uno de los modelos propuestos en la práctica. El análisis se centra en la interpretación de la solución óptima, su significado en el contexto del negocio y una evaluación de la sensibilidad de la solución a los recursos disponibles.
== Modelo 1
Este primer modelo corresponde a un problema clásico de asignación, resuelto mediante Programación Lineal Entera. El objetivo es asignar 5 autobuses $#create_indexed_set("a", 5)$ a 5 talleres $#create_indexed_set("t", 5)$  de forma unívoca (uno a uno), minimizando la distancia total recorrida.
=== Interpretar la solución
El solver de LibreOffice Calc ha encontrado una solución óptima que cumple con todas las restricciones del problema. Cómo se aprecia en la @fig:m1_calc, el valor mínimo de la función objetivo es de *573 km*. Esto representa la distancia total mínima que deben recorrer todos los autobuses para llegar a sus talleres asignados.
La asignación específica que logra este resultado óptimo es la siguiente:

- El *Autobús $a_1$* es asignado al *Taller $t_5$* (distancia de 141 km).
- El *Autobús $a_2$* es asignado al *Taller $t_1$* (distancia de 66 km).
- El *Autobús $a_3$* es asignado al *Taller $t_3$* (distancia de 109 km).
- El *Autobús $a_4$* es asignado al *Taller $t_4$* (distancia de 147 km).
- El *Autobús $a_5$* es asignado al *Taller $t_2$* (distancia de 110 km).

#figure(
  image("../../../doc/typst/img/P1.1.png", width: 90%),
  caption: [Implementación y solución del Modelo 1 en LibreOffice Calc. Se muestra el vector de costes (amarillo) transformado para que tome forma matricial en la hoja de cálculo, las restricciones y el óptimo encontrado.]
) <fig:m1_calc>


== Modelo 2: Minimización del impacto de averías

=== Interpretar la solución
- *Interpretación de la Solución*: El modelo divide los $m$ autobuses en dos conjuntos: los 'asignados' (máximo $n$) y los 'no asignados' ($m-n$, si $m>n$ $union a_i | k^p dot p_i < k^d dot d_i $). Los autobuses asignados incurren en un coste proporcional a la distancia recorrida ($k^d dot d_i$), mientras que los no asignados generan una penalización por pasajero afectado ($k^p dot p_i$).

- *Comportamiento del Modelo*: Los gráficos de coste @fig:m1_optim_scal muestran un 'punto de inflexión' en tiempo de cálculo claro, cuando el número de autobuses $m$ supera el número de franjas $n$ (en el caso de $n=100$).

    -- Escenario No Saturado ($m <= n$): El coste es relativamente bajo. El modelo simplemente decide para cada autobús si es más barato asignarlo (coste $k^d dot d_i$) o rechazarlo (coste $k^p dot p_i$).

    -- Escenario Saturado ($m > n$): El coste se dispara linealmente. El modelo asigna los $n$ autobuses que le generan el menor coste (aquellos donde $k^p dot p_i$ #sym.gt.double $k^d dot d_i$) y rechaza a todos los demás. La pendiente de esta recta en  la @fig:m1_optim_extrem representa el coste medio de penalización por cada autobús adicional que el sistema no puede absorber.

#figure(
  image("../../../p1-522253-522100/parte-2/test-results/modelo-1/resultados-1-escalabilidad-tiempo.png", width: 70%),
) <fig:m1_optim_scal>
#figure(
  image("../../../p1-522253-522100/parte-2/test-results/modelo-1/resultados-1-extremo-tiempo.png", width: 70%),
) <fig:m1_optim_extrem>

=== Interpretación económica

- *Identificación*: El experimento demuestra que, en cualquier escenario de alta demanda ($m > n$), la restricción limitante es el parámetro $n$, el número de franjas de taller disponibles.

- *Impacto*: Esta restricción es la que determina la asignación de la segunda parte de la función objetivo. El modelo pasa de ser un simple selector de costes mínimos a ser un gestor de un recurso escaso., i.e las franjas.

- *Interpretación Económica*: El parámetro $n$ representa la capacidad operativa máxima de la compañía para gestionar incidencias. Los tests demuestran que el coste total es altamente sensible a esta restricción. Cualquier autobús que exceda la capacidad ($m-n$) acaba generando un coste directo de penalización. Esto justifica económicamente la inversión en ampliar la capacidad de franas, i.e. aumentar $n$.


=== Análisis de la Complejidad del Problema

- *Variables y Restricciones*: El modelo define $m$ variables de decisión binarias (una por autobús, $x_i$). El número de restricciones principales es solo una ($sum x_i <= n$), siendo el resto simples cotas de las variables.
- *Dificultad de Resolución*: Los experimentos de escalabilidad, especialmente el test extremo (resultados-1-extremo.csv), demuestran que el problema es computacionalmente muy eficiente.
- *Análisis de los Tiempos*: El tiempo de resolución escala de forma perfectamente lineal con el número de variables $m$. Como se observa en resultados-1-extremo-tiempo.png, hemos sido capaces de resolver un problema con 20.000 variables en solo 0,64 segundos.
- *Conclusión*: La estructura del problema (un "problema de selección de los $N$ mejores") es muy simple para un solver moderno como GLPK.

== Modelo 3: Maximización de satisfacción de los pasajeros

Al analizar este modelo nos dimos cuenta de un comportamiento mucho más complejo que los anteriores, condicionado a una alta sensibilidad a las restricciones y una dificultad computacional no lineal.

=== Interpretar la solución

Con el objetivo de verificar y validar la lógica fundamental del modelo, se ejecutó un escenario computacionalmente más simple (m=10 buses, n=5 franjas, u=3 talleres). El objetivo era observar cómo varía el coste óptimo (conflictos entre pasajeros) a medida que aumenta la 'holgura' de plazas.

Como podemos observar en la @fig:m2-coste, el comportamiento del modelo es el que esperabamos:
- El problema es *infactible* si las plazas disponibles son menores que los autobuses (en nuestro caso, $d < 0.67$). Esto confirma que la restricción de asignar todos los buses es una restricción 'dura', es decir, que o todos los autobuses deben ser asignados" a una (y solo una) franja de algún taller, o el problema se considerará infactible .
- El coste óptimo (conflictos) *disminuye* a medida que se añaden plazas extra (coste de 236.0 en $d=0.67$, pero 205.0 en $d=0.75$). Esto se explica dado que el solver utiliza esa plaza adicional para reubicar un autobús y evitar un conflicto, mejorando la satisfacción global.

#figure(
  image("../img/M2-coste.png", width: 70%),
  caption: [
    Coste óptimo (conflictos) vs. Disponibilidad de plazas en un escenario de 10 autobuses (`resultados-2-rapido-optimo.png`).
  ]
) <fig:m2-coste>

=== Interpretación económica

Hemos analizado que la restricción limitante más importante de este modelo es la de viabilidad: $N_text("plazas disponibles") >= m$.

Económicamente, los tests demuestran que el sistema es *extremadamente frágil* cuando opera cerca de este límite:
1.  Es *económicamente costoso*: Como se vio en la @fig:m2-coste, operar con la mínima holgura (10 plazas) crea un coste de conflictos mayor que operar con holgura (11 plazas).
2.  Es *operacionalmente arriesgado*: Si $N_text("plazas") = m$, un solo imprevisto, como puede ser una plaza que no queda disponible, hace que todo el plan sea infactible.

=== Contribución unitaria de cada recurso a la función objetivo

En este modelo, el recurso principal es la plaza de taller disponible. En contraste con el Modelo 2, la contribución de añadir un recurso (una plaza extra) no es un simple ahorro lineal, sino que tiene un impacto dramático en el coste computacional para encontrar la solución.

El hallazgo más relevante se observa en la @fig:m2-tiempo. Tras una serie de pruebas, encontramos que el problema no es más difícil en el límite de factibilidad (10 plazas, 4.4s), sino *inmediatamente después*:
- Al añadir 1 plaza de holgura (11 plazas), el tiempo se dispara a *71.6 segundos*.
- Al añadir 2 plazas (12 plazas), el problema se vuelve *intratable* y resulta en `Timeout` (> 5 minutos).

#figure(
  image("../img/M2-tiempo.png", width: 70%),
  caption: [
    Tiempo de resolución (s) vs. Disponibilidad (`resultados-2-rapido-tiempo.png`). Se observa un pico de dificultad extremo justo después del límite de factibilidad.
  ]
) <fig:m2-tiempo>

Este 'pico de dificultad' en la gráfica es consecuencia de que el solver debe probar qué plazas dejar vacías, lo cual es un problema combinatorio mucho más complejo que simplemente encontrar un matching uno a uno.

Este descubrimiento se confirma al escalar el problema. En escenarios realistas (p.ej., $m=80$ autobuses, $~80.000$ variables), el modelo resultó *intratable* en todos los casos factibles probados, como se documenta en el fichero `resultados-2-ruptura.csv`. 

Aprovechamos para mencionar que todas las pruebas han sido creadas mediante un script y los resultados están en la carpeta `p1-522253-522100\parte-2\test-results`, de esta manera se pueden revisar y comprobar los análisis reflejados en esta memoria (especialmente los timeout y los infactibles que claramente no generan gráfica o la generan a medias).

En resumen, la relación entre los recursos y el tiempo de cálculo es no lineal. Hemos visto que la dificultad se dispara abruptamente al añadir holgura, lo que convierte a esta formulación en una solución impracticable para escenarios de un tamaño práctico.