# Revisión de interfaz — 2026-10-02

## Alcance y procedencia

Guía y Práctica (`src/templates/app.html.j2`). Público confirmado:
hispanohablantes que estudian GA por su cuenta, en móvil y ordenador, offline.
Producto documentado en `PRODUCT.md`. Mejoras autorizadas por el usuario.

La revisión inicial utilizó dos agentes independientes:
`ses_f02258ce3ffe24OoQESXJeQE5i` (diseño) y
`ses_f02252fc9ffeu147Qlqst9ibYG` (auditoría técnica).
Tras reanudar, los archivos temporales anteriores ya no estaban disponibles.
Los resultados visuales retenidos en la conversación se archivaron en
`.impeccable/critique/2026-10-02T23-48-44Z__src-templates-app-html-j2.md`.
El detector se repitió sobre `src/`; los resultados técnicos siguientes
proceden de la comprobación directa del resultado actual.

## Resultado técnico actual

**16/20 — Bueno.** Evaluación acotada al código y a los escenarios ejercitados;
no es una certificación de accesibilidad ni una medición de Core Web Vitals.

| Dimensión | Nota /4 | Evidencia y límite |
|---|---:|---|
| Accesibilidad | 3 | Área principal, salto de navegación, idioma inglés, pestañas de teclado y contraste; lector de pantalla no ejercitado |
| Rendimiento | 3 | HTML autónomo, fuentes locales, eventos delegados, cero solicitudes HTTP(S); sin perfil de latencia en hardware limitado |
| Adaptación | 3 | 320, 390 y 1280 px, texto al 200%, toque sintetizado; tokens de lectura siguen siendo blancos táctiles pequeños en línea |
| Temas | 3 | Dos temas con colores semánticos y contraste medido; sombra de ficha aún usa negro literal |
| Integridad de implementación | 4 | Identidad de manual consistente, datos fonéticos preservados, controles funcionales sin red ni storage |

### Hallazgos y resolución

| Prioridad | Hallazgo | Fuente | Resolución |
|---|---|---|---|
| P1 | Referencia extensa antes de la lectura | `src/templates/practica.html.j2` | Selector primero; leyenda y objetivos plegados; ayuda visible |
| P1 | IPA móvil de 10,4 px, formas débiles aún menores | `src/styles/practice.css` | Base 16 px en ambas vistas y fichas, escala hasta 200% |
| P1 | Tablas Markdown desbordan el documento en móvil | `src/templates/guia.html.j2` | Contenedor desplazable con nombre y acceso por teclado, tabla semántica conservada |
| P2 | Falta área principal, salto e idioma inglés | `src/templates/base.html.j2`, `practica.html.j2` | Añadidos `main`, enlace de salto y `lang="en-US"` |
| P2 | Reducción de movimiento anulada por cascada posterior | `src/styles/practice.css` | Regla específica al final de los estilos; transiciones desactivadas, estados visibles |
| P2 | Ficha difícil de alcanzar con el ratón y posición obsoleta al redimensionar | `src/scripts/practice.js` | Cierre diferido cancelable, reposicionamiento y cierre de referencias ocultas |
| P2 | Etiquetas de leyenda fundidas con sus explicaciones | `src/templates/guia.html.j2`, `src/styles/guide.css` | Peso diferenciado, separador y columna de símbolos |

Patrón principal: la referencia y los ajustes ocupaban el primer plano mientras
el texto y sus ayudas quedaban relegados. Se corrigió la jerarquía utilizando
los componentes existentes. No se añadió una identidad nueva.

### Detector

Tres avisos iniciales, ninguno bloqueante:

- `side-tab`, `src/styles/common.css:26`: borde de aviso del sistema existente.
- `side-tab`, `src/styles/guide.css:11`: borde de cita del sistema existente.
- `border-accent-on-rounded`, `src/styles/common.css:19`: falso positivo; el
  selector corresponde a pestañas, no a una tarjeta redondeada.

Las líneas corresponden al estado previo a los cambios. Se conservaron estos
patrones intencionales. No se afirma disponer de un overlay visible al usuario.

## Verificación del HTML generado

Chromium y Firefox mediante Playwright, con `file://` y red desactivada:

- 12 combinaciones: dos motores × 320/390/1280 px × claro/oscuro.
- Dos escenarios adicionales con almacenamiento bloqueado y movimiento reducido.
- Cero errores JavaScript y cero solicitudes HTTP(S) en los escenarios completos.
- Sin desbordamiento horizontal del documento en las cinco secciones de contenido
  de la guía ni en las cinco lecturas con texto ampliado al 200% y vista interlineal.
  Las tablas conservan desplazamiento interno cuando lo necesitan.
- Pestañas con flechas y End, enlace de salto, fichas por foco/toque y Escape.
- Cambio de presentación, ocultación IPA/acento y tamaño; restauración tras recarga.
- IPA calculado: 16 px al 100%, 32 px al 200%; formas débiles a 16 px al 100%.
- Mínimo contraste entre tokens de texto y fondos `--bg`/`--surface`:
  **4,715:1 claro**, **7,573:1 oscuro**. Esto mide la paleta, no cada combinación
  arbitraria de texto/superficie imaginable.
- Título de Daily Life a **450 px** del inicio en viewport de 390 px, frente
  a unos **2.412 px** registrados por la evaluación A inicial.

Pruebas de toque sintetizadas; no se afirma haber usado un dispositivo físico.
Capturas y resultados detallados de esta ejecución se guardaron temporalmente
en `/tmp/opencode/ipa-after-*` y `/tmp/opencode/ipa-ui-results.json`.

## Pendientes delimitados

- Introducción de Phonics duplicada: revisión editorial independiente.
- Lectores de pantalla y eficiencia de recorrer muchos tokens con Tab:
  comprobar con usuarios antes de cambiar el modelo de interacción.

La pasada conserva el contenido fonético y su historial; se compararon los
SHA-256 de los 14 archivos de contenido/esquema/manifiesto antes y después.
Se verifican además la batería Python, build estricto, build de comprobación,
auditoría fonética estricta y limpieza de diff.
