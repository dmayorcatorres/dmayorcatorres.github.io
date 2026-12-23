# 4. Mantenimiento y actualización

## 4.1 Publicar (igual que el sitio anterior: sin cambiar la configuración de GitHub Pages)

El repositorio queda con la misma configuración de siempre: *Settings → Pages → Deploy from a branch → `main` / (root)*, con el dominio de `CNAME`. GitHub Pages sigue siendo gratuito y el dominio se mantiene como hasta ahora.

1. **Respaldar el sitio actual.** En GitHub, abra el selector de rama (`main` ▾), escriba `respaldo-sitio-2026` y pulse *Create branch*. Así puede volver atrás en cualquier momento.
2. **Subir los archivos.** En la página del repositorio: *Add file → Upload files*. Arrastre **todo el contenido** de la carpeta `subir-a-github/` del ZIP (no la carpeta misma), incluidas `_fuente/` y `.github/`, y pulse *Commit changes*.
   - Si su explorador oculta los elementos que empiezan con punto (`.github`, `.gitignore`, `.sitio-generado.txt`), actívelos para verlos o súbalos después; el sitio funciona aunque falten.
   - Los archivos con el mismo nombre (`index.html`, `contact.html`, `publications.html`…) se reemplazan. Los antiguos de nombre distinto (`style.css`, `profile.jpg`) pueden borrarse, porque el nuevo sitio no los usa.
3. **Esperar 1–2 minutos.** GitHub Pages publica automáticamente. El avance se ve en la pestaña *Actions* («pages build and deployment»).
4. **Comprobar** que `https://dagoberto-mayorca.com` muestra el sitio nuevo y que `https://dagoberto-mayorca.com/en/` muestra la versión en inglés.
5. **Volver atrás, si fuera necesario:** en *Settings → Pages* elija la rama `respaldo-sitio-2026`, o restaure los archivos desde esa rama.

> Por qué funciona sin configuración especial: el sitio ya generado (HTML, CSS e imágenes) está en la raíz, como antes. Las fuentes están en `_fuente/`, y GitHub Pages nunca publica las carpetas que empiezan con guion bajo.

## 4.2 Actualizar contenidos

**Opción A, desde la web de GitHub (sin instalar nada):**

1. Edite el archivo que corresponda en `_fuente/content/` (ver la tabla siguiente) con el ícono del lápiz y guarde (*Commit changes*).
2. Vaya a *Actions → Regenerar sitio → Run workflow*. En un minuto el flujo genera el sitio, lo verifica, guarda los cambios en `main` y solicita la publicación.
   - Si el flujo falla al guardar con un error de permisos, active una vez *Settings → Actions → General → Workflow permissions → Read and write permissions*.

**Opción B, en su computador (requiere Python 3 y Git):**

```bash
python3 _fuente/tools/build.py --serve      # vista previa en http://localhost:8000
python3 _fuente/tools/build.py --publish    # genera el sitio definitivo en la raíz
python3 _fuente/tools/check_site.py .       # verificación de calidad
git add -A && git commit -m "Actualizar sitio" && git push
```

`--publish` solo reemplaza los archivos que él mismo generó (los lista en `.sitio-generado.txt`). Nunca toca `_fuente/`, `README.md` ni otros archivos suyos.

### Dónde se cambia cada cosa

Ejemplos listos para copiar y las reglas del formato JSON: `_fuente/docs/07-guia-de-edicion.md`.

| Quiero… | Archivo |
|---|---|
| Añadir una publicación | `_fuente/content/publications.json` (copie un bloque y edítelo; `topics` admite `ecgi, biosignals, vision, ai, iot, biomech, agro, education`; `"featured": true` la muestra en Inicio) |
| Añadir o editar un proyecto | `content/projects.json` (campos `es` y `en`; los campos vacíos no se muestran) |
| Añadir un hito | `content/timeline.json` |
| Añadir un trabajo de grado dirigido o una participación como jurado | `content/supervision.json` (las cifras se recalculan solas) |
| Cambiar cargo, correo, perfiles, formación o distinciones | `content/profile.json` |
| Indicar la fecha de inicio del cargo | `content/profile.json → current_role.start` (p. ej., `"2026-12"`) |
| Completar Google Scholar, LinkedIn o ResearchGate | `content/profile.json → profiles[].url` (si `url` está vacío, el perfil no se muestra) |
| Editar los textos «Sobre mí», «Liderazgo» o «Colaboración» | `content/pages/es/*.html` y `content/pages/en/*.html` |
| Cambiar etiquetas, menús, títulos SEO o descripciones | `content/i18n.json` |
| Cambiar colores o tipografía | `static/assets/css/site.css` (variables al inicio) |
| Cambiar la fotografía | Desde GitHub: subir `_fuente/foto-nueva.jpg` y ejecutar «Regenerar sitio» con la casilla de imágenes y PDF marcada (guía 7.7). En local: `python3 _fuente/tools/make_images.py ruta/a/foto.jpg` (requiere Pillow y Playwright) |
| Regenerar los PDF de la hoja de vida | Desde GitHub: «Regenerar sitio» con la casilla de imágenes y PDF marcada. En local: `python3 _fuente/tools/build.py && python3 _fuente/tools/make_pdfs.py && python3 _fuente/tools/build.py --publish` (requiere Playwright) |

