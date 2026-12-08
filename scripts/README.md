# Herramientas de Bruno.OS

Ejecuta los comandos desde la raíz con Python 3.10 o posterior. Instala las dependencias con `python3 -m pip install -r requirements.txt`. FFmpeg se usa para convertir los iconos SVG antes de animarlos.

| Comando | Qué hace |
| --- | --- |
| `python3 scripts/build_profile.py --check` | Valida la configuración, el layout, los fragmentos y las rutas sin escribir. |
| `python3 scripts/build_profile.py` | Genera README, vista previa y recursos afectados por el cambio. |
| `python3 scripts/generate_theme.py` | Alias del generador de perfil para mantener el comando anterior. |
| `python3 scripts/preview.py` | Regenera la vista previa HTML a partir del README existente. |
| `python3 scripts/theme_preview.py` | Genera el catálogo `themes/theme.md` y sus imágenes en `assets/themes/`. Se ejecuta por separado. |
| `python3 scripts/stats.py` | Consulta el calendario visible de `profile.github` y genera la tarjeta local. |
| `python3 scripts/build_profile.py --readme-only` | Actualiza el README y la maqueta con recursos existentes. Útil después de generar la tarjeta local. |

La generación normal conserva una huella de las fuentes y los GIF en `assets/.profile-build.json`. Así, cambiar un título o párrafo no obliga a animar otra vez los iconos. Incluye este archivo al subir los recursos generados.

## Crear un icono

```sh
python3 scripts/icon.py mi-logo.png mi-herramienta --position 22
```

Acepta PNG transparente o SVG si FFmpeg puede convertirlo. Crea un GIF en `assets/gif/icons/` e imprime una etiqueta HTML para pegar en `content/tools.md`. `--position` desfasa la animación. Guarda la fuente con el mismo ID en `assets/icons/` si quieres que el generador reconstruya el GIF al cambiar de tema.

## Crear una barra o botón independiente

```sh
python3 scripts/ui.py window lab "lab.txt" --color "#ff82c1"
python3 scripts/ui.py button blog Blog --icon web --style dock
```

Las barras y los botones se guardan en `assets/windows/` y `assets/buttons/`. Para una ventana administrada por el perfil, usa `config.json` y su fragmento en `content/`. Para un botón adicional, añade su imagen y enlace en `content/dock.md`. Los botones pueden usar los estilos `dock` y `classic`, y los iconos `web`, `linkedin`, `folder`, `pulse` y `terminal`. Usa `--force` si quieres reemplazar un recurso del mismo nombre.

## Actualizar la tarjeta local

Define `GH_TOKEN` en tu entorno y ejecuta `python3 scripts/stats.py`. No guardes el token en el repositorio. El SVG se guarda en `assets/stats/activity.svg` y queda identificado con la cuenta consultada. Si cambias `profile.github`, genera otra tarjeta para que el README muestre las cifras de esa cuenta. [Ver la configuración completa](../INSTALACION.md#estadísticas).
