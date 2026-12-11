"""Generador programático de carruseles estáticos para AsTrade (Instagram y TikTok).

Produce láminas de alta conversión en formatos 4:5 (1080x1350) y 1:1 (1080x1080)
utilizando Python Pillow (PIL) con tipografía nativa TrueType, diseño dark/glow institucional
y cumplimiento estricto del estándar Zero-Blur (sin desenfoques por rasterización).
"""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from PIL import Image, ImageDraw, ImageFont

# Directorios de referencia
_content_dir = Path(__file__).resolve().parent.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))

# Intento de importación de modelos de script_generator
try:
    from engine.script_generator import CarouselSlide, ScriptPackage
except ImportError:
    try:
        from script_generator import CarouselSlide, ScriptPackage
    except ImportError:
        CarouselSlide = Any
        ScriptPackage = Any


# Constantes de Diseño y Paleta AsTrade Dark Glow
COLORS = {
    "bg_base": (11, 15, 25),            # #0b0f19
    "bg_surface": (22, 27, 34),         # #161b22
    "bg_surface_alt": (15, 21, 32),     # #0f1520
    "border_subtle": (48, 54, 61),      # #30363d
    "border_emerald": (16, 185, 129),   # #10b981
    "border_rose": (244, 63, 94),       # #f43f5e
    "border_amber": (245, 158, 11),     # #f59e0b
    "border_cyan": (6, 182, 212),       # #06b6d4
    "emerald": (16, 185, 129),          # #10b981
    "emerald_light": (52, 211, 153),    # #34d399
    "cyan": (6, 182, 212),              # #06b6d4
    "rose": (244, 63, 94),              # #f43f5e
    "amber": (245, 158, 11),            # #f59e0b
    "purple": (168, 85, 247),           # #a855f7
    "text_primary": (255, 255, 255),    # #ffffff
    "text_secondary": (148, 163, 184),  # #94a3b8
    "text_muted": (100, 116, 139),      # #64748b
    "pill_bg": (15, 23, 42),            # rgba(15, 23, 42)
}

DIMENSIONS = {
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
}


