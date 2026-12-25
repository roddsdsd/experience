"""Sustituto del binding de D1 para las pruebas: la misma interfaz, con SQLite en memoria.

D1 es SQLite, así que el SQL del repositorio y la migración se ejecutan tal cual.
Devuelve diccionarios, como el SDK de Python Workers tras convertir la respuesta.
"""

import sqlite3
from pathlib import Path

MIGRACIONES = Path(__file__).resolve().parent.parent / "migrations"


class _Sentencia:
    def __init__(self, conexion, sql, args=()):
        self._conexion, self._sql, self._args = conexion, sql, args

    def bind(self, *args):
        return _Sentencia(self._conexion, self._sql, args)

    def _ejecutar(self):
        cursor = self._conexion.execute(self._sql, self._args)
        filas = [dict(f) for f in cursor.fetchall()]
        self._conexion.commit()
        return cursor, filas

    async def all(self):
        _, filas = self._ejecutar()
        return {"results": filas, "success": True}

    async def first(self):
        _, filas = self._ejecutar()
        return filas[0] if filas else None

    async def run(self):
        cursor, _ = self._ejecutar()
        return {"success": True, "meta": {"changes": cursor.rowcount}}


class D1Falsa:
    def __init__(self):
        self._conexion = sqlite3.connect(":memory:")
        self._conexion.row_factory = sqlite3.Row
        for migracion in sorted(MIGRACIONES.glob("*.sql")):
            self._conexion.executescript(migracion.read_text())

    def prepare(self, sql):
        return _Sentencia(self._conexion, sql)
