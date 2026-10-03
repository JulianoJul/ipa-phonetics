# Historial del proyecto

## Lectura y accesibilidad — 2026-10-02

- Documentado el público y uso offline en `PRODUCT.md`; revisión visual inicial archivada en `.impeccable/critique/` y comprobaciones en `audit/interface-review.md`.
- Priorizada la selección de lectura; simbología y objetivos detallados inicialmente plegados. Ayuda de fichas visible junto al texto.
- IPA de práctica con base de 16 px, sin reducción móvil ni encogimiento de formas débiles; escala 100–200% también en límites y fichas.
- Añadidos área principal, enlace para saltar al contenido, idioma de las lecturas y tablas desplazables con acceso por teclado. Controles principales de al menos 44 px de alto.
- Separados términos y definiciones de la leyenda, ajustado el contraste de letras mudas y acotada la anchura de la prosa de la guía.
- Fichas con margen de tiempo para pasar el ratón a su contenido, reposicionamiento al redimensionar y cierre al cambiar de pestaña con teclado. Movimiento reducido con reglas específicas.

## Revisión fonética — 2026-10-02

- Añadidas las cinco geminaciones aprobadas en lighthouse stood, Last summer, makes scrambled, about ten y ten minutes; esta última conserva la asimilación y se realiza con [mː]. Variantes registradas con historial enlazado en `audit/approved_changes.yml`.
- Documentado el IPA por token como fragmento de habla conectada y la política de marcas didácticas seleccionadas. La validación de geminación comprueba la duración explícita, sin exigir letras iguales; `focus` recoge objetivos, no todas las marcas presentes.
- Añadido `make audit-boundaries` para inventariar todos los límites en `audit/boundaries.md` sin imponer variantes ni marcas.
- Corregidas las generalizaciones sobre vowel teams, schwa, sílabas de family, distribución de alófonos y contextos de B/H mudas. Eliminadas las transcripciones duplicadas de los ejemplos 5 y 6, conservando las realizaciones GA iniciales.

## En desarrollo — 2026-09-29

- Integradas intrusión [j]/[w], geminación y oclusiva sin liberación en la guía y ejemplos seleccionados de Daily Life, Science y Travel; IPA y marcas nuevas registradas en `audit/approved_changes.yml`.
- Reorganizada la asimilación en coalescencia y cambio de lugar; la intrusión de /r/ queda fuera del modelo GA rótico.
- La muestra de yod omitida usa una `j` tachada mediante CSS, no una marca Unicode combinante, para renderizarse en móvil y Firefox.
- La presentación completa queda primera y predeterminada en Ajustes de lectura; se quita «(actual)» de la opción interlineal.
- Corregido el contraste de las cabeceras de tablas de la Guía IPA en tema oscuro: la tinta sigue el fondo del tema en lugar de permanecer blanca sobre el acento azul claro.
- Añadido en Práctica un ajuste de tamaño IPA (100–200%), persistente por navegador y aplicado solo a las transcripciones fonéticas.
- Añadida una presentación con toda la lectura ortográfica primero y todo el IPA después; la vista interlineal sigue disponible como alternativa. Se reunieron los cuatro ajustes de lectura y se añadieron fichas offline de fenómenos por palabra para ratón, teclado y toque.

## 0.2.0 — 2026-09-27

- Unificadas Guía y Práctica en `dist/ipa.html`, con navegación principal, pestañas internas y hashes profundos.
- Añadidas marcas semánticas de límite, combinación consonántica y cluster interno; glotalización explícita de sustitución y refuerzo.
- Generadas las leyendas desde el registro de fenómenos, sin símbolos fonéticos inventados por el renderizador.
- Auditadas las cinco lecturas y documentadas variantes aprobadas y propuestas en `audit/`.
- Añadida `make audit`; el build estricto comprueba estructura, accesibilidad ARIA y fuentes de leyenda.

## 0.1.0 — 2026-09-27

- Creado el repositorio privado `JulianoJul/IPA`.
- Separadas la guía y las cinco lecturas de los HTML de aplicación.
- Añadido parser y validador con diagnósticos por archivo, línea y columna.
- Añadidas plantillas, estilos compartidos y pestañas accesibles.
- Generación de HTML autónomos offline en `dist/`.
- Incrustadas las fuentes Source Serif 4 y Source Code Pro, con sus licencias.
- Añadidas pruebas de parser, seguridad, build y paridad de las 331 palabras de práctica.

## Registro de migración

### Procedencia y referencias históricas

Los documentos fuente originales se conservaron en Git. Tras comprobar la paridad, las copias de `legacy/` se retiraron del árbol de trabajo; `tests/test_legacy_parity.py` obtiene la referencia histórica desde Git cuando está disponible. Los SHA-256 corresponden a los archivos del snapshot inicial del 2026-09-27:

| Archivo inicial | SHA-256 |
|---|---|
| `arquitectura_sistema_practica_fonetica.md` (documento histórico, retirado) | `f8df85c4c4e8c7adde3c25f2ab66124dc3cdd14ebe971b24720ea302db681078` |
| `guia_completa_ingles_v3.md` | `6073754ba02c8a8c8303ffe8a996ab33366d848591970571542873d4e9c4211a` |
| `guia_fonetica_ingles_2_auditada.html` | `eaf988e1a5a2a8a82a2ba8224a2ebb9f05590a714322df41a28b7722c3597b91` |
| `practica_lectura_fonetica_v4_auditada.html` | `b75f9b44a019e1dc1e29ca7a28d9451b42bc5f375229372ddc41fcc296ae6d9a` |

La práctica fuente se migró a cinco archivos `content/readings/*.phon.md`, y la guía a secciones Markdown en `content/guide/`. La prueba de paridad protege las 331 palabras originales y permite únicamente las diferencias registradas en `audit/approved_changes.yml`. El producto distribuido es `dist/ipa.html`.

La línea base fonética y las decisiones vigentes están en `audit/current_coverage.yml` y `audit/approved_changes.yml`; `make audit` regenera los recuentos. Las oportunidades aún no seleccionadas permanecen como propuestas en el manifiesto, no como realizaciones activas.

### Discrepancias editoriales pendientes de revisión fonética

No son bloqueos del compilador y no deben corregirse sin una decisión fonética o didáctica:

| Tema | Diferencia observada | Pendiente |
|---|---|---|
| Yod-dropping | La fuente Markdown original afirma que /j/ se omite tras varias coronales; la guía HTML auditada dice que suele omitirse en GA y que otras variedades pueden conservarla. | El contenido actual adopta provisionalmente la formulación auditada. Confirmar variedad objetivo, alcance y ejemplos. |
| Flap T/D | La fuente original limita el flap a posición intervocálica; la guía auditada lo describe tras sílaba tónica y antes de vocal átona, incluso entre palabras. | El contenido actual adopta provisionalmente la formulación auditada. Decidir si se conserva además una regla pedagógica simplificada. |

Para esta guía GA rótica, la /r/ intrusiva de algunas fuentes no forma parte de la regla de intrusión: la /r/ pronunciada ya pertenece a su palabra. Los ejemplos de otras variedades permanecen únicamente en las fuentes históricas.

Estas cuestiones son una revisión didáctica independiente del parser y del renderizador. Las fuentes originales y sus formulaciones alternativas siguen disponibles en el historial Git.
