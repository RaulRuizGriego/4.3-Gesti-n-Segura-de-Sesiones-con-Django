# Capturas de evidencia

Con el servidor en marcha (`python manage.py runserver`), toma una captura por prueba y guárdala en esta carpeta con el nombre indicado.
Para la prueba 5, abre el inspector (F12 → pestaña Elementos) y selecciona el recuadro «Texto que recibió el servidor».

| Archivo | URL | Qué debe verse |
|---|---|---|
| `1_entrada_valida.png` | `http://127.0.0.1:8000/catalogo/?titulo=Roma` | «Resultados para «Roma»» con 1 película |
| `2a_invalida_vacio.png` | `http://127.0.0.1:8000/catalogo/?titulo=` | Mensaje «Escribe el título…» |
| `2b_invalida_longitud.png` | título de 81 letras `a` escrito en el formulario | Mensaje «no puede pasar de 80 caracteres» |
| `2c_invalida_formato.png` | `http://127.0.0.1:8000/catalogo/?titulo=roma%3D1` | Mensaje «Usa solo letras…» |
| `3_con_coincidencias.png` | `http://127.0.0.1:8000/catalogo/?titulo=Ocean%27s` | *Ocean's Eleven* |
| `4_sin_coincidencias.png` | `http://127.0.0.1:8000/catalogo/?titulo=Harry+Potter` | «Ninguna película coincide…» |
| `5_escapado.png` | `http://127.0.0.1:8000/catalogo/?titulo=%3Cb%3EHola%3C%2Fb%3E+%26+adi%C3%B3s` | `<b>Hola</b> & adiós` como texto, con el inspector mostrando `&lt;b&gt;…&amp;…` |
| `6_sql.png` | `http://127.0.0.1:8000/catalogo/?titulo=%27%3B+DROP+TABLE+peliculas_pelicula%3B+--` | 0 resultados (y la tabla sigue con 9 películas en el admin) |
