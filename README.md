# Sistema Clínico El Esfuerzo

Software multiparadigma en Python para el registro de historiales clínicos del Hospital Distrital El Esfuerzo.

## Requisitos

- Python 3.10 o superior (se usa match/case)
- Biblioteca cryptography (cifrado de datos) y pytest (pruebas), con las versiones fijas de requirements.txt

## Instalación

```
git clone https://github.com/claudia-salinas/sistema-clinico-el-esfuerzo.git
cd sistema-clinico-el-esfuerzo
pip install -r requirements.txt
```

## Ejecución

```
python main.py
```

Al iniciar se elige un usuario. Cada rol ve solo sus opciones:

| Usuario | Rol | Puede |
|---|---|---|
| Marta Pérez, Raúl Quispe | Médico | Buscar pacientes, ver el historial completo, agregar atenciones y generar el reporte de atenciones por periodo |
| Juan López | Administrativo | Registrar y buscar pacientes y generar el reporte de atenciones por periodo; en el historial no ve diagnósticos |

El reporte (RF-06) pide una fecha de inicio y una fecha de fin, y muestra solo cantidades: total de atenciones y de pacientes atendidos. Nunca muestra datos clínicos.

## Seguridad

- El DNI, el teléfono y los datos clínicos (diagnóstico, tratamiento y notas) se mantienen cifrados con Fernet (RNF-01).
- Los pacientes y sus atenciones se guardan en `datos/pacientes.dat` con todo su contenido cifrado, y se cargan al iniciar el programa (CE-04).
- La bitácora (RF-05) registra quién hizo qué y cuándo, con el DNI enmascarado, y se guarda cifrada en `datos/bitacora.log`.
- Los nombres, los apellidos y la fecha de nacimiento no se cifran en memoria, porque la búsqueda por apellido los necesita.
- La clave se guarda en `datos/clave.key`. Esa carpeta no se sube al repositorio (está en el .gitignore). Si se pierde la clave, los datos cifrados con ella no se pueden recuperar.

## Pruebas

```
python -m pytest pruebas
python prueba_viabilidad.py
```

## Archivos

| Archivo | Contenido |
|---|---|
| main.py | Menú principal e inicio de sesión |
| modelos.py | Clases Paciente, HistorialClinico y Atencion |
| sistema.py | Clase SistemaClinico (registro y búsquedas) |
| usuarios.py | Roles de usuario: Usuario, Medico y Administrativo (RF-04) |
| bitacora.py | Bitácora de acciones (RF-05) |
| seguridad.py | Cifrado y enmascarado de DNI (RNF-01) |
| datos_prueba.py | Pacientes ficticios para las pruebas |
| prueba_viabilidad.py | Medición del tiempo de búsqueda (CE-02) |
| almacenamiento.py | Guardado y carga de los pacientes en un archivo cifrado (CE-04) |
| reportes.py | Reporte de atenciones por periodo (RF-06) |
| pruebas/ | Pruebas automáticas con pytest |
| requirements.txt | Bibliotecas necesarias, con versiones fijas |
