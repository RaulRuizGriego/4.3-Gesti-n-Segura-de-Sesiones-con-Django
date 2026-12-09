# Inyección SQL y XSS en una aplicación Django

Proyecto: **Videoclub**, un catálogo de películas con búsqueda por título.
Las tres medidas que se estudian (validación, consulta parametrizada y escapado) están aplicadas en el código y comprobadas con pruebas automáticas.

---

## 1. Fuentes consultadas

1. Documentación de Django, *Security in Django* (secciones de protección contra XSS e inyección SQL). <https://docs.djangoproject.com/en/5.2/topics/security/>
2. Documentación de Django, *Form and field validation*. <https://docs.djangoproject.com/en/5.2/ref/forms/validation/>
3. Documentación de Django, *Performing raw SQL queries* (uso de `%s` y lista de parámetros). <https://docs.djangoproject.com/en/5.2/topics/db/sql/>
4. Documentación de Django, *Automatic HTML escaping* (plantillas). <https://docs.djangoproject.com/en/5.2/ref/templates/language/#automatic-html-escaping>
5. OWASP, *SQL Injection Prevention Cheat Sheet* (secciones *Primary Defenses* y *Parameterized Queries*). <https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html>

Qué protecciones ofrece Django según estas lecturas: el ORM envía los valores como parámetros y no los mezcla con el SQL; el sistema de plantillas escapa por defecto `<`, `>`, `&`, `"` y `'`; y los formularios validan los datos en el servidor y devuelven errores asociados a cada campo.

---

## 2. Las vulnerabilidades, paso a paso

### 2.1 Inyección SQL

| Pregunta | Respuesta |
|---|---|
| ¿Por dónde entra el dato? | Por el parámetro `titulo` de la URL `/catalogo/?titulo=...`, que llega desde el formulario o desde Postman. |
| ¿Qué componente lo procesa y dónde está el riesgo? | La función `buscar_peliculas()` arma la consulta a SQLite. El riesgo aparece si el texto se pega dentro de la cadena SQL: la base de datos ya no distingue qué es instrucción y qué es dato, y ejecuta como código lo que alguien escribió. |
| ¿Qué consecuencia podría tener? | Leer datos que la búsqueda no debería mostrar (usuarios, contraseñas), modificarlos o borrarlos, o saltarse los filtros de la aplicación. |
| ¿Qué medida corresponde y cómo se verifica? | **Consulta parametrizada**: el SQL lleva marcadores `%s` y los valores van en una lista aparte. Se verifica buscando `'; DROP TABLE peliculas_pelicula; --` (pasa la validación porque solo usa caracteres permitidos): devuelve 0 resultados y la tabla conserva sus 9 registros. |

**Código vulnerable (no está en el proyecto, solo como contraste):**

```python
# MAL: el dato del usuario se vuelve parte de la instrucción SQL
sql = f"SELECT * FROM peliculas_pelicula WHERE titulo LIKE '%{titulo}%'"
Pelicula.objects.raw(sql)
```

**Código del proyecto** — `peliculas/consultas.py`:

```python
sql = (
    f"SELECT id, titulo, director, anio, genero FROM {tabla} "
    "WHERE titulo LIKE %s ESCAPE '\\'"
)
parametros = [f"%{_escapar_comodines(titulo)}%"]
...
return list(Pelicula.objects.raw(sql, parametros))   # instrucción y parámetros por separado
```

Dos detalles: `tabla` sale de `Pelicula._meta.db_table` (un nombre fijo, nunca del usuario), y `_escapar_comodines()` evita que un `%` o `_` escrito por la persona funcione como comodín de `LIKE`.

### 2.2 Cross-Site Scripting (XSS)

| Pregunta | Respuesta |
|---|---|
| ¿Por dónde entra el dato? | Por el mismo parámetro `titulo`, porque la página lo vuelve a mostrar («Resultados para …» y «Texto que recibió el servidor»). |
| ¿Qué componente lo procesa y dónde está el riesgo? | La plantilla `buscar.html`. El riesgo aparece si el texto se inserta sin escapar (por ejemplo con `\|safe` o `mark_safe`): el navegador interpretaría `<script>` como código y no como texto. |
| ¿Qué consecuencia podría tener? | Se ejecutaría JavaScript ajeno en el navegador de la víctima: robo de sesión, redirección a un sitio falso o acciones en su nombre. Bastaría con que abriera un enlace como `/catalogo/?titulo=<script>…</script>`. |
| ¿Qué medida corresponde y cómo se verifica? | **Escapado de salida**: `{{ variable }}` convierte `<`, `>`, `&`, `"` y `'` en entidades HTML. Se verifica escribiendo `<b>Hola</b> & adiós` y abriendo el inspector: debe verse `&lt;b&gt;Hola&lt;/b&gt; &amp; adiós` y no existir ningún elemento `<b>`. |

**Código del proyecto** — `peliculas/templates/peliculas/buscar.html`:

```html
<p class="eco-valor" id="texto-recibido">{{ texto_recibido }}</p>
<h2 id="titulo-resultados">Resultados para «{{ titulo_buscado }}»</h2>
```

En la plantilla no se usa `|safe`, `mark_safe` ni `{% autoescape off %}`.

