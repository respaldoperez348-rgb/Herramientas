
from kivymd.uix.screen import MDScreen # type: ignore
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDFillRoundFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.list import OneLineListItem
from kivy.uix.screenmanager import SlideTransition
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ListProperty
from datetime import datetime

try:
    from gamificacion import SistemaGamificacion
except ImportError:
    try:
        from proyecto.gamificacion import SistemaGamificacion
    except ImportError:
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from gamificacion import SistemaGamificacion

try:
    from exportar_reporte import exportar_reporte as generar_reporte_excel
except ImportError:
    try:
        from proyecto.exportar_reporte import exportar_reporte as generar_reporte_excel
    except ImportError:
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from exportar_reporte import exportar_reporte as generar_reporte_excel


class InsigniaCardItem(MDCard):
    titulo = StringProperty("")
    descripcion = StringProperty("")
    icono = StringProperty("medal")
    color_rgba = ListProperty([1, 1, 1, 1])
    progreso_texto = StringProperty("")
    xp_texto = StringProperty("+100 XP")
    desbloqueado = BooleanProperty(False)

    # Nuevas propiedades para gamificacion visual
    progreso_pct = NumericProperty(0)
    rareza = StringProperty("Común")


class LogrosModalContent(MDBoxLayout):
    pass


class HabitCard(MDCard):
    habit_id = None
    nombre = StringProperty("")
    descripcion = StringProperty("")
    progreso_texto = StringProperty("0 / 30 min")
    progreso_porcentaje = NumericProperty(0)
    porcentaje_label = StringProperty("0%")
    icono = StringProperty("check-circle-outline")
    categoria = StringProperty("Salud")
    completado_hoy = BooleanProperty(False)
    sesiones = NumericProperty(0)
    racha = NumericProperty(0)
    total_min = NumericProperty(0)
    objetivo = NumericProperty(30)
    horario = StringProperty("07:00 PM")

    def __init__(self, **kwargs):
        self.habit_id = kwargs.pop('habit_id', None)
        self.app = kwargs.pop('app', None)
        self.inicio_screen = kwargs.pop('inicio_screen', None)

        nombre_val = kwargs.pop('nombre', "")
        desc_val = kwargs.pop('descripcion', "")
        sesiones_val = kwargs.pop('sesiones', 0)
        racha_val = kwargs.pop('racha', 0)
        total_min_val = kwargs.pop('total_min', 0)
        objetivo_val = kwargs.pop('objetivo', 30)
        cat_val = kwargs.pop('categoria', "Salud")
        horario_val = kwargs.pop('horario', "07:00 PM")
        completado_val = kwargs.pop('completado_hoy', False)
        icono_val = kwargs.pop('icono', "")
        prog_txt_val = kwargs.pop('progreso_texto', "")
        porc_val = kwargs.pop('progreso_porcentaje', 0)

        super().__init__(**kwargs)

        self.nombre = nombre_val
        self.descripcion = desc_val
        self.sesiones = sesiones_val
        self.racha = racha_val
        self.total_min = total_min_val
        self.objetivo = objetivo_val
        self.categoria = cat_val
        self.horario = horario_val
        self.completado_hoy = completado_val

        # Icono según categoría o personalizado
        if icono_val:
            self.icono = icono_val
        else:
            cat_lower = cat_val.lower()
            if "agua" in nombre_val.lower() or "hidra" in cat_lower:
                self.icono = "water"
            elif "lect" in nombre_val.lower() or "estudio" in cat_lower:
                self.icono = "book-open-page-variant"
            elif "entrena" in nombre_val.lower() or "gym" in nombre_val.lower() or "deporte" in cat_lower:
                self.icono = "dumbbell"
            elif "python" in nombre_val.lower() or "código" in nombre_val.lower() or "prog" in cat_lower:
                self.icono = "xml"
            else:
                self.icono = "check-circle-outline"

        # Progreso texto y porcentaje
        if prog_txt_val:
            self.progreso_texto = prog_txt_val
            self.progreso_porcentaje = porc_val
            self.porcentaje_label = f"{int(porc_val)}%"
        else:
            if self.completado_hoy:
                self.progreso_porcentaje = 100
                self.porcentaje_label = "100%"
                if "agua" in self.nombre.lower():
                    self.progreso_texto = "8 / 8 vasos"
                else:
                    self.progreso_texto = f"{self.objetivo} / {self.objetivo} min"
            else:
                self.progreso_porcentaje = 0
                self.porcentaje_label = "0%"
                if "agua" in self.nombre.lower():
                    self.progreso_texto = "0 / 8 vasos"
                else:
                    self.progreso_texto = f"0 / {self.objetivo} min"

    def toggle_check(self):
        self.completado_hoy = not self.completado_hoy

        if self.completado_hoy:
            self.sesiones += 1
            self.racha += 1
            self.total_min += self.objetivo
            self.progreso_porcentaje = 100
            self.porcentaje_label = "100%"
            if "agua" in self.nombre.lower():
                self.progreso_texto = "8 / 8 vasos"
            else:
                self.progreso_texto = f"{self.objetivo} / {self.objetivo} min"
        else:
            self.sesiones = max(0, self.sesiones - 1)
            self.racha = max(0, self.racha - 1)
            self.total_min = max(0, self.total_min - self.objetivo)
            self.progreso_porcentaje = 0
            self.porcentaje_label = "0%"
            if "agua" in self.nombre.lower():
                self.progreso_texto = "0 / 8 vasos"
            else:
                self.progreso_texto = f"0 / {self.objetivo} min"

        if self.inicio_screen:
            self.inicio_screen.actualizar_estado_habito(
                self.habit_id,
                self.completado_hoy,
                self.sesiones,
                self.racha,
                self.total_min
            )

    def ver_detalle(self):
        if self.inicio_screen:
            self.inicio_screen.abrir_detalle_habito(self.habit_id)

    def editar_habito(self):
        if self.inicio_screen:
            self.inicio_screen.editar_habito_dialog(self.habit_id)

    def eliminar_habito(self):
        if self.inicio_screen:
            self.inicio_screen.eliminar_habito_dialog(self.habit_id)


