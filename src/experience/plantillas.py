"""Plantillas HTML de la pizarra.

Viven en un módulo de Python porque el Worker solo empaqueta código Python; así
no hace falta leer archivos en tiempo de ejecución.
"""

import zlib

from jinja2 import DictLoader, Environment, select_autoescape

from experience.notas import extracto

_BASE = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ titulo_pagina }} · experience</title>
  <link rel="stylesheet" href="/estilos.css">
  <script src="/pizarra.js" defer></script>
</head>
<body>
  <header class="cabecera">
    <a class="marca" href="/">experience</a>
    {% if autor %}
    <nav class="sesion" aria-label="Panel del autor">
      <a class="boton" href="/admin/notas/nueva">Nueva nota</a>
      <form method="post" action="/salir">
        <button class="boton boton-suave" type="submit">Salir</button>
      </form>
    </nav>
    {% endif %}
  </header>
  <main class="contenido">
    {% block contenido %}{% endblock %}
  </main>
  <footer class="pie">
    {% if autor %}
    <p>Has entrado como autor.</p>
    {% else %}
    <p><a href="/entrar">Entrar como autor</a></p>
    {% endif %}
  </footer>
</body>
</html>
"""

_ACCIONES = """{% macro acciones(nota) %}
<div class="acciones">
  <a class="boton" href="/admin/notas/{{ nota.id }}/editar">Editar</a>
  <form method="post" action="/admin/notas/{{ nota.id }}/borrar"
        data-confirmar="¿Borrar la nota «{{ nota.titulo }}»? No se puede deshacer.">
    <button class="boton boton-peligro" type="submit">Borrar</button>
  </form>
</div>
{% endmacro %}
"""

_PIZARRA = """{% extends "base.html" %}
{% from "acciones.html" import acciones %}
{% block contenido %}
<h1 class="titulo-pizarra">Pizarra</h1>
{% if not grupos %}
  <div class="vacio">
  {% if autor %}
    <p>Aún no hay notas.</p>
    <p><a class="boton" href="/admin/notas/nueva">Escribir la primera</a></p>
  {% else %}
    <p>Todavía no hay notas publicadas.</p>
  {% endif %}
  </div>
{% endif %}
{% for categoria, notas in grupos %}
<section class="categoria" aria-labelledby="categoria-{{ loop.index }}">
  <h2 id="categoria-{{ loop.index }}">{{ categoria }}</h2>
  <ul class="notas" role="list">
  {% for nota in notas %}
    <li>
      <a class="postit postit-{{ color(nota.categoria) }}{% if not nota.publicada %} postit-oculta{% endif %}"
         href="/notas/{{ nota.id }}" data-modal="modal-{{ nota.id }}">
        <span class="postit-titulo">{{ nota.titulo }}</span>
        {% set resumen = extracto(nota) %}
        {% if resumen %}<span class="postit-extracto">{{ resumen }}</span>{% endif %}
        {% if not nota.publicada %}<span class="estado">Oculta: solo la ves tú</span>{% endif %}
      </a>
      <dialog id="modal-{{ nota.id }}" class="modal postit-{{ color(nota.categoria) }}"
              aria-labelledby="modal-{{ nota.id }}-titulo">
        <div class="modal-cabecera">
          <h2 id="modal-{{ nota.id }}-titulo">{{ nota.titulo }}</h2>
          <button class="cerrar" type="button" data-cerrar aria-label="Cerrar la nota">
            <span aria-hidden="true">×</span>
          </button>
        </div>
        <div class="markdown">{{ nota.cuerpo_html | safe }}</div>
        {% if autor %}{{ acciones(nota) }}{% endif %}
      </dialog>
    </li>
  {% endfor %}
  </ul>
</section>
{% endfor %}
{% endblock %}
"""

_NOTA = """{% extends "base.html" %}
{% from "acciones.html" import acciones %}
{% block contenido %}
<article class="nota-sola postit-{{ color(nota.categoria) }}">
  <p class="volver"><a href="/">Volver a la pizarra</a></p>
  <h1>{{ nota.titulo }}</h1>
  {% if nota.categoria %}<p class="categoria-nota">{{ nota.categoria }}</p>{% endif %}
  {% if not nota.publicada %}<p class="estado">Oculta: solo la ves tú</p>{% endif %}
  <div class="markdown">{{ nota.cuerpo_html | safe }}</div>
  {% if autor %}{{ acciones(nota) }}{% endif %}
</article>
{% endblock %}
"""

_FORMULARIO = """{% extends "base.html" %}
{% block contenido %}
<h1>{{ titulo_pagina }}</h1>
{% if errores %}
<div class="errores" role="alert">
  <p>No se guardó la nota:</p>
  <ul>{% for e in errores %}<li>{{ e }}</li>{% endfor %}</ul>
</div>
{% endif %}
<form class="formulario" method="post" action="{{ accion }}">
  <label for="titulo">Título</label>
  <input id="titulo" name="titulo" required maxlength="120" value="{{ campos.titulo }}">

  <label for="categoria">Categoría</label>
  <input id="categoria" name="categoria" maxlength="40" list="categorias"
         value="{{ campos.categoria }}" aria-describedby="ayuda-categoria">
  <p class="ayuda" id="ayuda-categoria">Elige una existente o escribe una nueva. Vacía, va a «Sin categoría».</p>
  <datalist id="categorias">
    {% for c in categorias %}<option value="{{ c }}">{% endfor %}
  </datalist>

  <label for="cuerpo_md">Nota en Markdown</label>
  <textarea id="cuerpo_md" name="cuerpo_md" rows="14" maxlength="20000">{{ campos.cuerpo_md }}</textarea>

  <label class="casilla">
    <input type="checkbox" name="publicada" value="si"{% if campos.publicada %} checked{% endif %}>
    Publicada: la ven los lectores
  </label>

  <div class="acciones">
    <button class="boton" type="submit">Guardar nota</button>
    <a class="boton boton-suave" href="/">Volver a la pizarra</a>
  </div>
</form>
{% endblock %}
"""

_ENTRAR = """{% extends "base.html" %}
{% block contenido %}
<h1>Entrar como autor</h1>
{% if error %}<p class="errores" role="alert">{{ error }}</p>{% endif %}
<form class="formulario" method="post" action="/entrar">
  <label for="clave">Clave del autor</label>
  <input id="clave" name="clave" type="password" autocomplete="current-password" required>
  <div class="acciones">
    <button class="boton" type="submit">Entrar</button>
    <a class="boton boton-suave" href="/">Volver a la pizarra</a>
  </div>
</form>
{% endblock %}
"""

_ERROR = """{% extends "base.html" %}
{% block contenido %}
<div class="vacio">
  <h1>{{ titulo_pagina }}</h1>
  <p>{{ mensaje }}</p>
  <p><a class="boton" href="/">Volver a la pizarra</a></p>
</div>
{% endblock %}
"""

# Cada categoría conserva su color de papel aunque se añadan otras, porque se
# calcula a partir del nombre y no de su posición.
COLORES = 4


def color(categoria: str) -> int:
    return zlib.crc32(categoria.encode()) % COLORES


entorno = Environment(
    loader=DictLoader(
        {
            "base.html": _BASE,
            "acciones.html": _ACCIONES,
            "pizarra.html": _PIZARRA,
            "nota.html": _NOTA,
            "formulario.html": _FORMULARIO,
            "entrar.html": _ENTRAR,
            "error.html": _ERROR,
        }
    ),
    autoescape=select_autoescape(default=True),
    trim_blocks=True,
    lstrip_blocks=True,
)
entorno.globals.update(color=color, extracto=extracto)
