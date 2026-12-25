from datetime import datetime, timedelta, timezone

from experience.sesion import Rol, clave_correcta, firmar_sesion, rol_de

CLAVE = "una-clave-larga-de-prueba-0123456789abcdef"
AHORA = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)


def test_sin_cookie_es_lector():
    assert rol_de(None, CLAVE, AHORA) is Rol.LECTOR


def test_cookie_firmada_y_vigente_es_autor():
    cookie = firmar_sesion(CLAVE, AHORA + timedelta(days=1))
    assert rol_de(cookie, CLAVE, AHORA) is Rol.AUTOR


def test_cookie_caducada_es_lector():
    cookie = firmar_sesion(CLAVE, AHORA - timedelta(seconds=1))
    assert rol_de(cookie, CLAVE, AHORA) is Rol.LECTOR


def test_cookie_firmada_con_otra_clave_es_lector():
    cookie = firmar_sesion("otra-clave-larga-de-prueba-0123456789abcd", AHORA + timedelta(days=1))
    assert rol_de(cookie, CLAVE, AHORA) is Rol.LECTOR


def test_cookie_manipulada_es_lector():
    cookie = firmar_sesion(CLAVE, AHORA + timedelta(days=1))
    caduca, firma = cookie.split(".")
    alargada = f"{int(caduca) + 999999}.{firma}"
    assert rol_de(alargada, CLAVE, AHORA) is Rol.LECTOR


def test_cookie_mal_formada_es_lector():
    for basura in ["", "abc", "1.2.3", "x.y", ".", "9" * 400]:
        assert rol_de(basura, CLAVE, AHORA) is Rol.LECTOR


def test_sin_clave_configurada_nadie_es_autor():
    cookie = firmar_sesion(CLAVE, AHORA + timedelta(days=1))
    assert rol_de(cookie, None, AHORA) is Rol.LECTOR


def test_clave_corta_no_habilita_al_autor():
    corta = "corta"
    assert not clave_correcta(corta, corta)
    assert rol_de(firmar_sesion(corta, AHORA + timedelta(days=1)), corta, AHORA) is Rol.LECTOR


def test_clave_correcta_compara_el_intento():
    assert clave_correcta(CLAVE, CLAVE)
    assert not clave_correcta(CLAVE + "x", CLAVE)
    assert not clave_correcta("", CLAVE)
    assert not clave_correcta(CLAVE, None)
