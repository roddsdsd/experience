import asyncio

from fastapi import FastAPI, Request
from sqlalchemy import NullPool, create_engine, text
from sqlalchemy.engine import URL
from workers import asgi

app = FastAPI()

# Los sockets no bloquean el bucle de eventos: sin este cerrojo, dos peticiones
# podrían intercalar operaciones síncronas de SQLAlchemy (recomendación de
# Cloudflare para drivers síncronos con Hyperdrive).
cerrojo_bd = asyncio.Lock()


def motor_hyperdrive(hd):
    url = URL.create(
        "postgresql+pg8000",
        username=hd.user,
        password=hd.password,
        host=hd.host,
        port=int(hd.port),
        database=hd.database,
    )
    # Hyperdrive ya agrupa las conexiones y un socket no sobrevive a su petición.
    return create_engine(url, poolclass=NullPool, connect_args={"ssl_context": False})


def leer_fila(hd):
    with motor_hyperdrive(hd).connect() as conexion:
        fila = conexion.execute(
            text("SELECT id, texto FROM prueba_fase0 WHERE id = 1")
        ).one()
    return {"id": fila.id, "texto": fila.texto}


@app.get("/")
async def raiz():
    return {"estado": "ok"}


@app.get("/fila")
async def fila(req: Request):
    async with cerrojo_bd:
        return leer_fila(req.scope["env"].HYPERDRIVE)


@app.get("/fila-d1")
async def fila_d1(req: Request):
    db = req.scope["env"].DB
    fila = await db.prepare("SELECT id, texto FROM prueba_fase0 WHERE id = ?").bind(1).first()
    return fila


Default = asgi.entrypoint(app)
