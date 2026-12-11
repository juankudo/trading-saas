"""Motor de generación de guiones y copys promocionales para AsTrade.

Genera paquetes de guion estructurados en 3 actos (Gancho 0-3s, Agitación/Problema,
Solución AsTrade y CTA) con copys para redes sociales y desglose de carruseles.
Cumple estrictamente con la política de marca blanca (sin nombres comerciales de prop firms).
"""

import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ensure content directory and repo root are in sys.path
_content_dir = Path(__file__).resolve().parent.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))
if str(_content_dir.parent) not in sys.path:
    sys.path.insert(0, str(_content_dir.parent))

try:
    from engine.phonetics import to_phonetic_spanish
except ImportError:
    try:
        from phonetics import to_phonetic_spanish
    except ImportError:
        from content.engine.phonetics import to_phonetic_spanish


@dataclass
class BodyAct:
    """Acto o segmento de la narrativa audiovisual."""
    act: int
    name: str
    text: str
    visual_cue: str


@dataclass
class CarouselSlide:
    """Lámina individual para carrusel de Instagram/TikTok (4:5 o 1:1)."""
    slide: int
    kicker: str
    title: str
    body: str
    highlight: str = ""


@dataclass
class SocialCopy:
    """Texto para publicación en feed/reels con hashtags optimizados."""
    caption: str
    hashtags: List[str]


