# Evidencias de la práctica de autenticación y sesiones

Guarda capturas reales en esta carpeta. No incluyas contraseñas, SECRET_KEY ni el valor completo de ninguna cookie.

1. `01_acceso_sin_sesion.png` — abrir `/perfil/` en perfil limpio; debe redirigir a login.
2. `02_credenciales_incorrectas.png` — contraseña incorrecta y mensaje de error.
3. `03_cookie_segura_https.png` — DevTools > Application > Cookies; mostrar `Secure`, `HttpOnly` y `SameSite=Lax`.
4. `04_regeneracion_id.png` — comparar solo un fragmento del ID anónimo y del autenticado; ocultar el resto.
5. `05_dos_sesiones_simultaneas.png` — dos perfiles: uno muestra `cuenta1`, el otro `cuenta2`.
6. `06_cierre_sesion.png` — cerrar sesión en un perfil; su `/perfil/` redirige a login y el otro perfil conserva acceso.
7. `07_expiracion.png` — esperar 180 segundos sin enviar peticiones y volver a abrir `/perfil/`; debe pedir autenticación.
8. `08_configuracion_settings.png` — mostrar los ajustes `SESSION_*` y `CSRF_COOKIE_*` en `settings.py`.

Para la evidencia de IDs, puedes dejar visibles únicamente los primeros 6 caracteres y cubrir el resto en la captura. Los identificadores completos son secretos de sesión.
