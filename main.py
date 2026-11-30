"""Menú principal del Sistema Clínico El Esfuerzo (paradigma estructurado).

Ejecutar con:  python main.py
Requiere Python 3.10 o superior (se usa match/case).

Antes de ver el menú, la persona elige con qué usuario ingresa (RF-04).
Cada rol ve solo las opciones que tiene permitidas: el personal
administrativo no puede ver diagnósticos ni agregar atenciones.
Cada acción queda registrada en la bitácora (RF-05).
Los pacientes se guardan en un archivo cifrado y se cargan al iniciar (CE-04).
"""
from almacenamiento import Almacenamiento
from bitacora import Bitacora
from datos_prueba import generar_pacientes_de_prueba
from modelos import leer_fecha
from sistema import SistemaClinico
from usuarios import (Administrativo, Medico, AGREGAR_ATENCION, BUSCAR_PACIENTE,
                      REGISTRAR_PACIENTE, VER_HISTORIAL, VER_REPORTE)


def crear_usuarios_de_prueba():
    """Usuarios ficticios del hospital: dos médicos y un administrativo."""
    return {
        "1": Medico("mperez", "Marta Pérez"),
        "2": Medico("rquispe", "Raúl Quispe"),
        "3": Administrativo("jlopez", "Juan López"),
    }


def iniciar_sesion(usuarios):
    """Pide elegir un usuario. Devuelve el usuario o None si decide salir."""
    while True:
        print("\n=== INICIO DE SESIÓN ===")
        for numero, usuario in usuarios.items():
            print(f"{numero}. {usuario.nombre_completo} ({usuario.rol})")
        print("0. Salir del programa")
        opcion = input("Elija un usuario: ").strip()
        if opcion == "0":
            return None
        if opcion in usuarios:
            return usuarios[opcion]
        print("Opción no válida.")


def registrar_paciente(sistema, usuario, bitacora):
    dni = input("DNI (8 dígitos): ")
    nombres = input("Nombres: ")
    apellidos = input("Apellidos: ")
    nacimiento = input("Fecha de nacimiento (dd/mm/aaaa): ")
    telefono = input("Teléfono (9 dígitos): ")
    try:
        nuevo = usuario.registrar_paciente(
            sistema, dni, nombres, apellidos, leer_fecha(nacimiento), telefono)
        bitacora.registrar(usuario.nombre_usuario, "REGISTRAR_PACIENTE", dni=dni)
        print("Paciente registrado:", nuevo.mostrar_ficha())
        print("Se creó su historial clínico.")
        print("Total de pacientes:", sistema.total_pacientes)
    except ValueError as error:
        bitacora.registrar(usuario.nombre_usuario, "REGISTRAR_PACIENTE", dni=dni,
                           detalle=f"rechazado: {error}")
        print("No se pudo registrar:", error)


def buscar_por_dni(sistema, usuario, bitacora):
    dni = input("Ingrese el DNI: ")
    paciente = usuario.buscar_por_dni(sistema, dni)
    bitacora.registrar(usuario.nombre_usuario, "BUSCAR_PACIENTE", dni=dni,
                       detalle="encontrado" if paciente else "no encontrado")
    if paciente is not None:
        print("Paciente encontrado:", paciente.mostrar_ficha())
    else:
        print("No existe un paciente con ese DNI.")


def buscar_por_apellido(sistema, usuario, bitacora):
    texto = input("Ingrese el apellido: ")
    try:
        encontrados = usuario.buscar_por_apellido(sistema, texto)
    except ValueError as error:
        print(error)
        return
    bitacora.registrar(usuario.nombre_usuario, "BUSCAR_PACIENTE",
                       detalle=f"búsqueda por apellido: {len(encontrados)} resultado(s)")
    print(f"Se encontraron {len(encontrados)} paciente(s).")
    if len(encontrados) > 5:
        print("Se muestran solo los primeros 5:")
    for paciente in encontrados[:5]:
        print("  ", paciente.mostrar_ficha())


def agregar_atencion(sistema, usuario, bitacora):
    dni = input("DNI del paciente: ")
    diagnostico = input("Diagnóstico: ")
    tratamiento = input("Tratamiento: ")
    notas = input("Notas (opcional): ")
    documento = input("Documento adjunto (opcional, nombre del archivo): ")
    try:
        usuario.agregar_atencion(sistema, dni, diagnostico, tratamiento,
                                 notas, documento)
        bitacora.registrar(usuario.nombre_usuario, "AGREGAR_ATENCION", dni=dni)
        print("Atención registrada en el historial clínico.")
    except ValueError as error:
        # No se guarda el diagnóstico en la bitácora, solo el motivo del rechazo
        bitacora.registrar(usuario.nombre_usuario, "AGREGAR_ATENCION", dni=dni,
                           detalle=f"rechazado: {error}")
        print("No se pudo registrar la atención:", error)


def ver_historial(sistema, usuario, bitacora):
    dni = input("DNI del paciente: ")
    paciente = usuario.buscar_por_dni(sistema, dni)
    if paciente is None:
        bitacora.registrar(usuario.nombre_usuario, "VER_HISTORIAL", dni=dni,
                           detalle="no encontrado")
        print("No existe un paciente con ese DNI.")
        return
    print("Historial clínico de", paciente.mostrar_ficha())
    # Cada rol recibe el historial según lo que le toca ver
    lineas = usuario.ver_historial(paciente)
    bitacora.registrar(usuario.nombre_usuario, "VER_HISTORIAL", dni=dni)
    if not lineas:
        print("  Sin atenciones registradas.")
    for numero, linea in enumerate(lineas, start=1):
        print(f"  {numero}. {linea}")


