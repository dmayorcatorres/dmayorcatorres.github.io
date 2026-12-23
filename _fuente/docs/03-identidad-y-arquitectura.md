# 3. Identidad visual y arquitectura de información

## 3.1 Concepto visual

**«El campo del dipolo».** La ilustración de fondo representa las líneas equipotenciales y de campo de un dipolo eléctrico en coordenadas bipolares. El dipolo es el modelo físico clásico del corazón en electrocardiografía, de modo que la imagen enlaza la física, la señal cardíaca, los problemas inversos y la idea de *conectar* dos polos (ciencia y organización). No es un adorno decorativo: se genera matemáticamente en `tools/build.py → dipole_field_svg()`.

Se evitan los recursos «futuristas» (neón, partículas, 3D, animaciones). La estética combina la de un centro de investigación (orden, datos, serifa en la lectura larga) con la de las webs tecnológicas actuales: fondos claros, rejilla técnica, degradados sutiles y tarjetas flotantes.

## 3.2 Monograma DM

Se construye con trazos geométricos: una **D** de un solo trazo y una **M** cuyo vértice central baja como una señal, sobre fondo azul profundo. Debajo, una línea turquesa con un pequeño complejo QRS. Funciona desde 32 px (favicon) hasta el pie de página. Archivo: `static/favicon.svg`; código en `MONOGRAM` (build.py).

## 3.3 Paleta: tema claro tecnológico (contrastes verificados, WCAG 2.2 AA)

Versión 2 (21-12-2026), con fondos claros y un toque tecnológico. Se mantienen el azul profundo como ancla de identidad y el turquesa como acento, ahora en un degradado turquesa→azul.

| Token | Color | Uso | Contraste |
|---|---|---|---|
| `--ink` | `#0B1F33` azul profundo | Títulos, anclas | 16,0:1 sobre el fondo |
| `--bg` / `--bg-2` | `#F8FAFC` / `#F1F5F9` | Fondo y secciones alternas | — |
| `--paper` | `#FFFFFF` | Tarjetas | — |
| `--teal` | `#0F766E` | Enlaces, etiquetas | 5,2:1 sobre el fondo |
| `--grad` | `#0F766E → #0E7490 → #1D4ED8` | Botón principal, cifras, palabra destacada, bordes de acento | texto blanco ≥ 5,4:1 |
| `--muted` | `#475569` | Texto secundario | 7,2:1 |
| Pie de página | `#0B1220` con texto `#A5B4C8` | Cierre oscuro para dar ritmo | 8,9:1 |

Recursos «tecnológicos» aplicados con mesura:

- Rejilla técnica tenue, enmascarada en degradado radial, en el héroe y en las cabeceras.
- Destellos radiales turquesa y azul.
- Cabecera translúcida con desenfoque.
- Botones tipo píldora con degradado.
- Tarjetas redondeadas (14 px) con sombra suave y elevación al pasar el cursor.
- Etiquetas tipo «chip» con punto de estado.
- Indicador «En curso» con pulso, que se desactiva si el usuario prefiere menos movimiento.
- Línea de tiempo con trazo en degradado.

## 3.4 Tipografía (autoalojada, licencia OFL, sin servicios externos)

- **IBM Plex Sans 600**, con interletrado ajustado: títulos. Es una tipografía contemporánea y técnica.
- **IBM Plex Sans 400/500**: cuerpo de texto.
- **Source Serif 4**: textos largos de lectura («lede» y títulos de publicaciones). Conserva el tono académico.
- **IBM Plex Mono**: etiquetas, años y DOI.

## 3.5 Arquitectura de información

| Sección | ES | EN | Contenido principal |
|---|---|---|---|
| Inicio | `/` | `/en/` | Nombre, línea de especialidad, biografía breve (estudios → investigación → cargos), perfiles, 3 publicaciones seleccionadas, investigación actual y gestión tecnológica |
| Sobre mí | `/sobre-mi/` | `/en/about/` | Relato profesional, principios y línea de tiempo (`#trayectoria` / `#journey`) |
| Investigación | `/investigacion/` | `/en/research/` | 5 líneas, contribuciones, colaboraciones y 14 proyectos con filtro por área (`#proyectos` / `#projects`); glosario en inglés |
| Publicaciones | `/publicaciones/` | `/en/publications/` | 94 productos; filtro «Ámbito» (producción científica por defecto, técnica o todo), búsqueda, año, tipo y tema; DOI; copiar cita |
| Gestión TIC | `/gestion-tic/` | `/en/ict-management/` | Trayectoria en gestión tecnológica y ejes de gestión |
| Docencia | `/docencia/` | `/en/teaching/` | 52 trabajos dirigidos, jurados, vinculaciones y asignaturas |
| Contacto | `/colaboracion/` | `/en/collaborate/` | Formas de colaborar, correo y perfiles |
| Hoja de vida | `/hoja-de-vida/` | `/en/cv/` | Registro completo (formación primero, luego cargos) y PDF en español e inglés |
| Biografía y prensa | `/biografia/` | `/en/bio/` | Biografías oficiales de 50, 100 y 250 palabras en ES/EN con botón copiar; fotografía descargable (enlazada desde el pie) |

Las URL anteriores (`/publications.html`, `/projects.html`, `/teaching.html`, `/contact.html`) y las de la versión previa del rediseño (`/proyectos/`, `/trayectoria/`, `/liderazgo-tecnologico/` y sus equivalentes en inglés) redirigen a su nueva ubicación. Todas las URL nuevas son permanentes y sin extensión.

## 3.6 Decisión tecnológica

| Opción evaluada | Resultado |
|---|---|
| Mantener HTML manual | Descartada: duplicación de 20 páginas y alto riesgo de inconsistencias. |
| Jekyll (nativo de GitHub Pages) | Viable, pero requiere Ruby para previsualizar localmente y su i18n es limitada. |
| Frameworks JS (Astro, Next, Hugo) | Más dependencias y mantenimiento del que este sitio necesita. |
| **Generador Python sin dependencias, con el resultado en la raíz del repositorio** | **Elegida**: un solo archivo (`_fuente/tools/build.py`), Python estándar, HTML estático puro, sin servicios de pago. Se publica igual que el sitio anterior (GitHub Pages desde `main` / raíz, con el mismo dominio), sin cambiar ninguna configuración. |

Seguridad: política CSP estricta (sin scripts ni estilos en línea, ningún recurso de terceros), sin formularios ni rastreadores, `referrer-policy` y ninguna credencial en el repositorio. JavaScript solo como mejora progresiva: el sitio funciona completo sin él.
