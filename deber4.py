import random
from deap import base, creator, tools, algorithms
from collections import defaultdict
import numpy as np

# --- 1. Definición de Datos de Entrada (Según las imágenes) ---

# Aulas: {Id: {'Aula': Nombre, 'Capacidad': int}}
AULAS = {
    1: {'Aula': 'Aula A', 'Capacidad': 15},
    2: {'Aula': 'Aula B', 'Capacidad': 30},
    3: {'Aula': 'Aula C', 'Capacidad': 20},
    4: {'Aula': 'Aula D', 'Capacidad': 25},
}

# Profesores: {Id: {'Nombre': str}}
PROFESORES = {
    1: {'Nombre': 'Prof. García'},
    2: {'Nombre': 'Prof. Martínez'},
    3: {'Nombre': 'Prof. López'},
    4: {'Nombre': 'Prof. Ramos'},
}

# Franjas Horarias: {Id: {'Día': str, 'Hora': str}}
FRANJAS = {
    1: {'Día': 'Lunes', 'Hora': '9:00-11:00'},
    2: {'Día': 'Lunes', 'Hora': '11:00-13:00'},
    3: {'Día': 'Lunes', 'Hora': '13:00-15:00'},
    4: {'Día': 'Martes', 'Hora': '9:00-11:00'},
    5: {'Día': 'Martes', 'Hora': '11:00-13:00'},
    6: {'Día': 'Martes', 'Hora': '13:00-15:00'},
    7: {'Día': 'Miércoles', 'Hora': '9:00-11:00'},
    8: {'Día': 'Miércoles', 'Hora': '11:00-13:00'},
    9: {'Día': 'Miércoles', 'Hora': '13:00-15:00'},
    10: {'Día': 'Jueves', 'Hora': '9:00-11:00'},
    11: {'Día': 'Jueves', 'Hora': '11:00-13:00'},
    12: {'Día': 'Jueves', 'Hora': '13:00-15:00'},
    13: {'Día': 'Viernes', 'Hora': '9:00-11:00'},
    14: {'Día': 'Viernes', 'Hora': '11:00-13:00'},
    15: {'Día': 'Viernes', 'Hora': '13:00-15:00'},
}

# Asignaturas: {Id: {'Abreviación': str, 'Nombre': str, 'Profesores': [id_prof, ...]}}
ASIGNATURAS = {
    1: {'Abreviación': 'CS1', 'Nombre': 'Introducción a la Computación', 'Profesores': [1, 2]},
    2: {'Abreviación': 'IN1', 'Nombre': 'Ingles Introductorio', 'Profesores': [1, 3]},
    3: {'Abreviación': 'MA1', 'Nombre': 'Geometría', 'Profesores': [1, 2]},
    4: {'Abreviación': 'FIS1', 'Nombre': 'Física Introductoria', 'Profesores': [3, 4]},
    5: {'Abreviación': 'HIA', 'Nombre': 'Historia del Arte', 'Profesores': [4]},
    6: {'Abreviación': 'DRA', 'Nombre': 'Drama', 'Profesores': [1, 4]},
}

# Grupos: {Id: {'NumEstudiantes': int, 'Asignaturas': [id_asig, ...]}}
GRUPOS = {
    1: {'NumEstudiantes': 10, 'Asignaturas': [1, 3, 4]},
    2: {'NumEstudiantes': 30, 'Asignaturas': [2, 3, 5, 6]},
    3: {'NumEstudiantes': 18, 'Asignaturas': [3, 4, 5]},
    4: {'NumEstudiantes': 25, 'Asignaturas': [1, 4]},
    5: {'NumEstudiantes': 20, 'Asignaturas': [2, 3, 5]},
    6: {'NumEstudiantes': 22, 'Asignaturas': [1, 4, 5]},
    7: {'NumEstudiantes': 16, 'Asignaturas': [1, 3]},
    8: {'NumEstudiantes': 18, 'Asignaturas': [2, 6]},
    9: {'NumEstudiantes': 24, 'Asignaturas': [1, 6]},
    10: {'NumEstudiantes': 25, 'Asignaturas': [3, 4]},
}

