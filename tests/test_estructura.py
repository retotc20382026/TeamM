import importlib

import pytest


@pytest.mark.parametrize("nombre", ["modulo_1", "modulo_2", "modulo_3", "modulo_4"])
def test_modulo_importa(nombre):
    importlib.import_module(f"app.modulos.{nombre}")