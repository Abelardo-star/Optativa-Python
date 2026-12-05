import sys # pa leer argumentos al ejecutar el programa
from datetime import date
import pandas as pd

ARCHIVO_ENTRADA = "PR01_Datos.xlsx"
ARCHIVO_SALIDA = "PR01_Datos_actualizado.xlsx"
CURSO_ACTIVO = "2025-2026"
DOMINIO = "@g.educaand.es"
GRUPOS_VALIDOS = ("DAW1", "DAW2") 
TURNOS = ("Mañana", "Tarde")
ZONAS = ("Planta Baja", "Planta 1", "Planta 2")


def cargar_datos(ruta):
    """Lee todas las hojas del Excel y devuelve un dict {hoja: lista de dicts}."""
    hojas = pd.read_excel(ruta, sheet_name=None)
    datos = {} # aquí iremos guardando el resultado

    for nombre_hoja, df in hojas.items():
        # Cambiamos los NaN de pandas por None
        df = df.astype(object).where(df.notna(), None)
        #convierte la tabla en lista de diccionarios
        datos[nombre_hoja] = df.to_dict(orient="records")
    return datos


def guardar_datos(datos, ruta):
    """Convierte cada lista de dicts en DataFrame y escribe todas las hojas."""
    # Con with el archivo se cierra solo al terminar el bloque
    with pd.ExcelWriter(ruta) as escritor:
        for nombre_hoja, filas in datos.items():
            # pd.DataFrame(lista_de_dicts) crea la tabla y las claves pasan a ser columnas
            tabla = pd.DataFrame(filas)
            # index=False evita que pandas añada una columna extra con 0,1,2,3...
            tabla.to_excel(escritor, sheet_name=nombre_hoja, index=False)

def activos(lista):
    """Devuelve solo las personas que no tienen fecha_salida."""
    return [p for p in lista if p["fecha_salida"] is None]


def pedir_texto(mensaje):
    """Pregunta hasta que se escriba algo."""
    while True:
        valor = input(mensaje).strip()
        if valor != "":
            return valor
        print("  No puede estar vacío.")


def pedir_opcion(mensaje, opciones):
    """Pregunta hasta que se escriba una de las opciones válidas."""
    while True:
        valor = input(f"{mensaje} ({' / '.join(opciones)}): ").strip()
        for o in opciones:
            if valor.lower() == o.lower(): # sin importar mayúsculas
                return o
        print("  Opción no válida.")


def nuevo_id(lista, prefijo):
    """Genera el siguiente id: CNS001, CNS002... mirando el mayor que hay."""
    mayor = 0
    for p in lista:
        numero = int(p["id_persona"][len(prefijo):])
        if numero > mayor:
            mayor = numero
    return f"{prefijo}{mayor + 1}"


def pedir_datos_personales(lista, prefijo):
    """Pide los datos comunes y devuelve el diccionario de la persona."""
    return {
        "id_persona": nuevo_id(lista, prefijo),
        "nombre": pedir_texto("Nombre: "),
        "apellidos": pedir_texto("Apellidos: "),
        "telefono": int(pedir_texto("Teléfono: ")),
        "email_corporativo": None,
        "email_personal": pedir_texto("Email personal: "),
        "fecha_ingreso": date.today().isoformat(),
        "fecha_salida": None,
    }

def obtener_alertas(datos):
    """Comprueba alumnos, conserjes y limpieza y devuelve una lista de alertas."""
    alertas = []

    # Alumnos por grupo
    for grupo in GRUPOS_VALIDOS:
        total = len([a for a in activos(datos["Alumnos"]) if a["grupo_actual"] == grupo])
        if total < 10:
            alertas.append(f"Faltan alumnos en {grupo} (Actual: {total} / Mínimo: 10).")

    # Conserjería: 4 activos, 2 por turno
    conserjes = activos(datos["Conserjeria"])
    if len(conserjes) < 4:
        alertas.append("Falta personal de conserjería")
    else:
        manana = len([c for c in conserjes if c["turno"] == "Mañana"])
        tarde = len([c for c in conserjes if c["turno"] == "Tarde"])
        if manana != 2 or tarde != 2:
            alertas.append("Reparto de turnos de conserjería incorrecto")

    # Limpieza: 6 activos, 3 por turno y una persona por planta y turno
    limpieza = activos(datos["Limpieza"])
    if len(limpieza) < 6:
        alertas.append("Falta personal de limpieza")
    else:
        manana = len([l for l in limpieza if l["turno"] == "Mañana"])
        tarde = len([l for l in limpieza if l["turno"] == "Tarde"])
        if manana != 3 or tarde != 3:
            alertas.append("Reparto de turnos del personal de limpieza incorrecto")
        # Guardamos las parejas (zona, turno) que sí están cubiertas
        cubiertas = [(l["zona_asignada"], l["turno"]) for l in limpieza]
        for zona in ZONAS:
            for turno in TURNOS:
                if (zona, turno) not in cubiertas:
                    alertas.append("Zonas asignadas al personal de limpieza mal repartidas")
                    return alertas # con una vez basta
    return alertas


def alta_conserje(datos):
    persona = pedir_datos_personales(datos["Conserjeria"], "CNS")
    persona["turno"] = pedir_opcion("Turno", TURNOS)
    datos["Conserjeria"].append(persona)
    print(f"  Conserje {persona['id_persona']} dado de alta.")


def alta_limpieza(datos):
    persona = pedir_datos_personales(datos["Limpieza"], "LMP")
    persona["turno"] = pedir_opcion("Turno", TURNOS)
    persona["zona_asignada"] = pedir_opcion("Zona", ZONAS)
    datos["Limpieza"].append(persona)
    print(f"  Personal de limpieza {persona['id_persona']} dado de alta.")


def dar_de_baja(lista):
    """Sirve para cualquier hoja: busca por id y pone la fecha_salida de hoy."""
    id_buscado = pedir_texto("ID de la persona: ").upper()
    for persona in lista:
        if persona["id_persona"] == id_buscado:
            if persona["fecha_salida"] is not None:
                print(f"  Ya estaba de baja desde {persona['fecha_salida']}.")
            else:
                persona["fecha_salida"] = date.today().isoformat()
                print(f"  Baja registrada: {persona['nombre']} {persona['apellidos']}.")
            return
    print("  No existe nadie con ese ID.")


def mostrar_menu(datos):
    print("\n" + "=" * 70)
    print("           SISTEMA DE GESTIÓN ACADÉMICA - INSTITUTO DAW")
    print("=" * 70)
    alertas = obtener_alertas(datos)
    if alertas:
        print("[!] ALERTAS Y ESTADO DEL CENTRO:")
        for a in alertas:
            print(f"    [!] ALERTA: {a}")
    print("=" * 70)
    print("1. Alta de Alumno")
    print("2. Alta de Profesor")
    print("3. Alta de Conserje")
    print("4. Alta de Personal de Limpieza")
    print("5. Baja de Alumno")
    print("6. Baja de Profesor")
    print("7. Baja de Conserje")
    print("8. Baja de Personal de Limpieza")
    print("9. Cambiar Turno (Conserjería / Limpieza)")
    print("10. Cambiar Zona Asignada (Personal de Limpieza)")
    print("11. Asignar Profesor a Asignatura")
    print("12. Introducir / Modificar Nota Individual")
    print("13. Introducción Masiva de Notas por Grupo")
    print("14. Imprimir Expediente de Alumno")
    print("15. Guardar Cambios y Salir")
    print("=" * 70)
