# Bruno.OS · instalación

1. Descomprime el ZIP. Guarda una copia de tu README anterior.
2. En el repositorio público BrunoGGM/BrunoGGM, coloca README.md y assets/ en la raíz. Evita crear otra carpeta BrunoGGM dentro del repositorio. Conserva la estructura y las mayúsculas.
3. Revisa la pestaña Preview de GitHub y guarda los cambios. No hace falta instalar dependencias.
4. El resto de las carpetas es opcional. Conserva los créditos y la licencia de Devicon.

## Qué editar

- README.md contiene los textos, enlaces, tamaños, columnas y el objeto TypeScript. Los símbolos de ventana son decorativos.
- assets/gif/ contiene un directorio por animación. Reemplaza el archivo conservando el nombre o cambia la ruta en el README.
- assets/gif/icons/ contiene las animaciones individuales. assets/icons/ conserva los SVG originales para volver a la versión estática. Para ello cambia la ruta del GIF en README.md por assets/icons/nombre.svg. Para mover un icono, mueve su etiqueta img.
- assets/windows/ contiene las ocho barras. Cada SVG incluye su propio CSS. Cambia el texto, el color de fondo o la tipografía allí y actualiza el texto alternativo en README.md.
- preview/index.html es una maqueta local responsive. Ábrela con internet para cargar las estadísticas. Su CSS vive en preview/desktop.css. GitHub aplica sus propios estilos al README, especialmente en tablas y pantallas pequeñas.
- Después de editar, ejecuta `python3 scripts/preview.py` desde la raíz para actualizar la maqueta. Este conversor solo entiende el HTML y los bloques TypeScript de esta plantilla. Los cambios en los SVG se ven al recargar.

## Estadísticas

El README usa las direcciones de tu perfil anterior, con otros colores. La racha está visible. Las otras dos tarjetas se despliegan. Los proveedores pueden fallar, limitar solicitudes o mostrar datos en caché. El acceso Activity abre GitHub directamente. No hay números congelados ni automatizaciones activas.

### Alternativa para la racha

Si prefieres un SVG propio, incluye scripts/stats.py y copia docs/stats.yml.example a .github/workflows/stats.yml. Crea assets/stats/ si no existe. Habilita Actions y permite escritura del token en contents. Ejecuta Bruno OS stats desde Actions. Tras comprobar que aparece assets/stats/activity.svg, sustituye únicamente el src de la imagen de streak-stats en README.md por assets/stats/activity.svg.

El flujo opcional consulta el calendario visible de GitHub mediante GraphQL y guarda el SVG con un commit cuando cambia. Se ejecuta cada día a las 22:17 UTC y manualmente. Una rama protegida puede impedir el push. La racha cuenta días consecutivos hasta hoy UTC, por lo que puede diferir del proveedor externo. No necesita credenciales personales. No actives el flujo si no deseas commits automáticos.

## Créditos

- Iconos de Devicon, https://github.com/devicons/devicon. Licencia en docs/DEVICON-LICENSE.txt. Las marcas pertenecen a sus titulares.
- GIF recuperados del README original. Los derechos corresponden a sus autores. Orígenes en docs/GIF.md.
