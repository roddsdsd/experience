"""Rutas de la pizarra. Cualquiera la lee; solo el autor escribe en /admin."""

from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from experience.notas import Borrador, agrupar, leer_formulario, visible_para
from experience.plantillas import entorno
from experience.repositorio import Repositorio
from experience.sesion import (
    LONGITUD_MINIMA_CLAVE,
    Rol,
    clave_correcta,
    firmar_sesion,
    rol_de,
)

COOKIE = "sesion"
DURACION_SESION = timedelta(days=30)
# Una nota llena (20 000 caracteres, hasta 4 bytes cada uno) más el resto del formulario.
MAX_FORMULARIO = 100_000

_MENSAJES = {
    403: ("Solo lectura", "Solo el autor puede cambiar las notas."),
    404: ("No está", "Esta página no existe, o la nota no está publicada."),
    413: ("Demasiado largo", "El formulario es más grande de lo que admite una nota."),
}


def _ahora_utc() -> datetime:
    return datetime.now(timezone.utc)


def crear_app(
    repo_de: Callable[[Request], Repositorio],
    clave_de: Callable[[Request], str | None],
    ahora: Callable[[], datetime] = _ahora_utc,
) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    def rol(req: Request) -> Rol:
        return rol_de(req.cookies.get(COOKIE), clave_de(req), ahora())

    def pagina(req: Request, plantilla: str, estado: int = 200, **datos) -> HTMLResponse:
        es_autor = rol(req) is Rol.AUTOR
        html = entorno.get_template(plantilla).render(autor=es_autor, **datos)
        respuesta = HTMLResponse(html, status_code=estado)
        if es_autor:
            # La vista del autor lleva controles: ninguna caché debe servirla a un lector.
            respuesta.headers["Cache-Control"] = "private, no-store"
        return respuesta

    def exigir_autor(req: Request) -> None:
        if rol(req) is not Rol.AUTOR:
            raise HTTPException(403)

    async def formulario(req: Request) -> dict[str, str]:
        cuerpo = await req.body()
        if len(cuerpo) > MAX_FORMULARIO:
            raise HTTPException(413)
        campos = parse_qs(cuerpo.decode("utf-8", errors="replace"), keep_blank_values=True)
        return {nombre: valores[0] for nombre, valores in campos.items()}

    async def categorias(repo: Repositorio) -> list[str]:
        return sorted({n.categoria for n in await repo.listar() if n.categoria}, key=str.casefold)

    async def mostrar_formulario(req, titulo, accion, campos, errores=(), estado=200):
        return pagina(
            req,
            "formulario.html",
            estado,
            titulo_pagina=titulo,
            accion=accion,
            campos=campos,
            errores=errores,
            categorias=await categorias(repo_de(req)),
        )

    def a_la_pizarra() -> RedirectResponse:
        return RedirectResponse("/", status_code=303)

    @app.exception_handler(StarletteHTTPException)
    async def error(req: Request, exc: StarletteHTTPException):
        titulo, mensaje = _MENSAJES.get(exc.status_code, ("Algo falló", "Vuelve a intentarlo."))
        return pagina(req, "error.html", exc.status_code, titulo_pagina=titulo, mensaje=mensaje)

    @app.get("/")
    async def pizarra(req: Request):
        grupos = agrupar(await repo_de(req).listar(), rol(req))
        return pagina(req, "pizarra.html", titulo_pagina="Pizarra", grupos=grupos)

    @app.get("/notas/{id}")
    async def ver_nota(req: Request, id: int):
        nota = await repo_de(req).obtener(id)
        if nota is None or not visible_para(nota, rol(req)):
            raise HTTPException(404)
        return pagina(req, "nota.html", titulo_pagina=nota.titulo, nota=nota)

    @app.get("/entrar")
    async def ver_entrar(req: Request):
        if rol(req) is Rol.AUTOR:
            return a_la_pizarra()
        return pagina(req, "entrar.html", titulo_pagina="Entrar")

    @app.post("/entrar")
    async def entrar(req: Request):
        clave = clave_de(req)
        if not clave_correcta((await formulario(req)).get("clave", ""), clave):
            if clave is None or len(clave) < LONGITUD_MINIMA_CLAVE:
                error = (
                    "El panel está cerrado: falta configurar CLAVE_AUTOR"
                    f" con al menos {LONGITUD_MINIMA_CLAVE} caracteres."
                )
            else:
                error = "La clave no es correcta."
            return pagina(req, "entrar.html", 401, titulo_pagina="Entrar", error=error)
        respuesta = a_la_pizarra()
        respuesta.set_cookie(
            COOKIE,
            firmar_sesion(clave, ahora() + DURACION_SESION),
            max_age=int(DURACION_SESION.total_seconds()),
            httponly=True,
            secure=True,
            samesite="strict",
            path="/",
        )
        return respuesta

    @app.post("/salir")
    async def salir():
        respuesta = a_la_pizarra()
        respuesta.delete_cookie(COOKIE, path="/", secure=True, httponly=True, samesite="strict")
        return respuesta

    @app.get("/admin/notas/nueva")
    async def nueva_nota(req: Request):
        if rol(req) is not Rol.AUTOR:
            return RedirectResponse("/entrar", status_code=303)
        return await mostrar_formulario(req, "Nueva nota", "/admin/notas", {"publicada": True})

    @app.post("/admin/notas")
    async def crear_nota(req: Request):
        exigir_autor(req)
        campos = await formulario(req)
        resultado = leer_formulario(campos)
        if not isinstance(resultado, Borrador):
            return await mostrar_formulario(req, "Nueva nota", "/admin/notas", campos, resultado, 422)
        await repo_de(req).crear(resultado, ahora())
        return a_la_pizarra()

    @app.get("/admin/notas/{id}/editar")
    async def editar_nota(req: Request, id: int):
        if rol(req) is not Rol.AUTOR:
            return RedirectResponse("/entrar", status_code=303)
        nota = await repo_de(req).obtener(id)
        if nota is None:
            raise HTTPException(404)
        campos = {
            "titulo": nota.titulo,
            "categoria": nota.categoria,
            "cuerpo_md": nota.cuerpo_md,
            "publicada": nota.publicada,
        }
        return await mostrar_formulario(req, "Editar nota", f"/admin/notas/{id}", campos)

    @app.post("/admin/notas/{id}")
    async def guardar_nota(req: Request, id: int):
        exigir_autor(req)
        campos = await formulario(req)
        resultado = leer_formulario(campos)
        if not isinstance(resultado, Borrador):
            return await mostrar_formulario(
                req, "Editar nota", f"/admin/notas/{id}", campos, resultado, 422
            )
        if await repo_de(req).actualizar(id, resultado, ahora()) is None:
            raise HTTPException(404)
        return a_la_pizarra()

    @app.post("/admin/notas/{id}/borrar")
    async def borrar_nota(req: Request, id: int) -> Response:
        exigir_autor(req)
        await repo_de(req).borrar(id)
        return a_la_pizarra()

    return app
