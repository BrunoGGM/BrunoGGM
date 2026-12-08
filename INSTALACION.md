# Instalar y mantener Bruno.OS

## Editar el perfil

| Quiero cambiar… | Dónde lo edito |
| --- | --- |
| Nombre, marca, usuario de GitHub y contacto | `config.json`, en `profile` |
| Títulos y tamaño de las ventanas | `config.json`, en `windows` |
| Orden y columnas | `config.json`, en `layout` |
| Presentación, bloque TypeScript y texto de `me.txt` | `content/about.md`, `content/profile.md` y `content/me.md` |
| Contribuciones | `content/open_source.md` |
| Orden de los GIF del inventario | `content/tools.md` |
| Dock, iconos y destinos | `windows.dock` en `config.json` |
| Una animación original | `assets/gif/`. Para generar un icono a partir de su fuente SVG, usa `assets/icons/`. |
| Tema y variante | `theme` y `variant` en `config.json` |

El README y la vista previa se generan a partir de estos archivos. Si editas directamente un resultado generado, el próximo build puede sobrescribirlo.

### Personalizar la identidad

La identidad, las ventanas y el orden ya están definidos en `config.json`. Para personalizar una copia, cambia los valores de `profile` por los tuyos. Este ejemplo muestra solo esa parte del archivo:

```json
{
  "theme": "ancestralRelic",
  "variant": "light",
  "profile": {
    "brand": "NOMBRE DE TU ESCRITORIO",
    "name": "Tu nombre completo",
    "github": "tu-usuario",
    "website": "",
    "linkedin": ""
  }
}
```

Escribe el usuario de GitHub sin `@` ni enlace. El usuario alimenta el encabezado, las tarjetas externas y el generador opcional de estadísticas. Los enlaces del dock se editan directamente en `windows.dock.buttons`. Si omites un campo, se usa el valor predeterminado del proyecto. Al personalizar una copia, fija los enlaces de contacto con tus URL o déjalos como cadenas vacías para ocultarlos. Puedes indicar `first_name` si usas un nombre compuesto y `website_label` para personalizar la etiqueta de tu web.

Revisa los textos de `content/` y reemplaza la experiencia, la ubicación, las contribuciones y otros datos personales por los tuyos. Cambiar el usuario de GitHub actualiza los enlaces del perfil, pero los enlaces a proyectos o PR se editan en los fragmentos.

### Mover o añadir ventanas

Edita `layout` directamente en `config.json` si quieres cambiar el orden. [Los valores predeterminados](templates/defaults.json) sirven de referencia. Cada fila acepta uno o dos IDs. Una ventana ocupa el ancho completo. Dos se reparten el ancho por igual, salvo que indiques `widths` con dos porcentajes enteros que sumen 100. Quita un ID del layout para ocultar esa ventana.

Para añadir una ventana, crea `content/projects.md`, añade esta entrada dentro de `windows` y coloca `{"windows": ["projects"]}` donde quieras dentro de `layout`:

```json
"projects": {
  "title": "projects.md",
  "content": "content/projects.md",
  "color": "color4",
  "size": "small"
}
```

El ID también determina el archivo generado `assets/windows/projects.svg`. Puedes modificar el título sin renombrar archivos. El contenido de una ventana se guarda en un `.md` de `content/`. Los títulos pueden usar `{{brand}}`, `{{name}}` y `{{github}}` para reutilizar los valores del perfil.

### Tamaño y estilo de una ventana

Usa `windows.<id>.size` para elegir `small`, `medium` o `large`. Cambia el alto de la barra y el tamaño del título. El ancho sigue dependiendo de `layout`. Si omites el tamaño, se usa `medium`. Este perfil configura las ventanas en `small`.

Con la variante de tema `outlined`, la barra usa el fondo y el contorno del rol indicado en `color`. Las variantes `light` y `muted` usan un fondo de color plano.

### Personalizar el dock

Las entradas de `windows` pueden tener `type: "window"` o `type: "dock"`. Las ventanas normales usan título y archivo de contenido. El dock se define por completo en `config.json` y se coloca en `layout` por su ID.