# Lista de IDs de aulas y franjas para selección aleatoria
LISTA_IDS_AULAS = list(AULAS.keys())
LISTA_IDS_FRANJAS = list(FRANJAS.keys())

# --- 2. Preparación del Problema ---

# Crear la lista total de clases a programar (26 clases en total)
# Cada elemento es un diccionario que define una clase única (Grupo + Asignatura)
# Esta lista es fija y define el orden de los genes en el cromosoma.
CLASES_A_PROGRAMAR = []
for group_id, group_data in GRUPOS.items():
    for subject_id in group_data['Asignaturas']:
        CLASES_A_PROGRAMAR.append({
            'group_id': group_id,
            'subject_id': subject_id,
            'group_size': group_data['NumEstudiantes'],
            'valid_profs': ASIGNATURAS[subject_id]['Profesores']
        })

NUM_CLASES = len(CLASES_A_PROGRAMAR) # Debería ser 26

# Pares de franjas horarias consecutivas (para la restricción blanda)
# (1, 2), (2, 3) -> Lunes
# (4, 5), (5, 6) -> Martes
# etc.
FRANJAS_CONSECUTIVAS = set([
    (1, 2), (2, 3), (4, 5), (5, 6), (7, 8), (8, 9),
    (10, 11), (11, 12), (13, 14), (14, 15)
])

# --- 3. Configuración de DEAP ---

# Queremos minimizar las violaciones, por lo que usamos -1.0
creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
# Un individuo es una lista de genes, con el atributo de fitness
creator.create("Individual", list, fitness=creator.FitnessMin)

toolbox = base.Toolbox()

# Función para crear un individuo (cromosoma)
def create_individual():
    """
    Crea un individuo (horario completo).
    Un individuo es una lista de N tuplas (genes), donde N = 26.
    Cada gen = (id_aula, id_franja, id_profesor)
    """
    genes = []
    for clase in CLASES_A_PROGRAMAR:
        gen_aula = random.choice(LISTA_IDS_AULAS)
        gen_franja = random.choice(LISTA_IDS_FRANJAS)
        # El profesor DEBE ser uno de los que pueden dar la asignatura
        gen_prof = random.choice(clase['valid_profs'])
        genes.append((gen_aula, gen_franja, gen_prof))
    return creator.Individual(genes)

# Registrar las funciones de creación de individuo y población
toolbox.register("individual", create_individual)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)

# --- 4. Función de Fitness (Evaluación) ---

