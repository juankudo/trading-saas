---
name: astrade-audio-phonetics
description: Norma maestra y obligatoria de pronunciación inglesa para términos de trading y marca (trading, trade/trades, trader/traders, AsTrade, astradehub.com, Break Even, Stop Loss, Take Profit, Drawdown, Backtesting, Win Rate, Profit Factor, Profit Split) en locuciones TTS en español (tanto Edge TTS como Chatterbox Multilingual / Open-Higgsfield). Usar siempre antes de redactar guiones, generar voiceovers, configurar manifiestos de audio o auditar videos de AsTrade.
---

# 🎙️ Norma Maestra de Pronunciación Inglesa y Audio — AsTrade

Esta skill es **obligatoria y transversal** para cualquier producción audiovisual de **AsTrade** (`astradehub.com`), sin importar si la locución en español se genera con **Edge TTS** (`es-MX-JorgeNeural` / `es-ES-JorgeNeural`), **Chatterbox Multilingual** (`Spanish (es)` en ComfyUI / Open-Higgsfield) o cualquier otro motor TTS.

---

## 1. Tabla Fonética Oficial (TTS en Español -> Pronunciación Inglesa)

| Término en pantalla / UI | Texto obligatorio enviado al TTS | Prohibido en TTS | Prohibido en subtítulos / UI |
| :--- | :--- | :--- | :--- |
| `trading` | `tréiding` | `trading` | `tréiding` |
| `overtrading` | `óver tréiding` | `overtrading` | `óver tréiding` |
| `trade` / `trades` | `tréid` / `tréids` | `trade` / `trades` | `tréid` / `tréids` |
| `trader` / `traders` | `tréider` / `tréiders` | `trader` / `traders` | `tréider` / `tréiders` |
| `AsTrade` | **`As Tréid`** | `AsTrade` / `Astrade` / `As Trade` | `As Tréid` / `As-Treid` |
| `astradehub.com` | **`As Tréid jób punto com`** | `astradehub.com` | `jób punto com` |
| `Break Even` | `bréik íven` | `break even` | `bréik íven` / `break event` |
| `Stop Loss` | `stóp lós` | `stop loss` | `stóp lós` |
| `Take Profit` | `téik prófit` | `take profit` | `téik prófit` |
| `Drawdown` | `dróudaun` | `drawdown` | `dróudaun` |
| `Backtesting` | `bák tésting` | `backtesting` | `bák tésting` |
| `Win Rate` | `uín reit` | `win rate` | `uín reit` |
| `Profit Factor` / `Profit Split` | `prófit fáktor` / `prófit split` | `profit factor` / `profit split` | `prófit fáktor` / `prófit split` |
| `Setup` / `Payout` / `Dashboard` | `sétap` / `péiaut` / `dáshbord` | formas crudas en inglés | formas fonéticas |
| Siglas (`TP`, `SL`, `BE`, `P&L`) | `Té Pé`, `Ese Ele`, `Bé E`, `Pé y Ele` | siglas leídas en inglés | `Té Pé`, `Ese Ele`, `Bé E` |

> [!CAUTION]
> **Por qué NO usar `"As Trade"` para motores TTS en español:** Un motor TTS en modo español (como Chatterbox `Spanish (es)`) lee `"Trade"` literalmente como *"tra-de"* si no lleva el diptongo tónico **`Tréid`** (`As Tréid` y `tréid` / `tréids`).

---

## 2. Separación Estricta de Canales (Audio vs. Pantalla)

1. **Canal hablado (`tts_text` / `shots[*].narration`):**
   - Siempre procesado con `to_phonetic_spanish_tts()` de [astrade_phonetics.py](../../../scripts/audio/astrade_phonetics.py).
   - Validado antes de enviar al TTS con `assert_no_unadapted_english_tts()` (también activo automáticamente en [run_colab_open_higgsfield.py](../../../scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py) en `estimate` y `run`).
2. **Canal visual (`display_text`, subtítulos, tarjetas UI, PNGs):**
   - Siempre en ortografía limpia: **`AsTrade`**, **`trades`**, **`trading`**, **`Break Even`**, **`Stop Loss`**, **`Take Profit`**.
   - Validado con `assert_no_phonetic_leak_display()` para impedir que se cuele texto fonético (`tréids`, `As Tréid`, `bréik íven`, `stóp lós`, `téik prófit`, `break event`) en subtítulos o tarjetas.

---

## 3. Verificación Obligatoria Antes y Después del Render

1. **Pre-TTS (0 CU):**
   ```powershell
   $env:PYTHONUTF8 = "1"
   python -m unittest scripts.audio.astrade_phonetics -v
   ```
2. **Auditoría auditiva post-render (obligatoria):**
   - Usar `read_file` directamente sobre el `.mp3` de locución generado y sobre el `.mp4` final para confirmar audiblemente que los términos clave se escuchan en inglés (`/tréids/`, `/tréiding/`, `/as tréid/`, `/bréik íven/`, `/stóp lós/`, `/téik prófit/`) y no en español literal (*"tra-des"*, *"as-tra-de"*).
