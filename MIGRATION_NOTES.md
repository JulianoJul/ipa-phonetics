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
- `tests/test_legacy_parity.py` compara las 331 palabras originales con las fuentes nuevas. Verifica texto escrito, IPA, marcas, puntuación, linking y entonación: **331 comparadas, 0 diferencias**.
- La guía se dividió en cinco secciones Markdown. El contenido teórico parte de `legacy/guia_completa_ingles_v3.md`; las seis tarjetas de ejemplos se extrajeron de la guía HTML auditada.
- `dist/guia.html` y `dist/practica.html` se generan de forma determinista y autónoma.

## Discrepancias de contenido pendientes de revisión fonética

No son bloqueos del compilador y no se corrigieron silenciosamente:

| Tema | Guía Markdown | Guía HTML auditada | Estado |
|---|---|---|---|
| Yod-dropping | La fuente afirma categóricamente que se omite /j/ tras varias coronales. | Dice que suele omitirse en GA y que otras variedades pueden conservarla. | La nueva sección adopta provisionalmente la formulación auditada; la redacción alternativa permanece en `legacy/guia_completa_ingles_v3.md`. Confirmar alcance y ejemplos en revisión fonética. |
| Flap T/D | La fuente lo limita a posición intervocálica con sílaba siguiente átona. | Lo describe después de sílaba tónica y antes de vocal átona, incluso entre palabras. | La nueva sección adopta provisionalmente la formulación auditada; la alternativa permanece en `legacy/guia_completa_ingles_v3.md`. Confirmar si se desea conservar una regla pedagógica simplificada adicional. |
| Intrusión de /r/ | Incluye /r/ intrusiva tras vocales y ejemplos como *saw it* / *idea of* en GA. | La guía auditada solo presenta transiciones [w] y [j] en ese apartado. | Se omitieron provisionalmente las filas de /r/ en el contenido generado para seguir la referencia auditada. El original permanece en `legacy/guia_completa_ingles_v3.md`; revisar la variedad objetivo antes de reincorporarlas. |

Estas diferencias deben resolverse como revisión didáctica independiente, no como parte del parser o del renderizador.

Las discrepancias anteriores se documentaron antes de aplicar estas decisiones provisionales. Ninguna fue cambiada de forma silenciosa; los documentos de origen permanecen disponibles en `legacy/` y en Git.
