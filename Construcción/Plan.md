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
| Q15 | Repositorio | GitHub privado: `roddsdsd/experience`. |
| Q16 | antislop | Modo `during`: se aplica mientras se escribe. |
| Q17 | Cuentas | El autor ya tiene cuentas de Neon y Cloudflare. |
| Q18 | Entorno | En Windows se desarrolla en WSL2 (Ubuntu), con el repositorio en `~/experience`. |

## Pizarra (rama `pizarra-notas`, 2026-12-25)

Pedido del autor: «lo principal es reconocer los roles, solo yo soy autor, el resto son lectores. Basta con una pizarra que muestre o categorice (a mi control) las notas como post its y los despliegue en modales».

Lo que hace la rama, pendiente de que el autor lo acepte:

- **Q10 pasa a una pizarra:** en vez de una lista cronológica, las notas se agrupan por la categoría que escribe el autor. Cada categoría tiene su color de papel. Cada post-it abre un modal con la nota; sin JavaScript, enlaza a `/notas/{id}`.
- **Q11 pasa a una clave secreta:** el autor entra en `/entrar` con `CLAVE_AUTOR` (secreto del Worker, al menos 32 caracteres). La sesión es una cookie firmada con HMAC-SHA256, `HttpOnly`, `Secure` y `SameSite=Strict`, válida 30 días. Cambiar la clave cierra todas las sesiones. Sin clave configurada, nadie es autor. Cloudflare Access se puede poner delante de `/admin` más adelante sin tocar el código.
- **Q9 se mantiene:** cada nota está publicada u oculta. El lector solo ve las publicadas.
- **Datos en D1:** la pizarra usa la interfaz `Repositorio`. Hoy la implementa D1, que funciona en `wrangler dev` y cuesta menos CPU que Neon (entradas 25 y 26 de la actividad). Volver a Neon es escribir otro adaptador. **La decisión de arquitectura sigue abierta.**
- El Markdown se convierte al guardar (markdown-it, sin HTML crudo) para no gastar CPU en cada lectura.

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
- **Nota:** unidad de la pizarra. Título, categoría, cuerpo Markdown y estado publicada u oculta.
- **Categoría:** etiqueta libre que el autor pone a cada nota. Agrupa los post-its. Vacía, la nota va a «Sin categoría».
- **Pizarra:** página principal. Muestra las notas visibles como post-its, por categoría.
- **Oculta:** nota que solo ve el autor (el borrador de la pizarra).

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

1. **CPU del plan gratuito de Workers con FastAPI:** **confirmado (2026-12-06).** FastAPI sin base de datos cabe (4–8 ms), pero leer de Neon con SQLAlchemy cuesta 15–22 ms frente a 10 ms. Pendiente de decisión del autor.
2. **Cuenta de Cloudflare:** R2 y Zero Trust (Access) pueden pedir un método de pago aunque el uso sea gratuito. Se comprueba en la fase 0.
3. **SQLAlchemy síncrono a través de Hyperdrive:** compatibilidad del driver por confirmar en la fase 0.
4. ~~**OneDrive y Git**~~ **Resuelto (2026-12-06):** el desarrollo pasa a WSL (`~/experience`), fuera de OneDrive.

## Resultados de la fase 0

- **Windows nativo:** `pywrangler dev` falla ([workers-py#299](https://github.com/cloudflare/workers-py/issues/299)). Se desarrolla en WSL (decisión Q18).
- **WSL, en local:** FastAPI arranca en el runtime de Workers. HTTP 200: 0,11 s en la primera petición y unos 0,012 s en las siguientes.
- **Neon:** proyecto `experience` (`orange-tooth-30053221`) en el plan gratuito, región `aws-eu-central-1`, Postgres 18. Ramas `produccion` (predeterminada) y `desarrollo`.
- **Hyperdrive:** configuración `experience-desarrollo` contra la rama `desarrollo`, enlazada a la prueba como `HYPERDRIVE`.
- **SQLAlchemy síncrono + pg8000 a través de Hyperdrive:** funciona desplegado. `GET /fila` devuelve la fila sembrada, también con 10 peticiones simultáneas (con `asyncio.Lock` y `NullPool`). Resuelve el riesgo 3.
- **En local** la misma ruta falla al abrir la conexión con Neon desde `wrangler dev` (`OSError: [Errno 29] I/O error`). Pendiente de investigar antes de la fase 1.
- **CPU en Cloudflare (`wrangler tail`):** `/` gasta 4–8 ms en caliente. `/fila` gasta 15–22 ms en caliente y 1280–1425 ms en un isolate nuevo, con 1,6–3,2 s de tiempo total. El plan gratuito permite 10 ms por petición, con margen solo para excesos ocasionales. **La lectura de Neon no cabe en el plan gratuito.** Riesgo 1 confirmado.
- **D1 en lugar de Neon:** funciona en local y desplegado, con 130–200 ms de tiempo total. CPU: mediana de 9 ms y p90 de 12 ms; 8 de 30 lecturas pasan de 10 ms. FastAPI solo ya tiene una mediana de 5 ms. **Tampoco cabe con holgura.**
- **R2:** exige activar una suscripción con un proceso de compra, aunque el uso sea gratuito. No se ha activado.
- **Pendiente:** decisión del autor sobre la arquitectura. Access no se ha comprobado porque el autor propuso sustituirlo por una clave secreta.
