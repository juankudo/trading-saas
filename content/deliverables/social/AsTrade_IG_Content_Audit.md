# Auditoría Real de Contenido `@astradehub` (`ig-audit`)

Fecha de auditoría: `2026-12-11`  
Muestra analizada: **20 publicaciones** (total actual de la cuenta, `19` Reels + `1` post de Feed entre `2026-11-23` y `2026-12-11`).

> **Transparencia de métricas:** La conexión OAuth de Zapier devolvió `id`, `timestamp`, `media_type`, `media_product_type`, `permalink`, `caption`, `like_count` y `comments_count` para las `20` piezas. Las consultas a `/insights` (`views`, `reach`, `saved`, `shares`) devolvieron `(#10) Application does not have permission for this action`. Por tanto, el múltiplo outlier de esta pasada se calcula sobre **`like_count` respecto a la mediana de likes (`2.5`)**, y se dejan marcados `views`, `reach`, `hold@3s`, `% no-seguidores`, `guardados` y `compartidos` para completar desde la app móvil (*Instagram Insights*).

---

## 1. Resumen Numérico de la Cuenta

| Métrica observada (API) | Valor real |
| :--- | :--- |
| Publicaciones totales | `20` (`19` Reels, `1` Feed) |
| Seguidores / Seguidos | `6` / `7` |
| Likes totales / Mediana / Media | `63` / **`2.5`** / `3.15` likes por post |
| Comentarios totales | `3` (`0.15` por post) |
| Rango de fechas | `2026-11-23` (`8` Reels el mismo día) al `2026-12-11` |
| Vistas / Alcance / Retención 3s / Guardados / Compartidos | `N/D en API` *(permiso `instagram_manage_insights` no incluido en OAuth de Zapier; revisar en IG Insights móvil)* |

---

## 2. Top 5 y Bottom 5 (por Múltiplo Outlier sobre Mediana de Likes = `2.5`)

