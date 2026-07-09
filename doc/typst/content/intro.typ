
= Introducción

El presente documento detalla la modelización y resolución de una serie de problemas de optimización orientados a la gestión de una flota de autobuses, en el marco de la práctica de Programación Lineal en la asignatura de Heurística y Optimización. 

El objetivo es aplicar los principios de la programación lineal para formular soluciones que minimicen costes e impactos negativos en el servicio.

El informe se estructura en tres partes principales que abordan progresivamente la complejidad de los escenarios propuestos.

*La primera parte*: Se centra en un Problema de Asignación clásico. Se formula un modelo de programación lineal entera para asignar un conjunto de autobuses a un conjunto de talleres, con el objetivo de minimizar la distancia total recorrida por los autobuses hasta los talleres. Este modelo se implementa y resuelve utilizando una *hoja de cálculo*, estableciendo una base metodológica para los problemas subsiguientes.

*La segunda parte*: Profundiza en escenarios más complejos, cuya resolución se realiza mediante el *solver GLPK*, ejecutados a través de *scripts en Python*. Esta sección se divide en dos modelos avanzados:

*Minimización del impacto de averías*: Se aborda un problema de asignación con capacidad limitada, donde el número de autobuses puede exceder el de franjas de reparación disponibles. El modelo debe optimizar una función de coste dual que pondera tanto el coste por distancia de los autobuses asignados como la penalización por pasajeros afectados de aquellos no asignados.

*Maximización de la satisfacción de los pasajeros*: Se desarrolla un modelo para minimizar el impacto negativo sobre los usuarios debido a la coincidencia simultánea de autobuses en mantenimiento. Este problema presenta un objetivo de naturaleza intrínsecamente cuadrática, por lo que su formulación requiere la aplicación de técnicas de linealización para ser resuelto con herramientas de programación lineal entera.

Finalmente, *la tercera parte* del documento ofrece un análisis de los resultados obtenidos en las secciones anteriores. Se verifica la validez de las soluciones óptimas, se analiza la complejidad computacional de los modelos en términos del número de variables y restricciones, discutiendo su escalabilidad frente a variaciones en los parámetros de entrada, gracias a gráficos que evaluan el rendimiento temporal de los modelos bajo la ejecución del solver GLPK.