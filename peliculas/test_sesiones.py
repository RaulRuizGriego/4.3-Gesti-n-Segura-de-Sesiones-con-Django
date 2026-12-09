from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse


User = get_user_model()


class SesionesAutenticacionTests(TestCase):
    def setUp(self):
        self.usuario1 = User.objects.create_user(username="cuenta1", password="ClaveDemo-1-2026")
        self.usuario2 = User.objects.create_user(username="cuenta2", password="ClaveDemo-2-2026")

    def test_acceso_sin_sesion_redirige_a_login(self):
        response = self.client.get(reverse("perfil"), secure=True)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("login")))

    def test_credenciales_incorrectas_no_autentican(self):
        self.client.get(reverse("login"), secure=True)
        response = self.client.post(
            reverse("login"),
            {"username": "cuenta1", "password": "incorrecta"},
            secure=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        perfil = self.client.get(reverse("perfil"), secure=True)
        self.assertEqual(perfil.status_code, 302)

    def test_identificador_cambia_al_iniciar_sesion(self):
        anonima = self.client.get(reverse("login"), secure=True)
        clave_anonima = anonima.cookies[settings.SESSION_COOKIE_NAME].value
        self.client.post(
            reverse("login"),
            {"username": "cuenta1", "password": "ClaveDemo-1-2026"},
            secure=True,
        )
        clave_autenticada = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertNotEqual(clave_anonima, clave_autenticada)

    def test_cookie_tiene_atributos_de_seguridad(self):
        response = self.client.get(reverse("login"), secure=True)
        cookie = response.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(cookie["secure"])
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertEqual(settings.SESSION_COOKIE_AGE, 180)

    def test_dos_clientes_conservan_cuentas_independientes(self):
        cliente1, cliente2 = Client(), Client()
        cliente1.get(reverse("login"), secure=True)
        cliente2.get(reverse("login"), secure=True)
        cliente1.post(reverse("login"), {"username": "cuenta1", "password": "ClaveDemo-1-2026"}, secure=True)
        cliente2.post(reverse("login"), {"username": "cuenta2", "password": "ClaveDemo-2-2026"}, secure=True)
        perfil1 = cliente1.get(reverse("perfil"), secure=True)
        perfil2 = cliente2.get(reverse("perfil"), secure=True)
        self.assertContains(perfil1, "cuenta1")
        self.assertNotContains(perfil1, "cuenta2")
        self.assertContains(perfil2, "cuenta2")
        self.assertNotContains(perfil2, "cuenta1")

    def test_logout_cierra_sesion_y_restringe_perfil(self):
        self.client.get(reverse("login"), secure=True)
        self.client.post(reverse("login"), {"username": "cuenta1", "password": "ClaveDemo-1-2026"}, secure=True)
        respuesta_logout = self.client.post(reverse("logout"), secure=True)
        self.assertEqual(respuesta_logout.status_code, 302)
        respuesta_perfil = self.client.get(reverse("perfil"), secure=True)
        self.assertEqual(respuesta_perfil.status_code, 302)

    def test_segundo_inicio_tambien_regenera_id(self):
        self.client.get(reverse("login"), secure=True)
        self.client.post(reverse("login"), {"username": "cuenta1", "password": "ClaveDemo-1-2026"}, secure=True)
        self.client.post(reverse("logout"), secure=True)
        anonima_nueva = self.client.get(reverse("login"), secure=True)
        clave_anonima = anonima_nueva.cookies[settings.SESSION_COOKIE_NAME].value
        self.client.post(reverse("login"), {"username": "cuenta2", "password": "ClaveDemo-2-2026"}, secure=True)
        clave_autenticada = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertNotEqual(clave_anonima, clave_autenticada)

    def test_sesion_expirada_requiere_nuevo_inicio(self):
        self.client.get(reverse("login"), secure=True)
        self.client.post(reverse("login"), {"username": "cuenta1", "password": "ClaveDemo-1-2026"}, secure=True)
        sesion = self.client.session
        sesion.set_expiry(-1)  # simula una sesión cuyo plazo ya terminó.
        sesion.save()
        respuesta = self.client.get(reverse("perfil"), secure=True)
        self.assertEqual(respuesta.status_code, 302)
