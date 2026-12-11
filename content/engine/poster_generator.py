"""Generador de Posters Verticales 9:16 (1080x1920) para AsTrade Content Pipeline.

Produce imágenes de alta definición con diseño institucional dark/glow
para empaquetar previews y entregables de video MP4 vertical sin sobrecargar CPU.
"""

import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

# Directorios de referencia
_engine_dir = Path(__file__).resolve().parent
_content_dir = _engine_dir.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))

try:
    from engine.carousel_generator import COLORS, FontManager
except ImportError:
    from content.engine.carousel_generator import COLORS, FontManager


class VerticalPosterGenerator:
    """Generador de posters de alta fidelidad 9:16 (1080x1920) con branding AsTrade."""

    WIDTH = 1080
    HEIGHT = 1920

    def __init__(self, assets_dir: Optional[Path] = None):
        self.assets_dir = assets_dir or (_content_dir / "assets")
        self.brand_dir = self.assets_dir / "brand"
        self.charts_dir = self.assets_dir / "charts"

    def _draw_glowing_background(self, draw: ImageDraw.ImageDraw, canvas: Image.Image):
        """Dibuja el fondo institucional con degradados sutiles y orbes de resplandor."""
        w, h = self.WIDTH, self.HEIGHT

        # Fondo base oscuro
        draw.rectangle([(0, 0), (w, h)], fill=COLORS["bg_base"])

        # Líneas de cuadrícula milimétrica estilo terminal institucional
        grid_color = (20, 27, 40)
        grid_step = 60
        for x in range(0, w, grid_step):
            draw.line([(x, 0), (x, h)], fill=grid_color, width=1)
        for y in range(0, h, grid_step):
            draw.line([(0, y), (w, y)], fill=grid_color, width=1)

        # Orbe de resplandor esmeralda superior (elipse concéntrica)
        center_x, center_y = w // 2, 220
        for r in range(320, 40, -40):
            alpha = int(12 * (1 - r / 320))
            overlay_color = (16, 185, 129)
            # Dibujar anillos de resplandor suave
            draw.ellipse(
                [(center_x - r, center_y - r // 2), (center_x + r, center_y + r // 2)],
                outline=(22, 45, 42),
                width=2,
            )

    def _load_brand_icon(self, size: Tuple[int, int] = (80, 80)) -> Optional[Image.Image]:
        """Carga el icono de marca AsTrade si está disponible."""
        candidates = [
            self.brand_dir / "icon-192.png",
            self.brand_dir / "apple-touch-icon.png",
            self.brand_dir / "favicon-48.png",
        ]
        for c in candidates:
            if c.exists():
                try:
                    img = Image.open(c).convert("RGBA")
                    return img.resize(size, Image.Resampling.LANCZOS)
                except Exception:
                    continue
        return None

    def render_poster(
        self,
        title: str,
        hook: str,
        pillar: str,
        content_id: str,
        kicker: str = "ASTRADE TRADING JOURNAL",
        highlight_metrics: Optional[Dict[str, Any]] = None,
    ) -> Image.Image:
        """Renderiza una imagen completa de poster 9:16 (1080x1920) optimizada para video."""
        canvas = Image.new("RGBA", (self.WIDTH, self.HEIGHT), COLORS["bg_base"])
        draw = ImageDraw.Draw(canvas)

        # 1. Fondo institucional
        self._draw_glowing_background(draw, canvas)

        # Fuentes
        font_logo = FontManager.get_font("bold", 30)
        font_sublogo = FontManager.get_font("regular", 18)
        font_kicker = FontManager.get_font("bold", 20)
        font_hook = FontManager.get_font("bold", 40)
        font_body = FontManager.get_font("regular", 24)
        font_card_title = FontManager.get_font("bold", 26)
        font_stat_val = FontManager.get_font("bold", 42)
        font_stat_lbl = FontManager.get_font("regular", 18)
        font_cta = FontManager.get_font("bold", 36)
        font_footer = FontManager.get_font("regular", 20)

        # 2. HEADER: Branding y Píldora de Categoría
        header_y = 90
        pad_x = 70

        # Cargar icono
        icon = self._load_brand_icon((72, 72))
        if icon:
            canvas.paste(icon, (pad_x, header_y), icon)
            text_x = pad_x + 90
        else:
            text_x = pad_x

        draw.text((text_x, header_y + 6), "ASTRADE", font=font_logo, fill=COLORS["emerald_light"])
        draw.text((text_x, header_y + 44), "INSTITUTIONAL JOURNAL", font=font_sublogo, fill=COLORS["text_secondary"])

        # Píldora de Pilar
        pillar_text = f"● {pillar.upper()}"
        bbox_pill = font_kicker.getbbox(pillar_text)
        pw = (bbox_pill[2] - bbox_pill[0]) + 32
        ph = 42
        px = self.WIDTH - pad_x - pw
        py = header_y + 14
        draw.rounded_rectangle([(px, py), (px + pw, py + ph)], radius=21, fill=(15, 23, 42), outline=COLORS["border_emerald"], width=1)
        draw.text((px + 16, py + 10), pillar_text, font=font_kicker, fill=COLORS["emerald"])

        # 3. TARJETA SUPERIOR: Gancho Viral (0-3s)
        card1_top = 220
        card1_h = 320
        draw.rounded_rectangle(
            [(pad_x, card1_top), (self.WIDTH - pad_x, card1_top + card1_h)],
            radius=24,
            fill=COLORS["bg_surface"],
            outline=COLORS["border_emerald"],
            width=2,
        )

        # Kicker de advertencia
        draw.text((pad_x + 36, card1_top + 30), f"⚡ {kicker.upper()}", font=font_kicker, fill=COLORS["amber"])

        # Gancho / Título envuelto
        hook_lines = self._wrap_text(hook or title, font_hook, max_width=(self.WIDTH - 2 * pad_x - 72))
        y_text = card1_top + 75
        for line in hook_lines[:4]:
            draw.text((pad_x + 36, y_text), line, font=font_hook, fill=COLORS["text_primary"])
            y_text += 50

        # 4. TARJETA CENTRAL: Panel Visual / Gráfico / Métricas Específicas
        card2_top = card1_top + card1_h + 35
        card2_h = 750
        draw.rounded_rectangle(
            [(pad_x, card2_top), (self.WIDTH - pad_x, card2_top + card2_h)],
            radius=24,
            fill=COLORS["bg_surface_alt"],
            outline=COLORS["border_subtle"],
            width=2,
        )

        # Renderizar panel según contenido
        if "drawdown" in content_id.lower() or "01" in content_id:
            self._render_drawdown_kpis(draw, canvas, pad_x, card2_top, card2_h)
        elif "ratio" in content_id.lower() or "02" in content_id:
            self._render_ratio_kpis(draw, canvas, pad_x, card2_top, card2_h)
        elif "journal" in content_id.lower() or "03" in content_id:
            self._render_journal_kpis(draw, canvas, pad_x, card2_top, card2_h)
        else:
            self._render_generic_kpis(draw, canvas, pad_x, card2_top, card2_h, title)

        # 5. BANNER DE SUBTÍTULOS / SINCRONIZACIÓN DE AUDIO
        banner_top = card2_top + card2_h + 35
        banner_h = 130
        draw.rounded_rectangle(
            [(pad_x, banner_top), (self.WIDTH - pad_x, banner_top + banner_h)],
            radius=20,
            fill=(18, 24, 38),
            outline=COLORS["border_subtle"],
            width=1,
        )

        # Barras de onda de sonido animadas (visual)
        wave_x = pad_x + 40
        wave_center_y = banner_top + 65
        bar_heights = [18, 35, 55, 75, 45, 65, 80, 50, 70, 90, 60, 40, 25, 50, 70, 85, 45, 30]
        for idx, bh in enumerate(bar_heights):
            bx = wave_x + idx * 14
            color = COLORS["emerald"] if idx % 2 == 0 else COLORS["cyan"]
            draw.rounded_rectangle(
                [(bx, wave_center_y - bh // 2), (bx + 8, wave_center_y + bh // 2)],
                radius=4,
                fill=color,
            )

        draw.text((wave_x + len(bar_heights) * 14 + 30, banner_top + 34), "🎙️ LOCUCIÓN NEURAL INSTITUCIONAL", font=font_card_title, fill=COLORS["text_primary"])
        draw.text((wave_x + len(bar_heights) * 14 + 30, banner_top + 74), "Subtítulos dinámicos sincronizados palabra por palabra", font=font_body, fill=COLORS["text_secondary"])

        # 6. LLAMADA A LA ACCIÓN (CTA) & FOOTER
        cta_top = banner_top + banner_h + 40
        cta_h = 95
        # Botón CTA resplandeciente en verde esmeralda
        draw.rounded_rectangle(
            [(pad_x, cta_top), (self.WIDTH - pad_x, cta_top + cta_h)],
            radius=24,
            fill=COLORS["emerald"],
            outline=COLORS["emerald_light"],
            width=2,
        )
        cta_text = "Comienza gratis en astradehub.com 👉"
        bbox_cta = font_cta.getbbox(cta_text)
        cta_w = bbox_cta[2] - bbox_cta[0]
        draw.text(
            ((self.WIDTH - cta_w) // 2, cta_top + 26),
            cta_text,
            font=font_cta,
            fill=(11, 15, 25),
        )

        # Footer informativo
        footer_msg = "Guarda este video 🔖 • AsTrade Trading SaaS • Calidad Zero-Blur 1080x1920"
        bbox_foot = font_footer.getbbox(footer_msg)
        foot_w = bbox_foot[2] - bbox_foot[0]
        draw.text(((self.WIDTH - foot_w) // 2, self.HEIGHT - 70), footer_msg, font=font_footer, fill=COLORS["text_muted"])

        return canvas.convert("RGB")

    def _render_drawdown_kpis(self, draw: ImageDraw.ImageDraw, canvas: Image.Image, pad_x: int, top: int, height: int):
        """Renderiza las métricas institucionales de Drawdown Trailing y Límite Diario."""
        font_head = FontManager.get_font("bold", 30)
        font_sub = FontManager.get_font("regular", 22)
        font_big = FontManager.get_font("bold", 54)
        font_lbl = FontManager.get_font("regular", 20)
        font_badge = FontManager.get_font("bold", 22)

        # Encabezado del panel
        draw.text((pad_x + 36, top + 36), "📊 Semáforo de Riesgo & Trailing Drawdown", font=font_head, fill=COLORS["text_primary"])
        draw.text((pad_x + 36, top + 78), "Auditoría en tiempo real para evitar descalificaciones", font=font_sub, fill=COLORS["text_secondary"])

        # Barra de progreso de riesgo
        bar_x = pad_x + 36
        bar_y = top + 140
        bar_w = self.WIDTH - 2 * pad_x - 72
        bar_h = 28
        draw.rounded_rectangle([(bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h)], radius=14, fill=(30, 41, 59))
        
        # Segmento seguro (verde), advertencia (ámbar), peligro (rojo)
        w_green = int(bar_w * 0.50)
        w_amber = int(bar_w * 0.30)
        w_red = bar_w - w_green - w_amber
        draw.rounded_rectangle([(bar_x, bar_y), (bar_x + w_green, bar_y + bar_h)], radius=14, fill=COLORS["emerald"])
        draw.rectangle([(bar_x + w_green - 10, bar_y), (bar_x + w_green + w_amber, bar_y + bar_h)], fill=COLORS["amber"])
        draw.rounded_rectangle([(bar_x + w_green + w_amber - 10, bar_y), (bar_x + bar_w, bar_y + bar_h)], radius=14, fill=COLORS["rose"])

        # Puntero actual
        pointer_x = bar_x + int(bar_w * 0.28)
        draw.polygon([(pointer_x, bar_y - 12), (pointer_x - 10, bar_y - 28), (pointer_x + 10, bar_y - 28)], fill=COLORS["text_primary"])
        draw.text((pointer_x - 45, bar_y - 60), "ACTUAL: 1.4%", font=font_badge, fill=COLORS["emerald_light"])

        # 4 Tarjetas de métricas numéricas (Grid 2x2)
        grid_top = top + 230
        gw = (bar_w - 24) // 2
        gh = 180

        cards = [
            ("Límite Diario Permitido", "-$2,500.00", COLORS["amber"], "Regla de evaluación"),
            ("Pérdida Actual del Día", "-$420.00", COLORS["emerald"], "Margen seguro (83.2%)"),
            ("Trailing Drawdown Pico", "$103,800.00", COLORS["cyan"], "High Watermark registrado"),
            ("Stopout de Cuenta", "$98,610.00", COLORS["rose"], "Límite infranqueable"),
        ]

        for i, (title_lbl, val_str, color, footnote) in enumerate(cards):
            col = i % 2
            row = i // 2
            cx = bar_x + col * (gw + 24)
            cy = grid_top + row * (gh + 20)

            draw.rounded_rectangle([(cx, cy), (cx + gw, cy + gh)], radius=18, fill=COLORS["bg_surface"], outline=(48, 54, 61), width=1)
            draw.text((cx + 24, cy + 24), title_lbl, font=font_lbl, fill=COLORS["text_secondary"])
            draw.text((cx + 24, cy + 62), val_str, font=font_big, fill=color)
            draw.text((cx + 24, cy + 130), footnote, font=font_lbl, fill=COLORS["text_muted"])

        # Callout inferior de advertencia
        callout_y = grid_top + 2 * (gh + 20) + 15
        callout_w = bar_w
        callout_h = 70
        draw.rounded_rectangle([(bar_x, callout_y), (bar_x + callout_w, callout_y + callout_h)], radius=14, fill=(35, 20, 25), outline=COLORS["rose"], width=1)
        draw.text((bar_x + 20, callout_y + 22), "🚨 El Drawdown Trailing se congela al pico. Una vela de retroceso puede descalificarte.", font=font_sub, fill=(255, 200, 200))

    def _render_ratio_kpis(self, draw: ImageDraw.ImageDraw, canvas: Image.Image, pad_x: int, top: int, height: int):
        """Renderiza la comparativa matemática de Ratio 1:3 vs Win Rate."""
        font_head = FontManager.get_font("bold", 30)
        font_sub = FontManager.get_font("regular", 22)
        font_big = FontManager.get_font("bold", 54)
        font_lbl = FontManager.get_font("regular", 20)

        bar_x = pad_x + 36
        bar_w = self.WIDTH - 2 * pad_x - 72

        draw.text((bar_x, top + 36), "📈 Asimetría Matemática: Ratio 1:3 vs Win Rate", font=font_head, fill=COLORS["text_primary"])
        draw.text((bar_x, top + 78), "Por qué 40% de aciertos supera a 80% con ratio negativo", font=font_sub, fill=COLORS["text_secondary"])

        grid_top = top + 150
        gw = (bar_w - 24) // 2
        gh = 180

        cards = [
            ("Ratio Riesgo : Beneficio", "1 : 3.2", COLORS["emerald"], "Objetivo mínimo promedio"),
            ("Profit Factor Institucional", "2.48", COLORS["emerald_light"], "Excelente consistencia"),
            ("Tasa de Acierto (Win Rate)", "42.0%", COLORS["cyan"], "4 aciertos de 10 trades"),
            ("Resultado Neto / Mes", "+$4,840", COLORS["emerald"], "Curva de equidad ascendente"),
        ]

        for i, (title_lbl, val_str, color, footnote) in enumerate(cards):
            col = i % 2
            row = i // 2
            cx = bar_x + col * (gw + 24)
            cy = grid_top + row * (gh + 20)

            draw.rounded_rectangle([(cx, cy), (cx + gw, cy + gh)], radius=18, fill=COLORS["bg_surface"], outline=(48, 54, 61), width=1)
            draw.text((cx + 24, cy + 24), title_lbl, font=font_lbl, fill=COLORS["text_secondary"])
            draw.text((cx + 24, cy + 62), val_str, font=font_big, fill=color)
            draw.text((cx + 24, cy + 130), footnote, font=font_lbl, fill=COLORS["text_muted"])

        # Gráfico conceptual de equidad comparativa
        chart_y = grid_top + 2 * (gh + 20) + 15
        draw.rounded_rectangle([(bar_x, chart_y), (bar_x + bar_w, chart_y + 120)], radius=16, fill=(15, 23, 42), outline=COLORS["border_emerald"], width=1)
        draw.text((bar_x + 24, chart_y + 20), "COMPROBACIÓN MATEMÁTICA EN ASTRADE:", font=FontManager.get_font("bold", 20), fill=COLORS["emerald"])
        draw.text((bar_x + 24, chart_y + 55), "10 trades @ 1% de riesgo: 6 pérdidas (-6%) + 4 ganancias 1:3 (+12%) = +6% NETO", font=font_sub, fill=COLORS["text_primary"])
        draw.text((bar_x + 24, chart_y + 88), "No necesitas tener la razón siempre, necesitas una ventaja matemática asimétrica.", font=font_lbl, fill=COLORS["text_secondary"])

    def _render_journal_kpis(self, draw: ImageDraw.ImageDraw, canvas: Image.Image, pad_x: int, top: int, height: int):
        """Renderiza la galería visual comparativa de bitácora antes y después."""
        font_head = FontManager.get_font("bold", 30)
        font_sub = FontManager.get_font("regular", 22)
        font_badge = FontManager.get_font("bold", 20)

        bar_x = pad_x + 36
        bar_w = self.WIDTH - 2 * pad_x - 72

        draw.text((bar_x, top + 36), "📸 Bitácora Visual AsTrade: Registro en 30s", font=font_head, fill=COLORS["text_primary"])
        draw.text((bar_x, top + 78), "Auditoría de confluencias pre-trade vs ejecución real post-trade", font=font_sub, fill=COLORS["text_secondary"])

        # Intentar cargar capturas de tradingview
        before_chart = self.charts_dir / "before_setup_eurusd.png"
        after_chart = self.charts_dir / "after_fulltp_eurusd.png"

        chart_top = top + 140
        cw = (bar_w - 24) // 2
        ch = 380

        # Tarjeta 1: ANTES (Setup / Tesis)
        draw.rounded_rectangle([(bar_x, chart_top), (bar_x + cw, chart_top + ch)], radius=16, fill=COLORS["bg_surface"], outline=(48, 54, 61), width=1)
        draw.text((bar_x + 20, chart_top + 16), "1. ANTES: Setup & Confluencias", font=font_badge, fill=COLORS["cyan"])

        # Pegar imagen antes si existe
        if before_chart.exists():
            try:
                img_before = Image.open(before_chart).convert("RGBA")
                img_before = img_before.resize((cw - 24, ch - 80), Image.Resampling.LANCZOS)
                canvas.paste(img_before, (bar_x + 12, chart_top + 55), img_before)
            except Exception:
                draw.rectangle([(bar_x + 12, chart_top + 55), (bar_x + cw - 12, chart_top + ch - 12)], fill=(20, 27, 40))
                draw.text((bar_x + 30, chart_top + 160), "EURUSD 1H Order Block", font=font_sub, fill=COLORS["text_secondary"])

        # Tarjeta 2: DESPUÉS (Take Profit Alcanzado)
        cx2 = bar_x + cw + 24
        draw.rounded_rectangle([(cx2, chart_top), (cx2 + cw, chart_top + ch)], radius=16, fill=COLORS["bg_surface"], outline=COLORS["border_emerald"], width=2)
        draw.text((cx2 + 20, chart_top + 16), "2. DESPUÉS: Take Profit (+3.2R)", font=font_badge, fill=COLORS["emerald"])

        # Pegar imagen después si existe
        if after_chart.exists():
            try:
                img_after = Image.open(after_chart).convert("RGBA")
                img_after = img_after.resize((cw - 24, ch - 80), Image.Resampling.LANCZOS)
                canvas.paste(img_after, (cx2 + 12, chart_top + 55), img_after)
            except Exception:
                draw.rectangle([(cx2 + 12, chart_top + 55), (cx2 + cw - 12, chart_top + ch - 12)], fill=(20, 27, 40))
                draw.text((cx2 + 30, chart_top + 160), "EURUSD +62 Pips TP Hit", font=font_sub, fill=COLORS["emerald_light"])

        # Resumen de flujo institucional
        flow_y = chart_top + ch + 25
        flow_h = 135
        draw.rounded_rectangle([(bar_x, flow_y), (bar_x + bar_w, flow_y + flow_h)], radius=16, fill=(15, 23, 42), outline=COLORS["border_subtle"], width=1)
        draw.text((bar_x + 24, flow_y + 18), "⚡ FLUJO DE REGISTRO INSTITUCIONAL:", font=font_badge, fill=COLORS["emerald_light"])
        draw.text((bar_x + 24, flow_y + 54), "1. Pega la URL o captura de TradingView en 1 clic.", font=font_sub, fill=COLORS["text_primary"])
        draw.text((bar_x + 24, flow_y + 88), "2. AsTrade calcula automáticamente tu R:R real, P&L y califica tu emoción.", font=font_sub, fill=COLORS["text_secondary"])

    def _render_generic_kpis(self, draw: ImageDraw.ImageDraw, canvas: Image.Image, pad_x: int, top: int, height: int, title: str):
        """Renderiza un panel genérico con métricas y reglas institucionales."""
        font_head = FontManager.get_font("bold", 30)
        font_sub = FontManager.get_font("regular", 22)
        font_big = FontManager.get_font("bold", 54)
        font_lbl = FontManager.get_font("regular", 20)

        bar_x = pad_x + 36
        bar_w = self.WIDTH - 2 * pad_x - 72

        draw.text((bar_x, top + 36), "📊 Auditoría Institucional de Operativa", font=font_head, fill=COLORS["text_primary"])
        draw.text((bar_x, top + 78), f"Reglas y métricas clave: {title[:40]}", font=font_sub, fill=COLORS["text_secondary"])

        grid_top = top + 150
        gw = (bar_w - 24) // 2
        gh = 180

        cards = [
            ("Riesgo Máximo por Trade", "1.0%", COLORS["amber"], "Preservación estricta de capital"),
            ("Expectancy Matemática", "+$180.00", COLORS["emerald"], "Ventaja estadística positiva"),
            ("Sesión Más Rentable", "New York", COLORS["cyan"], "Volatilidad de alta confluencia"),
            ("Score de Disciplina", "98 / 100", COLORS["emerald_light"], "Cumplimiento del plan"),
        ]

        for i, (title_lbl, val_str, color, footnote) in enumerate(cards):
            col = i % 2
            row = i // 2
            cx = bar_x + col * (gw + 24)
            cy = grid_top + row * (gh + 20)

            draw.rounded_rectangle([(cx, cy), (cx + gw, cy + gh)], radius=18, fill=COLORS["bg_surface"], outline=(48, 54, 61), width=1)
            draw.text((cx + 24, cy + 24), title_lbl, font=font_lbl, fill=COLORS["text_secondary"])
            draw.text((cx + 24, cy + 62), val_str, font=font_big, fill=color)
            draw.text((cx + 24, cy + 130), footnote, font=font_lbl, fill=COLORS["text_muted"])

        callout_y = grid_top + 2 * (gh + 20) + 15
        draw.rounded_rectangle([(bar_x, callout_y), (bar_x + bar_w, callout_y + 110)], radius=16, fill=(15, 23, 42), outline=COLORS["border_emerald"], width=1)
        draw.text((bar_x + 24, callout_y + 20), "💡 VENTAJA COMPETITIVA ASTRADE:", font=FontManager.get_font("bold", 20), fill=COLORS["emerald"])
        draw.text((bar_x + 24, callout_y + 58), "Todo trader profesional audita sus métricas antes de escalar su capital.", font=font_sub, fill=COLORS["text_primary"])

    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Envuelve texto en varias líneas según el ancho máximo en píxeles."""
        words = text.split()
        lines: List[str] = []
        current_line: List[str] = []

        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = font.getbbox(test_line)
            if (bbox[2] - bbox[0]) <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
        if current_line:
            lines.append(" ".join(current_line))
        return lines


if __name__ == "__main__":
    generator = VerticalPosterGenerator()
    img = generator.render_poster(
        title="El Asesino Silencioso de Cuentas: El Drawdown Diario",
        hook="¿Sabías que un trailing drawdown te descalifica incluso en positivo?",
        pillar="Gestión de Riesgo & Drawdown",
        content_id="content_01_drawdown",
    )
    test_out = _content_dir / "deliverables" / "copies" / "test_poster_9_16.png"
    img.save(test_out)
    print(f"Generated test poster: {test_out} ({test_out.stat().st_size / 1024:.1f} KB)")
