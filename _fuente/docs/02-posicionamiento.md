# 2. Propuesta de posicionamiento internacional

## 2.1 Idea central

**Un investigador que lleva el método científico a la transformación tecnológica de las organizaciones.**

El posicionamiento no presenta tres perfiles (investigador, tecnólogo y directivo), sino una sola trayectoria: medir, validar y documentar, aplicado a problemas cada vez más amplios, del laboratorio a la institución. Esto da coherencia al paso hacia la gestión de TI y evita que el nuevo cargo parezca un cambio de rumbo.

- **Titular del sitio:** «Conectar la investigación científica con la transformación de las organizaciones» / *Connecting scientific research with the transformation of organizations*.
- **Lema (firma):** «Avanzar la ciencia · Conectar la tecnología · Inspirar la transformación» / *Advancing science · Connecting technology · Inspiring transformation*. Es el lema propuesto en el encargo, adoptado y traducido.

### Alternativas de lema, por si se quiere afinar

| Opción | Español | English | Cuándo conviene |
|---|---|---|---|
| A (actual) | Avanzar la ciencia · Conectar la tecnología · Inspirar la transformación | Advancing science · Connecting technology · Inspiring transformation | Equilibrio entre las tres dimensiones. |
| B | De la evidencia a la transformación | From evidence to transformation | Más breve; subraya el rigor como sello. |
| C | Ciencia rigurosa, tecnología con propósito | Rigorous science, purposeful technology | Para enfatizar la ética y el uso responsable de la IA. |
| D | Resolver problemas inversos, también en las organizaciones | Solving inverse problems, in science and in organizations | Más memorable y ligada a la tesis; algo más técnica. |

Cambiarlo solo requiere editar `content/profile.json → motto`.

## 2.2 Tres dimensiones, una evolución

| Dimensión | Evidencia en el sitio | Mensaje |
|---|---|---|
| Investigación científica | ECGI, modelos generativos, señales biomédicas, 13 artículos en revistas y 11 en congresos, doctorado con Sobresaliente, Investigador Sénior | Rigor y contribución verificable (DOI, ORCID, CvLAC). |
| Tecnologías de la información | Arquitecturas IoT, edge computing con RISC-V, sistemas de información, IA aplicada en organizaciones (TFM) | Comprensión técnica profunda al servicio de la institución. |
| Liderazgo e innovación | Gestión de proyectos internacionales, internacionalización, Talento Tech, 52 trabajos dirigidos, patente, nuevo cargo | Capacidad de formar personas y conducir procesos; una visión explícita sin logros atribuidos de antemano. |

## 2.3 Audiencias y lo que cada una encuentra

| Audiencia | Necesidad | Ruta en el sitio |
|---|---|---|
| Investigadores y centros de investigación | Saber en qué trabaja y si es un buen socio | Investigación → Publicaciones (filtradas por tema) → Colaboración |
| Universidades | Docencia, codirección y cooperación académica | Docencia → Colaboración → Hoja de vida |
| Directivos tecnológicos y organizaciones | Visión de TI y experiencia de gestión | Liderazgo TIC → Proyectos → Trayectoria |
| Empresas de base tecnológica | Capacidad de I+D y transferencia | Proyectos → Investigación (desarrollo tecnológico) |
| Evaluadores y convocatorias | Producción verificable | Publicaciones (DOI) y PDF de la hoja de vida |

## 2.4 Tono

- Primera persona, cálida y sobria («investigo», «asumo», «llego para aprender»).
- Sin superlativos («líder mundial», «experto reconocido»). Los datos se presentan sin adjetivos.
- El cargo se presenta de forma directa (Jefe de Infraestructura Tecnológica y Sistemas de Información) desde la primera línea del sitio. Las responsabilidades y los ejes de gestión se describen sin atribuir resultados que aún no estén documentados.
- Los títulos de las publicaciones se conservan en su idioma original para facilitar la verificación.

## 2.5 SEO internacional

- Español en `/` e inglés en `/en/`, con `hreflang` recíproco y `x-default` → inglés.
- Títulos y descripciones propios por página e idioma; Schema.org `Person` con ORCID, afiliación, formación y temas de experticia, y `ItemList` de publicaciones académicas.
- Términos de búsqueda trabajados: *electrocardiographic imaging, ECGI, deep learning, inverse problems, biomedical signal processing, IT governance, digital transformation higher education*, y sus equivalentes en español.

## 2.6 Recomendaciones para los próximos 10 años

1. **Fotografía profesional** con fondo neutro o de laboratorio e iluminación lateral suave. La actual cumple, pero resta autoridad.
2. **Completar los perfiles** (Google Scholar, LinkedIn, ResearchGate) y mantener ORCID sincronizado con Crossref.
3. **Publicar un breve texto o nota técnica cada trimestre** (por ejemplo, «IA responsable en la universidad» o «Qué es la ECGI»). La estructura admite añadir una sección «Notas» cuando haya contenido constante.
4. **Documentar los logros del cargo** solo cuando sean verificables: indicadores, proyectos entregados, certificaciones.
5. **Revisar el sitio cada semestre** con la lista de `docs/04-mantenimiento.md`.
