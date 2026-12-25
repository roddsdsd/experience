"""La pizarra vista desde el navegador: qué puede hacer cada rol."""

import asyncio
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from experience.app import crear_app
from experience.repositorio import RepositorioMemoria

CLAVE = "clave-del-autor-para-pruebas-0123456789"
AHORA = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def repo():
    return RepositorioMemoria()


def cliente(repo, clave=CLAVE):
    app = crear_app(repo_de=lambda _: repo, clave_de=lambda _: clave, ahora=lambda: AHORA)
    # La cookie de sesión lleva Secure, así que el cliente tiene que hablar HTTPS.
    return TestClient(app, base_url="https://testserver", follow_redirects=False)


@pytest.fixture
def lector(repo):
    return cliente(repo)


@pytest.fixture
def autor(repo):
    c = cliente(repo)
    assert c.post("/entrar", data={"clave": CLAVE}).status_code == 303
    return c


def crear(autor, titulo="Hola", categoria="Ideas", cuerpo="**hola**", publicada=True):
    datos = {"titulo": titulo, "categoria": categoria, "cuerpo_md": cuerpo}
    if publicada:
        datos["publicada"] = "si"
    r = autor.post("/admin/notas", data=datos)
    assert r.status_code == 303, r.text
    return r


# Entrar y salir


def test_la_clave_correcta_abre_la_sesion_del_autor(repo):
    r = cliente(repo).post("/entrar", data={"clave": CLAVE})
    assert r.status_code == 303
    assert r.headers["location"] == "/"
    cookie = r.headers["set-cookie"]
    for atributo in ["sesion=", "HttpOnly", "Secure", "SameSite=strict", "Path=/"]:
        assert atributo.lower() in cookie.lower()


def test_la_clave_incorrecta_no_abre_sesion(repo):
    r = cliente(repo).post("/entrar", data={"clave": "no-es-la-clave"})
    assert r.status_code == 401
    assert "set-cookie" not in r.headers
    assert "La clave no es correcta." in r.text


def test_sin_clave_configurada_el_panel_esta_cerrado(repo):
    r = cliente(repo, clave=None).post("/entrar", data={"clave": ""})
    assert r.status_code == 401
    assert "CLAVE_AUTOR" in r.text


def test_salir_cierra_la_sesion(autor):
    r = autor.post("/salir")
    assert r.status_code == 303
    assert autor.get("/admin/notas/nueva").status_code == 303


# Lo que puede hacer cada rol


def test_el_lector_no_puede_crear_editar_ni_borrar(repo, autor, lector):
    crear(autor)
    nota_id = 1
    assert lector.post("/admin/notas", data={"titulo": "x", "cuerpo_md": "x"}).status_code == 403
    assert lector.post(f"/admin/notas/{nota_id}", data={"titulo": "x", "cuerpo_md": "x"}).status_code == 403
    assert lector.post(f"/admin/notas/{nota_id}/borrar").status_code == 403
    assert [n.titulo for n in asyncio.run(repo.listar())] == ["Hola"]


def test_el_lector_que_abre_el_panel_va_a_entrar(lector):
    r = lector.get("/admin/notas/nueva")
    assert r.status_code == 303
    assert r.headers["location"] == "/entrar"


def test_el_lector_no_ve_controles_del_autor(autor, lector):
    crear(autor)
    pagina = lector.get("/").text
    assert "Nueva nota" not in pagina
    assert "/admin/" not in pagina
    assert "Entrar como autor" in pagina


def test_el_autor_ve_sus_controles_y_la_pagina_no_se_guarda_en_cache(autor):
    crear(autor)
    r = autor.get("/")
    assert "Nueva nota" in r.text
    assert "/admin/notas/1/editar" in r.text
    assert "/admin/notas/1/borrar" in r.text
    assert r.headers["cache-control"] == "private, no-store"


# La pizarra


def test_la_pizarra_vacia_lo_dice(lector):
    r = lector.get("/")
    assert r.status_code == 200
    assert "Todavía no hay notas publicadas." in r.text


def test_la_pizarra_agrupa_las_notas_por_categoria(autor, lector):
    crear(autor, "Lisboa", "Viajes")
    crear(autor, "Una idea", "Ideas")
    pagina = lector.get("/").text
    assert pagina.index(">Ideas<") < pagina.index(">Viajes<")
    assert pagina.index("Una idea") < pagina.index("Lisboa")


def test_cada_nota_trae_su_modal_con_el_markdown_convertido(autor, lector):
    crear(autor, cuerpo="**hola** <script>x</script>")
    pagina = lector.get("/").text
    assert 'href="/notas/1"' in pagina
    assert 'data-modal="modal-1"' in pagina
    assert '<dialog id="modal-1"' in pagina
    assert "<strong>hola</strong>" in pagina
    assert "<script>x" not in pagina


def test_las_notas_ocultas_solo_las_ve_el_autor(autor, lector):
    crear(autor, "Secreta", publicada=False)
    assert "Secreta" not in lector.get("/").text
    assert lector.get("/notas/1").status_code == 404
    assert "Secreta" in autor.get("/").text
    assert autor.get("/notas/1").status_code == 200


def test_la_pagina_de_la_nota_funciona_sin_javascript(autor, lector):
    crear(autor, "Hola", cuerpo="# Dentro")
    r = lector.get("/notas/1")
    assert r.status_code == 200
    assert "<h2>Dentro</h2>" in r.text
    assert lector.get("/notas/99").status_code == 404


# Escribir


def test_el_autor_edita_una_nota(autor, lector):
    crear(autor)
    formulario = autor.get("/admin/notas/1/editar")
    assert formulario.status_code == 200
    assert "**hola**" in formulario.text
    r = autor.post("/admin/notas/1", data={"titulo": "Cambiada", "categoria": "Otra", "cuerpo_md": "y", "publicada": "si"})
    assert r.status_code == 303
    pagina = lector.get("/").text
    assert "Cambiada" in pagina and ">Otra<" in pagina


def test_el_autor_borra_una_nota(autor, lector):
    crear(autor)
    assert autor.post("/admin/notas/1/borrar").status_code == 303
    assert "Hola" not in lector.get("/").text


def test_un_formulario_invalido_muestra_el_error_y_conserva_lo_escrito(autor):
    r = autor.post("/admin/notas", data={"titulo": " ", "categoria": "Ideas", "cuerpo_md": "lo que llevaba"})
    assert r.status_code == 422
    assert "Escribe un título." in r.text
    assert "lo que llevaba" in r.text


def test_editar_una_nota_que_no_existe_da_404(autor):
    assert autor.get("/admin/notas/9/editar").status_code == 404
    assert autor.post("/admin/notas/9", data={"titulo": "x", "cuerpo_md": "x"}).status_code == 404


def test_el_formulario_sugiere_las_categorias_que_ya_existen(autor):
    crear(autor, categoria="Viajes")
    assert '<option value="Viajes">' in autor.get("/admin/notas/nueva").text
