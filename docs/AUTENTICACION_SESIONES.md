# Práctica: autenticación y seguridad de sesiones

## 1. Recorrido y riesgos

### Inicio de sesión y fijación de sesión (session fixation)

**Entrada:** usuario y contraseña enviados por el formulario `/accounts/login/` mediante HTTPS y POST. **Procesamiento:** `LoginView` valida las credenciales con el sistema de autenticación de Django y establece la identidad autenticada en `request.session`. **Riesgo:** si se conserva el mismo identificador de una sesión anónima al cambiar a una sesión autenticada, alguien que hubiera fijado/conocido ese ID podría intentar reutilizarlo. **Control:** Django `login()` regenera la clave de sesión mediante `cycle_key()` (o limpia la sesión al cambiar de usuario). En `peliculas/auth_views.py` se crea primero un marcador anónimo para poder observar el cambio; el marcador no contiene datos sensibles. **Verificación:** comparar un fragmento de `sessionid` antes y después de iniciar sesión.

Recorrido: `formulario → LoginView/AuthenticationForm → auth_login() → cycle_key() → django_session (SQLite) + cookie sessionid nueva`.

### Acceso no autorizado a la página protegida

**Entrada:** solicitud a `/perfil/`. **Procesamiento:** middleware de sesión y autenticación leen el identificador de la cookie y preparan `request.user`; el decorador `@login_required` comprueba si el usuario está autenticado. **Riesgo:** una vista que no comprueba autenticación podría exponer información privada. **Control:** `@login_required` en `peliculas/views.py`; URL `/perfil/`. **Verificación:** entrar directamente en un perfil limpio debe redirigir al login.

Recorrido: `cookie sessionid → SessionMiddleware → AuthenticationMiddleware/request.user → @login_required → perfil o redirección al login`.

### Robo o exposición del identificador de sesión

**Entrada:** cookie `sessionid` del navegador. **Procesamiento:** navegador la adjunta a las solicitudes del sitio. **Riesgo:** si se transmite por HTTP, código JavaScript puede leerla o solicitudes cross-site pueden enviarla en ciertos contextos, un atacante podría secuestrar la sesión. **Controles:** HTTPS/TLS durante toda la sesión; `Secure=True`; `HttpOnly=True`; `SameSite=Lax`; token CSRF y cierre de sesión que invalida la sesión en servidor. **Verificación:** DevTools muestra atributos y la URL comienza con `https://`; `document.cookie` no debe mostrar `sessionid`.

Recorrido: `respuesta HTTPS Set-Cookie → navegador almacena sessionid (Secure/HttpOnly/Lax) → solicitudes HTTPS → Django busca sesión en la base de datos`.

### Reutilización de sesión después del cierre

**Entrada:** POST a `/accounts/logout/`. **Procesamiento:** `LogoutView` cierra la sesión y Django hace `flush()`; el registro ya no sirve para autenticar al navegador. **Riesgo:** si el identificador permanece válido, alguien podría reutilizar una sesión que el usuario creyó cerrada. **Control:** `LogoutView` recibe POST protegido por CSRF y limpia la sesión. **Verificación:** después del logout, `/perfil/` redirige al login; otro perfil de navegador que usa otra cookie permanece autenticado.

## 2. Almacenamiento, cookie, cifrado y firma

- **Almacenamiento:** `SESSION_ENGINE = "django.contrib.sessions.backends.db"`. Django guarda los datos serializados de cada sesión en la tabla `django_session` de SQLite.
- **Cookie:** el navegador recibe `sessionid`, que contiene el identificador aleatorio para que Django encuentre la sesión. No contiene el nombre de usuario, la contraseña ni el diccionario completo de la sesión.
- **Secure:** restringe el envío de la cookie a conexiones HTTPS. La opción no crea HTTPS por sí sola; el servidor se inicia con `runserver_plus --cert-file cert.crt`.
- **HttpOnly:** impide que JavaScript obtenga la cookie mediante `document.cookie`. No detiene por sí sola todo XSS ni impide que el navegador adjunte la cookie a las solicitudes.
- **SameSite=Lax:** reduce el envío de cookies en solicitudes cross-site, conservando el comportamiento habitual de navegación de nivel superior con métodos seguros. Se eligió como balance de compatibilidad y defensa CSRF. El token CSRF sigue habilitado y no se sustituye por SameSite.
- **HTTPS/TLS:** cifra los datos en tránsito entre navegador y servidor. Debe utilizarse durante toda la sesión, no solo al enviar la contraseña.
- **Firma:** Django firma datos de sesión para detectar alteraciones; una firma garantiza integridad/autenticidad, no confidencialidad. La práctica usa sesiones en base de datos, no el backend `signed_cookies`. TLS cifra el tráfico, pero tampoco equivale al almacenamiento cifrado de la base de datos.

## 3. Expiración

`SESSION_COOKIE_AGE = 180` establece 180 segundos (3 minutos). `SESSION_SAVE_EVERY_REQUEST = True` hace que el plazo se renueve en cada solicitud. Por tanto, la prueba de expiración es de inactividad: tras iniciar sesión y abrir el perfil, no se deben enviar solicitudes durante 180 segundos; después, el navegador deja de enviar la cookie expirada y `/perfil/` solicita autenticación. La expiración se cuenta desde la última respuesta que renovó la cookie.

## 4. Ubicación de la implementación

| Archivo | Implementación |
|---|---|
| `videoclub/settings.py` | Backend de base de datos, 180 segundos, renovación por petición y atributos de cookies. |
| `peliculas/auth_views.py` | `SessionLoginView`: crea marcador pre-login y utiliza el `LoginView` integrado que rota la clave. |
| `peliculas/views.py` | Vista `perfil` protegida con `@login_required`. |
| `videoclub/urls.py` | Rutas login, logout y perfil. |
| `peliculas/templates/registration/login.html` | Formulario de login con CSRF. |
| `peliculas/templates/peliculas/perfil.html` | Muestra `request.user.username` y formulario POST de logout. |
| `peliculas/test_sesiones.py` | Pruebas automatizadas de autenticación y sesiones. |

## 5. Fuentes consultadas

- Django, **How to use sessions**: https://docs.djangoproject.com/en/5.2/topics/http/sessions/ — almacenamiento en base de datos, expiración, `cycle_key()` y seguridad de sesiones.
- Django, **Using the Django authentication system**: https://docs.djangoproject.com/en/5.2/topics/auth/default/ — `LoginView`, `LogoutView` y `login_required`.
- Django, **Security**: https://docs.djangoproject.com/en/5.2/topics/security/ — protección de cookies y HTTPS.
- OWASP, **Session Management Cheat Sheet**: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html — TLS, Secure, HttpOnly, SameSite y ciclo de vida del identificador.
- django-extensions, **runserver_plus**: https://django-extensions.readthedocs.io/en/latest/runserver_plus.html — HTTPS local de desarrollo con certificado autofirmado.