- Usa `windows.dock.variant: "floating"` para la bandeja compacta con puntos debajo de los iconos. Las etiquetas se ocultan por defecto.
- Usa `"taskbar"` para la barra retro. Las etiquetas se muestran por defecto. El botón de GitHub conserva `"show_label": false` para mostrar solo el icono.
- Ajusta `windows.dock.size` a `"small"`, `"medium"` o `"large"`. En `floating`, `large` amplía el tamaño base un 35 %. En `taskbar`, `medium` y `large` tienen escalas propias con más espacio para las etiquetas. La barra selecciona versiones más compactas en pantallas estrechas. En este perfil está activo `taskbar` en `large`.
- Añade `"active": true` a un botón para mostrar un punto en `floating` o una raya en `taskbar`. Si usas `false` u omites el campo, se oculta el indicador. Es un indicador visual configurable.
- Reordena `buttons` para mover los accesos. Usa un ID distinto para cada uno. `label` da un nombre al enlace incluso cuando el texto está oculto.
- Pega una URL HTTP(S) en `href`. Se usa tal cual y puedes apuntarla al sitio que quieras. Si cambias tu usuario de GitHub, actualiza también los enlaces de los botones que apunten a tu perfil.
- Usa un icono incluido (`github`, `web`, `linkedin`, `folder`, `pulse` o `terminal`), o guarda un SVG autónomo en `assets/dock/icons/` y pega su ruta en `icon`. El color del botón acepta `neutral`, un rol del tema como `color1` o un hexadecimal. Tu SVG conserva sus propios colores.

El dock sigue la variante del tema. `light` y `muted` usan colores planos y `outlined` aplica el fondo y el contorno del rol de cada botón. Puedes combinar cualquier variante de tema con `floating` o `taskbar`.

Por ejemplo, después de guardar el archivo `assets/dock/icons/blog.svg`, añade esta entrada a `windows.dock.buttons`:

```json
{
  "id": "blog",
  "label": "Blog",
  "icon": "assets/dock/icons/blog.svg",
  "color": "#55C4C5",
  "href": "https://example.com/blog"
}
```

Ejecuta el generador para actualizar los SVG de los botones, el README y la vista previa. Cada acceso funciona como un enlace independiente.

### Generar y revisar antes de publicar

Instala las dependencias con Python 3.10 o posterior y asegúrate de tener FFmpeg disponible en el PATH para regenerar GIF a partir de SVG.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build_profile.py --check
python3 scripts/build_profile.py
```

Abre `preview/index.html` para revisar la maqueta local. Comprueba también el README en GitHub, que aplica sus propios estilos a las ventanas. El modo `--check` valida sin escribir. En [la guía de scripts](scripts/README.md) hay ejemplos para crear botones, iconos y otros recursos.

### Temas y publicación automática

Las variantes disponibles son `light`, `muted` y `outlined`. Las paletas viven en [themes/themes.json](themes/themes.json). Para actualizar solo el catálogo de temas y sus muestras ejecuta `python3 scripts/theme_preview.py`.

En este repositorio la rama principal es **`master`**. Cuando subes cambios de configuración o de los archivos fuente a esa rama, **Update Bruno.OS profile** valida, genera los archivos afectados y publica un commit si hay diferencias. También puedes ejecutarlo desde Actions. En una copia, el workflow usa la rama predeterminada del repositorio. Si la rama tiene restricciones de escritura, genera los archivos localmente y súbelos por el flujo habitual de tu repositorio.

## Instalar desde una copia o un ZIP

1. Conserva una copia de tu README anterior.
2. Copia el proyecto en la raíz del repositorio público de perfil, que debe tener el mismo nombre que tu usuario de GitHub.
3. Ajusta `config.json` y los fragmentos de `content/`. Valida y genera el perfil.
4. Revisa las imágenes y los enlaces y publica en la rama principal. Incluye el workflow si quieres regenerar el perfil automáticamente.

## Estadísticas

Por defecto, la racha visible y las tarjetas desplegables consultan servicios externos. Si una tarjeta falla, el botón **Activity** abre el calendario en GitHub.

Para activar la tarjeta local de rachas, cambia `stats.mode` a `local` en `config.json`. Define `GH_TOKEN` en el entorno y ejecuta `python3 scripts/stats.py`, seguido de `python3 scripts/build_profile.py --readme-only`. Hasta que haya un SVG para el usuario configurado, el perfil mostrará un enlace al calendario. Las tarjetas desplegables mantienen sus servicios externos.

Puedes programar esa actualización copiando [el flujo de ejemplo](docs/stats.yml.example) a `.github/workflows/stats.yml`. El flujo consulta el calendario visible, calcula las rachas en UTC y guarda la tarjeta si cambia. Se ejecuta a diario a las 22:17 UTC y se puede lanzar manualmente.

## Créditos

- Iconos de Devicon. Consulta [su licencia](docs/DEVICON-LICENSE.txt). Las marcas pertenecen a sus titulares.
- GIF del README original. Consulta [los enlaces de origen](docs/GIF.md).
- Logotipos adicionales de [Iconify Logos](https://icon-sets.iconify.design/logos/) (Pinia), [Simple Icons](https://simpleicons.org/) (daisyUI, Inertia y GitHub) y [Lobe Icons](https://github.com/lobehub/lobe-icons) (Codex, Claude Code, LM Studio y MCP). El icono genérico de REST API es [Braces de Lucide](https://lucide.dev/icons/braces).
- Bandera de México de [flag-icons](https://github.com/lipis/flag-icons). Consulta [su licencia](docs/FLAG-ICONS-LICENSE.txt).