def evaluate(individual):
    """
    Evalúa la aptitud de un individuo (horario).
    Calcula el número de violaciones de restricciones (duras y blandas).
    Un puntaje más bajo es mejor. 0 es una solución perfecta.
    """
    
    # Penalizaciones por restricciones duras (valor alto)
    PENALTY_HARD = 100 
    # Penalizaciones por restricciones blandas (valor bajo)
    PENALTY_SOFT = 1

    hard_violations = 0
    soft_violations = 0

    # Estructuras para detectar conflictos
    prof_slots = set()      # (prof_id, franja_id)
    aula_slots = set()      # (aula_id, franja_id)
    group_slots = set()     # (group_id, franja_id)
    
    # Estructuras para restricciones blandas
    prof_schedule = defaultdict(list) # prof_id -> [franja_id, ...]
    day_counts = defaultdict(int)     # día_str -> count

    # Iterar sobre cada gen (clase) en el individuo
    for i in range(NUM_CLASES):
        gene = individual[i]
        aula_id, franja_id, prof_id = gene
        
        clase_info = CLASES_A_PROGRAMAR[i]
        group_id = clase_info['group_id']
        group_size = clase_info['group_size']

        if prof_id not in clase_info['valid_profs']:
            hard_violations += 1

        # --- Chequeo de Restricciones Duras ---

        # 1. Conflicto de Profesor: ¿Está el profesor en dos lugares a la vez?
        prof_slot_key = (prof_id, franja_id)
        if prof_slot_key in prof_slots:
            hard_violations += 1
        else:
            prof_slots.add(prof_slot_key)

        # 2. Conflicto de Aula: ¿Está el aula usada por dos clases a la vez?
        aula_slot_key = (aula_id, franja_id)
        if aula_slot_key in aula_slots:
            hard_violations += 1
        else:
            aula_slots.add(aula_slot_key)
            
        # 4. Conflicto de Grupo: ¿Está el grupo en dos clases a la vez?
        group_slot_key = (group_id, franja_id)
        if group_slot_key in group_slots:
            hard_violations += 1
        else:
            group_slots.add(group_slot_key)
        
        # 5. Capacidad de Aula: ¿Es el aula lo suficientemente grande?
        if AULAS[aula_id]['Capacidad'] < group_size:
            hard_violations += 1
            
        # --- Recolección para Restricciones Blandas ---
        
        # Guardar la franja del profesor
        prof_schedule[prof_id].append(franja_id)
        
        # Contar clases por día
        day = FRANJAS[franja_id]['Día']
        day_counts[day] += 1

    # --- Cálculo de Penalizaciones Blandas ---

    # 1. (Ignorada) Preferencias de horario de profesores (datos no provistos)

    # 2. Distribución equilibrada
    # Penalizar la varianza en el número de clases por día
    counts = list(day_counts.values())
    if len(counts) > 0:
        # Usamos la varianza como medida de desequilibrio
        variance = np.var(counts)
        # Ponderamos la varianza para que sea una penalización suave
        soft_violations += variance * 0.1 

    # 3. Evitar horarios consecutivos para el mismo profesor
    for prof_id, franjas in prof_schedule.items():
        if len(franjas) > 1:
            sorted_franjas = sorted(franjas)
            for j in range(len(sorted_franjas) - 1):
                par = (sorted_franjas[j], sorted_franjas[j+1])
                # Chequear si el par está en la lista de consecutivos
                if par in FRANJAS_CONSECUTIVAS:
                    soft_violations += 1

    # Fitness total: ponderar violaciones duras mucho más alto
    total_penalty = (hard_violations * PENALTY_HARD) + (soft_violations * PENALTY_SOFT)
    
    return (total_penalty,)

# --- 5. Operadores Genéticos ---

# Función de mutación personalizada
def mutate_schedule(individual):
    """
    Muta un gen (clase) en el individuo.
    Selecciona una clase aleatoria (índice 0-25).
    Decide aleatoriamente qué mutar: aula, franja o profesor.
    Asegura que la mutación del profesor siga siendo válida.
    """
    # Elegir una clase (gen) aleatoria para mutar
    class_index = random.randrange(NUM_CLASES)
    
    # Obtener la información de la clase y el gen actual
    clase_info = CLASES_A_PROGRAMAR[class_index]
    aula_id, franja_id, prof_id = individual[class_index]
    
    # Elegir qué parte del gen mutar (0: aula, 1: franja, 2: profesor)
    mut_type = random.randint(0, 2)

    if mut_type == 0:
        # Mutar aula
        aula_id = random.choice(LISTA_IDS_AULAS)
    elif mut_type == 1:
        # Mutar franja
        franja_id = random.choice(LISTA_IDS_FRANJAS)
    else:
        # Mutar profesor (asegurándose de que sea válido)
        prof_id = random.choice(clase_info['valid_profs'])
        
    # Aplicar la mutación
    individual[class_index] = (aula_id, franja_id, prof_id)
    
    return individual, # DEAP requiere que la mutación devuelva una tupla

# Registrar la función de evaluación y los operadores genéticos
toolbox.register("evaluate", evaluate)
toolbox.register("mate", tools.cxTwoPoint) # Cruza de dos puntos
toolbox.register("mutate", mutate_schedule) # Nuestra mutación personalizada
toolbox.register("select", tools.selTournament, tournsize=3) # Selección por torneo

# --- 6. Función para Imprimir Resultados ---

