# experience

Blog de un solo autor: el autor escribe entradas en Markdown desde un panel web y cualquiera puede leerlas. Coste objetivo: 0 €.

El plan completo (decisiones, arquitectura, roadmap, glosario) está en [Construcción/Plan.md](Construcción/Plan.md). Léelo antes de empezar cualquier tarea.

## Convenciones obligatorias

- **Código:** sigue la skill `ub-mode` (`.claude/skills/ub-mode`). TDD, unidades pequeñas verificables, commits pequeños que dicen por qué, qué cambió y cómo se comprobó.
- **Interfaz, textos visibles y comentarios:** sigue la skill `antislop` y sus sub-skills (`.claude/skills/antislop*`). Modo elegido para este proyecto: `during` (se aplica mientras se escribe, no como auditoría final).
- **Registro de actividad:** toda acción manual (comando, instalación, configuración de un servicio) se anota en `Construcción/Actividad/AAAA-MM-DD.md` con qué, por qué, comando exacto y resultado. Formato en [Construcción/Actividad/README.md](Construcción/Actividad/README.md).
- **Separación:** todo lo ajeno al funcionamiento del sitio (pruebas, borradores, utilidades, documentación de proceso) vive en `Construcción/`. Las excepciones son `.claude/`, `.github/` y `skills-lock.json`, porque las herramientas los buscan en la raíz.
- **Idioma:** sitio, documentación y commits en español.

## Entorno

- Se desarrolla en Linux o macOS. En Windows, dentro de WSL2 con el repositorio en `~/experience`: `pywrangler` no funciona en Windows nativo (workers-py#299). La copia en OneDrive de Windows queda retirada; la fuente de verdad es GitHub.
- Finales de línea LF, forzados por `.gitattributes`.
- En WSL, uv y Node están en `~/.local/bin` y `~/.local/node/bin` (los instala `Construcción/entorno/preparar-linux.sh`).
- Preparar una máquina nueva: [Construcción/Nueva-maquina.md](Construcción/Nueva-maquina.md).
