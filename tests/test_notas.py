from datetime import datetime, timezone

from experience.notas import (
    SIN_CATEGORIA,
    Borrador,
    Nota,
    a_html,
    agrupar,
    extracto,
    leer_formulario,
)
from experience.sesion import Rol

AHORA = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)


def nota(id, titulo, categoria="", publicada=True):
    return Nota(
        id=id,
        titulo=titulo,
        categoria=categoria,
        cuerpo_md="",
        cuerpo_html="",
        publicada=publicada,
        creada_en=AHORA,
        actualizada_en=AHORA,
    )


def test_formulario_valido_da_un_borrador_con_html():
    resultado = leer_formulario(
        {"titulo": "  Hola  ", "categoria": " Ideas ", "cuerpo_md": "**fuerte**", "publicada": "si"}
    )
    assert resultado == Borrador(
        titulo="Hola",
        categoria="Ideas",
        cuerpo_md="**fuerte**",
        cuerpo_html="<p><strong>fuerte</strong></p>\n",
        publicada=True,
    )


def test_sin_casilla_de_publicar_queda_oculta():
    resultado = leer_formulario({"titulo": "Hola", "cuerpo_md": "x"})
    assert isinstance(resultado, Borrador)
    assert resultado.publicada is False
    assert resultado.categoria == ""


def test_titulo_vacio_es_un_error():
    errores = leer_formulario({"titulo": "   ", "cuerpo_md": "x"})
    assert errores == ["Escribe un título."]


def test_textos_demasiado_largos_son_errores():
    errores = leer_formulario(
        {"titulo": "t" * 121, "categoria": "c" * 41, "cuerpo_md": "m" * 20001}
    )
    assert errores == [
        "El título admite hasta 120 caracteres.",
        "La categoría admite hasta 40 caracteres.",
        "La nota admite hasta 20000 caracteres.",
    ]


def test_el_html_crudo_se_escapa():
    html = a_html('<script>alert(1)</script>\n\n<img src=x onerror="alert(1)">')
    assert "<script>" not in html
    assert "<img" not in html
    assert "&lt;script&gt;" in html


def test_los_enlaces_javascript_no_se_convierten():
    html = a_html("[pulsa](javascript:alert(1))")
    assert "href" not in html


def test_markdown_comun_se_convierte():
    html = a_html("# Título\n\n- uno\n- dos\n\n> cita\n\n[enlace](https://ejemplo.org)")
    assert "<h2>Título</h2>" in html
    assert "<li>uno</li>" in html
    assert "<blockquote>" in html
    assert '<a href="https://ejemplo.org">enlace</a>' in html


def test_el_lector_solo_ve_publicadas_agrupadas_por_categoria():
    notas = [
        nota(1, "b", "Viajes"),
        nota(2, "a", "Ideas"),
        nota(3, "oculta", "Ideas", publicada=False),
        nota(4, "suelta", ""),
    ]
    grupos = agrupar(notas, Rol.LECTOR)
    assert [(c, [n.id for n in ns]) for c, ns in grupos] == [
        ("Ideas", [2]),
        ("Viajes", [1]),
        (SIN_CATEGORIA, [4]),
    ]


def test_el_autor_ve_tambien_las_ocultas():
    notas = [nota(1, "visible", "Ideas"), nota(2, "oculta", "Ideas", publicada=False)]
    grupos = agrupar(notas, Rol.AUTOR)
    assert [(c, [n.id for n in ns]) for c, ns in grupos] == [("Ideas", [1, 2])]


def test_categorias_sin_notas_visibles_no_aparecen():
    assert agrupar([nota(1, "oculta", "Ideas", publicada=False)], Rol.LECTOR) == []


def test_el_extracto_es_texto_plano_y_corto():
    n = Nota(
        id=1, titulo="t", categoria="", cuerpo_md="",
        cuerpo_html=a_html("# Uno\n\nDos **tres** &amp; " + "x" * 300),
        publicada=True, creada_en=AHORA, actualizada_en=AHORA,
    )
    texto = extracto(n)
    assert texto.startswith("Uno Dos tres & x")
    assert len(texto) <= 141
    assert texto.endswith("…")


def test_los_titulos_de_la_nota_bajan_un_nivel_para_no_competir_con_el_de_la_pagina():
    html = a_html("# Uno\n\n## Dos\n\n###### Seis")
    assert "<h1>" not in html
    assert "<h2>Uno</h2>" in html
    assert "<h3>Dos</h3>" in html
    assert "<h6>Seis</h6>" in html
