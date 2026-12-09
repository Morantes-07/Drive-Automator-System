"""Resolución de rutas de recursos y de datos de usuario.

Las rutas no dependen de marcadores del repositorio (``.git``,
``requirements.txt``...). En desarrollo se derivan de la ubicación del propio
paquete; en un ejecutable de PyInstaller se separan dos conceptos:

- **Recursos de solo lectura** (iconos, assets): viajan con el ejecutable y se
  resuelven con ``sys._MEIPASS``.
- **Datos de usuario** (perfiles, tokens, programas): deben ser escribibles y
  persistir entre ejecuciones, así que viven en ``%LOCALAPPDATA%``.

El modo portable permite guardar los datos junto al ejecutable si existe un
archivo marcador, útil para distribuir una carpeta sin instalador.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

#: Raíz del repositorio, calculada desde este archivo (``src/utils/...``).
SOURCE_ROOT = Path(__file__).resolve().parents[2]

#: Nombre de la carpeta de datos dentro de ``LOCALAPPDATA``.
APP_DIRECTORY_NAME = "DriveOrganizer"

#: Archivo que activa el modo portable junto al ejecutable.
PORTABLE_MARKER = "portable.flag"

#: Variable de entorno que sustituye por completo la carpeta de datos.
DATA_DIRECTORY_ENV = "DRIVE_ORGANIZER_DATA_DIR"


def is_frozen() -> bool:
    """Indica si el código se ejecuta desde un binario empaquetado."""
    return bool(getattr(sys, "frozen", False))


def _executable_directory() -> Path:
    """Carpeta donde está el ejecutable en tiempo de ejecución."""
    return Path(sys.executable).resolve().parent


def _local_app_data() -> Path:
    """Carpeta ``LOCALAPPDATA`` del usuario, con respaldo portable."""
    value = os.environ.get("LOCALAPPDATA")
    if value:
        return Path(value)
    return Path.home() / "AppData" / "Local"


def application_directory() -> Path:
    """Carpeta que contiene la aplicación.

    En desarrollo es la raíz del repositorio; empaquetada es la carpeta del
    ejecutable. Se usa para archivos heredados que el usuario coloca junto a
    la aplicación, como las credenciales antiguas.
    """
    if is_frozen():
        return _executable_directory()
    return SOURCE_ROOT


def resource_path(*parts: str) -> Path:
    """Ruta a un recurso de solo lectura incluido con la aplicación.

    Args:
        *parts: Componentes relativos, por ejemplo ``"assets"`` e
            ``"flavicon_esumer.ico"``.

    Returns:
        Ruta dentro de ``sys._MEIPASS`` si está empaquetada, o dentro de la
        raíz del repositorio si se ejecuta desde el código fuente.
    """
    if is_frozen():
        base = Path(getattr(sys, "_MEIPASS", SOURCE_ROOT))
    else:
        base = SOURCE_ROOT
    return base.joinpath(*parts)


def user_data_directory() -> Path:
    """Carpeta escribible con perfiles, tokens y programas.

    Orden de resolución:

    1. ``DRIVE_ORGANIZER_DATA_DIR`` si está definida.
    2. ``data/`` en la raíz del repositorio cuando se ejecuta en desarrollo.
    3. ``data/`` junto al ejecutable si existe ``portable.flag``.
    4. ``%LOCALAPPDATA%\\DriveOrganizer`` en una instalación normal.
    """
    override = os.environ.get(DATA_DIRECTORY_ENV)
    if override:
        return Path(override).expanduser()

    if not is_frozen():
        return SOURCE_ROOT / "data"

    executable_dir = _executable_directory()
    if (executable_dir / PORTABLE_MARKER).is_file():
        return executable_dir / "data"
    return _local_app_data() / APP_DIRECTORY_NAME
