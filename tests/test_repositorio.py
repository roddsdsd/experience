import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from d1_falsa import D1Falsa
from experience.notas import leer_formulario
from experience.repositorio import RepositorioD1, RepositorioMemoria

AHORA = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(params=["memoria", "d1"])
def repo(request):
    return RepositorioMemoria() if request.param == "memoria" else RepositorioD1(D1Falsa())


def borrador(titulo="Hola", categoria="Ideas", cuerpo="*x*", publicada=True):
    campos = {"titulo": titulo, "categoria": categoria, "cuerpo_md": cuerpo}
    if publicada:
        campos["publicada"] = "si"
    return leer_formulario(campos)


def correr(corrutina):
    return asyncio.run(corrutina)


def test_crear_y_obtener(repo):
    creada = correr(repo.crear(borrador(), AHORA))
    obtenida = correr(repo.obtener(creada.id))
    assert obtenida == creada
    assert obtenida.titulo == "Hola"
    assert obtenida.cuerpo_html == "<p><em>x</em></p>\n"
    assert obtenida.publicada is True
    assert obtenida.creada_en == AHORA


def test_listar_de_la_mas_reciente_a_la_mas_antigua(repo):
    vieja = correr(repo.crear(borrador("vieja"), AHORA))
    nueva = correr(repo.crear(borrador("nueva"), AHORA + timedelta(minutes=1)))
    assert [n.id for n in correr(repo.listar())] == [nueva.id, vieja.id]


def test_actualizar_cambia_el_contenido_y_conserva_la_creacion(repo):
    creada = correr(repo.crear(borrador(), AHORA))
    luego = AHORA + timedelta(hours=1)
    cambiada = correr(repo.actualizar(creada.id, borrador("Otro", "", "y", False), luego))
    assert (cambiada.titulo, cambiada.categoria, cambiada.publicada) == ("Otro", "", False)
    assert cambiada.creada_en == AHORA
    assert cambiada.actualizada_en == luego
    assert correr(repo.obtener(creada.id)) == cambiada


def test_actualizar_una_nota_que_no_existe_devuelve_none(repo):
    assert correr(repo.actualizar(999, borrador(), AHORA)) is None


def test_borrar_es_idempotente(repo):
    creada = correr(repo.crear(borrador(), AHORA))
    correr(repo.borrar(creada.id))
    correr(repo.borrar(creada.id))
    assert correr(repo.obtener(creada.id)) is None
    assert correr(repo.listar()) == []
