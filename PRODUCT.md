# IPA — Fonética del inglés americano

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Hispanohablantes que estudian por su cuenta la pronunciación General American (GA).
Consultan la guía y practican lecturas sin conexión, tanto en móvil como en ordenador.
Público y uso confirmados por el usuario el 2026-10-02.

## Product Purpose

Ayudar a comprender y practicar la pronunciación GA mediante una guía en español,
lecturas en inglés, transcripción IPA y explicaciones de los fenómenos seleccionados.
La tarea principal es leer, comprobar la pronunciación y consultar una explicación
sin perder el contexto de la lectura.

## Operating Context

La aplicación se distribuye como un solo archivo `dist/ipa.html`, abierto directamente
con `file://`. Debe funcionar sin servidor, conexión, cuentas ni servicios externos.
El usuario alterna Guía y Práctica, elige una lectura y ajusta su presentación.
Puede consultar fichas de palabras mediante ratón, teclado o toque.

## Capabilities and Constraints

- Compilación con Python, Jinja2, Markdown y YAML; interfaz HTML/CSS/JavaScript.
- Cinco lecturas y una guía organizada por temas; navegación con pestañas y hashes.
- Dos presentaciones: lectura ortográfica completa seguida del IPA, e interlineal.
- Ajustes de visibilidad del IPA, acento y tamaño de las transcripciones.
- Preferencias locales cuando el navegador permite almacenamiento; controles
  utilizables también cuando lo bloquea.
- Temas claro y oscuro y fuentes WOFF2 incrustadas.
- Editar la interfaz en `src/` y regenerar `dist/`; nunca editar el HTML generado a mano.
- Preservar el contenido fonético durante ajustes de interfaz. Las variantes IPA
  nuevas requieren aprobación explícita y registro en `audit/approved_changes.yml`.
- El modelo es GA rótico; las marcas describen la realización seleccionada.
- El IPA por token representa un fragmento del habla conectada, no necesariamente
  la pronunciación aislada. Conservar las convenciones de `content/legend_guide.md`.

## Brand Commitments

Nombre existente: IPA — Fonética del inglés americano. Interfaz y explicaciones
en español; lecturas en inglés. No se ha solicitado un cambio de identidad.

## Evidence on Hand

- `content/guide/`: teoría y ejemplos.
- `content/readings/`: lecturas anotadas.
- `schema/phenomena.yml`: significado y etiquetas canónicas de las marcas.
- `audit/approved_changes.yml`: historial de variantes aprobadas.
- `audit/boundaries.md`: inventario mecánico de límites palabra → palabra.
- `tests/`: comprobaciones de contenido, renderizado y compilación.

## Product Principles

1. El contenido fonético y su trazabilidad tienen prioridad sobre la decoración.
2. La lectura y la consulta contextual deben funcionar completamente offline.
3. Mostrar el resultado de cada ajuste de forma clara y reversible.
4. Mantener acceso equivalente a la información con ratón, teclado y toque.
5. Distinguir ejemplos didácticos seleccionados de reglas obligatorias.

## Open Decisions

No se han establecido necesidades de accesibilidad específicas de una persona,
un nivel normativo contractual ni versiones mínimas de navegador. Evaluar
accesibilidad y compatibilidad a partir de evidencias, sin afirmar certificaciones.