Tras cualquier cambio, regenere el sitio (opción A u opción B). Si el chequeo de calidad falla, el flujo «Regenerar sitio» no guarda nada.

## 4.3 Reglas de contenido

- **Solo información verificable.** Cada logro debe tener soporte (DOI, acta, certificado, CvLAC).
- **El cargo directivo.** Añada resultados a «Liderazgo TIC» (sección de logros) solo cuando existan y puedan demostrarse con indicadores o documentos.
- **Privacidad.** Nunca publique teléfono, cédula, fecha de nacimiento ni dirección. El chequeo automático lo impide. No suba el PDF completo del CvLAC al repositorio (la carpeta `private/` está excluida por `.gitignore`).
- **Bilingüe.** Todo texto nuevo debe tener su versión `es` y `en`.

## 4.4 Revisión semestral (15 minutos)

- [ ] Publicaciones nuevas en `publications.json` (cruzar con ORCID y CvLAC).
- [ ] Trabajos dirigidos nuevos en `supervision.json`.
- [ ] Hitos nuevos en `timeline.json`.
- [ ] Regenerar los PDF de la hoja de vida.
- [ ] Ejecutar la auditoría de accesibilidad local (`_fuente/tools/a11y_check.py`) y revisar el informe.
- [ ] Revisar que los enlaces externos (DOI, perfiles) sigan activos.

## 4.6 Notas (sección «Notas» / «Notes»)

La sección aparece en el sitio solo cuando existe al menos una nota publicada; mientras tanto no hay ninguna página vacía.

1. Copie `_fuente/content/notes/_plantilla.md` con un nombre nuevo (por ejemplo `2027-02-ia-responsable.md`). Los archivos que empiezan por `_` se ignoran.
2. Complete la cabecera: `slug` (dirección, sin tildes ni espacios), `lang` (`es` o `en`), `title`, `date` (AAAA-MM-DD), `description` y `status`.
3. Escriba el texto en Markdown sencillo: subtítulos `##`, listas, **negrita**, *cursiva* y enlaces.
4. Revise el borrador en local: `python3 _fuente/tools/build.py --serve --borradores` y abra `http://localhost:8000/notas/`. Los borradores **nunca** se publican: ni `--publish` ni la acción «Regenerar sitio» los incluyen.
5. Cuando esté lista, cambie `status: borrador` por `status: publicado` y publique como siempre (apartado 4.1). La nota se añade sola al menú del pie, al sitemap y a los datos estructurados (`BlogPosting`).
6. Si escribe la misma nota en el otro idioma, use el mismo valor en `translation` en ambas (el `slug` de la otra) para que se enlacen entre sí.

Ya hay un borrador para revisar: `_fuente/content/notes/2027-01-ecgi-explicada.md` («Ver la actividad eléctrica del corazón desde la piel»).

## 4.7 Google Search Console (una sola vez)

Search Console indica a Google que el sitio es suyo y le entrega el mapa del sitio para que lo indexe antes.

1. Entre en <https://search.google.com/search-console> con su cuenta de Google y elija **Agregar propiedad → Prefijo de la URL**: `https://dagoberto-mayorca.com/`.
2. Como método de verificación elija **Etiqueta HTML**. Google muestra algo como `<meta name="google-site-verification" content="AbC123…">`.
3. Copie solo el valor de `content` en `_fuente/content/profile.json`, campo `"google_site_verification"`, y publique (apartado 4.1). El generador añade la etiqueta a la página de inicio.
4. Cuando la página publicada se haya actualizado (1–2 minutos), pulse **Verificar** en Search Console.
5. En **Sitemaps**, envíe `sitemap.xml`.
6. Opcional: repita los pasos con Bing Webmaster Tools, que permite importar la propiedad desde Search Console.

Alternativa sin tocar el sitio: la verificación por **proveedor de nombres de dominio** (registro TXT en el DNS donde compró el dominio) cubre también `www` y no depende de ninguna etiqueta.

## 4.5 Estructura del repositorio

```
index.html, en/, sobre-mi/, …   sitio publicado (generado por build.py --publish; no editar a mano)
assets/                         CSS, JS, fuentes, imágenes, PDF de la hoja de vida
CNAME                           dominio dagoberto-mayorca.com (no borrar)
README.md                       guía rápida
.sitio-generado.txt             lista de archivos generados (no se publica)
.github/workflows/              regenerar-sitio.yml (botón en Actions) · verificar.yml (chequeo automático)
_fuente/                        NO se publica
  content/                      datos y textos bilingües  ← lo que se edita
  static/                       recursos que se copian tal cual
  tools/                        build.py · check_site.py · a11y_check.py · make_images.py · make_pdfs.py · audit_coverage.py
  docs/                         diagnóstico, posicionamiento, identidad, mantenimiento, pruebas, auditoría
```
