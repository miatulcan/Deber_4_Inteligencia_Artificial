=========================================================
TAREA: PROGRAMACIÓN DE HORARIOS CON ALGORITMOS GENÉTICOS
=========================================================
Deber: Implementación de un Algoritmo Genético (DEAP) para la
          resolución del problema de horarios de clases.

--------------------
MIEMBROS DEL GRUPO
--------------------

* Gabriel Avalos
* Gabriel Cazares
* Isabella Tulcán
* María Eulalia Moncayo

-------------------------
CONTRIBUCIÓN DE CADA MIEMBRO
-------------------------

A continuación, se detalla las contribuciones conjuntos de todos los miembros del proyecto:

* Análisis del problema y definición de las estructuras de datos para Aulas, Profesores, Grupos y Asignaturas.
* Implementación de la función de fitness ('evaluate'), incluyendo el cálculo de penalizaciones para las restricciones duras (conflictos de profesor, aula, grupo y capacidad).
* Pruebas y depuración general del algoritmo.

* Configuración inicial del entorno DEAP (creator, toolbox, población).
* Diseño y codificación de la estructura del cromosoma (individuo) y la lista 'CLASES_A_PROGRAMAR'.
* Implementación de las restricciones blandas (distribución equilibrada y clases consecutivas).
* Ajuste de parámetros (NGEN, POP_SIZE) y análisis de los resultados.

* Definición de la función de mutación personalizada ('mutate_schedule').
* Codificación de los operadores genéticos (cruza, selección).
* Desarrollo de la función 'print_schedule' para mostrar los resultados.
* Documentación interna del código y redacción de este archivo 'readme.txt'.
* Verificación de la convergencia del algoritmo y análisis del puntaje de fitness.


-----------------------
DESCRIPCIÓN DEL PROYECTO
-----------------------
Este programa utiliza un Algoritmo Genético con la librería DEAP de Python para
resolver el problema de la programación de horarios de clases.

El objetivo es asignar 26 clases (combinaciones únicas de grupo y asignatura)
a un conjunto de recursos (aula, franja horaria y profesor), de manera que
se minimicen los conflictos.

El algoritmo busca satisfacer 5 restricciones duras (ej. un profesor no
puede estar en dos lugares a la vez, la capacidad del aula debe ser suficiente)
y optimizar 3 restricciones blandas (ej. distribuir las clases
equitativamente durante la semana). El "individuo" o "cromosoma" es una lista
que representa el horario completo, y cada "gen" es una tupla
(id_aula, id_franja, id_profesor) para una clase específica.


---------------------
MÓDULOS REQUERIDOS
---------------------
Este proyecto requiere Python 3 (se recomienda Python 3.7 o una versión 
más reciente) y las siguientes librerías externas:

* deap: Para la implementación del algoritmo genético.
* numpy: Para cálculos numéricos (usado en la función de fitness).


### 1. Cómo verificar si ya tienes las librerías

Puedes comprobar fácilmente si estas librerías ya están instaladas en tu
sistema. Abre una terminal (o Símbolo del sistema / PowerShell) y 
ejecuta los siguientes comandos:

pip show deap
pip show numpy

* Si la librería está instalada, verás un resumen con la versión, 
    ubicación y otros detalles.
* Si la librería NO está instalada, el comando te indicará 
    "Package(s) not found" (o un mensaje similar).


### 2. Cómo instalar las librerías

Si te falta alguna o ambas, puedes instalarlas usando `pip`, el gestor 
de paquetes de Python.

Ejecuta el siguiente comando en tu terminal:

pip install deap numpy

Este comando descargará e instalará automáticamente las últimas versiones
compatibles de ambas librerías y sus dependencias.


---------------------
CÓMO EJECUTAR
---------------------
1.  Asegúrese de tener Python y las librerías 'deap' y 'numpy' instaladas.
2.  Guarde el código en un archivo (ej. 'horarios_ga.py').
3.  Ejecute el archivo desde una terminal o línea de comandos:
    python horarios_ga.py

El programa mostrará el progreso de la evolución en la terminal y,
al finalizar, imprimirá el mejor horario encontrado junto con su puntaje
de fitness (penalización). Un puntaje menor a 1 indica que todas las
restricciones duras se han cumplido.