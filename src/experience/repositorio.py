"""Dónde se guardan las notas.

La pizarra solo conoce la interfaz `Repositorio`. Hay dos implementaciones: D1,
la base de datos del Worker, y una en memoria para las pruebas.
"""

from datetime import datetime
from typing import Protocol

from experience.notas import Borrador, Nota


class Repositorio(Protocol):
    async def listar(self) -> list[Nota]: ...
    async def obtener(self, id: int) -> Nota | None: ...
    async def crear(self, borrador: Borrador, ahora: datetime) -> Nota: ...
    async def actualizar(self, id: int, borrador: Borrador, ahora: datetime) -> Nota | None: ...
    async def borrar(self, id: int) -> None: ...


def _nota(id: int, b: Borrador, creada_en: datetime, actualizada_en: datetime) -> Nota:
    return Nota(
        id=id,
        titulo=b.titulo,
        categoria=b.categoria,
        cuerpo_md=b.cuerpo_md,
        cuerpo_html=b.cuerpo_html,
        publicada=b.publicada,
        creada_en=creada_en,
        actualizada_en=actualizada_en,
    )


def _orden_reciente(notas):
    return sorted(notas, key=lambda n: (n.creada_en, n.id), reverse=True)


class RepositorioMemoria:
    def __init__(self):
        self._notas: dict[int, Nota] = {}
        self._siguiente = 1

    async def listar(self):
        return _orden_reciente(self._notas.values())

    async def obtener(self, id):
        return self._notas.get(id)

    async def crear(self, borrador, ahora):
        nota = _nota(self._siguiente, borrador, ahora, ahora)
        self._notas[nota.id] = nota
        self._siguiente += 1
        return nota

    async def actualizar(self, id, borrador, ahora):
        anterior = self._notas.get(id)
        if anterior is None:
            return None
        nota = _nota(id, borrador, anterior.creada_en, ahora)
        self._notas[id] = nota
        return nota

    async def borrar(self, id):
        self._notas.pop(id, None)


_COLUMNAS = "id, titulo, categoria, cuerpo_md, cuerpo_html, publicada, creada_en, actualizada_en"


def _de_fila(fila: dict) -> Nota:
    return Nota(
        id=int(fila["id"]),
        titulo=fila["titulo"],
        categoria=fila["categoria"],
        cuerpo_md=fila["cuerpo_md"],
        cuerpo_html=fila["cuerpo_html"],
        publicada=bool(fila["publicada"]),
        creada_en=datetime.fromisoformat(fila["creada_en"]),
        actualizada_en=datetime.fromisoformat(fila["actualizada_en"]),
    )


def _contenido(b: Borrador) -> tuple:
    return (b.titulo, b.categoria, b.cuerpo_md, b.cuerpo_html, int(b.publicada))


class RepositorioD1:
    """Recibe el binding de D1 (`env.DB`). El SDK de Workers ya devuelve diccionarios."""

    def __init__(self, db):
        self._db = db

    async def listar(self):
        respuesta = await self._db.prepare(
            f"SELECT {_COLUMNAS} FROM notas ORDER BY creada_en DESC, id DESC"
        ).all()
        return [_de_fila(f) for f in respuesta["results"]]

    async def obtener(self, id):
        fila = await self._db.prepare(f"SELECT {_COLUMNAS} FROM notas WHERE id = ?").bind(id).first()
        return _de_fila(fila) if fila else None

    async def crear(self, borrador, ahora):
        momento = ahora.isoformat()
        fila = await self._db.prepare(
            "INSERT INTO notas (titulo, categoria, cuerpo_md, cuerpo_html, publicada,"
            " creada_en, actualizada_en) VALUES (?, ?, ?, ?, ?, ?, ?)"
            f" RETURNING {_COLUMNAS}"
        ).bind(*_contenido(borrador), momento, momento).first()
        return _de_fila(fila)

    async def actualizar(self, id, borrador, ahora):
        fila = await self._db.prepare(
            "UPDATE notas SET titulo = ?, categoria = ?, cuerpo_md = ?, cuerpo_html = ?,"
            " publicada = ?, actualizada_en = ? WHERE id = ?"
            f" RETURNING {_COLUMNAS}"
        ).bind(*_contenido(borrador), ahora.isoformat(), id).first()
        return _de_fila(fila) if fila else None

    async def borrar(self, id):
        await self._db.prepare("DELETE FROM notas WHERE id = ?").bind(id).run()
