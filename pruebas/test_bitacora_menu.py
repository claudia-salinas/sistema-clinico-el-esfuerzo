"""Prueba de CE-03: cada acción del menú queda registrada en la bitácora.
 
Se simulan las respuestas que escribiría la persona en el teclado.
"""
import main
from bitacora import Bitacora
from sistema import SistemaClinico
from usuarios import Administrativo, Medico
 
 
def escribir(monkeypatch, respuestas):
    """Simula lo que la persona escribe cuando el programa usa input()."""
    pendientes = iter(respuestas)
    monkeypatch.setattr("builtins.input", lambda mensaje="": next(pendientes))
 
 
def test_cada_accion_del_menu_queda_en_la_bitacora(tmp_path, monkeypatch):
    sistema = SistemaClinico()
    bitacora = Bitacora(str(tmp_path / "bitacora.log"))
    administrativo = Administrativo("jlopez", "Juan López")
    medico = Medico("mperez", "Marta Pérez")
 
    escribir(monkeypatch,
             ["12345678", "Ana", "Torres Flores", "14/05/1990", "987654321"])
    main.registrar_paciente(sistema, administrativo, bitacora)
 
    escribir(monkeypatch, ["12345678"])
    main.buscar_por_dni(sistema, medico, bitacora)
 
    escribir(monkeypatch, ["12345678", "Gripe fuerte", "Reposo", "", ""])
    main.agregar_atencion(sistema, medico, bitacora)
 
    escribir(monkeypatch, ["12345678"])
    main.ver_historial(sistema, medico, bitacora)
 
    acciones = [(e["usuario"], e["accion"]) for e in bitacora.leer()]
    assert acciones == [
        ("jlopez", "REGISTRAR_PACIENTE"),
        ("mperez", "BUSCAR_PACIENTE"),
        ("mperez", "AGREGAR_ATENCION"),
        ("mperez", "VER_HISTORIAL"),
    ]
 
 
def test_la_bitacora_no_guarda_diagnosticos_ni_dni_completo(tmp_path, monkeypatch):
    sistema = SistemaClinico()
    bitacora = Bitacora(str(tmp_path / "bitacora.log"))
    administrativo = Administrativo("jlopez", "Juan López")
    medico = Medico("mperez", "Marta Pérez")
 
    escribir(monkeypatch,
             ["12345678", "Ana", "Torres Flores", "14/05/1990", "987654321"])
    main.registrar_paciente(sistema, administrativo, bitacora)
    escribir(monkeypatch, ["12345678", "Gripe fuerte", "Reposo", "", ""])
    main.agregar_atencion(sistema, medico, bitacora)
 
    texto = str(bitacora.leer())
    assert "Gripe fuerte" not in texto
    assert "Reposo" not in texto
    assert "12345678" not in texto
 
 
def test_un_registro_rechazado_tambien_queda_en_la_bitacora(tmp_path, monkeypatch):
    sistema = SistemaClinico()
    bitacora = Bitacora(str(tmp_path / "bitacora.log"))
    administrativo = Administrativo("jlopez", "Juan López")
 
    escribir(monkeypatch,
             ["123", "Ana", "Torres Flores", "14/05/1990", "987654321"])
    main.registrar_paciente(sistema, administrativo, bitacora)
 
    entradas = bitacora.leer()
    assert len(entradas) == 1
    assert entradas[0]["accion"] == "REGISTRAR_PACIENTE"
    assert "rechazado" in entradas[0]["detalle"]
    assert sistema.total_pacientes == 0
 
