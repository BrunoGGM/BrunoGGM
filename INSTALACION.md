# Instalar y mantener Bruno.OS

Si el perfil ya está publicado, empieza por **Editar el perfil**. Usa **Instalar desde el ZIP** si vas a montar Bruno.OS en un repositorio vacío o restaurarlo desde una copia.

## Editar el perfil

| Quiero cambiar… | Dónde lo edito |
| --- | --- |
| Mi presentación y `profile.ts` | `README.md` |
| El texto de `me.txt` | Los párrafos bajo la imagen `assets/windows/me.svg` en `README.md` |
| El color o el título de una ventana | El SVG correspondiente en `assets/windows/`. Si cambias el título, actualiza también su texto alternativo en el README. |
| El orden de las tecnologías | Las etiquetas `img` bajo `~/toolbox` en el README. Hay tres bloques de siete, siete y cuatro iconos, sin títulos visibles. En pantallas estrechas, los iconos pueden repartirse en varias líneas. |
| Un GIF o un icono animado | `assets/gif/`. Cada tecnología tiene su carpeta en `assets/gif/icons/`. Los SVG de origen están en `assets/icons/`. |
| El destino de un botón | El atributo `href` del acceso en el README. Su imagen está en `assets/buttons/`. |

### Cambiar el tema

Edita únicamente `config.json` y selecciona un tema y una variante disponibles:

```json
{
  "theme": "catppuccin",
  "variant": "light"
}
```

Las variantes son `light`, `muted` y `outlined`. Los temas disponibles están definidos por las claves de `themes/themes.json`. Desde la raíz ejecuta:

```sh
python3 scripts/generate_theme.py
```

Este comando valida la configuración, regenera las ventanas, botones, GIFs, maqueta y referencias cromáticas del README. Repite el mismo comando dos veces para comprobar que no produce cambios innecesarios. Al subir el cambio de `config.json` a `main`, el workflow `Update Bruno.OS theme` genera y publica automáticamente los assets. También puede ejecutarse manualmente desde Actions. Para recuperar una configuración anterior, restaura el `config.json` anterior o usa `git checkout <commit> -- config.json`.

Para añadir un tema, añade una clave nueva en `themes/themes.json` con las mismas variantes y las seis claves `color1` a `color6`. Las variantes `light` y `muted` usan cadenas hexadecimales; `outlined` usa objetos `{ "background": "#...", "accent": "#..." }`. No es necesario modificar los scripts.

### Crear recursos y revisar cambios

Desde la raíz del repositorio, puedes generar una barra, un botón o un icono:

```sh
python3 scripts/ui.py window lab "~/bruno/lab.txt"
python3 scripts/ui.py button blog Blog --icon web
python3 scripts/icon.py mi-logo.png mi-herramienta --position 22
python3 scripts/preview.py
```

Para el tercer comando necesitas un PNG transparente y [Pillow](https://pypi.org/project/Pillow/). Pega la etiqueta que imprime el generador en la sección correspondiente del README. Los comandos y sus opciones están en [la guía de scripts](scripts/README.md).

Abre `preview/index.html` para revisar la maqueta local. Regenera ese archivo después de editar el README. Antes de guardar, comprueba también la pestaña **Preview** de GitHub y el ancho en móvil. La maqueta usa su propia hoja CSS y GitHub aplica sus estilos al perfil.

## Instalar desde el ZIP

1. Descomprime el ZIP y conserva una copia del README anterior.
2. Copia `README.md` y `assets/` en la raíz de tu repositorio público `BrunoGGM/BrunoGGM`. Conserva las rutas y las mayúsculas.
3. Copia `scripts/`, `preview/` y `docs/` si quieres usar los generadores, la maqueta o la configuración opcional. Conserva la documentación de créditos y licencia.
4. Revisa que las imágenes carguen en **Preview** y guarda los cambios en la rama principal.

## Estadísticas

La racha visible y las tarjetas desplegables leen datos de servicios externos. Si una tarjeta falla, el botón **Activity** abre el historial de contribuciones en GitHub.

Para usar la tarjeta local opcional, copia [el flujo de ejemplo](docs/stats.yml.example) a `.github/workflows/stats.yml` y conserva `scripts/stats.py`. Con Actions habilitado y permiso de escritura en `contents`, ejecuta **Bruno OS stats**. Cuando aparezca `assets/stats/activity.svg`, cambia el `src` de la tarjeta de racha en el README a esa ruta. El flujo se ejecuta diariamente a las 22:17 UTC y crea un commit si cambian las cifras. También se puede ejecutar manualmente. La racha se calcula hasta el día actual en UTC.

## Créditos

- Iconos de Devicon. Consulta [su licencia](docs/DEVICON-LICENSE.txt). Las marcas pertenecen a sus titulares.
- GIF del README original. Consulta [los enlaces de origen](docs/GIF.md).
- Logotipos adicionales de [Iconify Logos](https://icon-sets.iconify.design/logos/) (Pinia), [Simple Icons](https://simpleicons.org/) (daisyUI, Inertia y GitHub) y [Lobe Icons](https://github.com/lobehub/lobe-icons) (Codex, Claude Code, LM Studio y MCP). El icono genérico de REST API es [Braces de Lucide](https://lucide.dev/icons/braces).
- Bandera de México de [flag-icons](https://github.com/lipis/flag-icons). Consulta [su licencia](docs/FLAG-ICONS-LICENSE.txt).