def generar_reporte(sistema, usuario, bitacora):
    """Pide un periodo y muestra cuántas atenciones y pacientes hubo (RF-06)."""
    inicio = input("Fecha de inicio (dd/mm/aaaa): ")
    fin = input("Fecha de fin (dd/mm/aaaa): ")
    try:
        fecha_inicio = leer_fecha(inicio)
        fecha_fin = leer_fecha(fin)
        reporte = usuario.generar_reporte(sistema, fecha_inicio, fecha_fin)
    except ValueError as error:
        bitacora.registrar(usuario.nombre_usuario, "GENERAR_REPORTE",
                           detalle=f"rechazado: {error}")
        print("No se pudo generar el reporte:", error)
        return
    periodo = (f"{reporte['fecha_inicio'].strftime('%d/%m/%Y')} al "
               f"{reporte['fecha_fin'].strftime('%d/%m/%Y')}")
    # El reporte solo tiene fechas y cantidades, nunca datos clínicos
    bitacora.registrar(usuario.nombre_usuario, "GENERAR_REPORTE",
                       detalle=f"periodo {periodo}")
    print(f"Reporte de atenciones del {periodo}")
    print("  Total de atenciones:", reporte["total_atenciones"])
    print("  Pacientes atendidos:", reporte["total_pacientes_atendidos"])


# Opciones del menú: (código, permiso que se necesita, texto, función)
OPCIONES = [
    ("1", REGISTRAR_PACIENTE, "Registrar paciente nuevo", registrar_paciente),
    ("2", BUSCAR_PACIENTE, "Buscar paciente por DNI", buscar_por_dni),
    ("3", BUSCAR_PACIENTE, "Buscar pacientes por apellido", buscar_por_apellido),
    ("4", AGREGAR_ATENCION, "Agregar atención a un paciente", agregar_atencion),
    ("5", VER_HISTORIAL, "Ver historial clínico de un paciente", ver_historial),
    ("6", VER_REPORTE, "Generar reporte de atenciones por periodo", generar_reporte),
]


def menu_del_usuario(usuario):
    """Devuelve solo las opciones que el rol del usuario tiene permitidas."""
    return [opcion for opcion in OPCIONES if usuario.tiene_permiso(opcion[1])]


# Opciones que cambian los datos: después de ellas se guarda el archivo
OPCIONES_QUE_GUARDAN = ("1", "4")


def guardar_datos(sistema, almacenamiento):
    """Guarda todos los pacientes en el archivo cifrado."""
    try:
        almacenamiento.guardar(sistema.listar_pacientes())
    except OSError as error:
        print("No se pudieron guardar los datos:", error)


def trabajar_con_sesion(sistema, usuario, bitacora, almacenamiento):
    """Muestra el menú del usuario. Devuelve True si pidió cambiar de usuario."""
    while True:
        permitidas = menu_del_usuario(usuario)
        print("\n=== SISTEMA CLÍNICO EL ESFUERZO ===")
        print(f"Usuario: {usuario.nombre_completo} ({usuario.rol})")
        for codigo, _, texto, _ in permitidas:
            print(f"{codigo}. {texto}")
        print("7. Cambiar de usuario")
        print("8. Salir")
        opcion = input("Elija una opción: ").strip()

        codigos_permitidos = [o[0] for o in permitidas]
        match opcion:
            case "7":
                return True
            case "8":
                return False
            case "1" | "2" | "3" | "4" | "5" | "6" if opcion in codigos_permitidos:
                # Se busca la función solo entre las opciones de este rol
                elegida = next(o for o in permitidas if o[0] == opcion)
                try:
                    elegida[3](sistema, usuario, bitacora)
                    if opcion in OPCIONES_QUE_GUARDAN:
                        guardar_datos(sistema, almacenamiento)
                except PermissionError as error:
                    bitacora.registrar(usuario.nombre_usuario, "ACCESO_DENEGADO",
                                       detalle=str(error))
                    print("Acceso denegado:", error)
            case "1" | "2" | "3" | "4" | "5" | "6":
                # La opción existe, pero este rol no la tiene permitida
                bitacora.registrar(usuario.nombre_usuario, "ACCESO_DENEGADO",
                                   detalle=f"opción {opcion}")
                print("Opción no disponible para su rol.")
            case _:
                # El guion bajo es el "default" del switch
                print("Opción no válida.")


def cargar_sistema(almacenamiento):
    """Carga los pacientes del archivo cifrado.

    La primera vez, que todavía no hay archivo, se generan los 500 pacientes
    ficticios del hospital simulado y se guardan.
    """
    if almacenamiento.existe():
        return SistemaClinico(almacenamiento.cargar())
    sistema = SistemaClinico(generar_pacientes_de_prueba())
    guardar_datos(sistema, almacenamiento)
    return sistema


def main():
    almacenamiento = Almacenamiento()
    try:
        sistema = cargar_sistema(almacenamiento)
    except ValueError as error:
        # No se sigue, para no sobrescribir un archivo que no se pudo leer
        print("No se pudo leer el archivo de pacientes:", error)
        print("Si perdió la clave y desea empezar de cero, borre la carpeta datos.")
        return
    usuarios = crear_usuarios_de_prueba()
    bitacora = Bitacora()
    while True:
        usuario = iniciar_sesion(usuarios)
        if usuario is None:
            break
        bitacora.registrar(usuario.nombre_usuario, "INICIO_SESION")
        cambiar_usuario = trabajar_con_sesion(sistema, usuario, bitacora,
                                              almacenamiento)
        bitacora.registrar(usuario.nombre_usuario, "CIERRE_SESION")
        if not cambiar_usuario:
            break
    print("Programa finalizado.")


if __name__ == "__main__":
    main()