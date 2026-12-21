# 1. Diagnóstico del sitio existente y del perfil profesional

Fecha: 21 de diciembre de 2026 · Fuentes analizadas: repositorio `dmayorcatorres.github.io-main`, hoja de vida LaTeX (moderncv, 19 secciones) y CvLAC (PDF de 28 páginas, escaneado; leído con OCR y revisión visual).

## 1.1 Sitio existente

| Aspecto | Hallazgo | Severidad |
|---|---|---|
| Arquitectura | 5 páginas HTML estáticas escritas a mano, una hoja CSS de 3,7 KB, sin JavaScript ni proceso de construcción. Cada cambio exige editar varias páginas. | Media |
| Idioma | Solo inglés, aunque gran parte de la audiencia (Colombia, Ecuador, España, América Latina) es hispanohablante. Sin `hreflang`. | Alta |
| Información desactualizada | Se presenta como *PhD Candidate* (2020–present); la tesis se defendió el 21-07-2026 con calificación Sobresaliente. No menciona el nuevo cargo directivo. | Alta |
| Enlaces rotos | El botón *Download CV* apunta a `CV_Mayorca_Torres_v6.pdf`, que no existe en el repositorio (error 404). | Alta |
| Marcadores sin completar | La página de contacto muestra literalmente «Google Scholar — replace with your profile URL», y lo mismo para ORCID y LinkedIn, además de un bloque de instrucciones internas («Suggested use of this page»). | Alta |
| Datos personales | Número de celular personal publicado en `contact.html`. | Alta |
| Imagen | `profile.jpg` de 2316 × 3088 px y 488 KB sin optimizar ni versiones responsivas; selfie con fondo blanco. | Media |
| SEO | Sin Open Graph, datos estructurados, sitemap, robots.txt, canonical ni página 404. | Alta |
| Accesibilidad | Sin enlace para saltar al contenido, sin `aria-current`, sin estados de foco definidos y con la navegación duplicada sin etiquetas. | Media |
| Identidad | Plantilla genérica (tarjetas con sombra, Arial, azul estándar), sin elementos diferenciadores. | Media |
| Cifras | «20+ undergraduate theses» subestima los 34 trabajos de pregrado y 18 de maestría documentados. | Baja |

**Conclusión técnica.** Conservar la arquitectura manual no es sostenible para un sitio bilingüe de 20 páginas con más de 60 publicaciones. Se migró a un **generador estático propio en Python sin dependencias**: los datos están en JSON, los textos en fragmentos HTML y el sitio generado se guarda en la raíz del repositorio. Se publica igual que antes (GitHub Pages desde `main`, sin cambiar la configuración); el dominio y el hosting se mantienen, y se conservan las URL antiguas mediante redirecciones.

## 1.2 Evolución del perfil

1. **Ingeniería y medición (2004–2011).** Ingeniería Física en la Universidad del Cauca; visión por computador aplicada a la salud (huella plantar, pie diabético), con mención de honor.
2. **I+D en la industria (2011–2015).** Coordinador científico y gerente de proyectos en Trace Technologies (Suiza) y Kawara Solutions (Colombia); Especialización en Gerencia de Proyectos.
3. **Academia e investigación formativa (2016–2020).** Universidad Mariana: docencia, grupo GRIM, prototipos, coordinación de internacionalización; Maestría en Ingeniería Computacional (tesis meritoria).
4. **Especialización científica (2021–2026).** Doctorado en TIC en la Universidad de Granada, con Mención Internacional y calificación Sobresaliente: ECGI con aprendizaje profundo, publicaciones Q1/Q2, estancia en UM6P (Marruecos) y docencia en el Máster en IA de UNIR. Investigador Sénior de MinCiencias (2024).
5. **Liderazgo institucional (2026–).** Jefe de Infraestructura Tecnológica y Sistemas de Información de la Universidad Mariana.

**Fortalezas diferenciadoras (documentadas):** una línea doctoral muy específica y publicada (ECGI y modelos generativos); experiencia temprana en la industria internacional; volumen de formación de talento (52 trabajos dirigidos y 67 participaciones como jurado); una patente y 26 prototipos; docencia en un máster internacional de IA; reconocimiento como Investigador Sénior.

**Diferenciación entre categorías.** En el sitio se separan las *competencias demostradas* (publicaciones, proyectos, docencia), las *responsabilidades actuales* (el nuevo cargo, el proyecto INTI3-217), los *logros obtenidos* (patente, tesis, reconocimientos) y los *objetivos futuros* (la «visión de trabajo», presentada como orientación y no como logro).

## 1.3 Información contradictoria o por verificar

