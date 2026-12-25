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

## Desplegar

Cada push a `main` pasa las pruebas y despliega en Cloudflare con GitHub Actions (`.github/workflows/desplegar.yml`). La primera vez crea la base D1 `experience` y aplica las migraciones. Necesita tres secretos del repositorio (Settings > Secrets and variables > Actions):

- `CLOUDFLARE_API_TOKEN`: token con la plantilla «Edit Cloudflare Workers» y el permiso Account > D1 > Edit.
- `CLOUDFLARE_ACCOUNT_ID`: el id de la cuenta, en la portada de Workers & Pages.
- `CLAVE_AUTOR`: la clave para entrar como autor, de al menos 32 caracteres.

Sin ellos, el despliegue se salta con un aviso y las pruebas se ejecutan igual.
