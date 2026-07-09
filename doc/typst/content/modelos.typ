#import "../../typst/lib.typ": *

= Modelos
Esta sección detalla el proceso de modelado matemático utilizado para formalizar y resolver los problemas.
== Modelo básico en _Calc_
=== Identificación del problema
La primera parte de la práctica nos pide determinar la asignación de coste mínimo entre dos conjuntos de igual tamaño.

El problema nos pide asignar 5 autobuses ($A$) a 5 talleres ($T$), con el propósito de minimizar la distancia total recorrida. La principal restricción es que cada autobús debe ir a un único taller, y cada taller solo puede atender a un autobús.

Identificamos esto como un *Problema de Asignación*. De esta forma se busca la solución óptima del grafo bipartito formado por los conjutos de Talleres y Autobuses. Este tipo de problema requiere que las variables de decisión sean binarias ($x_(i,j)$), indicando si la asignación entre el autobús $j$ y el taller $i$ se realiza (valor 1) o no (valor 0).

Esta identificación es la que define y justifica el modelado detallado en la siguiente sección.
=== Modelación Matemática
- *Conjuntos:*:
  - Sea $T$ el conjunto que representa los talleres disponibles, donde $T = #create_indexed_set("t", 5)$.
  - Sea $A$ el conjunto que representa los autobuses, donde $A = #create_indexed_set("a", 5)$.
- *Parámetros:*:
  - $c_(i,j)$: Distancia en kilómetros desde el taller $t_i in T={1,2,...,5}$ hasta la posición del autobús $a_j in A={1,2,...,5}$. Estos valores se corresponden con los de la Tabla 1 del enunciado.
- *Variables de decisión:*
La variable $x_(i,j)$ se define como:
$
  x_(i,j) = cases(
    1 & "si el autobús "j" se asigna al taller "i \
    0 & "en caso contrario"
  ),\ forall i in T, j in A
$
Estas serán la variables de decisión binarias sobre la que se modelará el problema.
- *Restricciones:*
Por la naturaleza del Problema de Asignación, este se encuentra restringido en que solo puede haber un único autobús en un único taller. Esta condición se divide entre las dos siguientes restricciones:\
-- Solo puede haber un solo taller asignado a un autobús.
#rest_modelo1_1
Cómo solo puede haber un autobús asignado por taller $t_i$, i.e. $x_(i,j)$. Así, cómo $sum x_(i,j)$ debe tener valor 1 gracias la propiedad de la desigualdad, solo habrá un único $x_(i,j) = 1, forall j$ .\
-- Solo puede haber un solo autobús asignado a un taller. 
#rest_modelo1_2
Cómo solo puede haber un taller reparando un autobús $a_j$, i.e. $x_(i,j)$. Así, cómo $sum x_(i,j)$ debe tener valor 1 gracias la propiedad de la desigualdad, solo habrá un único $x_(i,j) = 1, forall i$ .\
-- Se limita la variable a un dominio binario.
#rest_modelo1_3
- *Función objetivo:*
Asimismo, la función objetivo será la función que logre minimizar la suma de la distancias que recorren todos los autobuses a sus respectivos talleres. Dado que las variables de decisión son binarias, se multiplicará la distancia del bus $j$ al taller $i$ por la variable que asigne si esa ruta se lleva a cabo
#fn_obj_modelo1
La función objetivo es calculada como la suma ponderada del coste de cada distancia por la variable binaria que determina cada suma.
== Modelado avanzado en GLPK
=== Minimización del impacto de averías
==== Identificación del problema

Este modelo aborda un escenario más complejo donde los recursos de reparación son limitados. A diferencia del problema de asignación básico, el número de autobuses averiados puede ser superior al número de franjas de taller disponibles.

El problema consiste en decidir qué subconjunto de autobuses será reparado. El objetivo es minimizar el impacto económico total, que se define por una función de coste dual:
1. El coste de transporte (proporcional a $k^d$ y la distancia $d_i$) para los autobuses que *sí* se asignan al taller.
2. Una penalización económica (proporcional a $k^p$ y los pasajeros $p_i$) para los autobuses que *no* se asignan y se quedan sin servicio.

