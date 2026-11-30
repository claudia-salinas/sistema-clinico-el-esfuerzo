"""Pruebas del guardado y la carga de pacientes en el archivo cifrado (CE-04)."""
from datetime import date

import pytest

import seguridad
from almacenamiento import Almacenamiento
from modelos import Atencion, Paciente


def crear_pacientes():
    ana = Paciente("12345678", "Ana", "Torres Flores", date(1990, 5, 14), "987654321")
    ana.historial.agregar_atencion(
        Atencion("Gripe", "Reposo", "fiebre alta", date(2026, 11, 20)))
    luis = Paciente("23456789", "Luis", "Rojas Vargas", date(1985, 11, 2), "976543210")
    return [ana, luis]


def test_guardar_y_cargar_devuelve_los_mismos_datos(tmp_path):
    almacenamiento = Almacenamiento(str(tmp_path / "pacientes.dat"))
    almacenamiento.guardar(crear_pacientes())
    cargados = almacenamiento.cargar()
    assert len(cargados) == 2
    ana = cargados[0]
    assert ana.obtener_nombre_completo() == "Ana Torres Flores"
    assert ana.coincide_dni("12345678")
    assert ana.fecha_nacimiento == date(1990, 5, 14)
    atencion = ana.historial.atenciones[0]
    assert atencion.diagnostico == "Gripe"
    assert atencion.fecha == date(2026, 11, 20)
    assert "Notas: fiebre alta" in atencion.mostrar()


def test_el_archivo_no_tiene_datos_personales_en_texto_plano(tmp_path):
    ruta = tmp_path / "pacientes.dat"
    Almacenamiento(str(ruta)).guardar(crear_pacientes())
    contenido = ruta.read_text(encoding="ascii")
    for dato in ("12345678", "987654321", "Torres Flores", "Gripe", "Reposo"):
        assert dato not in contenido


def test_cargar_sin_archivo_devuelve_lista_vacia(tmp_path):
    assert Almacenamiento(str(tmp_path / "no_existe.dat")).cargar() == []


def test_cargar_con_clave_incorrecta_lanza_error(tmp_path):
    almacenamiento = Almacenamiento(str(tmp_path / "pacientes.dat"))
    almacenamiento.guardar(crear_pacientes())
    # Se cambia la clave: se borra la guardada y se genera otra
    (tmp_path / "clave.key").unlink()
    seguridad.limpiar_cache()
    with pytest.raises(ValueError):
        almacenamiento.cargar()


def test_cargar_con_archivo_alterado_lanza_error(tmp_path):
    ruta = tmp_path / "pacientes.dat"
    almacenamiento = Almacenamiento(str(ruta))
    almacenamiento.guardar(crear_pacientes())
    ruta.write_text("texto-alterado", encoding="ascii")
    with pytest.raises(ValueError):
        almacenamiento.cargar()