def _generar_horarios_habito():
    """Horas disponibles cada 30 minutos, de 05:00 AM a 11:30 PM."""
    horarios = []
    for hora in range(5, 24):
        for minuto in (0, 30):
            if hora == 23 and minuto == 30:
                continue
            sufijo = "AM" if hora < 12 else "PM"
            hora12 = hora % 12 or 12
            horarios.append(f"{hora12:02d}:{minuto:02d} {sufijo}")
    return horarios


HORARIOS_HABITO = _generar_horarios_habito()


class SelectorHorario(MDBoxLayout):
    """Selector desplegable de horario para el formulario de hábitos."""

    def __init__(self, horario_inicial="07:00 PM", **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = 46
        self._horario = horario_inicial or "07:00 PM"

        self.btn_horario = MDRaisedButton(
            text=f"Horario: {self._horario}",
            size_hint_x=1,
            md_bg_color=(0.15, 0.20, 0.30, 1),
            on_release=self.abrir_menu,
        )
        self.add_widget(self.btn_horario)

        self.menu_horario = MDDropdownMenu(
            caller=self.btn_horario,
            items=[
                {
                    "text": hora,
                    "viewclass": "OneLineListItem",
                    "on_release": lambda *args, valor=hora: self.seleccionar(valor),
                }
                for hora in HORARIOS_HABITO
            ],
            width_mult=3,
            max_height=dp(360),
        )

    @property
    def text(self):
        return self._horario

    @text.setter
    def text(self, valor):
        self._horario = valor or "07:00 PM"
        if hasattr(self, "btn_horario"):
            self.btn_horario.text = f"Horario: {self._horario}"

    def abrir_menu(self, *args):
        self.menu_horario.open()

    def seleccionar(self, hora):
        self._horario = hora
        self.btn_horario.text = f"Horario: {hora}"
        self.menu_horario.dismiss()


class NuevoHabitoForm(MDBoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = 10
        self.padding = 6
        self.size_hint_y = None
        self.height = 290

        # Nombre personalizado
        self.nombre_field = MDTextField(
            hint_text="Nombre del hábito (ej. Meditar, Gym, Leer)",
            mode="rectangle",
            size_hint_y=None,
            height=46,
            font_size="13sp"
        )
        self.add_widget(self.nombre_field)

        # Categoría
        self.cat_field = MDTextField(
            hint_text="Categoría (Salud, Estudio, Deporte, Enfoque)",
            text="Salud",
            mode="rectangle",
            size_hint_y=None,
            height=46,
            font_size="13sp"
        )
        self.add_widget(self.cat_field)

        # Horario (selector con opciones)
        self.horario_field = SelectorHorario(horario_inicial="07:00 PM")
        self.add_widget(self.horario_field)

        # Objetivo diario en minutos
        self.obj_field = MDTextField(
            hint_text="Objetivo diario (minutos)",
            text="30",
            mode="rectangle",
            size_hint_y=None,
            height=46,
            font_size="13sp",
            input_filter="int"
        )
        self.add_widget(self.obj_field)


class PerfilForm(MDBoxLayout):
    def __init__(self, usuario_info=None, habitos_list=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = 12
        self.padding = 8
        self.size_hint_y = None
        self.height = 320

        info = usuario_info or {}
        nombre = info.get("nombre_usuario") or info.get("nombre", "Manuel David")
        email = info.get("email") or info.get("correo", "david.tineo@email.com")

        estado_rpg = SistemaGamificacion.calcular_estado_rpg(habitos_list or [])

        self.add_widget(MDLabel(
            text=f"Usuario: {nombre}",
            font_style="Subtitle1",
            bold=True,
            size_hint_y=None,
            height=24
        ))

        self.add_widget(MDLabel(
            text=f"Correo: {email}",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=(0.7, 0.75, 0.85, 1),
            size_hint_y=None,
            height=18
        ))

        self.add_widget(MDLabel(
            text=f"Rango: Nivel {estado_rpg['nivel']} - {estado_rpg['rango']} (+{estado_rpg['xp_total']} XP)",
            font_size="11sp",
            bold=True,
            theme_text_color="Custom",
            text_color=(0.88, 0.11, 0.28, 1),
            size_hint_y=None,
            height=20
        ))

        # Apariencia
        self.add_widget(MDLabel(
            text="Preferencias de Interfaz:",
            font_style="Caption",
            bold=True,
            size_hint_y=None,
            height=20
        ))

        self.add_widget(MDLabel(
            text="• Estilo: Glassmorphism Obsidian / Crimson\n• Barra de Navegación: Dock Flotante Activo\n• Versión: HabitPulse v3.0 (Avance Final)",
            font_size="11sp",
            theme_text_color="Custom",
            text_color=(0.6, 0.65, 0.75, 1),
            size_hint_y=None,
            height=54
        ))


class InicioScreen(MDScreen):

    _habitos_demo = [
        {
            "id": 1,
            "nombre": "Beber agua",
            "descripcion": "8 vasos de agua pura al día",
            "total_sesiones": 5,
            "racha_dias": 5,
            "total_segundos": 9000,
            "objetivo_diario_minutos": 30,
            "categoria": "Salud",
            "horario": "08:00 AM",
            "completado_hoy": True,
            "progreso_texto": "8 / 8 vasos",
            "progreso_porcentaje": 100,
            "icono": "water"
        },
        {
            "id": 2,
            "nombre": "Lectura técnica",
            "descripcion": "Leer y profundizar en temas técnicos relevantes.",
            "total_sesiones": 5,
            "racha_dias": 5,
            "total_segundos": 5400,
            "objetivo_diario_minutos": 30,
            "categoria": "Estudio",
            "horario": "07:00 PM",
            "completado_hoy": True,
            "progreso_texto": "30 / 30 min",
            "progreso_porcentaje": 100,
            "icono": "book-open-page-variant"
        },
        {
            "id": 3,
            "nombre": "Entrenamiento",
            "descripcion": "Fuerza y movilidad",
            "total_sesiones": 4,
            "racha_dias": 4,
            "total_segundos": 7200,
            "objetivo_diario_minutos": 60,
            "categoria": "Deporte",
            "horario": "06:30 PM",
            "completado_hoy": True,
            "progreso_texto": "45 / 60 min",
            "progreso_porcentaje": 75,
            "icono": "dumbbell"
        },
        {
            "id": 4,
            "nombre": "Estudiar Python",
            "descripcion": "Algoritmos y desarrollo backend",
            "total_sesiones": 0,
            "racha_dias": 0,
            "total_segundos": 0,
            "objetivo_diario_minutos": 45,
            "categoria": "Programación",
            "horario": "09:00 PM",
            "completado_hoy": False,
            "progreso_texto": "0 / 45 min",
            "progreso_porcentaje": 0,
            "icono": "xml"
        }
    ]

    avatar_icono = StringProperty("lightning-bolt")
    progreso_general_ratio = NumericProperty(0.68)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.current_user_id = None
        self.dialog = None
        self.filtro_busqueda = ""
        self._habitos_demo = [
            dict(h, _origen="demo") for h in type(self)._habitos_demo
        ]
        self._insignias_desbloqueadas_previas = set()
        self._notificacion_mostrada = set()

    def ir_a_perfil(self):
        if self.app:
            self.app.cambiar_pantalla('perfil', direccion='left')

    def _refrescar_habitos_desde_bd(self):
        """Carga los hábitos reales; si la BD está vacía, conserva los demo."""
        base_datos = getattr(self.app, "base_datos", None) if self.app else None
        if not base_datos or not hasattr(base_datos, "obtener_habitos_usuario"):
            return False

        user_id = self.current_user_id or 1
        try:
            habitos_bd = base_datos.obtener_habitos_usuario(user_id) or []
        except Exception as e:
            print(f"Error cargando hábitos de la BD: {e}")
            return False

        if not habitos_bd:
            self._habitos_demo = [
                dict(h, _origen="demo") for h in type(self)._habitos_demo
            ]
            return True

        habitos = []
        for h in habitos_bd:
            objetivo = int(h.get("objetivo_diario_minutos") or 30)
            total_segundos = int(h.get("total_segundos") or 0)
            minutos_hoy = 0
            if hasattr(base_datos, "obtener_minutos_hoy"):
                try:
                    minutos_hoy = int(base_datos.obtener_minutos_hoy(h.get("id")) or 0)
                except Exception:
                    minutos_hoy = 0

            porcentaje = int((minutos_hoy / objetivo) * 100) if objetivo else 0
            habito = dict(h)
            habito.update({
                "id": h.get("id"),
                "descripcion": h.get("descripcion") or "",
                "objetivo_diario_minutos": objetivo,
                "categoria": h.get("categoria") or "Salud",
                "horario": h.get("horario") or "07:00 PM",
                "total_sesiones": int(h.get("total_sesiones") or 0),
                "total_segundos": total_segundos,
                "racha_dias": int(h.get("racha_dias") or 0),
                "completado_hoy": minutos_hoy >= objetivo if objetivo else False,
                "progreso_texto": f"{minutos_hoy} / {objetivo} min",
                "progreso_porcentaje": min(100, porcentaje),
                "_origen": "bd",
            })
            habitos.append(habito)

        self._habitos_demo = habitos
        return True

    def exportar_reporte(self, *args):
        """Botón de Inicio: agenda la generación del Excel sin bloquear el toque."""
        app = getattr(self, "app", None)
        base_datos = getattr(app, "base_datos", None) if app else None

        if not base_datos:
            self._mostrar_dialogo_reporte(
                "Reporte no disponible",
                "No hay conexión con la base de datos. Intenta reiniciar la aplicación.",
            )
            return

        if not hasattr(base_datos, "obtener_datos_reporte"):
            self._mostrar_dialogo_reporte(
                "Reporte no disponible",
                "La base de datos activa no expone el método de reporte.",
            )
            return

        usuario = getattr(app, "usuario_actual", None) or {}
        usuario_id = None
        if isinstance(usuario, dict):
            usuario_id = usuario.get("id")
            if usuario_id is None:
                usuario_id = usuario.get("id_usuario")
        if usuario_id is None:
            usuario_id = getattr(self, "current_user_id", None)

        if usuario_id is None:
            self._mostrar_dialogo_reporte(
                "Reporte no disponible",
                "No hay un usuario activo del cual generar el reporte.",
            )
            return

        Clock.schedule_once(
            lambda dt: self._generar_reporte(usuario_id, usuario), 0.1
        )

    def _preparar_datos_reporte(self, datos):
        """Si la BD no tiene hábitos, usa los visibles en Inicio y lo marca."""
        if datos.get("habitos"):
            datos["fuente"] = datos.get("fuente") or "bd"
            datos["fuente_detalle"] = "Base de datos real"
            return datos

        habitos_demo = []
        for habito in (self._habitos_demo or []):
            if not isinstance(habito, dict):
                continue
            habitos_demo.append({
                "id_habito": habito.get("id"),
                "nombre": habito.get("nombre") or "Sin nombre",
                "categoria": habito.get("categoria") or "Sin categoría",
                "objetivo_minutos": int(habito.get("objetivo_diario_minutos") or 30),
                "sesiones_completadas": int(habito.get("total_sesiones") or 0),
                "total_segundos": int(habito.get("total_segundos") or 0),
                "racha_dias": int(habito.get("racha_dias") or 0),
            })

        datos["habitos"] = habitos_demo
        datos["fuente"] = "demo"
        datos["fuente_detalle"] = "Hábitos visibles en Inicio (demo)"

        # Los ids de demo no existen en la BD: evita vincular metas reales
        # con hábitos incorrectos solo por coincidencia numérica.
        datos["metas"] = [
            dict(meta, id_habito=0)
            for meta in (datos.get("metas") or [])
            if isinstance(meta, dict)
        ]
        return datos

    def _generar_reporte(self, usuario_id, usuario):
        try:
            datos = self.app.base_datos.obtener_datos_reporte(usuario_id)
            if not isinstance(datos, dict):
                raise ValueError("La base de datos no devolvió un reporte válido.")
            datos = self._preparar_datos_reporte(datos)
            resultado = generar_reporte_excel(datos)
        except Exception as e:
            print(f"Error exportando reporte: {e}")
            self._mostrar_dialogo_reporte(
                "No se pudo exportar",
                f"No se generó el archivo.\nDetalle: {e}",
            )
            return

        habitos = datos.get("habitos") or []
        metas = datos.get("metas") or []
        modo = str(datos.get("modo") or "desconocido").upper()

        avisos = []
        if datos.get("fuente") == "demo":
            avisos.append(
                "La BD no devolvió hábitos; se exportaron los hábitos visibles en Inicio (demo)."
            )
        if resultado.get("formato") == "csv":
            avisos.append(
                "Se creó un CSV con BOM UTF-8 porque openpyxl no está instalado. "
                "Para obtener XLSX con formato, instala: pip install openpyxl"
            )
        detalle = ("\n\n" + "\n".join(avisos)) if avisos else ""

        self._mostrar_dialogo_reporte(
            "Reporte exportado",
            f"Archivo: {resultado.get('ruta')}\n"
            f"Base de datos: {modo}\n"
            f"Fuente de hábitos: {datos.get('fuente_detalle') or 'Base de datos real'}\n"
            f"Hábitos: {len(habitos)} · Metas: {len(metas)}{detalle}",
        )

    def _mostrar_dialogo_reporte(self, titulo, texto):
        if self.dialog and hasattr(self.dialog, "dismiss"):
            try:
                self.dialog.dismiss()
            except Exception:
                pass

        dialogo = MDDialog(
            title=titulo,
            text=texto,
            buttons=[
                MDRaisedButton(
                    text="Aceptar",
                    md_bg_color=(0.06, 0.76, 0.52, 1),
                    on_release=lambda x: dialogo.dismiss(),
                )
            ],
            size_hint=(0.9, None),
        )
        self.dialog = dialogo
        dialogo.open()

    def on_pre_enter(self):
        if not self.app or not getattr(self.app, 'usuario_actual', None):
            if self.app:
                self.app.usuario_actual = {
                    "id": 1,
                    "id_usuario": 1,
                    "nombre_usuario": "David.tineo",
                    "email": "david.tineo@email.com",
                    "avatar": "lightning-bolt"
                }

        if self.app and self.app.usuario_actual:
            self.current_user_id = (
                self.app.usuario_actual.get("id")
                or self.app.usuario_actual.get("id_usuario", 1)
            )

            username = (
                self.app.usuario_actual.get("nombre_usuario")
                or self.app.usuario_actual.get("nombre", "David.tineo")
            )

            avatar = self.app.usuario_actual.get("avatar", "lightning-bolt")
            self.avatar_icono = avatar

            if hasattr(self.ids, 'bienvenido'):
                self.ids.bienvenido.text = f"¡Hola, {username}!"

            if hasattr(self.ids, 'avatar_icon'):
                self.ids.avatar_icon.icon = avatar

            self._refrescar_habitos_desde_bd()
            self.cargar_estadisticas()
            self.calcular_progreso_general()
            self.load_habits()

    def cargar_estadisticas(self):
        total_sesiones = sum(
            h.get('total_sesiones', 0) for h in self._habitos_demo
        )

        racha_max = max(
            (h.get('racha_dias', 0) for h in self._habitos_demo),
            default=4
        )

        minutos_totales = sum(
            h.get('total_segundos', 0) // 60 for h in self._habitos_demo
        )
        completados_hoy = sum(
            1 for h in self._habitos_demo if h.get('completado_hoy')
        )
        total_habitos = len(self._habitos_demo)

        minutos_hoy = sum(
            h.get('objetivo_diario_minutos', 30)
            for h in self._habitos_demo
            if h.get('completado_hoy')
        )

        if hasattr(self.ids, 'sesiones'):
            self.ids.sesiones.text = f"{completados_hoy}/{total_habitos}" if total_habitos else "0/0"

        if hasattr(self.ids, 'tiempo'):
            self.ids.tiempo.text = f"{minutos_totales} min"

        if hasattr(self.ids, 'racha'):
            self.ids.racha.text = f"{racha_max}d"

        if hasattr(self.ids, 'racha_header'):
            self.ids.racha_header.text = f"{racha_max} días"

        if hasattr(self.ids, 'hoy'):
            self.ids.hoy.text = f"{minutos_hoy}m"

    def calcular_progreso_general(self):
        total = len(self._habitos_demo)

        if total == 0:
            porcentaje = 0
        else:
            completados = sum(
                1 for h in self._habitos_demo
                if h.get('completado_hoy')
            )
            porcentaje = int((completados / total) * 100)

        self.progreso_general_ratio = round(porcentaje / 100.0, 3)

        if hasattr(self.ids, 'barra_progreso_general'):
            self.ids.barra_progreso_general.value = porcentaje

        if hasattr(self.ids, 'progreso_general_porcentaje'):
            self.ids.progreso_general_porcentaje.text = f"{porcentaje}%"

        # Calculo dinamico de gamificacion RPG
        minutos_totales = sum(
            h.get('total_segundos', 0) // 60
            for h in self._habitos_demo
        )

        estado_rpg = SistemaGamificacion.calcular_estado_rpg(
            self._habitos_demo,
            minutos_temporizador=minutos_totales
        )

        if hasattr(self.ids, 'nivel_xp_text'):
            self.ids.nivel_xp_text.text = estado_rpg['texto_resumen']

        if hasattr(self.ids, 'texto_insignias_banner'):
            self.ids.texto_insignias_banner.text = (
                f"Logros RPG: {estado_rpg['desbloqueadas_count']}/"
                f"{estado_rpg['total_insignias']} Desbloqueadas "
                f"(+{estado_rpg['xp_total']} XP)"
            )

        # Detectar nuevas insignias desbloqueadas
        desbloqueadas_ahora = {
            i['id'] for i in estado_rpg['insignias']
            if i['desbloqueado']
        }

        if self._insignias_desbloqueadas_previas:
            nuevas = (
                desbloqueadas_ahora -
                self._insignias_desbloqueadas_previas
            )

            for nid in nuevas:
                if nid not in self._notificacion_mostrada:
                    ins_info = next(
                        (
                            i for i in estado_rpg['insignias']
                            if i['id'] == nid
                        ),
                        None
                    )

                    if ins_info:
                        self.mostrar_felicitacion_logro(ins_info)
                        self._notificacion_mostrada.add(nid)
                        break

        self._insignias_desbloqueadas_previas = desbloqueadas_ahora

    def filtrar_habitos(self, texto):
        self.filtro_busqueda = texto.strip().lower()
        self.load_habits()

    def load_habits(self):
        try:
            if hasattr(self.ids, 'habits_container'):
                self.ids.habits_container.clear_widgets()

                habits = self._habitos_demo

                if self.filtro_busqueda:
                    habits = [
                        h for h in habits
                        if self.filtro_busqueda in h['nombre'].lower()
                        or self.filtro_busqueda in h.get('categoria', '').lower()
                    ]

                for habit in habits:
                    card = HabitCard(
                        habit_id=habit['id'],
                        nombre=habit['nombre'],
                        descripcion=habit.get('descripcion', ''),
                        sesiones=habit.get('total_sesiones', 0),
                        racha=habit.get('racha_dias', 0),
                        total_min=(
                            habit.get('total_segundos', 0) // 60
                            if habit.get('total_segundos') else 30
                        ),
                        objetivo=habit.get('objetivo_diario_minutos', 30),
                        categoria=habit.get('categoria', 'Salud'),
                        horario=habit.get('horario', '07:00 PM'),
                        completado_hoy=habit.get('completado_hoy', False),
                        icono=habit.get('icono', ''),
                        progreso_texto=habit.get('progreso_texto', ''),
                        progreso_porcentaje=habit.get('progreso_porcentaje', 100 if habit.get('completado_hoy') else 0),
                        app=self.app,
                        inicio_screen=self
                    )

                    self.ids.habits_container.add_widget(card)

        except Exception as e:
            print(f"Error cargando hábitos: {e}")

    def actualizar_estado_habito(
        self, habit_id, completado, sesiones, racha, total_min
    ):
        objetivo_hab = 30
        origen_hab = "demo"
        for h in self._habitos_demo:
            if h['id'] == habit_id:
                h['completado_hoy'] = completado
                h['total_sesiones'] = sesiones
                h['racha_dias'] = racha
                h['total_segundos'] = total_min * 60
                objetivo_hab = int(h.get('objetivo_diario_minutos', 30) or 30)
                origen_hab = h.get('_origen', 'demo')
                if completado:
                    h['progreso_texto'] = f"{objetivo_hab} / {objetivo_hab} min"
                    h['progreso_porcentaje'] = 100
                else:
                    h['progreso_texto'] = f"0 / {objetivo_hab} min"
                    h['progreso_porcentaje'] = 0
                break

        base_datos = getattr(self.app, "base_datos", None) if self.app else None
        if completado and origen_hab == "bd" and base_datos and hasattr(base_datos, "registrar_sesion"):
            try:
                mins_hoy = base_datos.obtener_minutos_hoy(habit_id) if hasattr(base_datos, "obtener_minutos_hoy") else 0
                if mins_hoy == 0:
                    base_datos.registrar_sesion(habit_id, objetivo_hab * 60)
            except Exception as e:
                print(f"Aviso registrando check diario en BD: {e}")

        self.cargar_estadisticas()
        self.calcular_progreso_general()

    def add_new_habit(self):
        form = NuevoHabitoForm()
        color_btn = self.app.color_acento if self.app and hasattr(self.app, 'color_acento') else (0.88, 0.24, 0.36, 1)

        self.dialog = MDDialog(
            title="Nuevo Hábito HabitPulse",
            type="custom",
            content_cls=form,
            buttons=[
                MDFlatButton(
                    text="Cancelar",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Crear Hábito",
                    md_bg_color=color_btn,
                    on_release=lambda x: self.crear_habito(form)
                )
            ],
            size_hint=(None, None),
            width=dp(460)
        )

        self.dialog.open()

    def crear_habito(self, form):
        nombre = form.nombre_field.text.strip()
        categoria = form.cat_field.text.strip() or "Salud"
        horario = form.horario_field.text.strip() or "07:00 PM"
        obj_text = form.obj_field.text.strip()

        if not nombre:
            return

        try:
            objetivo = max(1, int(obj_text)) if obj_text else 30
        except ValueError:
            objetivo = 30

        base_datos = getattr(self.app, "base_datos", None) if self.app else None
        user_id = self.current_user_id or 1
        guardado_bd = False

        if base_datos and hasattr(base_datos, "crear_habito"):
            try:
                nuevo_id = base_datos.crear_habito(
                    user_id,
                    nombre,
                    f"Hábito de {categoria}",
                    objetivo,
                    categoria,
                    horario,
                )
                if nuevo_id:
                    guardado_bd = True
                    self._refrescar_habitos_desde_bd()
            except Exception as e:
                print(f"Aviso creando hábito en BD: {e}")

        if not guardado_bd:
            nuevo_h = {
                "id": max(
                    (h['id'] for h in self._habitos_demo),
                    default=0
                ) + 1,
                "nombre": nombre,
                "descripcion": f"Hábito de {categoria}",
                "total_sesiones": 0,
                "racha_dias": 0,
                "total_segundos": 0,
                "objetivo_diario_minutos": objetivo,
                "categoria": categoria,
                "horario": horario,
                "completado_hoy": False,
                "_origen": "demo"
            }
            self._habitos_demo.append(nuevo_h)

        if self.dialog:
            self.dialog.dismiss()

        self.cargar_estadisticas()
        self.calcular_progreso_general()
        self.load_habits()

    def abrir_detalle_habito(self, habit_id):
        habito = next(
            (h for h in self._habitos_demo if h['id'] == habit_id),
            None
        )

        if not habito:
            return

        if self.app:
            self.app.habito_seleccionado = {
                "id": habito['id'],
                "nombre": habito['nombre'],
                "descripcion": habito.get(
                    'descripcion',
                    f"Hábito de {habito.get('categoria', 'Salud')}"
                ),
                "objetivo_diario_minutos": habito.get(
                    'objetivo_diario_minutos', 30
                ),
                "categoria": habito.get('categoria', 'Salud'),
                "horario": habito.get('horario', '07:00 PM'),
                "total_sesiones": habito.get('total_sesiones', 0),
                "racha_dias": habito.get('racha_dias', 0),
                "total_segundos": habito.get('total_segundos', 0),
                "total_min": (
                    habito.get('total_segundos', 0) // 60
                ),
                "minutos_hoy": (
                    habito.get('objetivo_diario_minutos', 30)
                    if habito.get('completado_hoy') else 0
                ),
                "completado_hoy": habito.get('completado_hoy', False),
                "origen": habito.get('_origen', 'demo')
            }

            self.app.cambiar_pantalla(
                'detalle_habito',
                direccion='left'
            )

    def editar_habito_dialog(self, habit_id):
        habito = next(
            (h for h in self._habitos_demo if h['id'] == habit_id),
            None
        )

        if not habito:
            return

        form = NuevoHabitoForm()
        form.nombre_field.text = habito['nombre']
        form.cat_field.text = habito.get('categoria', 'Salud')
        form.horario_field.text = habito.get('horario', '07:00 PM')
        form.obj_field.text = str(
            habito.get('objetivo_diario_minutos', 30)
        )
        color_btn = self.app.color_acento if self.app and hasattr(self.app, 'color_acento') else (0.88, 0.24, 0.36, 1)

        self.dialog = MDDialog(
            title="Editar Hábito",
            type="custom",
            content_cls=form,
            buttons=[
                MDFlatButton(
                    text="Cancelar",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Guardar",
                    md_bg_color=color_btn,
                    on_release=lambda x: self.actualizar_habito(
                        habit_id, form
                    )
                )
            ],
            size_hint=(None, None),
            width=dp(460)
        )

        self.dialog.open()

    def actualizar_habito(self, habit_id, form):
        nombre = form.nombre_field.text.strip()

        if not nombre:
            return

        categoria = form.cat_field.text.strip() or "Salud"
        horario = form.horario_field.text.strip() or "07:00 PM"

        try:
            objetivo = int(form.obj_field.text.strip())
        except ValueError:
            objetivo = 30

        habito = next((h for h in self._habitos_demo if h.get("id") == habit_id), None)
        if not habito:
            return

        base_datos = getattr(self.app, "base_datos", None) if self.app else None
        if habito.get("_origen") == "bd" and base_datos and hasattr(base_datos, "actualizar_habito"):
            descripcion = habito.get("descripcion") or f"Hábito de {categoria}"
            try:
                actualizado = base_datos.actualizar_habito(
                    habit_id, nombre, descripcion, objetivo, categoria, horario
                )
            except Exception as e:
                print(f"Error actualizando hábito en BD: {e}")
                actualizado = False

            if not actualizado:
                self._mostrar_dialogo_reporte(
                    "No se pudo actualizar",
                    "El hábito no se actualizó en la base de datos. "
                    "Revisa la consola para más detalle.",
                )
                return

            if self.dialog:
                self.dialog.dismiss()
            self._refrescar_habitos_desde_bd()
            for h in self._habitos_demo:
                if h.get("id") == habit_id:
                    h["horario"] = horario
                    break
        else:
            for h in self._habitos_demo:
                if h.get("id") == habit_id:
                    h['nombre'] = nombre
                    h['categoria'] = categoria
                    h['horario'] = horario
                    h['objetivo_diario_minutos'] = objetivo
                    break
            if self.dialog:
                self.dialog.dismiss()

        if self.dialog:
            self.dialog.dismiss()

        self.cargar_estadisticas()
        self.calcular_progreso_general()
        self.load_habits()

    def eliminar_habito_dialog(self, habit_id):
        habito = next(
            (h for h in self._habitos_demo if h['id'] == habit_id),
            None
        )

        nombre = habito['nombre'] if habito else "este hábito"

        self.dialog = MDDialog(
            title="¿Eliminar Hábito?",
            text=(f"¿Estás seguro de que deseas eliminar '{nombre}'?\n\n"
                  "También se eliminarán sus metas y recordatorios asociados."),
            buttons=[
                MDFlatButton(
                    text="Cancelar",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Eliminar",
                    md_bg_color=(0.9, 0.2, 0.2, 1),
                    on_release=lambda x: self.eliminar_habito(habit_id)
                )
            ],
            size_hint=(None, None),
            width=dp(420)
        )

        self.dialog.open()

    def eliminar_habito(self, habit_id):
        habito = next((h for h in self._habitos_demo if h.get("id") == habit_id), None)
        base_datos = getattr(self.app, "base_datos", None) if self.app else None
        if (
            habito
            and habito.get("_origen") == "bd"
            and base_datos
            and hasattr(base_datos, "eliminar_habito")
        ):
            try:
                eliminado = base_datos.eliminar_habito(habit_id)
            except Exception as e:
                print(f"Error eliminando de BD: {e}")
                eliminado = False

            if not eliminado:
                self._mostrar_dialogo_reporte(
                    "No se pudo eliminar",
                    "El hábito no se eliminó de la base de datos. "
                    "Revisa la consola para más detalle.",
                )
                return

            self._refrescar_habitos_desde_bd()
        else:
            self._habitos_demo = [
                h for h in self._habitos_demo if h.get("id") != habit_id
            ]

        if self.dialog:
            self.dialog.dismiss()

        self.cargar_estadisticas()
        self.calcular_progreso_general()
        self.load_habits()

    def abrir_perfil_dialog(self):
        self.ir_a_perfil()

    def abrir_logros_dialog(self):
        minutos_totales = sum(
            h.get('total_segundos', 0) // 60
            for h in self._habitos_demo
        )

        estado_rpg = SistemaGamificacion.calcular_estado_rpg(
            self._habitos_demo,
            minutos_temporizador=minutos_totales
        )

        content = LogrosModalContent()

        if hasattr(content.ids, 'titulo_rango_rpg'):
            content.ids.titulo_rango_rpg.text = (
                f"Nivel {estado_rpg['nivel']}: "
                f"{estado_rpg['rango']}"
            )

        if hasattr(content.ids, 'icono_rango_rpg'):
            content.ids.icono_rango_rpg.icon = estado_rpg['icono_rango']

        if hasattr(content.ids, 'conteo_desbloqueadas_texto'):
            content.ids.conteo_desbloqueadas_texto.text = (
                f"{estado_rpg['desbloqueadas_count']}/"
                f"{estado_rpg['total_insignias']} Insignias"
            )

        if hasattr(content.ids, 'barra_nivel_modal'):
            content.ids.barra_nivel_modal.value = (
                estado_rpg['porcentaje_nivel']
            )

        if hasattr(content.ids, 'xp_progreso_modal'):
            content.ids.xp_progreso_modal.text = (
                f"{estado_rpg['xp_total']} / "
                f"{estado_rpg['xp_max']} XP Acumulados"
            )

        if hasattr(content.ids, 'siguiente_nivel_modal'):
            falta_xp = max(
                0,
                estado_rpg['xp_max'] - estado_rpg['xp_total']
            )

            content.ids.siguiente_nivel_modal.text = (
                f"Faltan {falta_xp} XP para Nvl "
                f"{estado_rpg['nivel'] + 1}"
            )

        if hasattr(content.ids, 'contenedor_insignias'):
            container = content.ids.contenedor_insignias
            container.clear_widgets()

            for ins in estado_rpg['insignias']:
                item = InsigniaCardItem(
                    titulo=ins['titulo'],
                    descripcion=ins['descripcion'],
                    icono=ins['icono'],
                    color_rgba=ins['color_rgba'],
                    progreso_texto=ins['progreso_texto'],
                    xp_texto=f"+{ins['xp']} XP",
                    desbloqueado=ins['desbloqueado'],

                    # Nuevas propiedades
                    progreso_pct=ins.get('progreso_pct', 0),
                    rareza=ins.get('rareza', 'Común')
                )

                container.add_widget(item)

        color_btn = self.app.color_acento if self.app and hasattr(self.app, 'color_acento') else (0.88, 0.24, 0.36, 1)
        self.dialog = MDDialog(
            title="Logros y Rango RPG HabitPulse",
            type="custom",
            content_cls=content,
            buttons=[
                MDRaisedButton(
                    text="Cerrar",
                    md_bg_color=color_btn,
                    on_release=lambda x: self.dialog.dismiss()
                )
            ],
            size_hint=(None, None),
            width=dp(520)
        )

        self.dialog.open()

    def mostrar_felicitacion_logro(self, ins_info):
        dlg = MDDialog(
            title="Nueva Insignia Desbloqueada",
            text=(
                f"¡Excelente constancia! Has desbloqueado "
                f"'{ins_info['titulo']}' "
                f"({ins_info['descripcion']}). "
                f"Has sumado +{ins_info['xp']} XP "
                f"para tu rango RPG."
            ),
            buttons=[
                MDRaisedButton(
                    text="Aceptar",
                    md_bg_color=(0.06, 0.72, 0.50, 1),
                    on_release=lambda x: dlg.dismiss()
                )
            ],
            size_hint=(None, None),
            width=dp(420)
        )

        dlg.open()

    def cerrar_sesion_desde_perfil(self):
        if self.dialog:
            self.dialog.dismiss()

        if self.app:
            self.app.cerrar_sesion()

    def logout(self):
        if self.app:
            self.app.cerrar_sesion()