==== Modelación matemática
- *Conjuntos:*:
  - Sea $A$ el conjunto de autobuses averiados. Se define como $A = #create_indexed_set("a", "m")$, donde cada elemento $a_i ("con" i in {1,...,m})$, siendo $m$ el parámetro que indica el número total de autobuses.
  - Sea $T$ el conjunto de franjas de taller disponibles. Se define como $T = #create_indexed_set("s", "n")$ , siendo $n$ el parámetro que indica el número de franjas disponibles.

- *Parámetros:*:
  - $k^d$: Coste por kilómetro de transporte, tal que $k^d = "const"$..
  - $d_i$: Distancia en kilómetros hasta el taller del autobús $a_i in A$.
  - $k^p$: Penalización por pasajero no atendido, tal que $k^p = "const"$.
  - $p_i$: Número de pasajeros afectados en el autobús $a_i in A$.

- *Variables de decisión:*

  Se define una única familia de variables binarias $x_i$ para cada autobús $i$ en el conjunto $A$:
  $
    x_i = cases(
      1 & "si el autobús " i " se asigna a una plaza de un taller" \
      0 & "en caso contrario"
    ),\ forall i in A
  $

- *Restricciones:*
-- La restricción principal asegura que el número total de autobuses asignados no puede superar la capacidad $n$ del taller.
#rest_modelo2_1
Esta expresión matemática asegura la restricción, gracias al número total de autobuses asignados al taller, que está definido en la restricción como: $sum_(i = 1)^m x_i$, ha de ser menor o igual al de las $n$ franjas disponibles en el taller.\
-- Se limita la variable a un dominio binario.
#rest_modelo2_2

- *Función objetivo:*
La función objectivo busca minimizar el coste decidiendo que autobuses se asignan a plazas del taller.
#fn_obj_modelo2
Se busca minimizar el coste total $z$. La función suma el coste de transporte $k^d dot d_i dot x_i$ para los autobuses asignados (cuando $x_i=1$) y la penalización por pasajeros $k^p dot p_i dot (1 - x_i)$ para los autobuses no asignados (cuando $x_i=0$). Además el modelado de esta función objetivo permite que cuando se dé $k^p dot p_i < k^d dot d_i $ el viaje podría asumir el coste $k^p$ y no reparar el autobús en el taller, i.e. $x_i = 0$.
=== Maximización de satisfacción de los pasajeros
==== Identificación del problema

