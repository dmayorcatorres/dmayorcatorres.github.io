# 7. Guía rápida de edición de contenidos

Los contenidos del sitio están en `_fuente/content/`, en archivos JSON. Esta guía trae un ejemplo listo para copiar de cada cambio habitual. Después de editar, regenere el sitio con *Actions → Regenerar sitio → Run workflow*, como explica el apartado 4.2.

## 7.1 Cinco reglas del formato JSON

1. Los textos van entre comillas rectas `"…"`, nunca entre comillas tipográficas `“…”`. Al copiar desde Word, revise las comillas.
2. Los números (años) van **sin** comillas: `"year": 2027`.
3. Entre dos bloques `{ … }` va una coma; después del último, no.
4. Si un texto incluye comillas, escríbalas así: `\"`. Es más sencillo usar comillas angulares `« »`, que no necesitan nada especial.
5. Cuando no hay dato, use `null` (sin comillas) o deje el texto vacío `""`.

Si hay un error, el generador se detiene sin publicar nada y dice el archivo, la línea y la causa probable. En GitHub el mensaje aparece en *Actions*, dentro del paso «Generar el sitio en la raíz».

## 7.2 Añadir una publicación

Archivo: `publications.json`. Copie este bloque al principio de la lista (después del primer `[`) y termínelo con una coma.

```json
{
  "id": "journal-2027-titulo-breve-sin-tildes",
  "type": "journal",
  "year": 2027,
  "authors": "D. Mayorca-Torres, A. J. León-Salas, D. H. Peluffo-Ordóñez",
  "title": "Título completo del artículo",
  "venue": "Nombre de la revista (Editorial), volumen, páginas",
  "doi": "10.xxxx/xxxxx",
  "url": null,
  "metrics": "Q1 SJR",
  "topics": ["ecgi", "ai"],
  "lang": "en",
  "featured": false
},
```

- `id`: único; use letras, números y guiones.
- `type`: `journal`, `conference`, `chapter`, `proceedings`, `book`, `workingpaper`, `outreach`, `patent`, `software`, `prototype` o `technical`. Los cuatro últimos se muestran en «Producción técnica».
- `topics`: uno o varios de `ecgi`, `biosignals`, `vision`, `ai`, `iot`, `biomech`, `agro`, `education`.
- `featured: true` la muestra entre las tres publicaciones del inicio, que eligen las destacadas más recientes.
- Sin DOI: `"doi": null` y, si existe, la dirección en `"url"`.

## 7.3 Añadir una charla (con video opcional)

Archivo: `activities.json`, lista `talks`.

```json
{
  "date": "2027-03-15",
  "kind": "invited",
  "accepted": false,
  "text": "Título de la charla. Evento, ciudad",
  "video": "https://www.youtube.com/watch?v=XXXXXXXXXXX"
},
```

- `kind`: `invited` (charla invitada), `talk` (ponencia), `poster` u `organization` (organización de eventos).
- `video` es opcional: si se incluye, aparece un enlace «Video» junto a la charla.

## 7.4 Añadir un trabajo dirigido o una participación como jurado

Archivo: `supervision.json`. Los trabajos dirigidos van en la lista `supervision` y los jurados en `jury`. Las cifras del sitio se recalculan solas.

```json
{
  "year": 2027,
  "title": "Título del trabajo",
  "title_en": "English title (only for master's theses; optional)",
  "role": "director",
  "level": "master",
  "institution": "Universidad Internacional de La Rioja (UNIR), España",
  "honor": null
},
```

- `role`: `director` o `codirector` (en la lista `jury`, `jury`).
- `level`: `master` o `undergrad`.
- `honor`: `null`, `"meritoria"` o `"laureada"`.
- No escriba nombres de estudiantes: el sitio los omite por privacidad.

## 7.5 Fecha de inicio del cargo actual

Archivo: `profile.json`, bloque `current_role`. Cambie `"start": null` por la fecha:

```json
"start": "2026-12",
```

Si quiere que la fecha aparezca también en la línea de tiempo, edite el primer bloque de `timeline.json` (`"start": "2026"`).

## 7.6 Añadir un hito a la línea de tiempo

Archivo: `timeline.json`.

```json
{
  "start": "2027",
  "end": null,
  "kind": "research",
  "now": false,
  "es": {"title": "Título del hito", "org": "Institución", "text": "Una o dos frases."},
  "en": {"title": "Milestone title", "org": "Institution", "text": "One or two sentences."}
},
```

`kind` puede ser `education`, `research`, `industry`, `innovation`, `teaching`, `recognition` o `leadership`.

## 7.7 Cambiar la fotografía

1. En GitHub, entre en la carpeta `_fuente`, pulse *Add file → Upload files* y suba la foto con el nombre exacto `foto-nueva.jpg` (vertical, al menos 1000 × 1250 píxeles).
2. Vaya a *Actions → Regenerar sitio → Run workflow* y marque la casilla **«Regenerar también la foto, las imágenes para redes y la hoja de vida en PDF»**.
3. En unos tres minutos el flujo recorta la foto, genera sus versiones (sitio, biografía y prensa), actualiza las imágenes para redes y los PDF, y borra `foto-nueva.jpg` del repositorio.

## 7.8 Notas y Search Console

Vea los apartados 4.6 (notas) y 4.7 (Google Search Console) de la guía de mantenimiento.
