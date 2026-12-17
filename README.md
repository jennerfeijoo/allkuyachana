# Allku Yachana

[Web pública](https://jennerfeijoo.github.io/allkuyachana/) · Biblioteca de educación y comportamiento canino en español.

## Mantenimiento

GitHub Pages sirve los archivos estáticos de la raíz de la rama `main`. El navegador carga las imágenes WebP, los iconos y la fuente desde el propio sitio.

1. Edita el contenido de `_src/guias.txt`, `_src/textos/` o `_src/recursos.py`. Cada cabecera de guía comienza con `@ ` y contiene el nombre de archivo sin extensión, tema, título, descripción y referencias separados por barras verticales. El prefijo `# ` indica un subtítulo, `- ` un paso y `! ` una nota.
2. Para actualizar el directorio, revisa la [nomenclatura de la FCI](https://www.fci.be/es/nomenclature/) y `_src/razas.json`. Cada fila guarda nombre, número de estándar, grupo, origen, sección, denominaciones alternativas, ruta de ficha y estado provisional. Las notas prácticas se mantienen en `_src/recursos.py`.
3. En `_src/preguntas.json` cada pregunta va seguida de la solución y tres distractores. El generador añade los ejercicios de glosario y clasificación. Si cambia el orden del banco, incrementa la versión de almacenamiento en `assets/test.js`.
4. Desde la raíz, ejecuta `python _src/build.py` con Python 3.10 o posterior. El generador usa la biblioteca estándar y crea las páginas HTML, el índice de búsqueda, el test y el mapa del sitio.
5. Previsualiza con `python -m http.server 8000 --bind 127.0.0.1` y abre [la portada local](http://127.0.0.1:8000/). Comprueba enlaces, filtros y test antes de publicar los fuentes y los archivos generados juntos.

Los marcadores y resultados se guardan en localStorage. La bibliografía, licencias y créditos aparecen en [Fuentes](https://jennerfeijoo.github.io/allkuyachana/fuentes.html). No se distribuyen los libros consultados.
