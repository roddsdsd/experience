# Preparar una máquina nueva

Pasos para continuar el desarrollo en otra computadora.

**Sistemas:** Linux y macOS funcionan de forma nativa. En **Windows se desarrolla dentro de WSL2 (Ubuntu)**, porque `pywrangler` falla en Windows nativo ([workers-py#299](https://github.com/cloudflare/workers-py/issues/299)). En WSL, el repositorio va en la carpeta personal de Ubuntu (`~/experience`), nunca en `/mnt/c` ni en OneDrive.

## 1. Herramientas base

| Herramienta | Para qué | Instalación |
|---|---|---|
| Git | control de versiones | https://git-scm.com |
| GitHub CLI | acceso al repositorio privado (`gh auth login`) | https://cli.github.com |
| Claude Code | agente de desarrollo | https://claude.com/claude-code |

En Windows, además: WSL2 con Ubuntu (`wsl --install -d Ubuntu`) y la extensión **WSL** de VS Code.

## 2. Credenciales de Git en WSL

En WSL se reutiliza la sesión de GitHub CLI de Windows, así que no hace falta iniciar sesión dos veces:

```bash
git config --global user.name "<tu nombre>"
git config --global user.email "<tu email>"
git config --global core.autocrlf input
git config --global --add credential.https://github.com.helper ''
git config --global --add credential.https://github.com.helper "!'/mnt/c/Program Files/GitHub CLI/gh.exe' auth git-credential"
```

En Linux o macOS nativos basta con `gh auth login` y luego `gh auth setup-git`.

## 3. Clonar y preparar

```bash
cd ~
git clone https://github.com/roddsdsd/experience.git
cd experience
bash Construcción/entorno/preparar-linux.sh   # instala uv y Node 22 sin sudo
source ~/.bashrc
code .                                        # en WSL abre VS Code conectado a Ubuntu
```

En macOS, instala uv y Node con Homebrew en lugar del script. La versión de Python la fija cada `pyproject.toml` y uv la descarga sola.

## 4. Skills de Claude Code

Las skills del proyecto (`ub-mode`, `antislop*`) vienen con el repositorio, en `.claude/skills/`. No requieren instalación.

Las skills globales de uso general hay que instalarlas en cada máquina:

```bash
npx -y skills add vercel-labs/skills --skill find-skills -g -a claude-code -y
npx -y skills add mattpocock/skills --skill grill-me -g -a claude-code -y
npx -y skills add mattpocock/skills --skill grilling -g -a claude-code -y
```

## 5. Secretos

Los secretos no se guardan en Git. Se recuperan de cada servicio, y este documento se completará a medida que aparezcan:

- Cadena de conexión de Neon (rama `desarrollo`): en la consola de Neon.
- Credenciales de Cloudflare: `npx wrangler login`.
