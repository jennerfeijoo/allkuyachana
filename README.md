# Allku Yachana

[Web pública](https://jennerfeijoo.github.io/allkuyachana/) · Biblioteca de educación y comportamiento canino en [español](https://jennerfeijoo.github.io/allkuyachana/), [inglés](https://jennerfeijoo.github.io/allkuyachana/en/) y [danés](https://jennerfeijoo.github.io/allkuyachana/da/).

## Mantenimiento

GitHub Pages sirve los archivos estáticos de la raíz de la rama `main`. El navegador carga las imágenes WebP, los iconos y la fuente desde el propio sitio.

1. Edita el contenido de `_src/guias.txt`, `_src/textos/` o `_src/recursos.py`. Cada cabecera de guía comienza con `@ ` y contiene el nombre de archivo sin extensión, tema, título, descripción y referencias separados por barras verticales. El prefijo `# ` indica un subtítulo, `- ` un paso y `! ` una nota.
2. Para actualizar el directorio, revisa la [nomenclatura de la FCI](https://www.fci.be/es/nomenclature/) y `_src/razas.json`. Cada fila guarda nombre, número de estándar, grupo, origen, sección, denominaciones alternativas, ruta de ficha y estado provisional. Las notas prácticas se mantienen en `_src/recursos.py`.
3. En `_src/preguntas.json` cada pregunta va seguida de la solución y tres distractores. El generador añade los ejercicios de glosario y clasificación. Si cambia el orden del banco, incrementa la versión de almacenamiento en `assets/test.js`.
4. Actualiza las referencias en `_src/bibliografia.py` y los enlaces profesionales de `_src/recursos.py`. Cada guía cita identificadores que enlazan con entradas en la bibliografía del idioma elegido.
5. Mantén las traducciones en `_src/locales/en.json` y `_src/locales/da.json`. La clave es el texto español con los espacios normalizados. Las filas de `_src/locales/interface.txt` tienen el formato `español|inglés|danés` y prioridad sobre los JSON. Las denominaciones de las razas y las etiquetas del directorio están en `_src/locales/breeds.json`, con el número de estándar como identificador de cada raza. El generador indica qué textos faltan y falla si falta alguno.

## Generación y pruebas

Con Python 3.10 o posterior, ejecuta desde la raíz del repositorio lo siguiente.

```sh
python -m pip install -r _src/requirements.txt
python _src/build.py
python _src/verify.py
python -m http.server 8000 --bind 127.0.0.1
```

El generador crea los HTML, los índices de búsqueda, los bancos del test y el mapa del sitio. La verificación comprueba enlaces y anclas internos, rutas del selector, metadatos de idioma, identificadores de razas y referencias, y la correspondencia de los índices y tests entre las tres ediciones.

Abre [la portada local](http://127.0.0.1:8000/). Prueba los filtros, el buscador y el cambio de idioma durante una ronda. Publica los archivos fuente y los generados juntos en `main`.

Los marcadores y resultados se guardan en localStorage y se comparten entre idiomas en el mismo navegador. La [bibliografía](https://jennerfeijoo.github.io/allkuyachana/fuentes.html) incluye también los créditos y las licencias. No se distribuyen los libros consultados.
