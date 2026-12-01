import pytest
from database import encriptar_contrasena, verificar_contrasena


def _a_texto(hash_generado):
    """bcrypt puede devolver bytes o str según la implementación."""
    return hash_generado.decode() if isinstance(hash_generado, bytes) else hash_generado


def test_encriptar_contrasena_genera_hash_bcrypt_valido():
    hash_generado = _a_texto(encriptar_contrasena("MiClave123"))
    assert hash_generado != "MiClave123"
    assert hash_generado.startswith(("$2a$", "$2b$", "$2y$"))


def test_verificar_contrasena_correcta_e_incorrecta():
    hash_generado = encriptar_contrasena("MiClave123")
    assert verificar_contrasena("MiClave123", hash_generado) is True
    assert verificar_contrasena("ClaveEquivocada", hash_generado) is False


def test_mismo_password_genera_hashes_distintos():
    """bcrypt usa salt aleatorio: dos hashes de la misma clave no deben coincidir."""
    hash_1 = _a_texto(encriptar_contrasena("MiClave123"))
    hash_2 = _a_texto(encriptar_contrasena("MiClave123"))
    assert hash_1 != hash_2


def test_ambos_hashes_del_mismo_password_son_verificables():
    hash_1 = encriptar_contrasena("MiClave123")
    hash_2 = encriptar_contrasena("MiClave123")
    assert verificar_contrasena("MiClave123", hash_1) is True
    assert verificar_contrasena("MiClave123", hash_2) is True


def test_verificar_distingue_mayusculas_y_minusculas():
    hash_generado = encriptar_contrasena("MiClave123")
    assert verificar_contrasena("miclave123", hash_generado) is False


@pytest.mark.parametrize("clave", [
    "ñandú_2024!",
    "contraseña con espacios",
    "🔒clave🔑",
    "a" * 50,
])
def test_funciona_con_caracteres_especiales_y_claves_largas(clave):
    hash_generado = encriptar_contrasena(clave)
    assert verificar_contrasena(clave, hash_generado) is True


def test_verificar_con_clave_vacia_es_falso():
    hash_generado = encriptar_contrasena("MiClave123")
    assert verificar_contrasena("", hash_generado) is False
