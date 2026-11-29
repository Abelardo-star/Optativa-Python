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