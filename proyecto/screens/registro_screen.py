import logging
import re

from kivy.metrics import dp
from kivy.properties import (
    BooleanProperty,
    ListProperty,
    NumericProperty,
    StringProperty,
)
from kivy.uix.screenmanager import SlideTransition
from kivymd.uix.button import MDFlatButton, MDFillRoundFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.screen import MDScreen

logger = logging.getLogger(__name__)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,}$")


class RegisterScreen(MDScreen):
    """Pantalla de registro de usuarios con validación y medidor de seguridad."""

    password_oculto = BooleanProperty(True)
    confirm_oculto = BooleanProperty(True)
    fuerza_texto = StringProperty("")
    fuerza_progreso = NumericProperty(0.0)
    fuerza_color = ListProperty([0.55, 0.60, 0.70, 1])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.dialog = None
        self._ultimo_email_registrado = ""

    def on_pre_enter(self):
        """Reinicia el formulario y sus indicadores visuales al entrar."""
        self.password_oculto = True
        self.confirm_oculto = True
        self.fuerza_texto = ""
        self.fuerza_progreso = 0.0
        self.fuerza_color = [0.55, 0.60, 0.70, 1]
        self._ultimo_email_registrado = ""

        if hasattr(self.ids, "username"):
            self.ids.username.text = ""
        if hasattr(self.ids, "email"):
            self.ids.email.text = ""
        if hasattr(self.ids, "contrasena"):
            self.ids.contrasena.text = ""
        if hasattr(self.ids, "confirmar_contra"):
            self.ids.confirmar_contra.text = ""
        if hasattr(self.ids, "error_form"):
            self.ids.error_form.text = ""

    def toggle_password(self):
        """Alterna la visibilidad de la contraseña principal."""
        self.password_oculto = not self.password_oculto

    def toggle_confirm_password(self):
        """Alterna la visibilidad de la confirmación de contraseña."""
        self.confirm_oculto = not self.confirm_oculto

    def alternar_tema(self):
        """Cambia entre tema oscuro y claro usando los tokens globales de la app."""
        if self.app and hasattr(self.app, "aplicar_modo_tema"):
            estilo_actual = self.app.theme_cls.theme_style
            nuevo_estilo = "Light" if estilo_actual == "Dark" else "Dark"
            self.app.aplicar_modo_tema(nuevo_estilo)

    def limpiar_error(self):
        """Limpia el mensaje de error al editar algún campo."""
        if hasattr(self.ids, "error_form") and self.ids.error_form.text:
            self.ids.error_form.text = ""

    def evaluar_fortaleza_password(self, texto):
        """Calcula la seguridad de la contraseña y actualiza el indicador."""
        if not texto:
            self.fuerza_texto = ""
            self.fuerza_progreso = 0.0
            self.fuerza_color = [0.55, 0.60, 0.70, 1]
            return

        puntos = 0
        if len(texto) >= 6:
            puntos += 1
        if len(texto) >= 10:
            puntos += 1
        if any(c.isdigit() for c in texto):
            puntos += 1
        if any(c.isupper() or not c.isalnum() for c in texto):
            puntos += 1

        if puntos <= 1:
            self.fuerza_texto = "Seguridad: Débil"
            self.fuerza_progreso = 0.33
            self.fuerza_color = [0.88, 0.24, 0.36, 1]
        elif puntos <= 3:
            self.fuerza_texto = "Seguridad: Media"
            self.fuerza_progreso = 0.66
            self.fuerza_color = [0.85, 0.55, 0.08, 1]
        else:
            self.fuerza_texto = "Seguridad: Fuerte"
            self.fuerza_progreso = 1.0
            self.fuerza_color = [0.06, 0.72, 0.50, 1]

    def validate_form(self):
        """Valida nombre de usuario, correo, longitud y coincidencia de clave."""
        username = self.ids.username.text.strip()
        email = self.ids.email.text.strip()
        contrasena = self.ids.contrasena.text
        confirm = self.ids.confirmar_contra.text

        if not username or not email or not contrasena:
            return "Por favor completa todos los campos"

        if len(username) < 3:
            return "El usuario debe tener al menos 3 caracteres"

        if not _USERNAME_RE.match(username):
            return "El usuario solo puede contener letras, números, puntos o guiones"

        if not _EMAIL_RE.match(email):
            return "Ingresa un correo electrónico válido"

        if len(contrasena) < 6:
            return "La contraseña debe tener al menos 6 caracteres"

        if contrasena != confirm:
            return "Las contraseñas no coinciden"

        return None

    def registrar(self):
        """Ejecuta el registro tras validar el formulario."""
        error = self.validate_form()
        if error:
            self.ids.error_form.text = error
            return

        username = self.ids.username.text.strip()
        email = self.ids.email.text.strip()
        contrasena = self.ids.contrasena.text

        result = None
        if self.app and hasattr(self.app, "base_datos") and self.app.base_datos:
            try:
                result = self.app.base_datos.registrar_usuario(username, email, contrasena)
            except Exception as exc:
                logger.warning("Error consultando BaseDatos en registro: %s", exc)

        if result and result.get("exito"):
            self._ultimo_email_registrado = email
            self.show_success("Tu cuenta ha sido creada.\nYa puedes iniciar sesión con tu correo.")
        elif not getattr(self.app, "base_datos", None) or result is None:
            self._ultimo_email_registrado = email
            self.show_success("Cuenta creada en modo local.\nYa puedes iniciar sesión.")
        else:
            self.ids.error_form.text = (
                result.get("mensaje")
                or result.get("message")
                or "Error al registrar usuario"
            )

    def show_success(self, message):
        """Muestra confirmación de registro con dimensiones adaptadas a escritorio."""
        color_btn = (
            self.app.color_acento
            if self.app and hasattr(self.app, "color_acento")
            else (0.88, 0.24, 0.36, 1)
        )
        self.dialog = MDDialog(
            title="Cuenta creada",
            text=message,
            buttons=[
                MDFlatButton(
                    text="Cerrar",
                    on_release=lambda *args: self.dialog.dismiss(),
                ),
                MDFillRoundFlatButton(
                    text="Iniciar Sesión",
                    md_bg_color=color_btn,
                    text_color=(1, 1, 1, 1),
                    elevation=0,
                    on_release=self.go_to_login,
                ),
            ],
            size_hint=(None, None),
            width=dp(400),
        )
        self.dialog.open()

    def _transferir_email_a_login(self):
        if self._ultimo_email_registrado and self.manager:
            try:
                login_screen = self.manager.get_screen("login")
                login_screen.prefill_email = self._ultimo_email_registrado
            except Exception:
                pass

    def go_to_login(self, *args):
        """Cierra el diálogo y vuelve a Login prellenando el correo recién creado."""
        if self.dialog:
            self.dialog.dismiss()
        self._transferir_email_a_login()
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = "login"

    def go_back(self):
        """Regresa a la pantalla de Login."""
        self._transferir_email_a_login()
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = "login"
