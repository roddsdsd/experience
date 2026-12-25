"""Punto de entrada del Worker: conecta la pizarra con D1 y con la clave del autor."""

from workers import asgi

from experience.app import crear_app
from experience.repositorio import RepositorioD1


def _env(req):
    return req.scope["env"]


app = crear_app(
    repo_de=lambda req: RepositorioD1(_env(req).DB),
    clave_de=lambda req: getattr(_env(req), "CLAVE_AUTOR", None),
)

Default = asgi.entrypoint(app)
