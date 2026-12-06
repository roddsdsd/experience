# Preparar una máquina nueva

Pasos para continuar el desarrollo en otra computadora, con Windows, macOS o Linux.

## 1. Herramientas

| Herramienta | Para qué | Instalación |
|---|---|---|
| Git | control de versiones | https://git-scm.com |
| GitHub CLI | acceso al repositorio privado (`gh auth login`) | https://cli.github.com |
| Node.js 22+ | `npx skills`, `wrangler` | https://nodejs.org |
| uv | Python y dependencias | https://docs.astral.sh/uv/ |
| Claude Code | agente de desarrollo | https://claude.com/claude-code |

La versión de Python la fija el proyecto (`.python-version`, a partir de la fase 0). uv la descarga sola.

## 2. Clonar

```bash
git clone https://github.com/roddsdsd/experience.git
cd experience
```

## 3. Skills de Claude Code

Las skills del proyecto (`ub-mode`, `antislop*`) vienen con el repositorio, en `.claude/skills/`. No requieren instalación.

Las skills globales de uso general hay que instalarlas en cada máquina:

```bash
npx -y skills add vercel-labs/skills --skill find-skills -g -a claude-code -y
npx -y skills add mattpocock/skills --skill grill-me -g -a claude-code -y
npx -y skills add mattpocock/skills --skill grilling -g -a claude-code -y
```

## 4. Secretos

Los secretos no se guardan en Git. Se recuperan de cada servicio, y este documento se completará a medida que aparezcan:

- Cadena de conexión de Neon (rama `desarrollo`): en la consola de Neon.
- Credenciales de Cloudflare: `npx wrangler login`.
