"""Pruebas del reporte de atenciones por periodo (RF-06)."""
from datetime import date

import pytest

from reportes import generar_reporte_atenciones
from sistema import SistemaClinico
from usuarios import Administrativo, Medico, Usuario

NACIMIENTO = date(1990, 5, 14)
CLAVES_ESPERADAS = {"fecha_inicio", "fecha_fin", "total_atenciones",
                    "total_pacientes_atendidos"}


def crear_sistema():
    """Sistema con dos pacientes y tres atenciones en fechas distintas."""
    sistema = SistemaClinico()
    sistema.registrar_paciente(
        "12345678", "Ana", "Torres Flores", NACIMIENTO, "987654321")
    sistema.registrar_paciente(
        "23456789", "Luis", "Rojas Vargas", NACIMIENTO, "976543210")
    sistema.agregar_atencion("12345678", "Gripe", "Reposo",
                             fecha=date(2026, 3, 10))
    sistema.agregar_atencion("12345678", "Tos", "Jarabe",
                             fecha=date(2026, 3, 20))
    sistema.agregar_atencion("23456789", "Fiebre", "Paracetamol",
                             fecha=date(2026, 4, 5))
    return sistema


def test_el_reporte_cuenta_atenciones_y_pacientes_del_periodo():
    reporte = generar_reporte_atenciones(
        crear_sistema(), date(2026, 3, 1), date(2026, 4, 30))
    assert reporte["total_atenciones"] == 3
    assert reporte["total_pacientes_atendidos"] == 2


def test_el_reporte_deja_fuera_las_atenciones_de_otras_fechas():
    reporte = generar_reporte_atenciones(
        crear_sistema(), date(2026, 3, 1), date(2026, 3, 31))
    assert reporte["total_atenciones"] == 2
    assert reporte["total_pacientes_atendidos"] == 1


def test_el_reporte_incluye_las_fechas_de_inicio_y_fin():
    # Un periodo de un solo día debe incluir las atenciones de ese día
    reporte = generar_reporte_atenciones(
        crear_sistema(), date(2026, 3, 10), date(2026, 3, 10))
    assert reporte["total_atenciones"] == 1


def test_un_periodo_sin_atenciones_da_ceros():
    reporte = generar_reporte_atenciones(
        crear_sistema(), date(2025, 1, 1), date(2025, 12, 31))
    assert reporte["total_atenciones"] == 0
    assert reporte["total_pacientes_atendidos"] == 0


def test_un_sistema_sin_pacientes_da_ceros():
    reporte = generar_reporte_atenciones(
        SistemaClinico(), date(2026, 1, 1), date(2026, 12, 31))
    assert reporte["total_atenciones"] == 0
    assert reporte["total_pacientes_atendidos"] == 0


def test_fecha_de_inicio_mayor_que_la_final_da_error():
    with pytest.raises(ValueError, match="fecha"):
        generar_reporte_atenciones(
            crear_sistema(), date(2026, 5, 1), date(2026, 1, 1))


def test_el_reporte_solo_trae_fechas_y_cantidades():
    reporte = generar_reporte_atenciones(
        crear_sistema(), date(2026, 3, 1), date(2026, 4, 30))
    assert set(reporte.keys()) == CLAVES_ESPERADAS
    texto = str(reporte)
    for dato in ("Gripe", "Reposo", "Torres", "12345678"):
        assert dato not in texto


def test_medico_y_administrativo_pueden_generar_el_reporte():
    sistema = crear_sistema()
    for usuario in (Medico("mperez", "Marta Pérez"),
                    Administrativo("jlopez", "Juan López")):
        reporte = usuario.generar_reporte(
            sistema, date(2026, 3, 1), date(2026, 4, 30))
        assert reporte["total_atenciones"] == 3


def test_un_usuario_sin_permiso_no_puede_generar_el_reporte():
    # La clase base no tiene ningún permiso
    usuario = Usuario("invitado", "Invitado Prueba")
    with pytest.raises(PermissionError):
        usuario.generar_reporte(
            crear_sistema(), date(2026, 3, 1), date(2026, 4, 30))