class FontManager:
    """Administrador multi-plataforma de tipografías TrueType con soporte Windows y Linux."""

    @staticmethod
    def get_font(family: str = "bold", size: int = 24) -> ImageFont.FreeTypeFont:
        """Carga una fuente según el sistema operativo con fallbacks garantizados."""
        candidate_paths: List[str] = []

        if sys.platform == "win32":
            if family in ("bold", "black"):
                candidate_paths.extend([
                    r"C:\Windows\Fonts\segoeuib.ttf",
                    r"C:\Windows\Fonts\arialbd.ttf",
                    r"C:\Windows\Fonts\calibrib.ttf",
                ])
            elif family == "mono":
                candidate_paths.extend([
                    r"C:\Windows\Fonts\consola.ttf",
                    r"C:\Windows\Fonts\lucon.ttf",
                ])
            else:
                candidate_paths.extend([
                    r"C:\Windows\Fonts\segoeui.ttf",
                    r"C:\Windows\Fonts\arial.ttf",
                    r"C:\Windows\Fonts\calibri.ttf",
                ])
        else:
            # Linux / Google Colab / Ubuntu paths
            if family in ("bold", "black"):
                candidate_paths.extend([
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
                ])
            elif family == "mono":
                candidate_paths.extend([
                    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
                ])
            else:
                candidate_paths.extend([
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
                ])

        for path in candidate_paths:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue

        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def wrap_text(text: Optional[str], font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    """Divide un texto en múltiples líneas respetando el ancho máximo en píxeles."""
    if not text:
        return []
    words = str(text).split()
    lines: List[str] = []
    current_line: List[str] = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = font.getbbox(test_line)
        line_w = bbox[2] - bbox[0]
        if line_w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                lines.append(word)
                current_line = []

    if current_line:
        lines.append(" ".join(current_line))
    return lines


class CarouselGenerator:
    """Motor de renderizado estático de carruseles de alta conversión para AsTrade."""

    def __init__(self, output_dir: Optional[Union[str, Path]] = None):
        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = _content_dir / "deliverables" / "carousels"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _draw_ambient_glow(self, canvas: Image.Image, x: int, y: int, radius: int, color: Tuple[int, int, int], max_alpha: int = 40) -> Image.Image:
        """Dibuja un orbe de resplandor ambiental suave y nítido mediante gradiente radial sin blur."""
        w, h = canvas.size
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        step = max(10, radius // 25)
        for r in range(radius, 10, -step):
            alpha = int(max_alpha * (1.0 - (r / radius)) ** 1.6)
            if alpha <= 0:
                continue
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(color[0], color[1], color[2], alpha))
        return Image.alpha_composite(canvas, overlay)

    def _draw_tech_grid(self, draw: ImageDraw.ImageDraw, w: int, h: int, spacing: int = 60, grid_color: Tuple[int, int, int, int] = (48, 54, 61, 35)):
        """Dibuja una cuadrícula técnica sutil de fondo."""
        for gx in range(0, w, spacing):
            draw.line([(gx, 0), (gx, h)], fill=grid_color, width=1)
        for gy in range(0, h, spacing):
            draw.line([(0, gy), (w, gy)], fill=grid_color, width=1)

    def _draw_logo_mark(self, draw: ImageDraw.ImageDraw, x: int, y: int, size: int = 44):
        """Dibuja el isotipo oficial de AsTrade (triángulo institucional esmeralda y blanco)."""
        # Fondo redondeado
        draw.rounded_rectangle([x, y, x + size, y + size], radius=12, fill=(16, 185, 129, 255), outline=(52, 211, 153), width=2)
        # Vector chevron
        p1 = (x + size // 2, y + 10)
        p2 = (x + size - 10, y + size - 12)
        p3 = (x + 10, y + size - 12)
        draw.polygon([p1, p2, p3], fill=(11, 15, 25, 255))
        # Inner accent
        p4 = (x + size // 2, y + 18)
        p5 = (x + size - 16, y + size - 14)
        p6 = (x + 16, y + size - 14)
        draw.polygon([p4, p5, p6], fill=(255, 255, 255, 255))

    def _draw_pill(
        self,
        draw: ImageDraw.ImageDraw,
        x: int,
        y: int,
        text: Optional[str],
        font: ImageFont.FreeTypeFont,
        bg_color: Tuple[int, int, int],
        border_color: Tuple[int, int, int],
        text_color: Tuple[int, int, int],
        dot_color: Optional[Tuple[int, int, int]] = None,
        pad_x: int = 20,
        pad_y: int = 10,
    ) -> Tuple[int, int]:
        """Dibuja una insignia o pastilla técnica con borde nítido y punto de estado opcional."""
        text = str(text or "")
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]

        extra_w = 24 if dot_color else 0
        total_w = tw + pad_x * 2 + extra_w
        total_h = th + pad_y * 2

        draw.rounded_rectangle(
            [x, y, x + total_w, y + total_h],
            radius=total_h // 2,
            fill=bg_color,
            outline=border_color,
            width=2,
        )

        cur_x = x + pad_x
        if dot_color:
            dot_r = 5
            dot_cy = y + total_h // 2
            draw.ellipse([cur_x, dot_cy - dot_r, cur_x + dot_r * 2, dot_cy + dot_r], fill=dot_color)
            cur_x += dot_r * 2 + 10

        text_y = y + (total_h - th) // 2 - bbox[1]
        draw.text((cur_x, text_y), text, font=font, fill=text_color)
        return total_w, total_h

    def _draw_checklist_item(
        self,
        draw: ImageDraw.ImageDraw,
        x: int,
        y: int,
        text: Optional[str],
        font: ImageFont.FreeTypeFont,
        max_w: int,
        text_color: Tuple[int, int, int] = COLORS["text_primary"],
        check_color: Tuple[int, int, int] = COLORS["emerald"],
    ) -> int:
        """Dibuja un elemento de lista con casilla de verificación circular y texto multi-línea."""
        text = str(text or "")
        icon_size = 28
        # Círculo del check
        draw.ellipse([x, y + 2, x + icon_size, y + 2 + icon_size], fill=(17, 37, 28), outline=check_color, width=2)
        # Checkmark vector lines
        draw.line([(x + 7, y + 16), (x + 12, y + 22)], fill=check_color, width=3)
        draw.line([(x + 12, y + 22), (x + 21, y + 10)], fill=check_color, width=3)

        lines = wrap_text(text, font, max_w - 50)
        curr_y = y
        for line in lines:
            bbox = font.getbbox(line)
            draw.text((x + 44, curr_y), line, font=font, fill=text_color)
            curr_y += (bbox[3] - bbox[1]) + 8

        return max(icon_size + 16, curr_y - y + 12)

    def render_slide(
        self,
        slide_data: Dict[str, Any],
        slide_idx: int,
        total_slides: int,
        aspect_ratio: str = "4:5",
    ) -> Image.Image:
        """Renderiza una lámina individual del carrusel con calidad institucional zero-blur."""
        if aspect_ratio not in DIMENSIONS:
            aspect_ratio = "4:5"
        w, h = DIMENSIONS[aspect_ratio]

        # 1. Base Slate Canvas
        canvas = Image.new("RGBA", (w, h), (*COLORS["bg_base"], 255))

        # 2. Resplandor Ambiental según el índice y temática de la lámina
        if slide_idx == 1:
            # Portada: Glow Rose + Emerald
            canvas = self._draw_ambient_glow(canvas, w - 100, 200, 650, COLORS["rose"], max_alpha=40)
            canvas = self._draw_ambient_glow(canvas, 150, h - 200, 600, COLORS["emerald"], max_alpha=45)
        elif slide_idx == 2:
            # Problema/Trampa: Glow Rose + Amber
            canvas = self._draw_ambient_glow(canvas, w // 2, 250, 600, COLORS["rose"], max_alpha=45)
        elif slide_idx == 3:
            # Matemática Institucional: Glow Cyan
            canvas = self._draw_ambient_glow(canvas, w - 150, 450, 650, COLORS["cyan"], max_alpha=50)
        elif slide_idx == 4:
            # Solución AsTrade: Glow Emerald
            canvas = self._draw_ambient_glow(canvas, 200, 350, 700, COLORS["emerald"], max_alpha=55)
        else:
            # CTA / Checklist Final: Glow Emerald + Cyan
            canvas = self._draw_ambient_glow(canvas, w // 2, h // 2, 750, COLORS["emerald"], max_alpha=50)

        # 3. Dibujar Cuadrícula Técnica
        grid_overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw_grid = ImageDraw.Draw(grid_overlay)
        self._draw_tech_grid(draw_grid, w, h, spacing=60)
        canvas = Image.alpha_composite(canvas, grid_overlay)

        draw = ImageDraw.Draw(canvas)

        # Fuentes
        font_brand = FontManager.get_font("bold", 28)
        font_badge = FontManager.get_font("bold", 18)
        font_number = FontManager.get_font("mono", 18)
        font_title_cover = FontManager.get_font("black", 52 if aspect_ratio == "4:5" else 46)
        font_title_body = FontManager.get_font("bold", 38 if aspect_ratio == "4:5" else 34)
        font_body = FontManager.get_font("regular", 26 if aspect_ratio == "4:5" else 22)
        font_bold_body = FontManager.get_font("bold", 26 if aspect_ratio == "4:5" else 22)
        font_mono = FontManager.get_font("mono", 22)
        font_footer = FontManager.get_font("mono", 20)

        # 4. HEADER: Branding, Kicker Pill y Número de Lámina
        pad_x = 64
        top_y = 54

        # Logo AsTrade
        self._draw_logo_mark(draw, pad_x, top_y, size=44)
        draw.text((pad_x + 56, top_y + 4), "As", font=font_brand, fill=COLORS["text_primary"])
        bbox_as = font_brand.getbbox("As")
        draw.text((pad_x + 56 + (bbox_as[2] - bbox_as[0]), top_y + 4), "Trade", font=font_brand, fill=COLORS["emerald_light"])

        # Kicker / Badge Central
        kicker_text = str(slide_data.get("kicker") or ("REGLA DE FONDEO" if slide_idx == 2 else "ASTRADE JOURNAL")).upper()
        pill_w, pill_h = self._draw_pill(
            draw,
            pad_x + 230,
            top_y + 2,
            kicker_text,
            font_badge,
            bg_color=COLORS["bg_surface"],
            border_color=COLORS["border_subtle"],
            text_color=COLORS["cyan"] if slide_idx == 3 else COLORS["emerald"],
            dot_color=COLORS["cyan"] if slide_idx == 3 else COLORS["emerald"],
            pad_x=16,
            pad_y=6,
        )

        # Contador de Lámina (1/5, 2/5, etc.)
        num_str = f"{slide_idx} / {total_slides}"
        self._draw_pill(
            draw,
            w - pad_x - 110,
            top_y + 2,
            num_str,
            font_number,
            bg_color=COLORS["bg_surface"],
            border_color=COLORS["border_subtle"],
            text_color=COLORS["text_secondary"],
            pad_x=16,
            pad_y=6,
        )

        # Línea divisoria técnica superior
        draw.line([(pad_x, top_y + 60), (w - pad_x, top_y + 60)], fill=COLORS["border_subtle"], width=1)

        # 5. CONTENIDO SEGÚN TIPO DE SLIDE
        content_y = top_y + 90
        available_w = w - (pad_x * 2)

        title = str(slide_data.get("title") or "")
        body = str(slide_data.get("body") or "")
        highlight = str(slide_data.get("highlight") or "")

        if slide_idx == 1:
            # ==========================================
            # SLIDE 1: PORTADA / HOOK DE ALTO IMPACTO
            # ==========================================
            # Insignia de advertencia superior
            badge_text = "⚠️ ERROR CRÍTICO EN CUENTAS DE EVALUACIÓN"
            self._draw_pill(
                draw,
                pad_x,
                content_y + 20,
                badge_text,
                font_badge,
                bg_color=(41, 24, 25),
                border_color=COLORS["rose"],
                text_color=COLORS["rose"],
                dot_color=COLORS["rose"],
                pad_x=22,
                pad_y=10,
            )

            # Título Gigante
            title_lines = wrap_text(title, font_title_cover, available_w)
            curr_y = content_y + 90
            for line in title_lines:
                draw.text((pad_x, curr_y), line, font=font_title_cover, fill=COLORS["text_primary"])
                bbox = font_title_cover.getbbox(line)
                curr_y += (bbox[3] - bbox[1]) + 18

            # Tarjeta de contexto con borde sutil
            card_y = curr_y + 20
            card_h = 320 if aspect_ratio == "4:5" else 240
            draw.rounded_rectangle(
                [pad_x, card_y, w - pad_x, card_y + card_h],
                radius=24,
                fill=COLORS["bg_surface"],
                outline=COLORS["border_subtle"],
                width=2,
            )

            # Contenido de la tarjeta
            card_pad = 32
            draw.text((pad_x + card_pad, card_y + card_pad), "EL DIAGNÓSTICO:", font=font_mono, fill=COLORS["amber"])
            body_lines = wrap_text(body, font_body, available_w - (card_pad * 2))
            b_y = card_y + card_pad + 40
            for bline in body_lines:
                draw.text((pad_x + card_pad, b_y), bline, font=font_body, fill=COLORS["text_secondary"])
                bbox = font_body.getbbox(bline)
                b_y += (bbox[3] - bbox[1]) + 12

            # Botón / Llamado de Deslizar
            swipe_y = card_y + card_h + (50 if aspect_ratio == "4:5" else 30)
            draw.rounded_rectangle(
                [pad_x, swipe_y, w - pad_x, swipe_y + 74],
                radius=18,
                fill=(17, 37, 28),
                outline=COLORS["emerald"],
                width=2,
            )
            swipe_text = "DESLIZA PARA VER LA REGLA COMPLETA >>>"
            bbox_sw = font_bold_body.getbbox(swipe_text)
            draw.text(
                (w // 2 - (bbox_sw[2] - bbox_sw[0]) // 2, swipe_y + (74 - (bbox_sw[3] - bbox_sw[1])) // 2 - bbox_sw[1]),
                swipe_text,
                font=font_bold_body,
                fill=COLORS["emerald_light"],
            )

        elif slide_idx == 2:
            # ==========================================
            # SLIDE 2: LA TRAMPA / EL PROBLEMA
            # ==========================================
            draw.text((pad_x, content_y), title, font=font_title_body, fill=COLORS["text_primary"])
            bbox_t = font_title_body.getbbox(title)
            curr_y = content_y + (bbox_t[3] - bbox_t[1]) + 30

            # Tarjeta de Comparación / Trampa
            trap_h = 440 if aspect_ratio == "4:5" else 340
            draw.rounded_rectangle(
                [pad_x, curr_y, w - pad_x, curr_y + trap_h],
                radius=24,
                fill=COLORS["bg_surface"],
                outline=COLORS["border_rose"],
                width=2,
            )

            t_pad = 32
            draw.text((pad_x + t_pad, curr_y + t_pad), "LA ANATOMÍA DEL ERROR:", font=font_mono, fill=COLORS["rose"])
            
            body_lines = wrap_text(body, font_body, available_w - (t_pad * 2))
            by = curr_y + t_pad + 44
            for bline in body_lines:
                draw.text((pad_x + t_pad, by), bline, font=font_body, fill=COLORS["text_secondary"])
                bbox = font_body.getbbox(bline)
                by += (bbox[3] - bbox[1]) + 12

            if highlight:
                hy = curr_y + trap_h - 100
                draw.rounded_rectangle(
                    [pad_x + t_pad, hy, w - pad_x - t_pad, hy + 68],
                    radius=14,
                    fill=(41, 24, 25),
                    outline=COLORS["rose"],
                    width=1,
                )
                draw.text((pad_x + t_pad + 20, hy + 18), f"⚠️ {highlight}", font=font_bold_body, fill=COLORS["rose"])

            # Callout inferior
            inf_y = curr_y + trap_h + 30
            draw.text((pad_x, inf_y), "💡 Continúa deslizando para ver la matemática exacta...", font=font_mono, fill=COLORS["text_muted"])

        elif slide_idx == 3:
            # ==========================================
            # SLIDE 3: LA MATEMÁTICA INSTITUCIONAL (METRICS)
            # ==========================================
            draw.text((pad_x, content_y), title, font=font_title_body, fill=COLORS["text_primary"])
            bbox_t = font_title_body.getbbox(title)
            curr_y = content_y + (bbox_t[3] - bbox_t[1]) + 30

            # 3 Filas de Métricas con alto contraste
            metrics_data = [
                ("Balance de Evaluación:", "$100,000 USD", COLORS["text_secondary"], COLORS["text_primary"]),
                ("Ganancia Flotante (+3%):", "+$3,000 ($103,000)", COLORS["emerald_light"], COLORS["emerald"]),
                ("Nuevo Suelo de Stopout Trailing:", "$97,850 USD", COLORS["rose"], COLORS["rose"]),
            ]

            card_h = 360 if aspect_ratio == "4:5" else 300
            draw.rounded_rectangle(
                [pad_x, curr_y, w - pad_x, curr_y + card_h],
                radius=24,
                fill=COLORS["bg_surface"],
                outline=COLORS["border_cyan"],
                width=2,
            )

            my = curr_y + 30
            for label, val, c_lbl, c_val in metrics_data:
                draw.rounded_rectangle(
                    [pad_x + 24, my, w - pad_x - 24, my + 80],
                    radius=16,
                    fill=COLORS["bg_base"],
                    outline=COLORS["border_subtle"],
                    width=1,
                )
                draw.text((pad_x + 44, my + 24), label, font=font_mono, fill=c_lbl)
                bbox_v = font_bold_body.getbbox(val)
                draw.text((w - pad_x - 44 - (bbox_v[2] - bbox_v[0]), my + 22), val, font=font_bold_body, fill=c_val)
                my += 100

            # Explicación
            exp_y = curr_y + card_h + 30
            exp_lines = wrap_text(body, font_body, available_w)
            for eline in exp_lines:
                draw.text((pad_x, exp_y), eline, font=font_body, fill=COLORS["text_secondary"])
                bbox = font_body.getbbox(eline)
                exp_y += (bbox[3] - bbox[1]) + 10

        elif slide_idx == 4:
            # ==========================================
            # SLIDE 4: LA SOLUCIÓN CON ASTRADE
            # ==========================================
            draw.text((pad_x, content_y), title, font=font_title_body, fill=COLORS["text_primary"])
            bbox_t = font_title_body.getbbox(title)
            curr_y = content_y + (bbox_t[3] - bbox_t[1]) + 30

            card_h = 460 if aspect_ratio == "4:5" else 360
            draw.rounded_rectangle(
                [pad_x, curr_y, w - pad_x, curr_y + card_h],
                radius=24,
                fill=COLORS["bg_surface"],
                outline=COLORS["border_emerald"],
                width=2,
            )

            # Features checklist
            features = [
                "Auditoría de Drawdown Flotante en Tiempo Real.",
                "Semáforo de Riesgo que bloquea la sobreoperación.",
                "Cálculo exacto de lotajes según el 1% de capital.",
                "Bitácora Visual en 30 segundos con capturas antes/después.",
            ]

            fy = curr_y + 40
            for feat in features:
                fy += self._draw_checklist_item(draw, pad_x + 36, fy, feat, font_bold_body, available_w - 72)

            # Highlight
            if highlight:
                hy = curr_y + card_h + 24
                draw.text((pad_x, hy), f"✨ {highlight}", font=font_mono, fill=COLORS["emerald_light"])

        else:
            # ==========================================
            # SLIDE 5: CHECKLIST / RESUMEN & CTA FINAL
            # ==========================================
            draw.text((pad_x, content_y), title, font=font_title_body, fill=COLORS["text_primary"])
            bbox_t = font_title_body.getbbox(title)
            curr_y = content_y + (bbox_t[3] - bbox_t[1]) + 25

            # Checklist de Acción
            check_items = [
                "Define tu riesgo máximo al 1% por operación.",
                "Calcula tu flotante antes de tomar un segundo trade.",
                "Protege tu colchón de ganancias con ratio 1:3.",
                "Registra cada trade en AsTrade para auditar tu disciplina.",
            ]

            card_h = 360 if aspect_ratio == "4:5" else 300
            draw.rounded_rectangle(
                [pad_x, curr_y, w - pad_x, curr_y + card_h],
                radius=24,
                fill=COLORS["bg_surface"],
                outline=COLORS["border_subtle"],
                width=2,
            )

            cy = curr_y + 30
            for item in check_items:
                cy += self._draw_checklist_item(draw, pad_x + 32, cy, item, font_body, available_w - 64)

            # CTA Button Grande
            cta_y = curr_y + card_h + (35 if aspect_ratio == "4:5" else 20)
            draw.rounded_rectangle(
                [pad_x, cta_y, w - pad_x, cta_y + 110],
                radius=22,
                fill=(17, 37, 28),
                outline=COLORS["emerald"],
                width=2,
            )

            cta_sub = "Prueba la bitácora gratis en:"
            bbox_cs = font_mono.getbbox(cta_sub)
            draw.text((w // 2 - (bbox_cs[2] - bbox_cs[0]) // 2, cta_y + 18), cta_sub, font=font_mono, fill=COLORS["emerald_light"])

            cta_url = "astradehub.com"
            bbox_cu = font_title_body.getbbox(cta_url)
            draw.text((w // 2 - (bbox_cu[2] - bbox_cu[0]) // 2, cta_y + 50), cta_url, font=font_title_body, fill=COLORS["text_primary"])

        # 6. FOOTER: Branding y Recordatorio de Guardar
        footer_y = h - 65
        draw.line([(pad_x, footer_y - 20), (w - pad_x, footer_y - 20)], fill=COLORS["border_subtle"], width=1)
        draw.text((pad_x, footer_y), "astradehub.com", font=font_footer, fill=COLORS["emerald_light"])
        save_msg = "Guarda este post 🔖" if slide_idx == total_slides else "Desliza >>>"
        bbox_sm = font_footer.getbbox(save_msg)
        draw.text((w - pad_x - (bbox_sm[2] - bbox_sm[0]), footer_y), save_msg, font=font_footer, fill=COLORS["text_secondary"])

        return canvas.convert("RGB")

    def generate_carousel(
        self,
        script_package_or_data: Union[ScriptPackage, Dict[str, Any], List[Dict[str, Any]]],
        content_id: Optional[str] = None,
        aspect_ratio: str = "4:5",
    ) -> List[Path]:
        """Genera el lote completo de láminas PNG para un carrusel."""
        slides: List[Dict[str, Any]] = []

        if hasattr(script_package_or_data, "carousel_slides"):
            content_id = content_id or getattr(script_package_or_data, "id", "content_carousel")
            for s in script_package_or_data.carousel_slides:
                if hasattr(s, "title"):
                    slides.append({
                        "slide": getattr(s, "slide", len(slides) + 1),
                        "kicker": getattr(s, "kicker", ""),
                        "title": getattr(s, "title", ""),
                        "body": getattr(s, "body", ""),
                        "highlight": getattr(s, "highlight", ""),
                    })
                elif isinstance(s, dict):
                    slides.append(s)
        elif isinstance(script_package_or_data, dict):
            content_id = content_id or script_package_or_data.get("id", "content_carousel")
            slides = script_package_or_data.get("carousel_slides", [])
        elif isinstance(script_package_or_data, list):
            slides = script_package_or_data
            content_id = content_id or "content_carousel"
        else:
            raise ValueError(f"Formato de datos no soportado: {type(script_package_or_data)}")

        if not slides:
            # Fallback a 5 slides estándar si la lista está vacía
            slides = self._get_default_slides()

        target_dir = self.output_dir / content_id
        target_dir.mkdir(parents=True, exist_ok=True)

        total_slides = len(slides)
        ratio_tag = "4_5" if aspect_ratio == "4:5" else "1_1"
        generated_paths: List[Path] = []

        for idx, slide_info in enumerate(slides, start=1):
            slide_img = self.render_slide(slide_info, idx, total_slides, aspect_ratio=aspect_ratio)
            file_name = f"slide_{idx:02d}_{ratio_tag}.png"
            file_path = target_dir / file_name
            slide_img.save(file_path, "PNG", optimize=True)
            generated_paths.append(file_path)

        return generated_paths

    def _get_default_slides(self) -> List[Dict[str, Any]]:
        """Láminas por defecto de alta conversión para demostración."""
        return [
            {
                "slide": 1,
                "kicker": "Regla de Fondeo",
                "title": "¿Por qué el 90% pierde su cuenta por este único error?",
                "body": "No es tu estrategia. Es la regla del Drawdown Trailing que las firmas de evaluación calculan sobre tu balance flotante.",
                "highlight": "Calculado al tick sobre el punto más alto."
            },
            {
                "slide": 2,
                "kicker": "La Trampa",
                "title": "La Ilusión de la Ganancia Flotante",
                "body": "Si subes tu cuenta $3,000 en una operación abierta, tu límite de pérdida sube con ella. Si el precio retrocede, quedas descalificado incluso arriba de tu balance original.",
                "highlight": "El stopout no espera a que cierres el trade."
            },
            {
                "slide": 3,
                "kicker": "Matemática Pro",
                "title": "Auditoría de Números Reales",
                "body": "En una cuenta de $100k con límite del 5%, retroceder de $103k a $97.8k activa la descalificación automática inmediata.",
                "highlight": "Regla estricta de evaluación."
            },
            {
                "slide": 4,
                "kicker": "Solución AsTrade",
                "title": "Control Total con AsTrade",
                "body": "AsTrade audita tu drawdown en tiempo real, bloquea tu operativa ante sobreoperación y calcula tu lotaje seguro.",
                "highlight": "Auditoría continua sin estrés."
            },
            {
                "slide": 5,
                "kicker": "Checklist",
                "title": "Tu Plan de Protección Diario",
                "body": "Aplica estas reglas en cada sesión y protege tu cuenta financiada.",
                "highlight": "Comienza hoy en astradehub.com"
            }
        ]


if __name__ == "__main__":
    generator = CarouselGenerator()
    print("🎨 Renderizando carrusel de prueba 4:5...")
    paths_4_5 = generator.generate_carousel(generator._get_default_slides(), content_id="demo_test", aspect_ratio="4:5")
    print(f"  -> {len(paths_4_5)} láminas generadas en 4:5:")
    for p in paths_4_5:
        print(f"     * {p} ({p.stat().st_size / 1024:.1f} KB)")

    print("\n🎨 Renderizando carrusel de prueba 1:1...")
    paths_1_1 = generator.generate_carousel(generator._get_default_slides(), content_id="demo_test", aspect_ratio="1:1")
    print(f"  -> {len(paths_1_1)} láminas generadas en 1:1:")
    for p in paths_1_1:
        print(f"     * {p} ({p.stat().st_size / 1024:.1f} KB)")
