"""Pruebas de los requerimientos RF-01 (registrar), RF-02 (buscar) y
RF-03 (atenciones y documentos adjuntos)."""
from datetime import date

import pytest

from modelos import Paciente, leer_fecha
from sistema import SistemaClinico

NACIMIENTO = date(1990, 5, 14)


def crear_sistema():
    """Sistema con dos pacientes de ejemplo."""
    sistema = SistemaClinico()
    sistema.registrar_paciente(
        "12345678", "Ana", "Torres Flores", NACIMIENTO, "987654321")
    sistema.registrar_paciente(
        "23456789", "Luis", "Rojas Vargas", NACIMIENTO, "976543210")
    return sistema


# ----------------------------------------------------------------------
# RF-01: registrar pacientes
# ----------------------------------------------------------------------
def test_registrar_paciente_valido_crea_su_historial_vacio():
    sistema = SistemaClinico()
    paciente = sistema.registrar_paciente(
        "12345678", "Ana", "Torres Flores", NACIMIENTO, "987654321")
    assert sistema.total_pacientes == 1
    assert paciente.historial.cantidad() == 0


def test_dni_de_3_digitos_da_error():
    with pytest.raises(ValueError, match="DNI"):
        Paciente("123", "Ana", "Torres", NACIMIENTO, "987654321")


def test_dni_con_letras_da_error():
    with pytest.raises(ValueError, match="DNI"):
        Paciente("1234abcd", "Ana", "Torres", NACIMIENTO, "987654321")


def test_telefono_de_5_digitos_da_error():
    with pytest.raises(ValueError, match="teléfono"):
        Paciente("12345678", "Ana", "Torres", NACIMIENTO, "98765")


def test_nombre_vacio_da_error():
    with pytest.raises(ValueError, match="obligatorios"):
        Paciente("12345678", "", "Torres", NACIMIENTO, "987654321")


def test_apellido_vacio_da_error():
    with pytest.raises(ValueError, match="obligatorios"):
        Paciente("12345678", "Ana", "   ", NACIMIENTO, "987654321")


def test_fecha_futura_da_error():
    with pytest.raises(ValueError, match="futura"):
        leer_fecha("01/01/2099")


def test_fecha_con_formato_incorrecto_da_error():
    with pytest.raises(ValueError, match="formato"):
        leer_fecha("2099")


def test_fecha_valida_se_convierte_a_date():
    assert leer_fecha("14/05/1990") == date(1990, 5, 14)


def test_registrar_el_mismo_dni_dos_veces_da_error():
    sistema = crear_sistema()
    with pytest.raises(ValueError, match="Ya existe"):
        sistema.registrar_paciente(
            "12345678", "Otra", "Persona", NACIMIENTO, "911111111")
    assert sistema.total_pacientes == 2


# ----------------------------------------------------------------------
# RF-02: buscar pacientes
# ----------------------------------------------------------------------
def test_buscar_por_dni_encuentra_al_paciente():
    sistema = crear_sistema()
    paciente = sistema.buscar_por_dni("12345678")
    assert paciente is not None
    assert paciente.obtener_nombre_completo() == "Ana Torres Flores"


def test_buscar_un_dni_que_no_existe_devuelve_none():
    sistema = crear_sistema()
    assert sistema.buscar_por_dni("99999999") is None


def test_buscar_por_apellido_encuentra_al_paciente():
    sistema = crear_sistema()
    encontrados = sistema.buscar_por_apellido("rojas")
    assert len(encontrados) == 1
    assert encontrados[0].obtener_nombre_completo() == "Luis Rojas Vargas"


def test_buscar_por_apellido_no_distingue_mayusculas():
    sistema = crear_sistema()
    assert len(sistema.buscar_por_apellido("TORRES")) == 1


def test_buscar_un_apellido_que_no_existe_devuelve_lista_vacia():
    sistema = crear_sistema()
    assert sistema.buscar_por_apellido("zzz") == []


def test_buscar_por_apellido_de_1_letra_da_error():
    sistema = crear_sistema()
    with pytest.raises(ValueError, match="2 letras"):
        sistema.buscar_por_apellido("r")


# ----------------------------------------------------------------------
# RF-03: atenciones y documentos adjuntos
# ----------------------------------------------------------------------
def test_agregar_atencion_la_guarda_en_el_historial():
    sistema = crear_sistema()
    sistema.agregar_atencion("12345678", "Gripe", "Reposo")
    historial = sistema.buscar_por_dni("12345678").historial
    assert historial.cantidad() == 1
    assert historial.atenciones[0].diagnostico == "Gripe"


def test_agregar_atencion_respeta_la_fecha_indicada():
    sistema = crear_sistema()
    sistema.agregar_atencion(
        "12345678", "Gripe", "Reposo", fecha=date(2026, 11, 10))
    atencion = sistema.buscar_por_dni("12345678").historial.atenciones[0]
    assert atencion.fecha == date(2026, 11, 10)


def test_atencion_sin_diagnostico_da_error():
    sistema = crear_sistema()
    with pytest.raises(ValueError, match="obligatorios"):
        sistema.agregar_atencion("12345678", "", "Reposo")


def test_atencion_sin_tratamiento_da_error():
    sistema = crear_sistema()
    with pytest.raises(ValueError, match="obligatorios"):
        sistema.agregar_atencion("12345678", "Gripe", "")


def test_atencion_a_un_dni_que_no_existe_da_error():
    sistema = crear_sistema()
    with pytest.raises(ValueError, match="No existe"):
        sistema.agregar_atencion("99999999", "Gripe", "Reposo")


def test_atencion_con_documento_adjunto_lo_guarda():
    sistema = crear_sistema()
    sistema.agregar_atencion(
        "12345678", "Gripe", "Reposo", documento="receta1.pdf")
    atencion = sistema.buscar_por_dni("12345678").historial.atenciones[0]
    assert atencion.documentos == ["receta1.pdf"]


def test_atencion_sin_documento_tiene_lista_de_documentos_vacia():
    sistema = crear_sistema()
    sistema.agregar_atencion("12345678", "Gripe", "Reposo")
    atencion = sistema.buscar_por_dni("12345678").historial.atenciones[0]
    assert atencion.documentos == []


def test_varias_atenciones_se_guardan_en_orden():
    sistema = crear_sistema()
    sistema.agregar_atencion("12345678", "Gripe", "Reposo")
    sistema.agregar_atencion("12345678", "Tos", "Jarabe")
    atenciones = sistema.buscar_por_dni("12345678").historial.atenciones
    assert [a.diagnostico for a in atenciones] == ["Gripe", "Tos"]