@dataclass
class ScriptPackage:
    """Paquete integral de contenido listo para producción audiovisual y redes."""
    id: str
    title: str
    day: int
    pillar: str
    theme_id: str
    hook: str
    body_acts: List[BodyAct]
    solution: str
    cta: str
    narration_text: str
    phonetic_narration_text: str
    social_copy: SocialCopy
    carousel_slides: List[CarouselSlide]

    def to_dict(self) -> Dict[str, Any]:
        """Serializa el paquete a un diccionario estructurado."""
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        """Serializa a JSON con codificación UTF-8."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        """Genera un archivo Markdown documentado para el creador de contenido."""
        acts_md = "\n\n".join(
            f"### Acto {act.act}: {act.name}\n"
            f"- **Guion**: {act.text}\n"
            f"- **Acción Visual / Cue**: `{act.visual_cue}`"
            for act in self.body_acts
        )
        slides_md = "\n\n".join(
            f"#### Slide {slide.slide}: [{slide.kicker}] {slide.title}\n"
            f"{slide.body}\n"
            f"*{slide.highlight}*" if slide.highlight else ""
            for slide in self.carousel_slides
        )
        hashtags_str = " ".join(self.social_copy.hashtags)

        return (
            f"# {self.title}\n\n"
            f"**Pilar**: {self.pillar} | **Día**: {self.day} | **ID**: `{self.id}`\n\n"
            f"---\n\n"
            f"## 🪝 Gancho Viral (0-3s)\n"
            f"> \"{self.hook}\"\n\n"
            f"## 🎬 Estructura del Video Vertical (9:16)\n\n"
            f"{acts_md}\n\n"
            f"### Llamada a la Acción (CTA)\n"
            f"- **Texto**: {self.cta}\n"
            f"- **Enlace Oficial**: `astradehub.com`\n\n"
            f"---\n\n"
            f"## 🎙️ Locución Completa\n\n"
            f"### Texto Original\n"
            f"{self.narration_text}\n\n"
            f"### Texto Fonético Normalizado (Edge-TTS)\n"
            f"{self.phonetic_narration_text}\n\n"
            f"---\n\n"
            f"## 📱 Copy para Redes Sociales (Instagram / TikTok)\n\n"
            f"{self.social_copy.caption}\n\n"
            f"**Hashtags**:\n"
            f"{hashtags_str}\n\n"
            f"---\n\n"
            f"## 📊 Contenido de Carrusel (5 Láminas 4:5 / 1:1)\n\n"
            f"{slides_md}\n"
        )


class ScriptGenerator:
    """Motor de generación de guiones a partir del calendario de pilares."""

    DEFAULT_CALENDAR_PATH = (
        Path(__file__).resolve().parent.parent / "config" / "calendar.json"
    )

    def __init__(self, calendar_path: Optional[Path] = None):
        self.calendar_path = calendar_path or self.DEFAULT_CALENDAR_PATH
        self.calendar_data = self._load_calendar()
        self.pillars: List[Dict[str, Any]] = self.calendar_data.get("pillars", [])
        self.white_label_policy = self.calendar_data.get("white_label_policy", {})

    def _load_calendar(self) -> Dict[str, Any]:
        """Carga el calendario institucional en JSON."""
        if not self.calendar_path.exists():
            raise FileNotFoundError(f"Calendar not found at {self.calendar_path}")
        with open(self.calendar_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _sanitize_white_label(self, text: str) -> str:
        """Garantiza el cumplimiento estricto de la política de marca blanca."""
        if not text:
            return ""
        prohibited = set(self.white_label_policy.get("prohibited_brands", []))
        extra_brands = [
            "The Funded Trader", "TheFundedTrader",
            "Funded Next", "FundedNext",
            "My Forex Funds", "MyForexFunds",
            "Top Step", "Topstep",
            "FTMO", "Apex", "Funding Pips", "E8 Funding"
        ]
        prohibited.update(extra_brands)
        sorted_brands = sorted(prohibited, key=lambda b: len(b), reverse=True)
        sanitized = text
        for brand in sorted_brands:
            pattern = re.compile(rf"\b{re.escape(brand)}\b", re.IGNORECASE)
            sanitized = pattern.sub("firma de fondeo", sanitized)
        return sanitized

    def get_pillar_by_day(self, day: int) -> Dict[str, Any]:
        """Obtiene la configuración del pilar para un día (1 al 7)."""
        day_normalized = ((day - 1) % 7) + 1
        for p in self.pillars:
            if p.get("day") == day_normalized:
                return p
        return self.pillars[0]

    def generate_for_day(self, day: int, hook_index: int = 0) -> ScriptPackage:
        """Genera un paquete completo de contenido para un día específico del calendario."""
        p = self.get_pillar_by_day(day)
        day_num = p.get("day", day)
        theme_id = p.get("theme_id", f"pillar_{day_num}")
        content_id = f"content_{day_num:02d}_{theme_id}"
        title = self._sanitize_white_label(p.get("title", f"Pilar {day_num}"))
        pillar_name = self._sanitize_white_label(p.get("pillar", "General"))

        hooks = p.get("hooks", ["Optimiza tu trading institucional con AsTrade."])
        selected_hook = self._sanitize_white_label(hooks[hook_index % len(hooks)])

        pain = self._sanitize_white_label(p.get("pain_point", ""))
        agitation = self._sanitize_white_label(p.get("agitation", ""))
        solution = self._sanitize_white_label(p.get("solution_feature", ""))
        astrade_action = self._sanitize_white_label(p.get("astrade_action", ""))
        cta = self._sanitize_white_label(p.get("cta", "Ingresa ahora a astradehub.com"))
        hashtags = p.get("hashtags", ["#astrade", "#trading", "#forex"])

        # Construcción de los 3 actos narrativos con sanitización en cada campo
        act1_text = f"{selected_hook} {pain}"
        act1_cue = "Pulse ring rojo sobre drawdown / gráfico con vela de reversión brusca"

        act2_text = f"{agitation} La mayoría de traders ignoran que sin un control milimétrico de las reglas, la probabilidad matemática juega en su contra."
        act2_cue = "Zoom suave al cálculo de ratio y visualización de la curva de equidad"

        act3_text = f"Aquí es donde entra la ventaja de AsTrade: {solution}. {astrade_action}."
        act3_cue = "Aparición limpia de la tarjeta de métricas con resplandor verde esmeralda institucional"

        body_acts = [
            BodyAct(
                act=1,
                name="Gancho y Agitación de Dolor",
                text=self._sanitize_white_label(act1_text),
                visual_cue=self._sanitize_white_label(act1_cue),
            ),
            BodyAct(
                act=2,
                name="Anatomía de la Falla y Reglas",
                text=self._sanitize_white_label(act2_text),
                visual_cue=self._sanitize_white_label(act2_cue),
            ),
            BodyAct(
                act=3,
                name="Solución AsTrade y Ventaja",
                text=self._sanitize_white_label(act3_text),
                visual_cue=self._sanitize_white_label(act3_cue),
            ),
        ]

        # Locución continua consolidada
        narration_full = (
            f"{selected_hook} {pain} {agitation} "
            f"Para solucionar esto, {solution}. {astrade_action}. {cta}"
        )
        narration_clean = self._sanitize_white_label(narration_full)
        phonetic_narration = to_phonetic_spanish(narration_clean)

        # Copy para redes
        caption = self._sanitize_white_label(
            f"🚨 {title}\n\n"
            f"{selected_hook}\n\n"
            f"La cruda realidad: {pain}\n\n"
            f"💡 La solución profesional:\n"
            f"{solution}\n\n"
            f"👇 Da el salto al trading institucional:\n"
            f"🔗 {cta}"
        )
        social_copy = SocialCopy(caption=caption, hashtags=hashtags)

        # Slides de Carrusel (5 láminas estándar de alta retención)
        carousel_slides = [
            CarouselSlide(
                slide=1,
                kicker=self._sanitize_white_label("ERROR CRÍTICO"),
                title=self._sanitize_white_label(title),
                body=self._sanitize_white_label(selected_hook),
                highlight=self._sanitize_white_label("Desliza para ver la regla matemática 👉"),
            ),
            CarouselSlide(
                slide=2,
                kicker=self._sanitize_white_label("EL PROBLEMA"),
                title=self._sanitize_white_label("¿Por qué la mayoría falla?"),
                body=self._sanitize_white_label(pain),
                highlight=self._sanitize_white_label("No es el análisis técnico, son las reglas de cuenta."),
            ),
            CarouselSlide(
                slide=3,
                kicker=self._sanitize_white_label("LA TRAMPA"),
                title=self._sanitize_white_label("El Impacto Psicológico"),
                body=self._sanitize_white_label(agitation),
                highlight=self._sanitize_white_label("El mercado penaliza la improvisación."),
            ),
            CarouselSlide(
                slide=4,
                kicker=self._sanitize_white_label("EL SISTEMA"),
                title=self._sanitize_white_label("La Solución AsTrade"),
                body=self._sanitize_white_label(solution),
                highlight=self._sanitize_white_label(astrade_action),
            ),
            CarouselSlide(
                slide=5,
                kicker=self._sanitize_white_label("CHECKLIST & CTA"),
                title=self._sanitize_white_label("Eleva tu Operativa Hoy"),
                body=self._sanitize_white_label(f"Audita cada trade con rigor institucional.\n\n🌐 astradehub.com"),
                highlight=self._sanitize_white_label("Guarda este post y compártelo con tu comunidad."),
            ),
        ]

        return ScriptPackage(
            id=content_id,
            title=title,
            day=day_num,
            pillar=pillar_name,
            theme_id=theme_id,
            hook=selected_hook,
            body_acts=body_acts,
            solution=solution,
            cta=cta,
            narration_text=narration_clean,
            phonetic_narration_text=phonetic_narration,
            social_copy=social_copy,
            carousel_slides=carousel_slides,
        )

    def generate_package(self, day: int = 1, hook_index: int = 0) -> ScriptPackage:
        """Alias conveniente para generate_for_day."""
        return self.generate_for_day(day=day, hook_index=hook_index)

    def generate_custom_topic(
        self,
        topic: str,
        pillar_name: str = "Estrategia & Métricas",
        custom_id: Optional[str] = None,
    ) -> ScriptPackage:
        """Genera un paquete de guion para un tema personalizado ad-hoc."""
        topic_clean = self._sanitize_white_label(topic)
        pillar_clean = self._sanitize_white_label(pillar_name)

        # Clamping del slug/cid a max 40 caracteres para evitar errores Windows MAX_PATH
        slug = re.sub(r'[^a-zA-Z0-9]+', '_', topic_clean).strip('_').lower()
        if not custom_id:
            cid = f"content_custom_{slug}"[:40].rstrip('_')
        else:
            cid = custom_id[:40].rstrip('_')
        if not cid:
            cid = "content_custom_topic"

        title = self._sanitize_white_label(f"Dominio de Trading: {topic_clean}")
        hook = self._sanitize_white_label(
            f"¿Cometes este error al operar {topic_clean}? La mayoría de traders no se dan cuenta hasta que es tarde."
        )
        pain = self._sanitize_white_label(
            f"Operar {topic_clean} sin reglas preestablecidas genera inconsistencia y violaciones de drawdown no planificadas."
        )
        agitation = self._sanitize_white_label(
            "Cuando el mercado cambia de volatilidad, la falta de una bitácora analítica hace imposible diagnosticar la falla."
        )
        solution = self._sanitize_white_label(
            f"En AsTrade registras cada confluencia de {topic_clean} en 30 segundos, auditando automáticamente tu ratio riesgo beneficio y tu margen de pérdida diaria."
        )
        cta = self._sanitize_white_label("Profesionaliza tu operativa en astradehub.com")
        hashtags = ["#trading", "#astrade", "#forex", "#analisistecnico", "#cuentasdefondeo"]

        act1 = BodyAct(
            1,
            "Gancho Viral",
            hook,
            self._sanitize_white_label("Gráfico de alta definición con foco en el setup"),
        )
        act2 = BodyAct(
            2,
            "Anatomía del Error",
            self._sanitize_white_label(f"{pain} {agitation}"),
            self._sanitize_white_label("Animación de advertencia en ámbar institucional"),
        )
        act3 = BodyAct(
            3,
            "Solución AsTrade",
            solution,
            self._sanitize_white_label("Muestra del panel de métricas con resplandor verde esmeralda"),
        )

        narration = self._sanitize_white_label(f"{hook} {pain} {agitation} {solution} {cta}")
        phonetic = to_phonetic_spanish(narration)

        caption = self._sanitize_white_label(
            f"📊 Análisis de Trading: {topic_clean}\n\n"
            f"{hook}\n\n"
            f"Recuerda: {pain}\n\n"
            f"🚀 Solución institucional con AsTrade:\n{solution}\n\n"
            f"🔗 {cta}"
        )

        slides = [
            CarouselSlide(1, self._sanitize_white_label("ANÁLISIS INSTITUCIONAL"), topic_clean, hook, self._sanitize_white_label("Desliza para auditar el setup 👉")),
            CarouselSlide(2, self._sanitize_white_label("LA FALLA COMÚN"), self._sanitize_white_label("¿Dónde se pierde el trade?"), pain, self._sanitize_white_label("La emoción nubla la ejecución.")),
            CarouselSlide(3, self._sanitize_white_label("EL DIAGNÓSTICO"), self._sanitize_white_label("Lo que dicen tus números"), agitation, self._sanitize_white_label("La bitácora revela la verdad.")),
            CarouselSlide(4, self._sanitize_white_label("LA HERRAMIENTA"), self._sanitize_white_label("Ventaja AsTrade"), solution, self._sanitize_white_label("Registro en 30 segundos.")),
            CarouselSlide(5, self._sanitize_white_label("PLAN DE ACCIÓN"), self._sanitize_white_label("Audita tu Próximo Trade"), self._sanitize_white_label("Accede a tu panel en astradehub.com"), self._sanitize_white_label("Guarda este post.")),
        ]

        return ScriptPackage(
            id=cid,
            title=title,
            day=0,
            pillar=pillar_clean,
            theme_id="custom_topic",
            hook=hook,
            body_acts=[act1, act2, act3],
            solution=solution,
            cta=cta,
            narration_text=narration,
            phonetic_narration_text=phonetic,
            social_copy=SocialCopy(caption=caption, hashtags=hashtags),
            carousel_slides=slides,
        )

    def save_package(self, package: ScriptPackage, output_dir: Path) -> Dict[str, Path]:
        """Guarda los artefactos del paquete en formatos JSON y Markdown."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        json_path = output_dir / f"{package.id}_meta.json"
        md_path = output_dir / f"{package.id}_script.md"

        with open(json_path, "w", encoding="utf-8") as f:
            f.write(package.to_json(indent=2))

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(package.to_markdown())

        return {"json": json_path, "markdown": md_path}


if __name__ == "__main__":
    generator = ScriptGenerator()
    pkg = generator.generate_for_day(2)  # Martes: Drawdown
    print(f"Generated Package ID: {pkg.id}")
    print(f"Title: {pkg.title}")
    print(f"Hook: {pkg.hook}")
    print(f"Phonetic Narration (preview):\n{pkg.phonetic_narration_text[:160]}...")
