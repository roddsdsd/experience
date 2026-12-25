"""Notas de la pizarra: qué es una nota válida y cómo se agrupan para cada rol."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime

from markdown_it import MarkdownIt

from experience.sesion import Rol

SIN_CATEGORIA = "Sin categoría"
MAX_TITULO = 120
MAX_CATEGORIA = 40
MAX_CUERPO = 20000

# html=False escapa cualquier HTML escrito a mano, y markdown-it descarta los
# enlaces javascript:, vbscript: y file:. Con eso el resultado se puede insertar
# en la página sin otro saneado.
_markdown = MarkdownIt("commonmark", {"html": False})


def a_html(cuerpo_md: str) -> str:
    return _markdown.render(cuerpo_md)


@dataclass(frozen=True)
class Borrador:
    """Lo que el autor envía, ya comprobado. Se convierte a HTML una sola vez, al guardar."""

    titulo: str
    categoria: str
    cuerpo_md: str
    cuerpo_html: str
    publicada: bool


@dataclass(frozen=True)
class Nota:
    id: int
    titulo: str
    categoria: str
    cuerpo_md: str
    cuerpo_html: str
    publicada: bool
    creada_en: datetime
    actualizada_en: datetime


def leer_formulario(campos: Mapping[str, str]) -> Borrador | list[str]:
    """Comprueba los campos del formulario. Devuelve el borrador o la lista de errores."""
    titulo = campos.get("titulo", "").strip()
    categoria = campos.get("categoria", "").strip()
    cuerpo_md = campos.get("cuerpo_md", "").replace("\r\n", "\n")
    errores = []
    if not titulo:
        errores.append("Escribe un título.")
    elif len(titulo) > MAX_TITULO:
        errores.append(f"El título admite hasta {MAX_TITULO} caracteres.")
    if len(categoria) > MAX_CATEGORIA:
        errores.append(f"La categoría admite hasta {MAX_CATEGORIA} caracteres.")
    if len(cuerpo_md) > MAX_CUERPO:
        errores.append(f"La nota admite hasta {MAX_CUERPO} caracteres.")
    if errores:
        return errores
    return Borrador(
        titulo=titulo,
        categoria=categoria,
        cuerpo_md=cuerpo_md,
        cuerpo_html=a_html(cuerpo_md),
        publicada="publicada" in campos,
    )


def visible_para(nota: Nota, rol: Rol) -> bool:
    return nota.publicada or rol is Rol.AUTOR


def agrupar(notas: Iterable[Nota], rol: Rol) -> list[tuple[str, list[Nota]]]:
    """Notas visibles por categoría, en orden alfabético; las que no tienen categoría, al final."""
    grupos: dict[str, list[Nota]] = {}
    for nota in notas:
        if visible_para(nota, rol):
            grupos.setdefault(nota.categoria, []).append(nota)
    orden = sorted(grupos, key=lambda c: (c == "", c.casefold()))
    return [(c or SIN_CATEGORIA, grupos[c]) for c in orden]