El problema consiste en la asignación óptima de un conjunto de autobuses a un conjunto de recursos discretos, definidos por franjas horarias en talleres. 
El objetivo es minimizar una función de coste que penaliza la asignación simultánea de pares de autobuses a la misma franja horaria. Esta estructura de costes confiere al problema una naturaleza intrínsecamente no lineal. Formalmente, la activación de una penalización depende del producto de las variables de decisión binarias asociadas; por ejemplo, un término de la forma  
$x_(i,j,k) dot x_(i,j',l)​$ 
para los autobuses $k$, $l$ en la franja $i$. 

Para resolverlo mediante programación lineal, es imperativo reformular el modelo a través de técnicas de linealización, que transforman los términos cuadráticos en un sistema de inecuaciones lineales. todo ello sujeto a las restricciones operativas de asignación y capacidad.
==== Modelación Matemática
- *Conjuntos:*
  - Sea $T$ el conjunto que representa los tallere. Se define como $T = #create_indexed_set("t", "u")$ donde cada elemento $t_j ("con" j in {1,...,u})$ es un taller individual y el parámetro $u$ representa la cantidad total de talleres en la región de operación.

  - Sea $A$ el conjunto que representa los autobuses. Se define como $A = #create_indexed_set("a", "m")$, donde cada elemento $a_k ("con" k in {1,...,m})$ corresponde a un autobús, y el parámetro $m$ es el número total de autobuses en el modelo.

  - Sea $F$ el conjunto que representa las franjas horarias de atención disponibles en los talleres. Se define como $F = #create_indexed_set("s", "n")$ donde cada elemento $s_i ("con" i in {1,...,n})$ representa un intervalo de tiempo en el cual se puede hacer una reparación. El parámetro $n$ indica el número total de franjas de atención que ofrece cada taller.

  - Sea $P$ el conjunto que contiene todos los pares únicos de autobuses, utilizado para evaluar las coincidencias. Se define formalmente a partir del producto cartesiano del conjunto de autobuses consigo mismo, con la condición de orden estricto: $P = {(k,l) in A times A | k < l}$. La creación de este conjutno tiene el propósito de:

    - 1. Evitar la duplicidad: Dado que el parámetro de coste es simétrico se evitan dobles comparaciones. Con la condición $k < l$ evitamos la comparación del par $(a_2, a_1)$ tras la comparación del par $(a_1, a_2)$. 

    - 2. Eliminar auto-comparaciones: Con la condición de desigualdad estricta evitamos comparación de los pares $(a_k,a_k)$ de la diagonal de la matriz $c$. 
- *Parámetros:*

  - $c_(i,j)$: Representa el número de pasajeros que coinciden entre el autobús $i$ y el autobús $j$. Es el coste que se desea minimizar en el caso de que ambos autobuses se reparen simultáneamente. Estos valores se organizan en una matriz simétrica:
    #c_matrix
    Es decir, por la simetría, para tratar los datos basta con la triangular superior (o inferior). Además, podemos ignorar a la diagonal ($c_(i,j) | i=j$) dado que no tiene sentido contabilizar la coincidencia de un autobús consigo mismo. Por ello se ha diseñado el conjunto $P$


  - $o_(i,j)$: Es una matriz de disponibilidad. $o_(i,j) = 1$ si la franja $i$ en el taller $j$ está disponible. $o_(i,j) = 0$ si no lo está.
- *Variables de decisión:*
  Se definene las siguientes varaibles de decisión como:
  $
    x_(i,j,k) = cases(
      1 & "si el autobús " k " se asigna a una franja " i " de el taller" j "." \
      0 & "en caso contrario."
    ),\ forall i in T,forall j in F,forall k in A
  $
  $
    y_(i,k,l)​=cases(
      1 & "​si los autobuses " k " y " l " son asignados a la misma franja" i "."\ 0 & "en caso contrario."​
    ),\ forall i in F, forall (k,l) in P
  $
- *Restricciones:*
-- Cada autobús debe ser asignado a exactamente una franja en un único taller. Esto significa que para cada autobús $k$ la suma de todas sus asignaciones a franjas $i$ y talleres $j$ debe ser exactamente 1. Así evitamos la duplicidad de autobuses.
#rest_modelo3_1
-- Cada franja disponible en un taller solo puede ser ocupada por un autobús como máximo. Si una franja no está disponible $o_(i,j) = 0$, no puede ser ocupada. La variable binaria $o_(i,j)$ actúa como una limitante superior para la suma de asignaciones en cada combinación de franja y taller:
#rest_modelo3_2
-- Vinculación de variables: Las restricciones activan la variable $y_(i,k,l)$ sii el par de autobuses del par $(k,l)$ son asignados simultáneamente a la franja $i$. El conjunto de las tres incuaciones es una equivalencia lógica que linealiza la expresión: $(y_(i,k,l) arrow.l.r.double.long sum_(j) x_(i,j,k) and sum_(j)x_(i,j,l))$ comentada en la introducción al problema. De esta forma, las inecuaciones cumplen los siguientes fines:

  1. Asegurarse de que $y_(i,k,l)$ sea 1 sii el autobús $k$ está asignado en la franja $i$:
#rest_modelo3_3
  2. Asegurarse de que $y_(i,k,l)$ sea 1 sii el autobús $l$ está asignado en la franja $i$:
#rest_modelo3_4
  3. Garantizar la condición recíproca en la que la suma de ambos autobuses fuerzan $y_(i,k,l) >= 1$ garantizando la activación de la variable:
#rest_modelo3_5
#underline("Nota"): Los autores se inspiraron en el modelado del '_and_ lógico' del _Ej.1, Enero 2018_ planteado en clase.\
-- Se limitan las variables a un dominio binario.
#rest_modelo3_6
- *Función objetivo:*

  Como el objetivo es minimizar la suma de los costes de coincidencias. Un coste $c_(k,l)$ se aplica si los autobuses $k$ y $l$ coinciden en alguna franja horaria $i$. Así, la variable $y_(i,k,l)$ se encarga de esto para cada franja. Por ende, la función objetivo es:
  #fn_obj_modelo3
  La función objetivo cuantifica el impacto total agregado a los pasajeros. La expresión matemática pondera el coste $c_(k,l)$ sii la variable $y_(i,k,l)$ está activada, que será la función que el _solver_ buscará minimizar.