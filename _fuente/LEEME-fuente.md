# dagoberto-mayorca.com

Sitio personal bilingüe (español / English) de **Dagoberto Mayorca Torres**: investigación científica, inteligencia artificial y liderazgo en TIC.

- **Generador:** `tools/build.py`, Python 3.9+ con la biblioteca estándar (sin dependencias).
- **Publicación:** GitHub Pages desde la rama `main` (raíz), como el sitio anterior. El sitio generado está en la raíz del repositorio y estas fuentes en `_fuente/`, que GitHub Pages no publica.
- **Contenido:** carpeta `content/` (JSON y fragmentos HTML). Es lo único que se edita en el día a día.

```bash
python3 _fuente/tools/build.py --serve     # vista previa en http://localhost:8000
python3 _fuente/tools/build.py --publish   # genera el sitio en la raíz del repositorio
python3 _fuente/tools/check_site.py .      # chequeo de calidad
```

## Documentación

1. [Diagnóstico del sitio y del perfil](docs/01-diagnostico.md)
2. [Posicionamiento internacional](docs/02-posicionamiento.md)
3. [Identidad visual y arquitectura de información](docs/03-identidad-y-arquitectura.md)
4. [Mantenimiento y actualización](docs/04-mantenimiento.md) ← **empiece aquí antes de publicar**
5. [Informe de pruebas](docs/05-informe-pruebas.md)
6. [Auditoría de cobertura: hoja de vida y CvLAC](docs/06-auditoria-cobertura.md)
7. [Guía rápida de edición de contenidos](docs/07-guia-de-edicion.md): ejemplos para copiar

## Licencias

Contenido © Dagoberto Mayorca Torres. Fuentes Source Serif 4 e IBM Plex bajo SIL Open Font License (ver `static/assets/fonts/`).