| # | Contradicción | Decisión tomada | Acción sugerida |
|---|---|---|---|
| 1 | Correo: `d.mayorca@umariana.edu.co` (CvLAC) frente a `dmayorca@umariana.edu.co` (LaTeX y sitio). | Se usa `dmayorca@` | Confirmar cuál es el correcto y corregir el otro. |
| 2 | Proyecto UAV-café: «Chachagüí» (LaTeX) frente a «Buesaco» (resumen en CvLAC). | Se omite el municipio | Unificar. |
| 3 | Fechas de proyectos en el sitio anterior (p. ej., «2020–present», «2016–2018», «2011–2013») distintas de las de LaTeX y CvLAC (2021–2023, 2019–2021, 2012–2014). | Se usan las de LaTeX y CvLAC | — |
| 4 | Inicio del doctorado: «2020» (sitio anterior) frente a «2021» (LaTeX y CvLAC). | 2021 | — |
| 5 | «MIU City University Miami» aparece en el sitio anterior, pero no en LaTeX ni en CvLAC. | Omitido | Si es real, añadir a `content/teaching.json` con su soporte. |
| 6 | Talento Tech: los contratos terminan el 25/11/2024, pero una entrada indica «2024-06 – 2025-05». | 2024 | Verificar. |
| 7 | Artículo BSPC 2026: CvLAC lista a Peluffo como primer autor y el DOI con una errata (`10.1016/5.bspc…`). | Se usa el orden de LaTeX y el DOI correcto | Corregir el CvLAC. |
| 8 | Artículo RCTA: CvLAC «2021, p. 1–8» frente a LaTeX «2022, 1(39), 118–125». | LaTeX (coincide con el DOI) | Corregir el CvLAC. |
| 9 | La patente aparece en CvLAC como «Patente en el exterior», pero es colombiana (SIC). | Colombiana | Corregir la tipología en CvLAC. |
| 10 | Concepto técnico preliminar: «fecha de envío agosto 2026», posterior a la evaluación de avance (junio 2026). | Se indica 2025–2026 | Probable errata en CvLAC. |
| 11 | Dos notas del Boletín CEI comparten la misma URL (`…/view/2403`). | Se mantiene | Verificar la URL de una de ellas. |
| 12 | Líneas de investigación en CvLAC: no incluyen IA ni ECGI, y «Visión artificial» figura como inactiva. | — | Actualizar las líneas en CvLAC. |
| 13 | Cuatro TFM con sustentación «autorizada para el 16/09/2026». | Se listan con fecha 2026 | Confirmar que se sustentaron. |
| 14 | El nuevo cargo no figura en LaTeX ni en CvLAC y no tiene fecha de inicio. | Se muestra como «Actualidad» | Indicar la fecha en `content/profile.json → current_role.start`. |
| 15 | Continuidad como profesor de la Universidad Mariana y de UNIR tras asumir el cargo. | Se mantiene «2016–» y «2022–» | Confirmar y, si corresponde, cerrar las fechas en `content/teaching.json`. |
| 16 | Perfiles: el ORCID `0000-0002-4342-0238` proviene de un índice bibliográfico externo; no se dispone de los ID de Google Scholar, ResearchGate ni LinkedIn. | ORCID enlazado; Scholar con una búsqueda por autor; ResearchGate y LinkedIn ocultos | Completar `content/profile.json → profiles`. |
| 17 | TFM de EMCALI (Icesi): CvLAC registra «Generación de modelos de pronóstico para evaluar el riesgo de retiro de clientes…» (2022, otro estudiante); LaTeX registra «Análisis y pronóstico de la deserción de clientes…» (2023-12). | Se usa la versión de LaTeX | Verificar si es el mismo trabajo y unificar. |
| 18 | Peritaje vehicular con realidad aumentada: aparece tres veces en CvLAC (Unimar 2019, Autónoma 2019 «otro tipo» y prototipo 2020) y una en LaTeX (2021-06, Autónoma). | Se usa LaTeX | Depurar los duplicados en CvLAC. |
| 19 | Artículo de Revista UNIMAR (2017): en CvLAC se titula «Reconstrucción de un objeto rotado mediante uso de técnica de triangulación láser» y en LaTeX, «Reconstrucción de objetos 3D con simetría axial a partir de triangulación láser». | Se muestran ambos títulos | Unificar con el título publicado. |
| 20 | Cinco ponencias tienen en CvLAC un título distinto al de LaTeX (p. ej., LAWCN 2019, ICAT 2019, CIBSIR 2018). | Se muestra el título de LaTeX y, entre corchetes, el de CvLAC | Unificar. |
| 21 | Siete eventos solo figuran en CvLAC: tres de 2026 (charla IEEE CIS, Congreso de las Fronteras, II Congreso Internacional de Ingeniería), Galeras Geek, TESSA 2018, «Actualidad de la mecatrónica…» (UTN) y CIBSIR 2018 como compilador. | Se incluyeron, marcados «(CvLAC)» | Añadirlos a la hoja de vida LaTeX. |

## 1.4 Datos sensibles excluidos

El CvLAC contiene número de cédula, fecha y lugar de nacimiento, dirección residencial, teléfono y correo personal. **Nada de esto se incluyó** en el sitio, los PDF ni el repositorio, y `tools/check_site.py` bloquea la publicación si algún patrón de ese tipo aparece. Por privacidad, los trabajos dirigidos se muestran sin los nombres de los estudiantes, y las referencias académicas, sin teléfonos ni correos.
