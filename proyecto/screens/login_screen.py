import logging
import re

from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.screenmanager import SlideTransition
from kivymd.uix.screen import MDScreen

logger = logging.getLogger(__name__)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class LoginScreen(MDScreen):
    """Pantalla de inicio de sesión adaptada para escritorio con validaciones."""

    password_oculto = BooleanProperty(True)
    prefill_email = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None

    def on_pre_enter(self):
        """Prepara el formulario y sugiere credenciales de demostración si está vacío."""
        self.password_oculto = True
        if self.prefill_email and hasattr(self.ids, "email"):
            self.ids.email.text = self.prefill_email
            if hasattr(self.ids, "contrasena"):
                self.ids.contrasena.text = ""
            self.prefill_email = ""
        else:
            if hasattr(self.ids, "email") and not self.ids.email.text:
                self.ids.email.text = "david.tineo@email.com"
            if hasattr(self.ids, "contrasena") and not self.ids.contrasena.text:
                self.ids.contrasena.text = "master.1"

        if hasattr(self.ids, "error_form"):
            self.ids.error_form.text = ""

    def toggle_password(self):
        """Alterna la visibilidad del campo contraseña."""
        self.password_oculto = not self.password_oculto

    def alternar_tema(self):
        """Cambia entre tema oscuro y claro usando los tokens globales de la app."""
        if self.app and hasattr(self.app, "aplicar_modo_tema"):
            estilo_actual = self.app.theme_cls.theme_style
            nuevo_estilo = "Light" if estilo_actual == "Dark" else "Dark"
            self.app.aplicar_modo_tema(nuevo_estilo)

    def limpiar_error(self):
        """Limpia el mensaje de error mientras el usuario corrige sus datos."""
        if hasattr(self.ids, "error_form") and self.ids.error_form.text:
            self.ids.error_form.text = ""

    @staticmethod
    def validar_credenciales(identificador, password):
        """Valida formato básico de usuario o correo y contraseña."""
        identificador = (identificador or "").strip()
        if not identificador or not password:
            return "Por favor completa tu correo/usuario y contraseña"

        if "@" in identificador:
            if not _EMAIL_RE.match(identificador):
                return "Ingresa un correo electrónico válido"
        elif len(identificador) < 3:
            return "El usuario debe tener al menos 3 caracteres"

        if len(password) < 4:
            return "La contraseña debe tener al menos 4 caracteres"

        return None

    def login(self):
        """Valida credenciales y autentica contra BaseDatos o modo demostración."""
        email = self.ids.email.text.strip()
        password = self.ids.contrasena.text

        error = self.validar_credenciales(email, password)
        if error:
            self.ids.error_form.text = error
            return

        result = None
        if self.app and hasattr(self.app, "base_datos") and self.app.base_datos:
            try:
                result = self.app.base_datos.iniciar_sesion(email, password)
            except Exception as exc:
                logger.warning("Error consultando BaseDatos en login: %s", exc)

        if result and result.get("exito"):
            self.app.usuario_actual = result["usuario"]
            self.ids.error_form.text = ""
            self.manager.transition = SlideTransition(direction="left")
            self.manager.current = "inicio"
        elif not getattr(self.app, "base_datos", None) or result is None:
            nombre_u = email.split("@")[0].capitalize() if "@" in email else email
            self.app.usuario_actual = {
                "id": 1,
                "id_usuario": 1,
                "nombre": nombre_u,
                "nombre_usuario": nombre_u,
                "correo": email,
                "email": email,
            }
            self.ids.error_form.text = ""
            self.manager.transition = SlideTransition(direction="left")
            self.manager.current = "inicio"
        else:
            self.ids.error_form.text = (
                result.get("mensaje")
                or result.get("message")
                or "Credenciales incorrectas"
            )

    def go_to_registro(self):
        """Navega hacia la pantalla de creación de cuenta."""
        self.manager.transition = SlideTransition(direction="left")
        self.manager.current = "registro"
