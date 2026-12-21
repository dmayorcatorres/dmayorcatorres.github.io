# dagoberto-mayorca.com

Sitio personal bilingüe (español / English) de **Dagoberto Mayorca Torres**, publicado con GitHub Pages desde la rama `main` (carpeta raíz) y el dominio propio de `CNAME`.

| Carpeta / archivo | Qué es |
|---|---|
| `index.html`, `en/`, `sobre-mi/`, `assets/`… | **El sitio publicado** (generado; no se edita a mano) |
| `_fuente/content/` | Textos y datos del sitio (JSON y HTML): **lo que se edita** |
| `_fuente/tools/build.py` | Generador (solo Python 3, sin dependencias) |
| `_fuente/docs/` | Diagnóstico, posicionamiento, identidad, mantenimiento, pruebas y auditoría |
| `CNAME` | Dominio `dagoberto-mayorca.com` (no borrar) |

GitHub Pages no publica las carpetas que empiezan con `_` ni los archivos que empiezan con `.`, así que `_fuente/` queda en el repositorio pero no en la web.

## Actualizar el sitio

Opción A, en GitHub sin instalar nada: edite un archivo en `_fuente/content/` y luego vaya a *Actions → Regenerar sitio → Run workflow*.

Opción B, en su computador:

```bash
python3 _fuente/tools/build.py --publish   # regenera el sitio en la raíz
git add -A && git commit -m "Actualizar sitio" && git push
```

Instrucciones detalladas: [`_fuente/docs/04-mantenimiento.md`](_fuente/docs/04-mantenimiento.md).
