"""Quién es quién: un único autor, identificado por una clave secreta, y lectores."""

import hashlib
import hmac
from datetime import datetime
from enum import Enum

# Con menos caracteres la clave se puede adivinar probando; por debajo de este
# mínimo el panel queda cerrado y todo visitante es lector.
LONGITUD_MINIMA_CLAVE = 32


class Rol(Enum):
    AUTOR = "autor"
    LECTOR = "lector"


def _clave_utilizable(clave: str | None) -> bool:
    return clave is not None and len(clave) >= LONGITUD_MINIMA_CLAVE


def clave_correcta(intento: str, clave: str | None) -> bool:
    if not _clave_utilizable(clave):
        return False
    return hmac.compare_digest(intento.encode(), clave.encode())


def _firma(clave: str, caduca: int) -> str:
    return hmac.new(clave.encode(), f"sesion:{caduca}".encode(), hashlib.sha256).hexdigest()


def firmar_sesion(clave: str, caduca_en: datetime) -> str:
    """Valor de la cookie de sesión: la fecha de caducidad y su firma con la clave.

    Cambiar la clave invalida todas las sesiones abiertas.
    """
    caduca = int(caduca_en.timestamp())
    return f"{caduca}.{_firma(clave, caduca)}"


def rol_de(cookie: str | None, clave: str | None, ahora: datetime) -> Rol:
    if not cookie or not _clave_utilizable(clave):
        return Rol.LECTOR
    caduca_txt, _, firma = cookie.partition(".")
    if not caduca_txt.isdigit() or len(caduca_txt) > 12:
        return Rol.LECTOR
    caduca = int(caduca_txt)
    if not hmac.compare_digest(firma, _firma(clave, caduca)):
        return Rol.LECTOR
    return Rol.AUTOR if caduca > ahora.timestamp() else Rol.LECTOR
