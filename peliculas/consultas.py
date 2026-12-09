"""MEDIDA 2 · CONSULTA PARAMETRIZADA.

La instrucción SQL se escribe con marcadores `%s` y los datos del usuario viajan
en una lista aparte. El controlador de la base de datos los une al ejecutar, de
modo que el texto escrito por la persona SIEMPRE se trata como dato y nunca como
parte de la instrucción.

Está escrita con SQL explícito (en lugar del ORM) para que la separación
"instrucción / parámetros" se vea de forma directa en el código.
"""
from .models import Pelicula


def _escapar_comodines(texto):
    """Evita que % y _ escritos por el usuario funcionen como comodines de LIKE."""
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def buscar_peliculas(titulo, genero="", desde=None):
    tabla = Pelicula._meta.db_table  # nombre fijo, no viene del usuario

    sql = (
        f"SELECT id, titulo, director, anio, genero FROM {tabla} "
        "WHERE titulo LIKE %s ESCAPE '\\'"
    )
    parametros = [f"%{_escapar_comodines(titulo)}%"]

    if genero:
        sql += " AND genero = %s"
        parametros.append(genero)
    if desde is not None:
        sql += " AND anio >= %s"
        parametros.append(desde)

    sql += " ORDER BY titulo"

    # Instrucción y parámetros se entregan por separado.
    return list(Pelicula.objects.raw(sql, parametros))
