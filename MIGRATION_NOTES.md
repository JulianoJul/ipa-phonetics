# Notas de migración

## Estado inicial — 2026-09-27

El repositorio se creó como privado antes de iniciar la migración estructural.
Los originales se conservaron en el commit inicial. Tras superar las pruebas de
paridad, los tres documentos de contenido se movieron intactos a `legacy/`; la
especificación de arquitectura permanece en la raíz y su versión inicial está
disponible en el historial Git.

SHA-256 iniciales:

| Archivo | SHA-256 |
|---|---|
| `arquitectura_sistema_practica_fonetica.md` | `f8df85c4c4e8c7adde3c25f2ab66124dc3cdd14ebe971b24720ea302db681078` |
| `guia_completa_ingles_v3.md` | `6073754ba02c8a8c8303ffe8a996ab33366d848591970571542873d4e9c4211a` |
| `guia_fonetica_ingles_2_auditada.html` | `eaf988e1a5a2a8a82a2ba8224a2ebb9f05590a714322df41a28b7722c3597b91` |
| `practica_lectura_fonetica_v4_auditada.html` | `b75f9b44a019e1dc1e29ca7a28d9451b42bc5f375229372ddc41fcc296ae6d9a` |

## Estado de implementación

- La práctica se migró desde el HTML auditado a cinco archivos `.phon.md`.
- `tests/test_legacy_parity.py` compara las 331 palabras originales con las fuentes nuevas. Verifica texto, IPA, marcas, puntuación, linking y entonación; solo permite diferencias aprobadas en `audit/approved_changes.yml`.
- La guía se dividió en cinco secciones Markdown. El contenido teórico parte de `legacy/guia_completa_ingles_v3.md`; las seis tarjetas de ejemplos se extrajeron de la guía HTML auditada.
- Guía y Práctica se integran en el único producto `dist/ipa.html`, autónomo y con navegación profunda `#guide/...` / `#practice/...`.
- `audit/current_coverage.yml` conserva la línea base confirmada; `make audit` cuenta marcas por alcance, foco y cobertura mínima.

## Decisiones fonéticas de esta implementación

El usuario aprobó las variantes que se aplicaron. Todas las realizaciones seleccionadas se escriben en IPA y quedan trazadas con contexto, lectura, bloque y justificación en `audit/approved_changes.yml`.

| Fenómeno | Línea base | Después de la auditoría |
|---|---:|---:|
| Flap T/D | 8 | 10 |
| Glotalización | 1 | 2 |
| Asimilación | 3 | 4 |
| Elisión | 0 | 6 |
| Yod omitida | 4 | 4 |
| Combinación consonántica | 0 | 4 |
| Grupo consonántico interno | no separado | 2 |
| Linking | 74 | 81 límites conectados |

Las marcas de `/h/` omitida en *her* y los grupos `/kt/` describen IPA que ya estaba escrito; no cambian su realización. Las oportunidades no seleccionadas (*and* con elisión de `/d/` y *that practicing* con refuerzo glotal) permanecen `proposed` y no están activas en las lecturas.

## Referencias históricas

Los tres documentos fuente de `legacy/` ya no están en el árbol de trabajo por decisión del usuario. Sus SHA-256 iniciales de la tabla superior siguen sirviendo de referencia y la prueba de paridad obtiene el HTML desde el historial Git cuando está disponible; no se han restaurado copias al árbol.

## Discrepancias de contenido pendientes de revisión fonética

No son bloqueos del compilador y no se corrigieron silenciosamente:

| Tema | Guía Markdown | Guía HTML auditada | Estado |
|---|---|---|---|
| Yod-dropping | La fuente afirma categóricamente que se omite /j/ tras varias coronales. | Dice que suele omitirse en GA y que otras variedades pueden conservarla. | La nueva sección adopta provisionalmente la formulación auditada; la alternativa de origen permanece en el historial Git. Confirmar alcance y ejemplos en revisión fonética. |
| Flap T/D | La fuente lo limita a posición intervocálica con sílaba siguiente átona. | Lo describe después de sílaba tónica y antes de vocal átona, incluso entre palabras. | La nueva sección adopta provisionalmente la formulación auditada; la alternativa de origen permanece en el historial Git. Confirmar si se desea conservar una regla pedagógica simplificada adicional. |
| Intrusión de /r/ | Incluye /r/ intrusiva tras vocales y ejemplos como *saw it* / *idea of* en GA. | La guía auditada solo presenta transiciones [w] y [j] en ese apartado. | Se omitieron provisionalmente las filas de /r/ en el contenido generado para seguir la referencia auditada; revisar la variedad objetivo antes de reincorporarlas. |

Estas diferencias deben resolverse como revisión didáctica independiente, no como parte del parser o del renderizador.

Las discrepancias anteriores se documentaron antes de aplicar estas decisiones provisionales. Ninguna fue cambiada de forma silenciosa; los documentos originales permanecen disponibles en el historial Git.