### TOP 5
1. **`3.2x`** · `06/12/2026` · `8 likes`, `1 comentario` · Reel [DgmDoNVuoJi](https://www.instagram.com/reel/DgmDoNVuoJi/)  
   *Caption:* `👏astradehub.com link en bio #tradingeducation...` (`7` hashtags)
2. **`2.4x`** · `04/12/2026` · `6 likes`, `0 comentarios` · Reel [DggtgJ7OIVw](https://www.instagram.com/reel/DggtgJ7OIVw/)  
   *Caption:* `astradehub.com` (`0` hashtags)
3. **`2.4x`** · `03/12/2026` · `6 likes`, `1 comentario` · Reel [Dgd3Um5ugCQ](https://www.instagram.com/reel/Dgd3Um5ugCQ/)  
   *Caption:* `astradehub.com` (`0` hashtags)
4. **`2.0x`** · `04/12/2026` · `5 likes`, `1 comentario` · Reel [Dgi0OA5OqXr](https://www.instagram.com/reel/Dgi0OA5OqXr/)  
   *Caption:* `astradehub.com #tradingsignals #traders #finanzas #mercados` (`4` hashtags)
5. **`1.6x`** · `10/12/2026` · `4 likes`, `0 comentarios` · Reel [DgwFteOOzYz](https://www.instagram.com/reel/DgwFteOOzYz/)  
   *Primera línea:* `El **90% de los traders va a repetir exactamente el mismo año otra vez**.` (`12` hashtags, `hookscore.py`: `27.2 WEAK`)

### BOTTOM 5 (y piezas con defectos críticos)
1. **`0.4x`** · `23/11/2026` · `1 like`, `0 comentarios` · Reel [DgGdzEHOXZK](https://www.instagram.com/reel/DgGdzEHOXZK/) *(parte de la ráfaga de 8 Reels en 1 día con caption solo URL)*
2. **`0.8x`** · `07/12/2026` · `2 likes`, `0 comentarios` · Reel [DgpvWgdOWNb](https://www.instagram.com/reel/DgpvWgdOWNb/) *(promo Black Friday ya caducada; primera línea de 17 palabras, `hookscore.py`: `23.4 WEAK`)*
3. **`0.8x`** · `09/12/2026` · `2 likes`, `0 comentarios` · Reel [Dgtnk2vuRoh](https://www.instagram.com/reel/Dgtnk2vuRoh/) *(primera línea larga sin tensión inmediata, `hookscore.py`: `0.0 WEAK`)*
4. **`0.8x`** · `02/12/2026` · `2 likes`, `0 comentarios` · Feed [DgbZHHSJbHH](https://www.instagram.com/p/DgbZHHSJbHH/) *(único post estático, caption completamente vacío)*
5. **`0.8x`** · `11/12/2026` · `2 likes`, `0 comentarios` · Reel [Dg0lNetO2L1](https://www.instagram.com/reel/Dg0lNetO2L1/) *(recién publicado hoy; esperar 48–72 horas de distribución antes de evaluarlo)*

*(Nota sobre `hookscore.py`: el script evalúa señales de tensión y pronombres en inglés, por lo que sus puntajes absolutos en español salen penalizados en `STAKES`/`ADDRESS`, pero acierta exactamente al señalar exceso de palabras >12 y falta de números en tus primeras líneas.)*

---

## 3. Lo que Dicen los Datos Reales

1. **Ráfagas de subida no escalan alcance:** El `23/11/2026` se publicaron `8` Reels el mismo día con caption de una sola línea (`astradehub.com`); `7` de los `8` quedaron entre `1` y `3` likes (`≤ 1.2x`), sin generar comentarios ni seguidores.
2. **El mayor cuello de botella hoy es la conversión perfil + interacción (`6` seguidores tras `20` posts):** Como marca `ig-audit`, un perfil con `45/100` (nombre sin palabras clave, bio con `AsTrade.com` no clickeable y sin fijados claros) pierde a quien llega desde un Reel. Además, `3` comentarios en `20` posts indican cero ronda diaria de interacción saliente.
3. **Errores de formato detectados en captions en vivo:**
   - En [DgwFteOOzYz](https://www.instagram.com/reel/DgwFteOOzYz/) se publicó Markdown literal (`**90%...**` y `` `astradehub.com` ``).
   - En [Dgi0OA5OqXr](https://www.instagram.com/reel/Dgi0OA5OqXr/) se usó `#tradingsignals`, lo cual contradice la posición oficial de AsTrade (*"AsTrade no vende señales"*).
   - Los `6` Reels del `07/12` al `11/12` usan **`12` hashtags** cada uno e incluyen `astradehub.com` en el texto no clickeable, cuando el límite oficial actual de Instagram recomendado por `ig-caption` es **3 a 5 hashtags específicos**.

---

## 4. Qué Dejar de Hacer vs. Qué Repetir Más

- **DEJAR DE HACER (STOP):**
  - Publicar bloques de `12` hashtags o etiquetas genéricas (`#fypreel`, `#tradingsignals`).
  - Pegar Markdown literal (`**negritas**` o comillas invertidas) y URLs dentro del caption.
  - Subir más de `1` Reel al día o publicar sin una primera línea corta (`≤ 125` caracteres) antes del botón `... más`.
  - Mantener ofertas vencidas visibles en el grid (archivar el Reel de Black Friday [DgpvWgdOWNb](https://www.instagram.com/reel/DgpvWgdOWNb/)).
- **HACER MÁS (DO MORE):**
  - Reels visuales 3D / 2.5D estilo `Dg0lNetO2L1` y `Dgyc6HhuIcU` con subtítulos gigantes en pantalla, **empezando con un gancho específico de `5–12` palabras y una cifra concreta** antes de los 2 segundos.
  - Captions limpios de `3` hashtags con una sola acción (`Comenta "DATOS"`).
  - Ronda diaria de `20` minutos comentando con criterio en `10` cuentas del nicho antes de publicar, y revisar semanalmente en Instagram móvil **Retención a los 3s (`hold@3s`)**, **Compartidos por alcance (`sends/reach`)** y **% de no seguidores** para completar este registro.
