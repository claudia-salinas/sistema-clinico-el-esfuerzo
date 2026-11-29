"""Reporte de atenciones por periodo (RF-06).

Usa programación funcional (filter, map, reduce y lambda) y devuelve solo
fechas y cantidades, nunca datos clínicos o personales.
"""
from functools import reduce


def generar_reporte_atenciones(sistema, fecha_inicio, fecha_fin):
    """Cuenta las atenciones y los pacientes atendidos dentro de un periodo."""

    # Comprobamos que las fechas estén en el orden correcto.
    if fecha_inicio > fecha_fin:
        raise ValueError("La fecha de inicio no puede ser mayor que la fecha fin.")

    # Obtenemos una copia de todos los pacientes registrados.
    pacientes = sistema.listar_pacientes()

    # Para cada paciente, seleccionamos las atenciones del periodo.
    atenciones_por_paciente = list(map(
        lambda paciente: list(filter(
            lambda atencion: fecha_inicio <= atencion.fecha <= fecha_fin,
            paciente.historial.atenciones
        )),
        pacientes
    ))

    # Sumamos la cantidad de atenciones de todos los pacientes.
    total_atenciones = reduce(
        lambda acumulado, atenciones: acumulado + len(atenciones),
        atenciones_por_paciente,
        0
    )

    # Conservamos los pacientes que tienen al menos una atención en el periodo.
    pacientes_con_atenciones = list(filter(
        lambda atenciones: len(atenciones) > 0,
        atenciones_por_paciente
    ))

    # Contamos cuántos pacientes diferentes fueron atendidos.
    total_pacientes = len(pacientes_con_atenciones)

    # Devolvemos solo fechas y cantidades; nunca datos clínicos o personales.
    return {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "total_atenciones": total_atenciones,
        "total_pacientes_atendidos": total_pacientes
    }
