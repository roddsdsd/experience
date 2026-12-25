# experience

Blog personal: entradas en Markdown, escritas desde un panel privado y abiertas a cualquier lector.

FastAPI en Cloudflare Workers, Postgres en Neon e imágenes en Cloudflare R2. Funciona dentro de los planes gratuitos.

- Plan y arquitectura: [Construcción/Plan.md](Construcción/Plan.md)
- Preparar una máquina para desarrollar: [Construcción/Nueva-maquina.md](Construcción/Nueva-maquina.md)

## Probar la pizarra en local (WSL o Linux)

```bash
uv sync
uv run pytest
printf 'CLAVE_AUTOR=%s\n' "$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')" > .dev.vars
npx wrangler d1 migrations apply experience --local
uv run pywrangler dev
```

Abre http://localhost:8787 y entra como autor en `/entrar` con la clave de `.dev.vars`.
