"""MEDIDA 1 · VALIDACIÓN DE ENTRADAS (se ejecuta en el servidor).

Campos del formulario de búsqueda y sus reglas:

| Campo   | ¿Obligatorio? | Tipo            | Límites / formato                                          |
|---------|---------------|-----------------|------------------------------------------------------------|
| titulo  | Sí            | texto           | 2 a 80 caracteres; letras, números, espacios y . , : ; ' ¿ ? ¡ ! & - |
| genero  | No            | opción de lista | solo valores del catálogo (drama, comedia, ...)            |
| desde   | No            | entero          | entre 1900 y 2100                                          |
"""
from django import forms
from django.core.validators import RegexValidator

# Puntuación que sí aparece en títulos reales: ¿Quién...?, Ocean's, Pain & Gain, Coco: ...
SOLO_TEXTO_DE_TITULO = RegexValidator(
    regex=r"^[\w\s.,:;'¿?¡!&\-]+$",
    message="Usa solo letras, números, espacios y puntuación básica (. , : ; ' ¿ ? ¡ ! & -).",
)


class BusquedaForm(forms.Form):
    titulo = forms.CharField(
        label="Título de la película",
        min_length=2,
        max_length=80,
        strip=True,
        validators=[SOLO_TEXTO_DE_TITULO],
        error_messages={
            "required": "Escribe el título (o parte del título) que buscas.",
            "min_length": "El título debe tener al menos 2 caracteres.",
            "max_length": "El título no puede pasar de 80 caracteres.",
        },
    )
    genero = forms.ChoiceField(
        label="Género",
        required=False,
        choices=[("", "Cualquiera")] + [
            ("drama", "Drama"),
            ("comedia", "Comedia"),
            ("fantasia", "Fantasía"),
            ("animacion", "Animación"),
            ("crimen", "Crimen"),
        ],
        error_messages={"invalid_choice": "Elige un género de la lista."},
    )
    desde = forms.IntegerField(
        label="Estrenada desde",
        required=False,
        min_value=1900,
        max_value=2100,
        error_messages={
            "invalid": "El año debe ser un número entero.",
            "min_value": "El año no puede ser menor que 1900.",
            "max_value": "El año no puede ser mayor que 2100.",
        },
    )
