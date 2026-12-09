from django.db import models


class Pelicula(models.Model):
    GENEROS = [
        ("drama", "Drama"),
        ("comedia", "Comedia"),
        ("fantasia", "Fantasía"),
        ("animacion", "Animación"),
        ("crimen", "Crimen"),
    ]

    titulo = models.CharField(max_length=150)
    director = models.CharField(max_length=100)
    anio = models.PositiveSmallIntegerField("año")
    genero = models.CharField(max_length=20, choices=GENEROS)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} ({self.anio})"
