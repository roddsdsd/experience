from fastapi import FastAPI
from workers import asgi

app = FastAPI()


@app.get("/")
async def raiz():
    return {"estado": "ok"}


Default = asgi.entrypoint(app)