### 2.3 Entradas sin validar

| Pregunta | Respuesta |
|---|---|
| ¿Por dónde entra el dato? | Por los tres campos del formulario: `titulo`, `genero` y `desde`. |
| ¿Qué componente lo procesa y dónde está el riesgo? | La vista `buscar()`, si usara los valores sin comprobar que existan, que sean del tipo esperado o que respeten un límite. Cualquier cosa escrita llegaría tal cual a la consulta y a la página. |
| ¿Qué consecuencia podría tener? | Textos enormes que encarecen la consulta, errores por tipos inesperados y más oportunidades para que funcionen los otros dos ataques. |
| ¿Qué medida corresponde y cómo se verifica? | **Validación en el servidor** con un formulario de Django, antes de consultar la base de datos. Se verifica dejando el título vacío, pasando de 80 caracteres, usando un carácter prohibido o un año no numérico: cada caso debe rechazarse con un mensaje claro. |

Reglas definidas — `peliculas/forms.py`:

| Campo | ¿Obligatorio? | Tipo | Límites / formato |
|---|---|---|---|
| `titulo` | Sí | Texto | 2 a 80 caracteres (se recortan espacios); letras, números, espacios y `. , : ; ' ¿ ? ¡ ! & -` |
| `genero` | No | Opción de lista | Solo drama, comedia, fantasía, animación o crimen |
| `desde` | No | Entero | Entre 1900 y 2100 |

En `peliculas/views.py` la validación ocurre antes de cualquier consulta:

```python
if form.is_bound and form.is_valid():
    ...
    resultados = buscar_peliculas(titulo, datos["genero"], datos["desde"])
```

---

## 3. Recorrido del dato

```
Persona ──► Formulario / Postman      GET /catalogo/?titulo=...&genero=...&desde=...
                │
                ▼
        Vista buscar()                      peliculas/views.py
                │
   (1) Validación  BusquedaForm.is_valid()  peliculas/forms.py
        ├─ inválido ─► mensaje por campo ─► plantilla  (no se consulta la base)
        └─ válido
                │
   (2) Consulta parametrizada               peliculas/consultas.py
        SQL con %s  +  lista de parámetros ──► SQLite
                │
                ▼
   (3) Plantilla buscar.html                {{ variable }}  (escapado automático)
                │
                ▼
        Navegador: < > & aparecen como texto
```

Las tres medidas se complementan: la validación reduce lo que puede entrar, la parametrización protege la base de datos y el escapado protege al navegador. Ninguna reemplaza a las otras: en la prueba 6 la carga SQL pasa la validación y es la parametrización la que la neutraliza; en la prueba 5b la etiqueta HTML es rechazada por la validación y, aun así, se escapa al mostrarla.

---

## 4. Dónde está cada medida en el código

| Medida | Archivo | Fragmento |
|---|---|---|
| Validación de entradas | `peliculas/forms.py` | `class BusquedaForm` |
| Validación antes de procesar | `peliculas/views.py` | `if form.is_bound and form.is_valid():` |
| Consulta parametrizada | `peliculas/consultas.py` | `Pelicula.objects.raw(sql, parametros)` |
| Escapado en HTML | `peliculas/templates/peliculas/buscar.html` | `{{ texto_recibido }}`, `{{ titulo_buscado }}` |
| Pruebas automáticas | `peliculas/tests.py` | `class CatalogoSeguroTests` (18 pruebas) |

---

## 5. Pruebas y resultados

Resultado de `python manage.py shell < pruebas/registrar_pruebas.py` con los datos de prueba cargados:

| Prueba | Entrada | Esperado | Observado |
|---|---|---|---|
| 1 Entrada válida | `titulo='Roma'` | acepta y lista resultados | OK |
| 2a Inválida: vacío | `titulo=''` | mensaje de campo obligatorio | OK |
| 2b Inválida: 81 caracteres | `titulo='a'` × 81 | mensaje de longitud | OK |
| 2c Inválida: carácter prohibido | `titulo='roma=1'` | mensaje de formato | OK |
| 2d Inválida: año no numérico | `titulo='Roma', desde='abc'` | mensaje de tipo | OK |
| 3a Con coincidencias | `titulo="Ocean's"` | devuelve *Ocean's Eleven* | OK |
| 3b Con coincidencias (¿?) | `titulo='¿Quién engañó'` | devuelve *Roger Rabbit* | OK |
| 4 Sin coincidencias | `titulo='Harry Potter'` | mensaje de vacío | OK |
| 5a Escapado: & | `titulo='Tom & Jerry'` | `&` se muestra como `&amp;` | OK |
| 5b Escapado: etiqueta HTML | `titulo='<b>Hola</b> & adiós'` | se ve como texto, no como `<b>` | OK |
| 6 SQL que pasa la validación | `titulo="'; DROP TABLE peliculas_pelicula; --"` | 0 resultados, tabla intacta | OK |

Tras las pruebas la tabla conserva sus 9 registros. Además, `python manage.py test` ejecuta 18 pruebas automáticas, todas correctas.

Las capturas de pantalla de cada prueba están en la carpeta `capturas/` (ver `capturas/LEEME.md`).
