"""Guardado y carga de los pacientes en un archivo cifrado (CE-04).

Los pacientes y sus atenciones se guardan en datos/pacientes.dat. Todo el
contenido del archivo se cifra con seguridad.py, así que al abrirlo no se
puede leer ningún dato personal ni clínico. La carpeta datos/ no se sube
al repositorio (está en el .gitignore).
"""
import json
import os

import seguridad
from modelos import Paciente


class Almacenamiento:

    def __init__(self, ruta=None):
        # Si no se indica una ruta, se guarda en la carpeta datos
        self.__ruta = ruta if ruta else seguridad.ruta_en_datos("pacientes.dat")

    @property
    def ruta(self):
        return self.__ruta

    def existe(self):
        """Indica si ya hay un archivo de pacientes guardado."""
        return os.path.exists(self.__ruta)

    def guardar(self, pacientes):
        """Guarda la lista de pacientes (con sus atenciones) en el archivo cifrado."""
        datos = {"pacientes": list(map(lambda p: p.a_diccionario(), pacientes))}
        contenido = seguridad.cifrar(json.dumps(datos, ensure_ascii=False))
        # Primero se escribe un archivo temporal, para no dejar el archivo
        # a medias si el programa se cierra mientras guarda.
        temporal = self.__ruta + ".tmp"
        with open(temporal, "w", encoding="ascii") as archivo:
            archivo.write(contenido)
        os.replace(temporal, self.__ruta)

    def cargar(self):
        """Devuelve la lista de pacientes guardada, o una lista vacía si no hay archivo.

        Lanza ValueError si el archivo no se puede leer (clave incorrecta o
        archivo alterado).
        """
        if not self.existe():
            return []
        with open(self.__ruta, "r", encoding="ascii") as archivo:
            contenido = archivo.read().strip()
        try:
            datos = json.loads(seguridad.descifrar(contenido))
            return list(map(Paciente.desde_diccionario, datos["pacientes"]))
        except (KeyError, TypeError) as error:
            raise ValueError(f"El archivo de pacientes tiene un formato incorrecto: {error}")
