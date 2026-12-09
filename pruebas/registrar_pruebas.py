"""Ejecuta los casos de prueba contra la base de datos real y arma la tabla
entrada / esperado / observado para pegarla en la documentación.

Uso (con la base migrada y los datos cargados):
    python manage.py shell < pruebas/registrar_pruebas.py
"""
from django.test import Client

cliente = Client()

# (nombre, parámetros GET, fragmento esperado en la respuesta, descripción del esperado)
CASOS = [
    ("1 Entrada válida", {"titulo": "Roma"}, "Resultados para «Roma»", "acepta y lista resultados"),
    ("2a Inválida: vacío", {"titulo": ""}, "Escribe el título (o parte del título) que buscas.", "mensaje de campo obligatorio"),
    ("2b Inválida: 81 caracteres", {"titulo": "a" * 81}, "no puede pasar de 80 caracteres", "mensaje de longitud"),
    ("2c Inválida: carácter prohibido", {"titulo": "roma=1"}, "Usa solo letras, números", "mensaje de formato"),
    ("2d Inválida: año no numérico", {"titulo": "Roma", "desde": "abc"}, "El año debe ser un número entero.", "mensaje de tipo"),
    ("3a Con coincidencias", {"titulo": "Ocean's"}, "Steven Soderbergh", "devuelve Ocean's Eleven"),
    ("3b Con coincidencias (¿?)", {"titulo": "¿Quién engañó"}, "Robert Zemeckis", "devuelve Roger Rabbit"),
    ("4 Sin coincidencias", {"titulo": "Harry Potter"}, "Ninguna película coincide", "mensaje de vacío"),
    ("5a Escapado: &", {"titulo": "Tom & Jerry"}, "Resultados para «Tom &amp; Jerry»", "& se muestra como &amp;"),
    ("5b Escapado: etiqueta HTML", {"titulo": "<b>Hola</b> & adiós"}, "&lt;b&gt;Hola&lt;/b&gt; &amp; adiós", "se ve como texto, no como <b>"),
    ("6 SQL que pasa la validación", {"titulo": "'; DROP TABLE peliculas_pelicula; --"}, "Ninguna película coincide", "0 resultados, la tabla sigue intacta"),
]

print("| Prueba | Entrada | Esperado | Observado |")
print("|---|---|---|---|")
for nombre, params, fragmento, esperado in CASOS:
    html = cliente.get("/catalogo/", params).content.decode()
    observado = "OK" if fragmento in html else "FALLA"
    entrada = ", ".join(f"{k}={str(v)[:28]!r}" for k, v in params.items())
    print(f"| {nombre} | `{entrada}` | {esperado} | {observado} |")

from peliculas.models import Pelicula
print(f"\nRegistros en la tabla tras las pruebas: {Pelicula.objects.count()} (debe seguir siendo 9)")
