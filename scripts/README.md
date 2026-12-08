# Taller de Bruno.OS

Ejecuta los comandos desde la raíz del repositorio con Python 3.10 o posterior. Los generadores imprimen la etiqueta que debes pegar en README.md. Así eliges dónde va cada pieza. Usa `--help` para consultar opciones y `--force` solo cuando quieras reemplazar un recurso.

## generate_theme.py · cambiar el tema completo

Edita `config.json` y ejecuta:

```sh
python3 scripts/generate_theme.py
```

El comando valida `theme` y `variant`, carga `themes/themes.json` y regenera ventanas, botones, GIFs de iconos, la maqueta y las referencias cromáticas del README. Las barras de las ventanas consumen `color1` a `color6` en orden de aparición en el perfil y vuelven a `color1` solo al terminar la paleta. El texto generado es negro o blanco según el fondo de cada ventana o tarjeta; los colores de acento de las paletas se conservan para elementos decorativos. Es determinista y puede ejecutarse varias veces.

## icon.py · animar un logotipo

Es el único script que requiere Pillow. Usa un PNG transparente, preferiblemente de 128 px o más. Si tienes un SVG, expórtalo primero a PNG.

```sh
python3 -m pip install "Pillow>=10"
python3 scripts/icon.py mi-logo.png rust --position 23
```

Crea assets/gif/icons/rust/rust.gif con rebote, brillo y destello. La posición empieza en cero y desfasa la animación según una cuadrícula de seis columnas. Pega la etiqueta dentro de toolbox. Conserva el original en assets/icons.

## ui.py · ventanas y botones

```sh
python3 scripts/ui.py window lab "~/bruno/lab.txt"
python3 scripts/ui.py button blog Blog --icon web
```

La ventana genera una barra en assets/windows. Coloca debajo texto o una tabla HTML. Los controles de ventana son decorativos. El botón se guarda en assets/buttons. Para hacerlo clicable, añade el destino en el README.

```html
<a href="https://soybru.no/"><img src="assets/buttons/blog.svg" width="158" alt="Blog"></a>
```

Elige web, linkedin, folder, pulse o terminal. Para añadir otro dibujo, amplía el diccionario icons en ui.py con formas SVG centradas en el origen. Los nombres de archivo admiten minúsculas ASCII, números, guiones y guiones bajos.

## preview.py · revisar cambios

Ejecuta `python3 scripts/preview.py` y abre preview/index.html. El script sobrescribe la maqueta a partir del README. Edita el README y no el HTML generado. Solo interpreta esta plantilla y sus bloques TypeScript. Comprueba también la vista previa de GitHub porque aplica estilos propios.

## theme_preview.py · visualizar todas las paletas

```sh
python3 scripts/theme_preview.py
```

Genera `themes/theme.md` y las imágenes SVG de `assets/themes`. La página muestra los temas en filas de dos y los seis colores de cada variante `light`, `muted` y `outlined` en bloques de tres colores.

## stats.py · estadísticas opcionales

El perfil utiliza servicios externos por defecto. Para generar una tarjeta local, define GH_TOKEN en tu entorno y ejecuta `python3 scripts/stats.py`. Nunca guardes el token en el repositorio. Consulta el calendario visible de BrunoGGM mediante GraphQL y sobrescribe assets/stats/activity.svg con el total y las rachas en UTC. No cambia el README. Para enlazar la tarjeta o programar su actualización consulta INSTALACION.md.

## Cambiar el estilo de los accesos

Todos los botones tienen un lienzo de 260 × 78. Muéstralos a 160 × 48 en el README. El estilo predeterminado `dock` usa fondo oscuro, icono de color y flecha. Con `classic` recuperas el fondo de color. El texto se ajusta hasta 20 caracteres, aunque conviene usar etiquetas cortas.

```sh
python3 scripts/ui.py button repos Repositories --icon folder --style dock --force
python3 scripts/ui.py button web Website --icon web --style classic --force
python3 scripts/preview.py
```

Si conservas el nombre del archivo, el enlace existente seguirá funcionando.
