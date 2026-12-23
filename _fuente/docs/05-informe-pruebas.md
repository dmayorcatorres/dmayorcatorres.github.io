# 5. Informe de pruebas: funcionalidad, accesibilidad y rendimiento

Fecha: 21 de diciembre de 2026 · Entorno: Chromium (Playwright 1.63) sobre el sitio construido en `_site/`, servido localmente. 20 páginas de contenido (10 por idioma), 2 páginas 404 y 4 redirecciones.

## 5.1 Resumen

| Área | Herramienta | Resultado |
|---|---|---|
| Calidad estructural (enlaces, SEO, hreflang, JSON-LD, datos sensibles) | `tools/check_site.py` | **0 errores** en 26 archivos HTML · 10 avisos (enlaces externos de revistas solo disponibles por `http`) |
| Accesibilidad WCAG 2.0/2.1/2.2 A+AA + buenas prácticas | axe-core 4 · `tools/a11y_check.py` | **0 infracciones** en 40 combinaciones (20 páginas × escritorio 1366 px y móvil 390 px) |
| Lighthouse (perfil móvil) | Lighthouse 13.9 | Inicio y Publicaciones (tema claro v2): **100 / 100 / 100 / 100** en Inicio y 99/100/100/100 en Publicaciones (Rendimiento, Accesibilidad, Buenas prácticas, SEO) |
| Pruebas funcionales | Playwright | **19 / 19 superadas** |
| Errores de consola JavaScript | Playwright | **0** |

## 5.2 Rendimiento

| Métrica | Valor |
|---|---|
| LCP (móvil, Lighthouse) | 1,3 s (Inicio) · 1,6 s (Publicaciones) |
| CLS | 0 (se precarga el peso 600 de los títulos para evitar el salto que medía 0,195 en la primera versión clara) |
| TBT | 20–30 ms |
| Peso transferido por página | 195–219 KB (Publicaciones: 303 KB, con todos los registros y sus datos estructurados) |
| Solicitudes por página | 10–11, todas al propio dominio |
| Fotografía | De 488 KB (original) a 37 KB (WebP 800 px) |
| JavaScript | 1 archivo de 6 KB, diferido; el sitio funciona sin él |

## 5.3 Accesibilidad: medidas implementadas

- Enlace «Saltar al contenido», un único `h1` por página, jerarquía de encabezados sin saltos y regiones (`header`, `nav`, `main`, `footer`) con etiquetas.
- Contraste mínimo de 5,2:1 en el texto (ver la paleta en el documento 3) y foco visible de 3 px en todos los controles.
- Objetivos táctiles de al menos 44 × 44 px (WCAG 2.5.8) en botones, chips y menú.
- Menú móvil con patrón *disclosure* (`aria-expanded`, `aria-controls`, cierre con Escape y devolución del foco).
- Filtros con `aria-pressed`, etiquetas visibles y contador de resultados en una región `aria-live`.
- `lang` por página y `lang`/`hreflang` en el selector de idioma; textos alternativos en las imágenes informativas y `alt=""` en las decorativas.
- `prefers-reduced-motion` respetado; sin animaciones automáticas.
- Hoja de estilos de impresión (es la base de los PDF).

**Hallazgos corregidos durante las pruebas:** (1) el nombre accesible del selector de idioma no contenía el texto visible («EN»), en todas las páginas; (2) había saltos de `h1` a `h3` en Proyectos, Trayectoria y Colaboración. Ambos se corrigieron y la segunda ronda dio 0 infracciones.

**Límites de la verificación automática.** axe-core detecta alrededor de la mitad de los criterios WCAG. Se recomienda una revisión manual con lector de pantalla (NVDA o VoiceOver) antes del lanzamiento, sobre todo en los filtros de Publicaciones.

## 5.4 Pruebas funcionales (Playwright)

