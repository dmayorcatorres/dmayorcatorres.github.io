# 6. Auditoría de cobertura: hoja de vida y CvLAC frente al sitio

Fecha: 21 de diciembre de 2026 · Herramienta: `tools/audit_coverage.py`.

## Método

1. Se extrajeron los registros de la hoja de vida LaTeX (19 archivos de `Heads/`) y del CvLAC completo (28 páginas escaneadas, leídas con OCR en español): títulos, cargos, proyectos, trabajos dirigidos, jurados, eventos, productos y reconocimientos. En total son **614 registros**.
2. Cada registro se buscó en el texto de las 26 páginas del sitio y en los PDF de la hoja de vida, comparando secuencias de tres palabras significativas sin tildes ni mayúsculas. Esto tolera diferencias de formato y de OCR.
3. Los registros no encontrados se revisaron uno a uno.

## Resultado

| Momento | Registros cubiertos |
|---|---|
| Antes de la auditoría (versión 2) | 277 / 614 (45 %) |
| **Después (versión 3)** | **538 / 614 (88 % automático; 100 % tras la revisión manual)** |

Los 76 registros que la comparación automática no reconoce **sí están en el sitio**, pero con otra redacción o con ruido de OCR:

- Fragmentos de metadatos del CvLAC («Rol en el evento: Ponente…», «Evaluador: D. Mayorca-Torres»).
- Reconocimientos del CvLAC con la fecha pegada al nombre por el OCR («Juniode 2022 Mención Laureada»). En el sitio figuran en la lista detallada de distinciones.
- Títulos en inglés o en otra versión del mismo producto (por ejemplo, Phoenix I). Ambas versiones se muestran.
- Errores de OCR («1l Encuentro», «Inteligellence», «determinaciones»).

## Contenido añadido en esta revisión

| Bloque | Antes | Ahora | Dónde |
|---|---|---|---|
| Ponencias, conferencias, pósteres y organización de eventos | 0 | **74** (67 de LaTeX + 7 solo de CvLAC) | Investigación · Hoja de vida |
| Participación como jurado | solo la cifra | **67 títulos** | Docencia · Hoja de vida |
| Comités y actividades de evaluación (proyectos, revistas, semilleros) | 4 resumidos | **17** | Docencia · Hoja de vida |
| Distinciones | 7 agrupadas | **16 detalladas**, con año | Hoja de vida |
| Prototipos industriales | solo la cifra | **26 individuales** | Publicaciones (filtro «Prototipo industrial») |
| Otra producción técnica (conceptos técnicos, consultoría, informe, apropiación social, red IEEE, curso dictado) | 0 | **6** | Publicaciones |
| Proyectos de investigación | 10 | **14**, con su título oficial registrado | Proyectos · Hoja de vida |
| Estancias internacionales | 1 | **2**, con anfitrión y resultados | Trayectoria · Hoja de vida |
| Títulos exactos de las tesis (doctorado, maestría, especialización, pregrado) y sus directores | parcial | completos | Sobre mí · Hoja de vida |
| Formación complementaria, áreas de actuación y líneas registradas en CvLAC | 0 | completas | Investigación · Hoja de vida |
| Experiencia profesional con funciones (Trace, Kawara, Universidad del Cauca, SDAS, internacionalización) | sin funciones | con funciones | Hoja de vida |
| Total de la producción | 62 | **94** | Publicaciones |

La **Hoja de vida web** es ahora el registro completo: 11 secciones con índice de navegación. Los PDF en español e inglés tienen 22 páginas.

## Excluido a propósito

- **Datos personales del CvLAC:** cédula, fecha y lugar de nacimiento, dirección y teléfono residenciales, correo y teléfono personales, sexo.
- **Nombres de estudiantes** en los trabajos dirigidos y los jurados, por privacidad. Los títulos, el año, el nivel y la institución sí se muestran.
- **Horas por asignatura y semestre** (CvLAC, 2016–2019): están resumidas en la lista de asignaturas impartidas.
- **Teléfonos y correos de las referencias académicas:** disponibles a solicitud.

## Cómo repetir la auditoría

```bash
mkdir -p private   # carpeta excluida del repositorio por .gitignore
# private/cv_raw.json: registros extraídos del LaTeX · private/cvlac_ocr.txt: tesseract -l spa sobre el PDF del CvLAC
python3 tools/build.py && python3 tools/audit_coverage.py _site private/cv_raw.json private/cvlac_ocr.txt -v
```
