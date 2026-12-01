
"""Motor de gamificacion de HabitTracker.
Calcula insignias y progreso usando los campos existentes de los habitos.
"""

class SistemaGamificacion:
    NIVELES = [
        {"nivel": 1, "rango": "Novato Constante", "xp_min": 0, "xp_max": 250, "icono": "seedling"},
        {"nivel": 2, "rango": "Guardián del Enfoque", "xp_min": 250, "xp_max": 500, "icono": "shield-check"},
        {"nivel": 3, "rango": "Maestro HabitTracker", "xp_min": 500, "xp_max": 850, "icono": "crown"},
        {"nivel": 4, "rango": "Titán de la Rutina", "xp_min": 850, "xp_max": 1300, "icono": "fire"},
        {"nivel": 5, "rango": "Leyenda de la Constancia", "xp_min": 1300, "xp_max": 2000, "icono": "star"},
    ]

    @staticmethod
    def _numero(valor):
        try:
            return max(0, int(valor or 0))
        except (TypeError, ValueError):
            return 0

    @classmethod
    def evaluar_insignias(cls, habitos, minutos_temporizador=0):
        habitos = habitos or []

        racha_max = max(
            (cls._numero(h.get("racha_dias")) for h in habitos),
            default=0
        )

        total_habitos = len(habitos)

        completados = sum(
            1 for h in habitos if h.get("completado_hoy", False)
        )

        porcentaje = (
            completados / total_habitos * 100
            if total_habitos else 0
        )

        minutos_habitos = sum(
            cls._numero(h.get("total_segundos")) // 60
            for h in habitos
        )

        minutos = max(
            cls._numero(minutos_temporizador),
            minutos_habitos
        )

        sesiones = sum(
            cls._numero(h.get("total_sesiones"))
            for h in habitos
        )

        # Comprueba si se ha completado un hábito
        # cuyo horario programado es antes de las 8 AM.
        habito_matutino = any(
            h.get("completado_hoy", False)
            and any(
                t in str(h.get("horario", "")).upper()
                for t in (
                    "05:00 AM",
                    "06:00 AM",
                    "07:00 AM",
                    "08:00 AM"
                )
            )
            for h in habitos
        )

        definiciones = [
            (
                "primer_paso", "Primer paso",
                "Crea tu primer hábito", "medal",
                "#22C55E", 40, 1, total_habitos,
                "hábitos", "Comienza creando un hábito", "Común"
            ),
            (
                "coleccionista", "Coleccionista",
                "Mantén 3 hábitos activos", "layers",
                "#38BDF8", 60, 3, total_habitos,
                "hábitos", "Crea 3 hábitos", "Común"
            ),
            (
                "arquitecto_rutinas", "Arquitecto de rutinas",
                "Mantén 5 hábitos activos", "view-grid",
                "#8B5CF6", 100, 5, total_habitos,
                "hábitos", "Crea 5 hábitos", "Rara"
            ),
            (
                "primer_cumplimiento", "¡Hecho está!",
                "Completa al menos un hábito hoy", "check-circle",
                "#10B981", 50, 1, completados,
                "hábitos", "Completa un hábito hoy", "Común"
            ),
            (
                "dia_perfecto", "Día perfecto",
                "Completa todos tus hábitos del día", "star-circle",
                "#F59E0B", 120, 100, int(porcentaje),
                "%", "Completa el 100% de hoy", "Épica"
            ),
            (
                "racha_3", "En marcha",
                "Consigue una racha de 3 días", "fire",
                "#FB923C", 60, 3, racha_max,
                "días", "Alcanza 3 días de racha", "Común"
            ),
            (
                "racha_fuego", "Racha de fuego",
                "Consigue una racha de 7 días", "fire",
                "#F97316", 150, 7, racha_max,
                "días", "Alcanza 7 días de racha", "Rara"
            ),
            (
                "racha_14", "Voluntad de acero",
                "Consigue una racha de 14 días", "shield-star",
                "#EF4444", 250, 14, racha_max,
                "días", "Alcanza 14 días de racha", "Épica"
            ),
            (
                "racha_30", "Imparable",
                "Consigue una racha de 30 días", "trophy",
                "#EAB308", 500, 30, racha_max,
                "días", "Alcanza 30 días de racha", "Legendaria"
            ),
            (
                "madrugador", "Amanecer productivo",
                "Completa un hábito programado antes de las 8:00 AM",
                "weather-sunset-up", "#FBBF24", 100, 1,
                1 if habito_matutino else 0,
                "hábito", "Completa un hábito matutino", "Rara"
            ),
            (
                "enfoque_60", "Enfoque absoluto",
                "Acumula 60 minutos de concentración", "timer-sand",
                "#06B6D4", 120, 60, minutos,
                "min", "Acumula 60 minutos", "Rara"
            ),
            (
                "enfoque_180", "Mente enfocada",
                "Acumula 180 minutos de concentración", "brain",
                "#6366F1", 220, 180, minutos,
                "min", "Acumula 180 minutos", "Épica"
            ),
            (
                "enfoque_600", "Maestro del enfoque",
                "Acumula 600 minutos de concentración", "head-lightbulb",
                "#A78BFA", 400, 600, minutos,
                "min", "Acumula 600 minutos", "Legendaria"
            ),
            (
                "sesiones_10", "Diez sesiones",
                "Registra 10 sesiones de hábito", "numeric-10-box",
                "#14B8A6", 100, 10, sesiones,
                "sesiones", "Registra 10 sesiones", "Rara"
            ),
            (
                "sesiones_50", "Disciplina constante",
                "Registra 50 sesiones de hábito", "target",
                "#EC4899", 250, 50, sesiones,
                "sesiones", "Registra 50 sesiones", "Épica"
            ),
        ]

        insignias = []

        colores = {
            "Común": (0.35, 0.75, 0.55, 1),
            "Rara": (0.20, 0.65, 1.0, 1),
            "Épica": (0.65, 0.40, 1.0, 1),
            "Legendaria": (1.0, 0.68, 0.12, 1),
        }

        for (
            ident, titulo, descripcion, icono,
            hex_color, xp, meta, actual,
            unidad, pista, rareza
        ) in definiciones:

            progreso = min(meta, actual)
            desbloqueado = actual >= meta

            pct = (
                int((progreso / meta) * 100)
                if meta else 0
            )

            if desbloqueado:
                texto = f"✓ Logrado · {meta} {unidad}"
            else:
                texto = (
                    f"{progreso}/{meta} {unidad} · {pista}"
                )

            insignias.append({
                "id": ident,
                "titulo": titulo,
                "descripcion": descripcion,
                "icono": icono,
                "color_hex": hex_color,
                "color_rgba": colores[rareza],
                "xp": xp,
                "meta": meta,
                "unidad": unidad,
                "progreso_actual": progreso,
                "progreso_pct": pct,
                "desbloqueado": desbloqueado,
                "progreso_texto": texto,
                "rareza": rareza,
            })

        return insignias

    @classmethod
    def calcular_estado_rpg(
        cls, habitos, minutos_temporizador=0
    ):
        habitos = habitos or []

        insignias = cls.evaluar_insignias(
            habitos, minutos_temporizador
        )

        completados = sum(
            1 for h in habitos if h.get("completado_hoy", False)
        )

        minutos_habitos = sum(
            cls._numero(h.get("total_segundos")) // 60
            for h in habitos
        )

        minutos = max(
            cls._numero(minutos_temporizador),
            minutos_habitos
        )

        # Mantiene el esquema de XP existente.
        xp_base = 250
        xp_habitos = completados * 40
        xp_tiempo = minutos // 2

        xp_insignias = sum(
            i["xp"] for i in insignias if i["desbloqueado"]
        )

        xp_total = (
            xp_base + xp_habitos + xp_tiempo + xp_insignias
        )

        nivel_info = cls.NIVELES[0]

        for nivel in cls.NIVELES:
            if xp_total >= nivel["xp_min"]:
                nivel_info = nivel

        xp_min = nivel_info["xp_min"]
        xp_max = nivel_info["xp_max"]
        tramo = xp_max - xp_min

        porcentaje_nivel = (
            min(
                100,
                int(((xp_total - xp_min) / tramo) * 100)
            )
            if tramo else 100
        )

        desbloqueadas = sum(
            1 for i in insignias if i["desbloqueado"]
        )

        return {
            "xp_total": xp_total,
            "nivel": nivel_info["nivel"],
            "rango": nivel_info["rango"],
            "icono_rango": nivel_info["icono"],
            "xp_min": xp_min,
            "xp_max": xp_max,
            "xp_en_nivel": max(0, xp_total - xp_min),
            "porcentaje_nivel": porcentaje_nivel,
            "insignias": insignias,
            "desbloqueadas_count": desbloqueadas,
            "total_insignias": len(insignias),
            "texto_resumen": (
                f"Nvl {nivel_info['nivel']} "
                f"{nivel_info['rango']} • "
                f"{xp_total} / {xp_max} XP"
            ),
        }
