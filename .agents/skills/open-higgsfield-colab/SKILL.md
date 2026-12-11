---
name: open-higgsfield-colab
description: >-
  Instala, configura y ejecuta pipelines de mojomast/open-higgsfield-skills
  (video-director, FLUX Klein, LTX-2.x, Wan, Chatterbox, ACE-Step sobre ComfyUI)
  en Google Colab mediante google-colab-cli (L4/A100/T4, caché de pesos en Google Drive,
  control estricto de compute units y advertencias de licencias comerciales). Usar siempre
  que el usuario pida montar, depurar o correr Open Higgsfield Skills en Google Colab.
---

# `open-higgsfield-colab` — Montaje y Ejecución en Google Colab CLI

Skill puente para operar las **37 Agent Skills** de `mojomast/open-higgsfield-skills` desde este entorno **sin GPU local**, automatizando el aprovisionamiento, caché de modelos en Google Drive y cierre seguro de sesiones mediante `google-colab-cli` (`colab`).

---

## 1. Arquitectura Integrada

```text
Prompt del usuario
  └─> video-director (story-bible → shot-planning → manifest.json)
        └─> open-higgsfield-colab (estimación + licencias + spend gate)
              └─> run_colab_open_higgsfield.py (google-colab-cli)
                    ├─ GPU Colab VM (L4 / A100 / T4) + Drive Cache opcional
                    └─ remote_runner_open_higgsfield.py (ComfyUI + custom nodes + runner.py)
                          └─> outputs.zip → colab.py ingest → still-qa / film-assembly
```

- **Instalador idempotente:** [install_open_higgsfield_skills.py](../../../scripts/setup/install_open_higgsfield_skills.py)
- **Orquestador CLI local:** [run_colab_open_higgsfield.py](../../../scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py)
- **Runner remoto en Colab:** [remote_runner_open_higgsfield.py](../../../scripts/cloud/open_higgsfield/remote_runner_open_higgsfield.py)
- **Skill upstream base:** [google-colab-runner](../google-colab-runner/SKILL.md) y [video-director](../video-director/SKILL.md)

---

## 2. Preflight Inicial (0 Compute Units)

Antes de planificar o lanzar cualquier render en Colab, verifica el entorno local con `PYTHONUTF8=1`:

```powershell
$env:PYTHONUTF8 = "1"
python scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py check
```

Valida:
1. Presencia y sesión autenticada de `colab` (`colab usage`).
2. Manifiesto upstream `.agents/skills/.open-higgsfield-upstream.json` (`37` skills).
3. Integridad de las rutas de `video-director` (`direct.py routes`).

---

## 3. Reglas Obligatorias (Costo, Hardware y Licencias)

Derivado de la guía de buenas prácticas del video de referencia (`tD1WKyOtrwA`) y `video-director`:

### A. Compuerta de Compute Units (Nunca gastar sin confirmación)
1. **Siempre** corre primero `estimate` (gasta `0 CU`) y muestra al usuario:
   - Balance actual (`colab usage`).
   - Tiempo estimado de sesión (arranque + descarga de pesos + GPU work + reserva de cierre).
   - Compute units estimados según la GPU.
2. Ninguna llamada a `run` o `tunnel` iniciará una VM si no se incluye `--yes` explícitamente tras recibir aprobación humana.
3. En modo `run`, la VM se detiene siempre en el bloque `finally:` (`colab stop -s <session>`). En modo `tunnel`, recuerda ejecutar `colab stop -s <session>` al finalizar porque Colab factura por minuto conectado.

### B. Tabla de GPUs y Tiers en Google Colab

| GPU (`--gpu`) | VRAM nominal | Tier automático | Tarifa ref. Colab (`CU/h` aprox.) | Uso recomendado |
| :--- | :--- | :--- | :--- | :--- |
| **`L4`** *(Default)* | `24 GB` (`~22.5 GiB`) | `standard` | `~4.8` | Mejor equilibrio costo/VRAM para FLUX 3 Klein + LTX/Wan estándar |
| `T4` | `16 GB` *(sin `bf16`)* | `draft` | `~1.8` | Pruebas rápidas; LTX 22B puede requerir GGUF o sufrir OOM |
| `A100` | `40 GB` | `max` | `~11.8` | Alta calidad / upscaling SeedVR2 / transiciones FLF |
| `H100` | `80 GB` | `max` | `~18.0` | Cargas pesadas (sujeto a disponibilidad del plan) |

> Nota: Las tarifas `CU/h` de `gpu-tiers.json` son estimaciones de referencia; verifica siempre la cifra viva en `colab usage` o el panel de recursos de Colab y usa `--cu-per-hour` si necesitas ajustar la proyección.

### C. Tabla de Licencias para Uso Comercial (¡Crítico!)
Que un modelo tenga pesos abiertos (*open-weights*) **no** garantiza uso comercial sin restricciones:

| Modelo / Familia | Licencia | Uso comercial | Acción recomendada si `commercial_use: true` |
| :--- | :--- | :--- | :--- |
| **FLUX.2 Klein 4B** (`draft`) | `Apache-2.0` | Permitido | Seguro como ruta base para pruebas y anuncios si se evita LTX |
| **FLUX.2 Klein 9B** (`standard` / `max`) | Licencia restringida para pesos locales | **Restringido** | Advertir al usuario; usar alternativa autorizada o licencia comercial |
| **LTX-2.x / LTX23** (Lightricks) | *LTX-2 Community License* (No OSI) | **Con restricciones** | Leer términos antes de vender anuncios/videos a clientes |
| **Qwen-Image-Edit / Wan 2.1 / Chatterbox** | Apache-2.0 / MIT *(según model card)* | Revisar model card | Confirmar licencia vigente en Hugging Face antes de publicar |