| # | Prueba | Resultado |
|---|---|---|
| 1 | `?tema=ecgi` en la URL aplica el filtro (4 productos) | Superada |
| 2 | El chip del tema activo queda con `aria-pressed=true` | Superada |
| 3 | «Limpiar filtros» restaura los 94 registros | Superada |
| 4 | La búsqueda ignora tildes («electromiografica») | Superada |
| 5 | Filtro por tipo «Patente» → 1 | Superada |
| 6 | Filtro por año oculta los grupos de años vacíos | Superada |
| 7 | El contador accesible se actualiza | Superada |
| 8 | Filtro de proyectos por área | Superada |
| 9–10 | Redirecciones de `/publications.html` y `/contact.html` | Superada |
| 11 | El selector de idioma lleva a la página equivalente | Superada |
| 12–14 | Menú móvil: cerrado al cargar, se abre, Escape lo cierra y devuelve el foco | Superada |
| 15 | El primer Tab enfoca «Saltar al contenido» | Superada |
| 16–17 | Sin JavaScript: las 94 publicaciones y productos y la navegación son visibles | Superada |
| 18–19 | Los PDF de la hoja de vida (ES y EN) se descargan con el tipo correcto | Superada |

## 5.5 SEO y datos estructurados

- `title` y `description` únicos por página e idioma; `canonical`; `hreflang` es/en/x-default en las 20 páginas.
- `sitemap.xml` con alternativas de idioma y `robots.txt`.
- Open Graph y Twitter Card con imagen 1200 × 630 por idioma.
- JSON-LD válido en todas las páginas: `WebSite`, `Person` (ORCID, afiliación, formación, `knowsAbout`, `sameAs`), `ProfilePage`/`AboutPage`/`CollectionPage`/`ContactPage`, `BreadcrumbList` e `ItemList` con 94 `ScholarlyArticle`/`Chapter`/`Book`/`SoftwareApplication` (con su DOI cuando existe).
- Recomendación tras publicar: validar en *Rich Results Test* y dar de alta el dominio en Google Search Console enviando el sitemap.

## 5.6 Seguridad y privacidad

- Política CSP estricta por `meta` (`default-src 'self'`, sin `unsafe-inline`); comprobado que bloquea scripts inyectados.
- Ningún recurso de terceros: fuentes autoalojadas, sin analítica, sin cookies ni formularios.
- Chequeo automático de patrones sensibles (teléfono, cédula, fecha de nacimiento, dirección): 0 coincidencias en el sitio, los PDF y el repositorio.

## 5.7 Cómo repetir las pruebas

```bash
python3 tools/build.py && python3 tools/check_site.py
npm install axe-core && pip install playwright && playwright install chromium
python3 tools/a11y_check.py --json a11y-report.json
npx lighthouse http://localhost:8000/ --view     # con el sitio servido por build.py --serve
```

## 5.8 Revisión tras la etapa 1 de la auditoría (23-12-2026)

| Prueba | Resultado |
|---|---|
| Chequeo estático (30 páginas, enlaces, hreflang, JSON-LD, datos sensibles) | 0 errores |
| axe-core WCAG 2.1 AA, 18 páginas × 2 anchos (sin contar páginas de redirección) | 0 infracciones |
| Lighthouse `/`, `/publicaciones/`, `/biografia/` | Rendimiento 99–100, accesibilidad 100, buenas prácticas 100, SEO 100; CLS 0 |
| Pruebas funcionales (25), incluidas: ámbito por defecto = producción científica (56), «Todo» (94), «Técnica» (38); redirecciones `/proyectos/`, `/trayectoria/`, `/liderazgo-tecnologico/`; 6 biografías con botón copiar | 25/25 superadas |

## 5.9 Sección de notas y verificación de Search Console (23-12-2026)

| Prueba | Resultado |
|---|---|
| Compilación pública (`--publish`) con una nota en borrador | La sección «Notas» no se genera, la nota no aparece en el sitemap |
| Vista previa con `--borradores` (33 páginas) | 0 errores en el chequeo estático; aviso de borrador visible y `noindex` en la nota |
| axe-core en `/notas/`, `/en/notes/` y la nota (1366 y 390 px) | 0 infracciones |
| Etiqueta `google-site-verification` | Solo se emite en el inicio cuando el campo de `profile.json` tiene valor |

## 5.10 Ajustes de redacción, internacionalización y mantenibilidad (23-12-2026)

| Prueba | Resultado |
|---|---|
| Archivo JSON con una coma faltante | La generación se detiene antes de escribir nada y muestra archivo, línea, columna y causas probables |
| Validación de contenidos (campos obligatorios, tipos, `id` únicos, formatos de fecha) | Detectó cuatro prototipos con `id` repetido; corregidos |
| Flujo «Regenerar sitio» con la opción de imágenes y PDF | Sintaxis YAML válida; la opción está desactivada por defecto |
| Chequeo estático tras los cambios | 0 errores en 30 páginas |
