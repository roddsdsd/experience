# Plan del proyecto

Acordado en la entrevista del 2026-12-06.

## Decisiones

| # | Tema | Decisión |
|---|---|---|
| Q1 | Autores | Uno solo: el propietario. Sin gestión de usuarios. |
| Q2 | Cómo se escribe | Panel web con inicio de sesión. |
| Q3 | Visitantes | Solo lectura: sin comentarios, reacciones ni cuentas. |
| Q4 | Formato | Markdown (títulos, negritas, enlaces, listas, citas, imágenes). |
| Q5 | Coste y dominio | Alojamiento y subdominio gratuitos. Dominio propio más adelante. |
| Q6 | Versiones | Git + GitHub. El push a `main` despliega. |
| Q7 | Idioma | Solo español. |
| Q8 | Modelo de contenido | Una entrada = un bloque Markdown con título, fecha y estado. |
| Q9 | Borradores | Sí: estados `borrador` y `publicada`. |
| Q10 | Organización | Lista cronológica. Sin etiquetas ni buscador en la v1. |
| Q11 | Autenticación | Cloudflare Access protege `/admin`. Sin login propio. |
| Q12 | Acceso a datos | SQLAlchemy (síncrono) + Alembic. |
| Q13 | Desarrollo | Contra una rama de Neon dedicada. Sin Postgres local. |
| Q14 | Imágenes | Incluidas desde la v1, guardadas en Cloudflare R2. |

## Arquitectura

```
 Lectores ──► Cloudflare (caché CDN) ──► Worker: FastAPI ──► Hyperdrive ──► Neon Postgres
                                            │  páginas HTML (Jinja2)
 Autor ──► /admin ──► Cloudflare Access ───►│  panel de escritura Markdown
                                            └─► R2 (imágenes)

 GitHub ──push a main──► GitHub Actions ──► tests ──► despliegue (wrangler)
```

- **Un solo servicio:** FastAPI genera el HTML de las páginas, sin una aplicación de frontend aparte.
- **La caché absorbe las lecturas:** las páginas públicas se cachean en Cloudflare para que los lectores casi nunca despierten a Neon. Eso protege la cuota de cómputo y el límite de CPU.
- **El Markdown se sanea** al convertirlo a HTML. Se comprueba en la frontera de entrada (ub-mode: Boundary Discipline).

### Límites del plan gratuito (consultados el 2026-12-06)

- **Neon Free:** 100 CU-hours al mes y 1 GB por proyecto. Se suspende tras 5 minutos sin uso. Sin cobro por exceso: al llenarse, deja de aceptar escrituras.
- **Cloudflare Workers Free:** límite de CPU por petición. Está **sin verificar** para FastAPI; se resuelve en la fase 0.
- **Hyperdrive:** incluido en todos los planes de Workers. En Python requiere una fecha de compatibilidad igual o posterior a 2026-09-08.
- **Python Workers:** SQLAlchemy síncrono documentado; el asíncrono no funciona (no hay greenlet). Drivers probados: psycopg, pg8000, asyncpg.

## Modelo de datos (borrador, se fija en la fase 1)

**entradas**

| campo | tipo | regla |
|---|---|---|
| id | entero | clave primaria |
| slug | texto | único; forma parte de la URL |
| titulo | texto | no vacío |
| cuerpo_md | texto | Markdown en bruto |
| estado | enum `borrador`/`publicada` | |
| creada_en, actualizada_en | timestamptz | |
| publicada_en | timestamptz | CHECK: no nulo si y solo si `estado = publicada` |

**imagenes**

| campo | tipo | regla |
|---|---|---|
| id | entero | clave primaria |
| clave_r2 | texto | única |
| tipo_mime | texto | lista blanca de tipos de imagen |
| bytes | entero | con tamaño máximo |
| creada_en | timestamptz | |

## Glosario

- **Entrada:** unidad de contenido. Un título y un cuerpo Markdown.
- **Borrador:** entrada que solo ve el autor.
- **Publicada:** entrada visible para todos. Tiene fecha de publicación.
- **Slug:** identificador legible de la entrada en la URL (`/entradas/mi-primera-entrada`).
- **Autor:** la única persona que escribe. Se identifica mediante Cloudflare Access.
- **Lector:** cualquier visitante. Solo lee.
- **Panel:** zona `/admin`, protegida, donde el autor gestiona entradas e imágenes.

## Roadmap

Cada fase termina con un entregable comprobable y se registra en `Actividad/`.

| Fase | Entregable |
|---|---|
| **0. Prueba técnica** | FastAPI en un Python Worker lee una fila de Neon a través de Hyperdrive, usando SQLAlchemy síncrono. Se miden el arranque y la CPU frente al plan gratuito. Se confirma si R2 y Access exigen tarjeta. Si algo no cabe en el plan gratuito, se replantea el alojamiento antes de seguir. |
| **1. Base** | Estructura del proyecto con uv, pytest y CI en GitHub Actions. Esquema y migraciones con Alembic. Ramas de Neon `desarrollo` y `produccion`. Despliegue automático. |
| **2. Lectura pública** | Lista de entradas publicadas y página de detalle. Markdown convertido a HTML y saneado. Caché en Cloudflare. |
| **3. Panel de escritura** | `/admin` tras Cloudflare Access: crear, editar, borrar, publicar y despublicar. Subida de imágenes a R2 e inserción en el Markdown. |
| **4. Acabado** | RSS, SEO, sitemap, página 404 y vaciado de la caché al publicar. |

## Riesgos abiertos

1. **CPU del plan gratuito de Workers con FastAPI:** se resuelve en la fase 0.
2. **Cuenta de Cloudflare:** R2 y Zero Trust (Access) pueden pedir un método de pago aunque el uso sea gratuito. Se comprueba en la fase 0.
3. **SQLAlchemy síncrono a través de Hyperdrive:** compatibilidad del driver por confirmar en la fase 0.
4. **OneDrive y Git:** la carpeta del proyecto está dentro de OneDrive. La sincronización puede bloquear o corromper archivos de `.git`. Si da problemas, se mueve el repositorio fuera de OneDrive; GitHub ya cubre la copia de seguridad.
