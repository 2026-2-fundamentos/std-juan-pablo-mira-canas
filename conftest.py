"""Permite correr las pruebas de todas las actividades juntas (p. ej. desde VS Code).

Todas las actividades guardan su código en un paquete llamado `src`. Si varias
actividades se prueban en la misma sesión de pytest, Python reutiliza el `src`
importado por la primera, y las demás terminan ejecutando código ajeno. Antes de
cada prueba se descarta ese `src` cacheado para que cada actividad importe el suyo.
"""

import importlib
import sys

import pytest


@pytest.fixture(autouse=True)
def forget_cached_src_package():
    for name in list(sys.modules):
        if name == "src" or name.startswith("src."):
            del sys.modules[name]
    importlib.invalidate_caches()
    yield
