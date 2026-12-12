# Plan Semanal `@astradehub` (`ig-plan`)

*(Copia versionada en el repositorio de `~/.claude/instagram/plan.md`.)*

Anclado a horario prime LATAM / España: `19:00 CET` (`15:00 ART/CLT`, `12:00 CST MX`).  
Recuerda: **la hora importa mucho menos que los primeros 2 segundos del video y la ronda diaria de comentarios.**

---

## 1. Calendario de Publicación (4 Piezas + Stories Diarias)

```text
MON  Solo interacción  (20 min ronda en 10 cuentas antes de publicar nada)
TUE  19:00 CET  REEL      PROOF    #5  Time Collapse     - De 18 min calculando lotaje en webs a 12 s en AsTrade
WED  Solo Stories + interacción (3 a 5 frames en app.html + sticker de encuesta)
THU  19:00 CET  CAROUSEL  TEACH    Job B caption         - Los 4 errores que drenan una evaluación (y cómo auditarlos)
FRI  19:00 CET  REEL      OPINION  #2  Negative Command  - Deja de cambiar de estrategia cada 30 días sin auditar sesgos
SAT  -
SUN  18:30 CET  REEL      STORY    #1  Cost Confession   - Cómo perder 3 evaluaciones por no medir drawdown por sesión
```

### Detalle de Ganchos por Pieza (con `ig-reel/hooks.json` + `hookscore.py`)

1. **Martes — REEL `PROOF` (Fórmula `#5 Time Collapse`):**
   - *Voz en off (0–2s):* `"De 18 minutos calculando lotaje a 12 segundos antes de entrar."` (`hookscore.py`: `49.2`, 11 palabras, 2 marcadores concretos `18` y `12`, payload en palabra 2)
   - *Texto en pantalla (0–2s):* `18 MIN -> 12 SEG`
   - *Ángulo real:* Abrir `calculadora/index.html` con presets guardados para cuentas de distinto tamaño (`$10K`, `$50K`, `$100K`) vs. planilla externa.

2. **Jueves — CARRUSEL `TEACH` (5 slides `1080×1350`, `Job B caption`):**
   - *Portada Slide 1:* `4 ERRORES QUE QUEMAN EVALUACIONES`
   - *Slides 2–4:* (1) Mover el Stop Loss por miedo, (2) Sobreoperar fuera de tu sesión ganadora, (3) No calcular el lotaje fijo según drawdown restante.
   - *Slide 5 (CTA):* `Prueba 7 días gratis ($0 hoy). Comenta DATOS.`

3. **Viernes — REEL `OPINION` (Fórmula `#2 Negative Command`):**
   - *Voz en off (0–2s):* `"Deja de cambiar de estrategia cada 30 días."` (`hookscore.py`: `44.0`, 9 palabras, marcador `30`)
   - *Texto en pantalla (0–2s):* `NO ES TU ESTRATEGIA`
   - *Ángulo real:* Posición central de AsTrade: la mayoría cambia de setup antes de acumular `50` trades auditados en Backtesting Pro.

4. **Domingo — REEL `STORY` (Fórmula `#1 Cost Confession`):**
   - *Voz en off (0–2s):* `"Perdí 3 cuentas de evaluación por no medir este número."` (`hookscore.py`: `59.6 OK`, 12 palabras, `SPECIFICITY 75`, `STAKES 70`, `FRONTLOAD 100`)
   - *Texto en pantalla (0–2s):* `3 CUENTAS PERDIDAS`
   - *Ángulo real:* Escena anónima de bitácora mostrando cómo el drawdown acumulado por sesión NY vs. Londres explica el tropiezo (100% Marca Blanca).

---

## 2. Caption Listo para Copiar (Martes · Validado con `caption.py` + `detect.py`)

```text
Comenta DATOS si ya operaste hoy sin saber tu Profit Factor por sesión.

La mayoría pasa semanas buscando una nueva estrategia cuando el 80% de sus pérdidas viene del mismo horario o de repetir trades tras un stop loss.

Cuando registras cada operación en nuestra bitácora de trading ves en segundos tu curva de equidad, tu drawdown real y las horas donde sí tienes ventaja. Dejas de adivinar qué falló y corriges con números.

#bitacoradetrading #psicotrading #gestionderiesgo
```

**Primer comentario fijado recomendado:**
`Si quieres auditar tus sesiones y drawdown en AsTrade durante 7 días gratis ($0 hoy), entra desde el link de nuestra bio (astradehub.com).`

**Recibo de validación CLI:**
- `caption.py`: `477 / 2200` chars (`PASS`), primera línea `71` chars (`PASS`), `2` marcadores visibles (`PASS`), `3` hashtags específicos (`PASS`), palabras clave `"bitácora de trading"` y `"drawdown"` (`2/2 PASS`), `0` links muertos (`PASS`).
- `detect.py`: `BURSTINESS 78.9`, `SPECIFICITY 57.4`, `SLOP DENSITY 100.0`, `FINGERPRINT 100.0` (`0` caracteres invisibles, `0` guiones largos `—`, `0` muletillas).

---

## 3. Stories Diarias (3 a 5 Frames)

- **Lunes / Miércoles / Sábado:**
  1. Captura nítida de métrica real en `app.html` (efectividad por sesión).
  2. Encuesta binaria (*"¿Sabes en qué hora pierdes más? Sí, lo mido / Opero por intuición"*).
  3. Link directo a `https://astradehub.com` (*"7 días gratis, $0 hoy"*).
- **Jueves / Domingo:** Recordatorio de la pieza publicada + respuesta rápida a dudas de gestión de riesgo.

---

## 4. Ronda Diaria de Interacción (20 Minutos ANTES de Publicar)

Lista fija de `10` cuentas activas de trading en español (redactando respuestas con criterio real mediante `ig-comment`):

- **5 cuentas de alcance (Reach):** educadores grandes (`50K–500K`) de trading en español; comentar en los primeros `15` min aportando criterio técnico.
- **3 cuentas pares (Peers):** herramientas o traders educativos de tamaño similar (`500–10K`) para reciprocidad orgánica.
- **2 compradores potenciales (Buyers):** traders documentando evaluaciones o bitácora diaria; construir relación genuina sin vender en comentarios.