def print_schedule(individual):
    """
    Imprime el horario de forma legible, similar al ejemplo de salida.
    """
    print("\n" + "="*90)
    print("HORARIO GENERADO")
    print("="*90)
    
    header = f"{'Asignatura':<30} {'Profesor':<16} {'Grupo':<6} {'Aula':<10} {'Cap.':<5} {'Tamaño':<6} {'Día':<10} {'Hora':<15}"
    print(header)
    print("-" * (len(header) + 10))

    schedule_items = []
    
    for i in range(NUM_CLASES):
        gene = individual[i]
        clase_info = CLASES_A_PROGRAMAR[i]
        
        aula_id, franja_id, prof_id = gene
        
        # Obtener nombres de los datos
        asignatura_nombre = ASIGNATURAS[clase_info['subject_id']]['Nombre']
        profesor_nombre = PROFESORES[prof_id]['Nombre']
        group_id = clase_info['group_id']
        aula_nombre = AULAS[aula_id]['Aula']
        aula_cap = AULAS[aula_id]['Capacidad']
        group_size = clase_info['group_size']
        dia = FRANJAS[franja_id]['Día']
        hora = FRANJAS[franja_id]['Hora']
        
        schedule_items.append({
            'dia_num': list(FRANJAS.keys()).index(franja_id), # Para ordenar
            'asignatura': asignatura_nombre,
            'profesor': profesor_nombre,
            'grupo': group_id,
            'aula': aula_nombre,
            'cap': aula_cap,
            'tamaño': group_size,
            'dia': dia,
            'hora': hora
        })
        
    # Ordenar por día y hora para una lectura más fácil
    schedule_items.sort(key=lambda x: x['dia_num'])
    
    for item in schedule_items:
        # Marcar problemas de capacidad en la salida
        cap_ok = "OK" if item['cap'] >= item['tamaño'] else "!!"
        
        print(f"{item['asignatura']:<30} {item['profesor']:<16} {item['grupo']:<6} "
              f"{item['aula']:<10} {item['cap']:<5} {item['tamaño']:<6} "
              f"{item['dia']:<10} {item['hora']:<15} {cap_ok}")

    # Imprimir un resumen de violaciones
    fitness = evaluate(individual)[0]
    print("-" * (len(header) + 10))
    print(f"Puntaje de Fitness Final (Penalización): {fitness}")
    # Un puntaje menor a 1 significa que no hay restricciones duras (penalty=100)
    if fitness < 1: 
        print("¡SOLUCIÓN ÓPTIMA ENCONTRADA! (Todas las restricciones duras cumplidas)")
    else:
        print("La solución tiene conflictos pendientes (revisar puntaje).")
    print("="*90)


# --- 7. Ejecución del Algoritmo Genético ---

def main():
    # Parámetros del algoritmo
    POP_SIZE = 500  # Tamaño de la población
    CXPB = 0.6      # Probabilidad de cruza
    MUTPB = 0.3     # Probabilidad de mutación
    NGEN = 200      # Número de generaciones

    # Crear población inicial
    population = toolbox.population(n=POP_SIZE)

    # El "Salón de la Fama" guarda al mejor individuo
    hof = tools.HallOfFame(1)

    # Configurar estadísticas para ver el progreso
    stats = tools.Statistics(lambda ind: ind.fitness.values)
    stats.register("avg", np.mean)
    stats.register("std", np.std)
    stats.register("min", np.min)
    stats.register("max", np.max)

    print("Iniciando evolución...")

    # Ejecutar el algoritmo
    algorithms.eaSimple(population,
                        toolbox,
                        cxpb=CXPB,
                        mutpb=MUTPB,
                        ngen=NGEN,
                        stats=stats,
                        halloffame=hof,
                        verbose=True)

    print("\nEvolución finalizada.")

    # El mejor individuo está en el Salón de la Fama
    best_individual = hof[0]
    
    # Imprimir el mejor horario encontrado
    print_schedule(best_individual)


if __name__ == "__main__":
    main()