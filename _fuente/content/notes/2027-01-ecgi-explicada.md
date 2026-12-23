---
slug: ver-el-corazon-desde-la-piel
lang: es
title: Ver la actividad eléctrica del corazón desde la piel: la imagen electrocardiográfica explicada
date: 2027-01-15
description: Qué es la imagen electrocardiográfica no invasiva (ECGI), por qué es un problema inverso difícil y qué puede aportar el aprendizaje profundo.
status: borrador
---
Un electrocardiograma convencional registra la actividad eléctrica del corazón con unos pocos electrodos sobre la piel. Es una herramienta extraordinaria, pero muestra una sombra de lo que ocurre dentro: cada derivación resume, en una sola curva, la actividad de millones de células. La imagen electrocardiográfica no invasiva (ECGI, por sus siglas en inglés) intenta algo más ambicioso: reconstruir cómo se propaga la activación eléctrica sobre la superficie del propio corazón a partir de mediciones tomadas en el torso.

## Dos problemas, uno fácil y otro difícil

Para entender la ECGI conviene separar dos preguntas.

1. **El problema directo.** Si conociéramos la actividad eléctrica en el corazón, ¿qué potenciales mediríamos en la piel? Esta pregunta tiene una respuesta estable: con un modelo de la geometría del corazón y del torso, obtenido por tomografía o resonancia, las ecuaciones del campo eléctrico permiten calcularla.
2. **El problema inverso.** Si medimos los potenciales en la piel, ¿qué actividad los produjo? Esta es la pregunta clínicamente útil, y también la difícil.

El problema inverso es *mal planteado*: variaciones muy pequeñas en las mediciones, como el ruido de un electrodo o un error de pocos milímetros en la geometría, pueden producir reconstrucciones muy distintas. Por eso no basta con «invertir» el modelo directo. Hay que añadir información adicional sobre cómo debe ser una solución razonable; a esto se le llama regularización.

## Por qué interesa

Localizar con precisión el origen de una arritmia ayuda a planificar tratamientos como la ablación por catéter. Una técnica que lo estime antes del procedimiento, sin entrar en el corazón, puede orientar al equipo clínico. Ya existen sistemas comerciales de ECGI, pero su uso sigue siendo limitado y la investigación busca reconstrucciones más precisas, más robustas y menos costosas.

## Qué aporta el aprendizaje profundo

Las redes neuronales pueden aprender la relación entre las señales del torso y la actividad cardíaca a partir de ejemplos. Esto plantea dos dificultades.

- **Pocos datos.** Las mediciones simultáneas en torso y corazón son escasas, porque obtenerlas exige procedimientos invasivos. Una respuesta es generar datos sintéticos realistas; en un trabajo reciente proponemos para ello una red generativa condicional ([Biomedical Signal Processing and Control, 2026](https://doi.org/10.1016/j.bspc.2026.110622)).
- **Respetar la física.** Una red que solo imita datos puede producir reconstrucciones que ningún corazón real generaría. Incorporar el modelo directo y la geometría como parte del entrenamiento, lo que se conoce como aprendizaje informado por la física, ayuda a mantener las soluciones dentro de lo plausible. Ese fue el eje de mi tesis doctoral en la Universidad de Granada.

Para quien quiera una visión de conjunto del campo, en una revisión sistemática analizamos las técnicas computacionales, los conjuntos de datos y las características empleadas en ECGI ([Medical & Biological Engineering & Computing, 2025](https://doi.org/10.1007/s11517-024-03264-z)).

## Lo que queda por resolver

La ECGI con aprendizaje profundo es todavía un área de investigación. Los retos principales son validar los métodos con datos clínicos reales, lograr que funcionen con la anatomía de pacientes distintos a los del entrenamiento y explicar sus resultados de forma que el equipo clínico pueda confiar en ellos. Son problemas en los que la ingeniería, las matemáticas y la medicina tienen que trabajar juntas.