### D. Norma Obligatoria de Pronunciación Inglesa en Locuciones ES (Chatterbox / Open-Higgsfield)
Todo `manifest.json` con `brief.audio.language == "es"` y `narration: true` **DEBE** usar texto adaptado fonéticamente en `shots[*].narration` según [astrade-audio-phonetics](../astrade-audio-phonetics/SKILL.md) y [astrade_phonetics.py](../../../scripts/audio/astrade_phonetics.py) antes de enviarse a Chatterbox Multilingual (`Spanish (es)`):
- `trading` → `tréiding` · `trade` / `trades` → `tréid` / `tréids` · `trader` / `traders` → `tréider` / `tréiders`
- `AsTrade` → **`As Tréid`** · `astradehub.com` → **`As Tréid jób punto com`**
- `Break Even` → `bréik íven` · `Stop Loss` → `stóp lós` · `Take Profit` → `téik prófit` · `Drawdown` → `dróudaun`
- **Compuerta automática:** `run_colab_open_higgsfield.py` valida `shots[*].narration` con `find_unadapted_english_tts()` en `estimate` (aviso) y bloquea `run` (0 CU gastados) si quedan términos ingleses crudos salvo `--skip-phonetics-check`. Los subtítulos/UI visibles en pantalla siguen usando ortografía limpia (`trades`, `AsTrade`, `Break Even`, `Stop Loss`, `Take Profit`).

---

## 4. Tres Modos de Ejecución en Google Colab

### Modo 1 — Batch Automatizado por CLI *(Recomendado)*
Empaqueta el manifiesto, levanta la VM, monta caché de modelos en Google Drive (opcional), descarga solo los pesos del tier, ejecuta ComfyUI + `runner.py`, descarga `<id>-outputs.zip`, integra con `colab.py ingest` y apaga la VM automáticamente:

```powershell
# 1. Estimar sin costo
$env:PYTHONUTF8 = "1"
python scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py estimate `
  --manifest ruta/al/manifest.json --gpu L4

# 2. (Opcional) si usas modelos gated de Hugging Face, exporta HF_TOKEN solo en esta sesión de terminal:
$env:HF_TOKEN = "hf_tu_token_aqui"

# 3. Tras confirmación explícita del usuario, ejecutar con caché en Google Drive:
python scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py run `
  --manifest ruta/al/manifest.json `
  --gpu L4 `
  --drive-cache `
  --max-minutes 45 `
  --yes

# 4. (Opcional) Regenerar un job puntual sin repetir clips/música ya listos (ej. solo locución):
python scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py run `
  --manifest ruta/al/manifest.json `
  --gpu T4 `
  --only-jobs voiceover `
  --max-minutes 20 `
  --yes
```

- Con `--drive-cache`, los modelos descargados se guardan en `/content/drive/MyDrive/open-higgsfield-cache/models`, evitando re-descargar `20–99 GB` en futuras sesiones.

### Modo 2 — Túnel Interactivo (`orchestrate` con QA en vivo)
Útil cuando quieres que `video-director` evalúe cada imagen/toma (`still-qa`, `shot-qc`, reintentos) contra ComfyUI en tiempo real:

```powershell
# 1. Levantar ComfyUI + cloudflared en Colab (tras estimate y aprobación con --yes)
python scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py tunnel `
  --manifest ruta/al/manifest.json --gpu L4 --drive-cache --yes

# 2. Copiar la línea TUNNEL_URL=https://xxxx.trycloudflare.com que imprime el runner y ejecutar:
python .agents/skills/video-director/scripts/direct.py approve ruta/al/manifest.json spend
python .agents/skills/video-director/scripts/direct.py run ruta/al/manifest.json `
  --target google-colab --url https://xxxx.trycloudflare.com

# 3. OBLIGATORIO al terminar: apagar la sesión para detener el consumo de compute units
colab stop -s open-higgsfield-tunnel
```

### Modo 3 — Fallback Manual en Navegador (`.ipynb`)
Si prefieres ejecutar en la interfaz web de Colab sin usar `colab exec`:
```powershell
python .agents/skills/video-director/scripts/direct.py package --target google-colab ruta/al/manifest.json --out dist/open_higgsfield
```
Sube el `.ipynb` generado a Google Colab, configura el secreto `HF_TOKEN` en el panel de secretos de Colab y ejecuta las celdas; luego importa los resultados localmente con `colab.py ingest`.

---

## 5. Seguridad de Credenciales y Mantenimiento

- **Nunca** escribas `HF_TOKEN` dentro de `.json`, `.py`, `.md` ni en bundles `.zip`. `run_colab_open_higgsfield.py` lo pasa solo por `--env HF_TOKEN=...` en memoria al kernel de Colab y `remote_runner_open_higgsfield.py` limpia `os.environ["HF_TOKEN"]` al terminar las descargas.
- Para actualizar o reparar las 37 skills desde upstream sin perder esta skill ni tus skills de AsTrade:
  ```powershell
  python scripts/setup/install_open_higgsfield_skills.py
  ```
- Consulta [colab-troubleshooting.md](./references/colab-troubleshooting.md) ante errores de CUDA/`torch`, OOM en `T4` o caídas de sesión.
