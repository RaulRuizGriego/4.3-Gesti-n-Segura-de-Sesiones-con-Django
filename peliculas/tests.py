from django.test import TestCase
from django.urls import reverse

from .consultas import buscar_peliculas
from .models import Pelicula


class CatalogoSeguroTests(TestCase):
    fixtures = ["peliculas"]

    def buscar(self, **params):
        return self.client.get(reverse("buscar"), params)

    # ---- 1. Entrada válida ----
    def test_entrada_valida(self):
        r = self.buscar(titulo="Roma")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Resultados para «Roma»")
        self.assertContains(r, "Alfonso Cuarón")

    # ---- 2. Entrada inválida ----
    def test_titulo_vacio_rechazado(self):
        r = self.buscar(titulo="")
        self.assertContains(r, "Escribe el título (o parte del título) que buscas.")
        self.assertNotContains(r, "Resultados para")

    def test_titulo_demasiado_largo_rechazado(self):
        r = self.buscar(titulo="a" * 81)
        self.assertContains(r, "El título no puede pasar de 80 caracteres.")

    def test_caracteres_no_permitidos_rechazados(self):
        r = self.buscar(titulo="roma=1")
        self.assertContains(r, "Usa solo letras, números")

    def test_genero_fuera_de_lista_rechazado(self):
        r = self.buscar(titulo="Roma", genero="terror-inventado")
        self.assertContains(r, "Elige un género de la lista.")

    def test_anio_no_numerico_rechazado(self):
        r = self.buscar(titulo="Roma", desde="abc")
        self.assertContains(r, "El año debe ser un número entero.")

    # ---- 3. Búsqueda con coincidencias (con puntuación legítima) ----
    def test_coincidencia_con_apostrofe(self):
        r = self.buscar(titulo="Ocean's")
        self.assertContains(r, "Steven Soderbergh")

    def test_coincidencia_con_signos_de_interrogacion(self):
        r = self.buscar(titulo="¿Quién engañó")
        self.assertContains(r, "Robert Zemeckis")

    def test_coincidencia_con_ampersand(self):
        r = self.buscar(titulo="Pain & Gain")
        self.assertContains(r, "Michael Bay")

    def test_filtros_de_genero_y_anio(self):
        # "ro" coincide con Amores perros (drama, 2000), Roma (drama, 2018) y Roger Rabbit (comedia, 1988)
        r = self.buscar(titulo="ro", genero="drama", desde=2005)
        self.assertContains(r, "Alfonso Cuarón")          # Roma
        self.assertNotContains(r, "Amores perros")        # filtrada por año
        self.assertNotContains(r, "Roger Rabbit")         # filtrada por género

    # ---- 4. Búsqueda sin coincidencias ----
    def test_sin_coincidencias(self):
        r = self.buscar(titulo="Harry Potter")
        self.assertContains(r, "Ninguna película coincide con esa búsqueda.")

    # ---- 5. Escapado de datos ----
    def test_escapado_de_ampersand_en_titulo_valido(self):
        r = self.buscar(titulo="Tom & Jerry")
        self.assertContains(r, "Resultados para «Tom &amp; Jerry»")

    def test_escapado_de_html_en_texto_rechazado(self):
        carga = "<script>alert(1)</script>"
        r = self.buscar(titulo=carga)
        self.assertNotContains(r, carga)  # nunca aparece como etiqueta real
        self.assertContains(r, "&lt;script&gt;alert(1)&lt;/script&gt;")

    def test_escapado_de_comillas(self):
        r = self.buscar(titulo='"><img src=x onerror=alert(1)>')
        self.assertNotContains(r, "<img src=x")
        self.assertContains(r, "&quot;&gt;&lt;img src=x onerror=alert(1)&gt;")

    # ---- 6. Inyección SQL ----
    def test_carga_sql_que_pasa_la_validacion_no_daña_la_base(self):
        # Solo usa caracteres permitidos (' ; - letras), así que llega a la consulta.
        carga = "'; DROP TABLE peliculas_pelicula; --"
        r = self.buscar(titulo=carga)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Ninguna película coincide")
        self.assertEqual(Pelicula.objects.count(), 9)

    def test_comilla_simple_no_rompe_la_consulta(self):
        self.assertEqual(len(buscar_peliculas("'")), 1)  # solo "Ocean's Eleven"

    def test_comodines_de_like_se_tratan_como_texto(self):
        self.assertEqual(buscar_peliculas("%"), [])
        self.assertEqual(buscar_peliculas("_"), [])

    def test_resultados_iguales_a_los_del_orm(self):
        for texto in ["o", "Roma", "ocean", "gain", "zzz"]:
            esperado = list(Pelicula.objects.filter(titulo__icontains=texto).order_by("titulo"))
            self.assertEqual(buscar_peliculas(texto), esperado, texto)
