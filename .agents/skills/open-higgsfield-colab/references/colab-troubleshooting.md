# Troubleshooting — Open Higgsfield Skills en Google Colab

## 1. Error o conflicto de `torch` / CUDA al instalar custom nodes
- **Síntoma:** Algunos `requirements.txt` de custom nodes intentan reinstalar `torch`, `torchvision`, `torchaudio` o `xformers` incompatibles con la versión CUDA de la imagen base de Google Colab.
- **Solución incorporada:** `remote_runner_open_higgsfield.py` filtra automáticamente esas dependencias antes de ejecutar `pip install -r`.
- **Cómo diagnosticar si un nodo falla al cargar:** Revisa `/content/comfyui.log` (el runner en modo `batch` lo incluye dentro de `<id>-outputs.zip` si hubo ejecución parcial, o puedes descargarlo con `colab download -s <session> /content/comfyui.log .`).

## 2. Out Of Memory (OOM) en GPU `T4` (16 GB)
- **Síntoma:** ComfyUI se queda sin VRAM al cargar FLUX + LTX-2.x o Wan 22B en `T4` (`draft`).
- **Causas:** `T4` tiene `16 GB` y no soporta nativamente `bf16`/`fp8` acelerado como `L4`/`A100`.
- **Solución:**
  1. Cambia a `--gpu L4` (`24 GB`, tier `standard` por defecto) o `--gpu A100` (`40 GB`, tier `max`).
  2. Si necesitas quedarte en `T4`, reduce resolución/frames en el manifiesto o fuerza `--tier draft` y verifica que el flujo use modelos cuantizados (GGUF).

## 3. Desconexión inesperada de sesión (`exit 5` / timeout)
- **En modo `batch` (`run`):** El archivo `outputs/state.json` guarda qué `still`/`video` ya terminaron. Si habilitaste `--drive-cache`, los pesos permanecen en `/content/drive/MyDrive/open-higgsfield-cache/models`.
- **En modo `tunnel` (`orchestrate`):** Si `direct.py run` sale con código `5`, vuelve a lanzar `tunnel --yes`, copia la nueva URL `trycloudflare.com` y ejecuta exactamente el mismo comando `direct.py run ... --url <nueva_url>` para reanudar desde el último paso completado en el `manifest.json`.

## 4. `colab drivemount` abre OAuth interactivo o falla
- `colab drivemount` solicita autorización OAuth en tu navegador predeterminado por cada sesión nueva; en ejecuciones automáticas (*headless*) puede bloquear indefinidamente la VM si no apruebas la ventana emergente.
- Por defecto los scripts headless operan directo sobre el almacenamiento NVMe local de la VM (descarga rápida dentro del datacenter de Colab). Si activas `--drive-cache`, mantén el navegador a mano para aprobar OAuth antes de `60s`; ante timeout o fallo, los scripts caen automáticamente al disco local `/content/ComfyUI/models` para no desperdiciar compute units.
- Verifica también espacio libre suficiente en Drive (`20–99 GB` según los workflows) si usas `--drive-cache` en modo interactivo.

## 5. Verificar que no quedaron VMs cobrando Compute Units
Siempre confirma tras terminar cualquier prueba:
```powershell
colab sessions
colab usage
```
Si ves alguna sesión huérfana activa (`open-higgsfield-run` o `open-higgsfield-tunnel`), libérala de inmediato:
```powershell
colab stop -s open-higgsfield-tunnel
```

## 6. `ffmpeg` local en Windows (`mock_comfy.py` / `film-assembly`)
- Los tests estáticos completos de upstream (`.agents/skills/google-colab-runner/tests/test_static.py`) ejecutan `mock_comfy.py`, que invoca `ffmpeg` para generar assets dummy (`still.png`, `clip.mp4`, `sound.wav`). Lo mismo aplica al ensamblado final local (`film-assembly`, `subtitles-captions`).
- En máquinas Windows sin `ffmpeg` en el `PATH`, la validación de empaquetado/nbformat/`no token-shaped strings` pasa normalmente, pero la fase del mock server falla (`FileNotFoundError`). En Google Colab Linux `ffmpeg` ya viene disponible o se instala en la VM durante la ejecución remota.

