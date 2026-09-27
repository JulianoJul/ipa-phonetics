# Arquitectura e implementación — Sistema de fonética

> Especificación de trabajo para Luna.
>
> Este documento reemplaza la propuesta anterior. Define la arquitectura objetivo, el formato de contenido, las validaciones y el orden exacto de implementación.

## 1. Objetivo

Convertir los archivos actuales en un sistema mantenible donde:

1. La guía y las lecturas tengan una única fuente editable.
2. El contenido no se escriba manualmente dentro de páginas HTML completas.
3. Los estilos y comportamientos compartidos existan una sola vez en el código fuente.
4. Un compilador valide todo antes de generar los documentos finales.
5. El resultado sean dos archivos HTML autónomos que funcionen sin servidor y sin conexión:
   - `dist/guia.html`
   - `dist/practica.html`
6. Agregar o corregir una lectura no requiera modificar HTML, CSS ni JavaScript.

La solución debe continuar usando tecnologías sencillas:

- Python 3.11 o superior para compilación y validación;
- HTML semántico;
- CSS;
- JavaScript nativo;
- Markdown y una sintaxis fonética pequeña para el contenido.

No se debe introducir React, Vue, una base de datos, un servidor web ni un sistema de paquetes de JavaScript.

---

## 2. Archivos actuales y su función durante la migración

Los cuatro archivos existentes son:

```text
arquitectura_sistema_practica_fonetica.md
guia_completa_ingles_v3.md
guia_fonetica_ingles_2_auditada.html
practica_lectura_fonetica_v4_auditada.html
```

Durante la implementación:

- `guia_fonetica_ingles_2_auditada.html` es la referencia visual y funcional de la guía.
- `practica_lectura_fonetica_v4_auditada.html` es la referencia visual, funcional y fonética de la práctica.
- `guia_completa_ingles_v3.md` es una referencia adicional de contenido teórico.
- Este documento es la especificación de implementación.

### Regla de seguridad para Luna

Luna no debe borrar, renombrar ni sobrescribir los tres archivos de contenido actuales durante las primeras fases.

Primero debe generar los nuevos archivos dentro de `dist/`, comparar los resultados y ejecutar las pruebas. Los archivos actuales solo podrán moverse a `legacy/` al finalizar la migración y después de confirmar que no se perdió contenido.

Si la guía Markdown y la guía HTML contienen información fonética contradictoria, Luna no debe decidir silenciosamente cuál es correcta. Debe registrarlo en `MIGRATION_NOTES.md`, conservar provisionalmente el valor de la versión auditada y solicitar revisión humana.

---

## 3. Decisiones de arquitectura

### 3.1 Fuentes y resultados separados

Los archivos editables estarán en `content/` y `src/`.

Los archivos generados estarán exclusivamente en `dist/`.

Nada dentro de `dist/` se editará manualmente.

### 3.2 Renderizado durante la compilación

El contenido fonético se convertirá a HTML mediante Python durante el build.

El navegador no analizará Markdown ni la sintaxis fonética. El JavaScript del navegador solo manejará:

- pestañas;
- tema claro/oscuro;
- mostrar u ocultar IPA;
- mostrar u ocultar estrés;
- navegación por hash;
- persistencia de preferencias;
- accesibilidad por teclado.

Esto elimina la necesidad de:

```text
textos.compilados.js
window.PHONETIC_TEXTS
fetch()
```

### 3.3 Salida autónoma

El build insertará en cada HTML final:

- CSS;
- JavaScript;
- contenido ya renderizado;
- fuentes locales, cuando estén disponibles.

Por tanto, `guia.html` y `practica.html` podrán abrirse directamente con `file://` y copiarse individualmente a otro dispositivo.

### 3.4 Una sola implementación compartida

El tema, las pestañas, las variables visuales y las clases fonéticas se definirán una sola vez en `src/` y se insertarán en ambos documentos durante el build.

### 3.5 Nombres estables

Los nombres finales no llevarán números de versión:

```text
guia.html
practica.html
```

Las versiones se controlarán mediante Git y `CHANGELOG.md`, no mediante nombres como `_v4_auditada`.

---

## 4. Estructura objetivo

```text
english/
├── README.md
├── CHANGELOG.md
├── MIGRATION_NOTES.md
├── pyproject.toml
│
├── content/
│   ├── guide/
│   │   ├── 01-phonics.md
│   │   ├── 02-habla-americana.md
│   │   ├── 03-entonacion.md
│   │   ├── 04-ejemplos.md
│   │   └── 05-referencia-ipa.md
│   │
│   └── readings/
│       ├── daily-life.phon.md
│       ├── science.phon.md
│       ├── travel.phon.md
│       ├── story.phon.md
│       └── dialogue.phon.md
│
├── schema/
│   ├── phenomena.yml
│   └── reading.schema.json
│
├── src/
│   ├── templates/
│   │   ├── base.html.j2
│   │   ├── guia.html.j2
│   │   └── practica.html.j2
│   │
│   ├── styles/
│   │   ├── tokens.css
│   │   ├── phonetics.css
│   │   ├── common.css
│   │   ├── guide.css
│   │   └── practice.css
│   │
│   ├── scripts/
│   │   ├── common.js
│   │   └── practice.js
│   │
│   └── fonts/
│       ├── SourceSerif4-Latin.woff2
│       ├── SourceSerif4-LatinExt.woff2
│       ├── SourceCodePro-Latin.woff2
│       ├── SourceCodePro-LatinExt.woff2
│       ├── SourceSerif4-OFL.txt
│       └── SourceCodePro-OFL.txt
│
├── tools/
│   ├── __init__.py
│   ├── build.py
│   ├── guide_parser.py
│   ├── phon_parser.py
│   ├── models.py
│   ├── renderer.py
│   ├── validator.py
│   └── diagnostics.py
│
├── tests/
│   ├── fixtures/
│   │   ├── valid/
│   │   └── invalid/
│   ├── snapshots/
│   ├── test_guide_parser.py
│   ├── test_phon_parser.py
│   ├── test_renderer.py
│   ├── test_validator.py
│   ├── test_build.py
│   └── test_legacy_parity.py
│
├── dist/
│   ├── guia.html
│   └── practica.html
│
└── legacy/
    └── se usará únicamente al terminar la migración
```

### Responsabilidad de cada carpeta

| Carpeta | Responsabilidad |
|---|---|
| `content/` | Contenido humano editable. |
| `schema/` | Vocabulario de fenómenos y reglas estructurales. |
| `src/templates/` | Estructura HTML sin contenido específico. |
| `src/styles/` | Estilos compartidos y específicos. |
| `src/scripts/` | Interacción del navegador. |
| `src/fonts/` | Tipografías para salida offline. |
| `tools/` | Parser, validación, renderizado y build. |
| `tests/` | Pruebas automáticas y casos inválidos. |
| `dist/` | Resultado generado; nunca se edita a mano. |
| `legacy/` | Archivos originales después de completar la migración. |

---

## 5. Flujo completo

```text
content/guide/*.md
          │
          ├──► guide_parser.py ──► HTML de la guía
          │
content/readings/*.phon.md
          │
          └──► phon_parser.py ──► modelo interno
                                      │
                                      ▼
                                validator.py
                                      │
                                      ▼
                                 renderer.py
                                      │
                    templates + CSS + JS + fuentes
                                      │
                                      ▼
                                  build.py
                                      │
                         ┌────────────┴────────────┐
                         ▼                         ▼
                 dist/guia.html          dist/practica.html
```

El orden obligatorio del build es:

1. descubrir archivos fuente;
2. leerlos como UTF-8;
3. normalizar Unicode a NFC;
4. analizar metadatos;
5. analizar contenido;
6. construir el modelo interno;
7. validar todos los archivos;
8. detenerse si existe al menos un error;
9. renderizar en memoria;
10. generar los HTML en archivos temporales;
11. verificar la estructura básica de los HTML;
12. reemplazar los archivos de `dist/` de forma atómica.

Un build con errores no debe dejar resultados parciales.

---

## 6. Fuente de la guía

La guía se dividirá por secciones dentro de `content/guide/`.

Se usará Markdown normal para:

- títulos;
- párrafos;
- listas;
- tablas;
- citas;
- énfasis.

Se permitirá HTML inline exclusivamente para marcado fonético semántico, por ejemplo:

```md
c<span class="ph-short">a</span>t <span class="ipa">/kæt/</span>
```

El validador de la guía solo permitirá las etiquetas:

```text
span
strong
em
code
br
```

Y solo permitirá clases incluidas en `schema/phenomena.yml` o en esta lista estructural:

```text
lex
ipa
pair
vs
```

No se permitirán en el contenido:

- `<script>`;
- `<style>`;
- manejadores como `onclick`;
- URL `javascript:`;
- iframes;
- estilos inline nuevos.

Los estilos inline existentes se convertirán a clases durante la migración.

### Fuente de verdad después de la migración

Una vez que la guía generada tenga paridad con la actual:

```text
content/guide/*.md
```

será la única fuente editable de la teoría. La guía HTML anterior quedará solo como archivo histórico.

---

## 7. Formato de las lecturas `.phon.md`

Los archivos de práctica usarán:

1. front matter YAML para metadatos;
2. bloques fonéticos para párrafos y turnos;
3. tokens compactos para texto escrito e IPA.

La extensión será `.phon.md` para dejar claro que no es Markdown convencional.

### 7.1 Metadatos

Ejemplo:

```yaml
---
schemaVersion: 1
id: daily-life
order: 10
kind: reading
navTitle: Daily Life
title: A Morning Routine
subtitle: Una rutina matutina
level:
  min: A2
  max: B1
topic:
  id: daily-routine
  label: Rutina diaria
focus:
  - schwa
  - flap
  - weak-form
instructions: >-
  Practica las palabras funcionales reducidas, el flap y las sílabas átonas.
---
```

Para un diálogo:

```yaml
kind: dialogue
```

### 7.2 Valores normalizados

`id` debe usar únicamente:

```text
a-z
0-9
-
```

Los niveles permitidos son:

```text
A1
A2
B1
B2
C1
C2
```

`focus` contiene identificadores definidos en `schema/phenomena.yml`, nunca etiquetas libres separadas por comas.

### 7.3 Bloques

Cada párrafo o turno visible se representa con un bloque:

```text
::: block
@phrase tone=fall
Every{ˈɛvri} morning{ˈmɔːrnɪŋ}.
:::
```

Un turno de diálogo añade el hablante:

```text
::: block speaker="ALEX"
@phrase tone=rise
Hey{heɪ}, did{dɪdʒ} you{ə} order{ˈɔːrdər} already{ɔːlˈrɛɾi}?
@note did you → dɪdʒə por asimilación.
:::
```

Reglas:

- Un bloque genera un elemento `.rp`.
- `speaker` es opcional salvo en lecturas de tipo `dialogue`.
- Cada bloque debe contener al menos una `@phrase`.
- Una frase termina cuando empieza otra `@phrase` o cuando termina el bloque.
- `@note` añade una nota al bloque y no forma parte de la lectura fonética.

### 7.4 Entonación

Los tonos permitidos son:

```text
none
fall
rise
fall-rise
level
high-rise
```

Ejemplo:

```text
@phrase tone=fall
...
```

Por defecto, el tono se aplica al último token de la frase. Si se necesita otro alcance se puede indicar:

```text
@phrase tone=high-rise toneTarget=4
```

`toneTarget` usa un índice basado en 1 dentro de la frase. Debe emplearse únicamente cuando el objetivo no sea el último token.

El núcleo tonal puede marcarse dentro del IPA:

```text
whole{[stress+nucleus:ˈhoʊl]}
```

### 7.5 Tokens

La forma general de un token es:

```text
ORTOGRAFÍA{IPA}
```

Ejemplo simple:

```text
cat{kæt}
```

Con marcado:

```text
[stress:Ev]ery{[stress:ˈɛv][unstressed:ri]}
```

Con varias propiedades sobre el mismo segmento:

```text
learn{[stress+rhotic:lɜːrn]}
```

La parte anterior a `{}` genera la línea inglesa.

La parte dentro de `{}` genera la línea IPA.

### 7.6 Puntuación

La puntuación se escribe una sola vez, después de `}`:

```text
morning{ˈmɔːrnɪŋ},
hello{həˈloʊ}!
question{ˈkwɛstʃən}?
```

El renderizador la colocará en ambas líneas visuales.

No se debe escribir así:

```text
morning,{ˈmɔːrnɪŋ,}
```

Puntuación reconocida:

```text
.
,
:
;
?
!
…
—
```

Las comillas de apertura y cierre también deben conservarse, pero se almacenarán internamente como `punctuationBefore` y `punctuationAfter`.

### 7.7 Linking

El linking se expresa como una relación entre palabras mediante `~`:

```text
wakes{weɪks}~up{ʌp}
turn{tɜːrn}~it{ɪt}~off{ɔːf}
```

El compilador generará el símbolo `⌣` en el límite correspondiente.

No se escribirá `[link:⌣]` dentro del IPA porque el linking no pertenece exclusivamente a una de las dos palabras.

### 7.8 Pausas y varias frases dentro de un bloque

Para una segunda frase con pausa breve:

```text
::: block
@phrase tone=fall
Breakfast{ˈbrɛkfəst} is{ɪz} ready{ˈrɛdi}.
@phrase tone=fall pauseBefore=short
She{ʃi} makes{meɪks} coffee{ˈkɔːfi}.
:::
```

Valores permitidos para `pauseBefore`:

```text
none
short
medium
```

### 7.9 Caracteres reservados

Dentro de texto o IPA, estos caracteres se escapan con `\` cuando deban mostrarse literalmente:

```text
\{
\}
\[
\]
\:
\+
\~
\\
```

El parser debe informar línea y columna cuando encuentre un escape inválido.

### 7.10 HTML en lecturas

No se permitirá HTML dentro de `content/readings/*.phon.md`.

Todo elemento visual deberá expresarse mediante el formato fonético o metadatos. Esto permite escapar el contenido de forma segura.

---

## 8. Registro de fenómenos

`schema/phenomena.yml` será la única lista de marcas válidas.

Estructura inicial:

```yaml
marks:
  stress:
    cssClass: sp-stress
    targets: [orthography, ipa]
    label: Sílaba tónica

  unstressed:
    cssClass: sp-weak
    targets: [ipa]
    label: Segmento átono

  weak-form:
    cssClass: sp-weak
    targets: [ipa]
    label: Forma débil

  schwa:
    cssClass: sp-weak
    targets: [ipa]
    label: Schwa

  tense:
    cssClass: sp-tense
    targets: [ipa]
    label: Vocal tensa

  lax:
    cssClass: sp-lax
    targets: [ipa]
    label: Vocal relajada

  rhotic:
    cssClass: sp-rhotic
    targets: [orthography, ipa]
    label: Vocal rótica o R americana

  yod-drop:
    cssClass: sp-yod
    targets: [ipa]
    label: Yod omitida

  flap:
    cssClass: sp-flap
    targets: [ipa]
    label: Flap T/D

  glottal:
    cssClass: sp-glot
    targets: [ipa]
    label: Glottal stop

  elision:
    cssClass: sp-elision
    targets: [orthography, ipa]
    label: Elisión

  assimilation:
    cssClass: sp-assim
    targets: [ipa]
    label: Asimilación

  combination:
    cssClass: sp-comb
    targets: [ipa]
    label: Combinación consonántica

  nucleus:
    cssClass: int-nucleus
    targets: [ipa]
    label: Núcleo tonal

tones:
  none:
    cssClass: null
  fall:
    cssClass: int-fall
  rise:
    cssClass: int-rise
  fall-rise:
    cssClass: int-fr
  level:
    cssClass: int-lvl
  high-rise:
    cssClass: int-hr
```

También incluirá las marcas utilizadas por la guía:

```text
ph-short
ph-long
ph-me
ph-team
ph-dip
ph-bossy
ph-hard
ph-soft
ph-silent
ph-suffix
```

### Regla importante

Los símbolos fonéticos deben existir como texto real en el contenido o ser insertados explícitamente por el renderizador.

No se deben usar pseudoelementos CSS `::before` o `::after` para introducir información esencial como `ʔ` o `j`. Los pseudoelementos pueden utilizarse solo como decoración. Esto garantiza que copiar texto y usar lectores de pantalla no pierda información.

---

## 9. Modelo interno

El parser convertirá cada lectura a objetos tipados. Una representación equivalente sería:

```json
{
  "metadata": {
    "schemaVersion": 1,
    "id": "daily-life",
    "order": 10,
    "kind": "reading",
    "navTitle": "Daily Life",
    "title": "A Morning Routine",
    "subtitle": "Una rutina matutina",
    "level": { "min": "A2", "max": "B1" },
    "focus": ["schwa", "flap", "weak-form"]
  },
  "blocks": [
    {
      "speaker": null,
      "notes": [],
      "phrases": [
        {
          "tone": "fall",
          "toneTarget": "last",
          "pauseBefore": "none",
          "tokens": [
            {
              "orthography": [
                { "value": "Ev", "marks": ["stress"] },
                { "value": "ery", "marks": [] }
              ],
              "ipa": [
                { "value": "ˈɛv", "marks": ["stress"] },
                { "value": "ri", "marks": ["unstressed"] }
              ],
              "punctuationBefore": "",
              "punctuationAfter": "",
              "boundaryAfter": "space"
            }
          ]
        }
      ]
    }
  ]
}
```

Las clases de `tools/models.py` deben representar como mínimo:

```text
ReadingMetadata
Reading
Block
Phrase
Token
Segment
Diagnostic
SourceLocation
```

Cada nodo analizado debe conservar su archivo, línea y columna para producir errores útiles.

---

## 10. Renderizado de práctica

El renderizador debe generar una estructura equivalente a:

```html
<section id="tab-daily-life" class="tab-panel" role="tabpanel">
  <div class="reading-meta">...</div>
  <div class="info-box">...</div>
  <div class="reading-section">
    <h2>A Morning Routine — Una rutina matutina</h2>
    <div class="read-block">
      <div class="rp">
        <span class="wt">
          <span class="el"><span class="sp-stress">Ev</span>ery</span>
          <span class="fl"><span class="sp-stress">ˈɛv</span><span class="sp-weak">ri</span></span>
        </span>
      </div>
    </div>
  </div>
</section>
```

Reglas de renderizado:

1. Todo texto procedente de lecturas se escapa antes de insertarse.
2. No se usa `innerHTML` con valores de contenido sin escapar.
3. Las clases provienen de `phenomena.yml`, nunca directamente del archivo de lectura.
4. La puntuación se renderiza en inglés e IPA a partir del mismo campo.
5. El linking se genera desde `boundaryAfter: link`.
6. El tono se aplica al token indicado por `toneTarget`.
7. Las notas se renderizan fuera de `.wt`.
8. Los hablantes se renderizan una vez por bloque.
9. El orden de pestañas depende de `order`, no del orden del sistema de archivos.
10. Cada pestaña y botón tendrá identificadores estables derivados de `id`.

---

## 11. CSS

### 11.1 Separación

`tokens.css` contendrá:

- variables de color;
- radios;
- espaciado base;
- tema claro y oscuro.

`phonetics.css` contendrá exclusivamente:

- `.ph-*`;
- `.sp-*`;
- `.int-*`;
- `.lex`;
- `.ipa`;
- estilos fonéticos compartidos.

`common.css` contendrá:

- reset;
- tipografía general;
- encabezado;
- botones;
- pestañas;
- cajas compartidas;
- accesibilidad;
- preferencias de movimiento reducido.

`guide.css` y `practice.css` contendrán únicamente estilos específicos.

### 11.2 Temas

Los colores semánticos deben tener contraste suficiente en ambos temas. Luna debe comprobar especialmente los colores actuales en fondo oscuro; no debe asumir que mantener exactamente el mismo color produce contraste accesible.

### 11.3 Estado oculto

Ocultar IPA debe preservar el espacio para evitar saltos de layout:

```css
body.hide-ipa .fl {
  visibility: hidden;
}
```

Al revelar por hover o foco:

```css
body.hide-ipa .wt:hover .fl,
body.hide-ipa .wt:focus-within .fl {
  visibility: visible;
}
```

No depender solo de hover porque no existe de forma fiable en pantallas táctiles.

---

## 12. JavaScript y accesibilidad

No se usarán atributos inline como:

```html
onclick="..."
onchange="..."
```

Los eventos se registrarán mediante `addEventListener`.

### Pestañas

La navegación deberá implementar:

- `role="tablist"`;
- `role="tab"`;
- `role="tabpanel"`;
- `aria-selected`;
- `aria-controls`;
- `tabindex` correcto;
- teclas izquierda y derecha;
- `Home` y `End`;
- activación con Enter o Espacio;
- actualización de `location.hash`;
- apertura directa de una pestaña desde el hash.

### Preferencias

Se guardarán en `localStorage`:

```text
phonetics.theme
phonetics.showIpa
phonetics.showStress
phonetics.activeGuideTab
phonetics.activePracticeTab
```

El sistema debe seguir funcionando si `localStorage` no está disponible.

### Tema

Orden de preferencia:

1. valor explícito guardado;
2. `prefers-color-scheme`;
3. tema claro.

El botón de tema tendrá una etiqueta accesible y actualizará `aria-pressed`.

---

## 13. Validaciones obligatorias

### 13.1 Archivos y metadatos

El compilador debe detectar:

- YAML inválido;
- campos requeridos ausentes;
- campos desconocidos en modo estricto;
- `schemaVersion` incompatible;
- IDs inválidos o duplicados;
- valores `order` duplicados;
- niveles CEFR inválidos;
- `level.min` superior a `level.max`;
- `kind` distinto de `reading` o `dialogue`;
- fenómenos de `focus` desconocidos.

### 13.2 Sintaxis fonética

Debe detectar:

- `{` o `}` sin pareja;
- `[` o `]` sin pareja;
- etiqueta sin `:`;
- segmento vacío;
- marca desconocida;
- marca usada en un destino no permitido;
- IPA ausente;
- palabra escrita ausente;
- escape inválido;
- HTML dentro de una lectura;
- linking sin token a la izquierda o derecha;
- bloque sin frase;
- frase sin tokens;
- `tone` inválido;
- `toneTarget` fuera de rango;
- `pauseBefore` inválido.

### 13.3 Puntuación

La puntuación no se compara entre dos copias porque solo existe una vez.

Debe producir error si se encuentra puntuación terminal escrita dentro del IPA cuando debería estar después de `}`.

### 13.4 Diálogos

En una lectura `kind: dialogue`:

- todo bloque debe declarar `speaker`;
- el hablante no puede estar vacío;
- se permite repetir hablantes en bloques diferentes.

En una lectura normal, `speaker` genera una advertencia.

### 13.5 Unicode

Antes del análisis se normalizará a NFC.

El validador debe advertir sobre:

- caracteres de control;
- espacios no separables inesperados;
- comillas o guiones visualmente similares usados de forma inconsistente;
- símbolos IPA no reconocidos, sin bloquear automáticamente extensiones legítimas.

### 13.6 HTML generado

Después del renderizado se comprobará como mínimo:

- un solo `<!DOCTYPE html>`;
- atributo `lang="es"`;
- `<meta charset="UTF-8">`;
- IDs únicos;
- cada `aria-controls` apunta a un elemento existente;
- exactamente una pestaña activa por grupo;
- ningún enlace externo necesario para funcionar offline;
- ausencia de `onclick` y `onchange` inline;
- ausencia de `window.PHONETIC_TEXTS`.

---

## 14. Diagnósticos

Todo diagnóstico tendrá:

```text
severidad
código
archivo
línea
columna
mensaje
sugerencia opcional
```

Ejemplo:

```text
ERROR P104 content/readings/travel.phon.md:42:18
Marca desconocida: "flopp".
Sugerencia: usa "flap".
```

Otro ejemplo:

```text
ERROR P207 content/readings/daily-life.phon.md:31:7
El token "Sarah" no tiene transcripción IPA.
```

Las severidades son:

```text
ERROR
WARNING
INFO
```

Con errores, el proceso termina con código distinto de cero y no actualiza `dist/`.

---

## 15. Interfaz de línea de comandos

Luna debe implementar estos comandos:

```bash
python3 -m tools.build
python3 -m tools.build --check
python3 -m tools.build --strict
python3 -m tools.build --verbose
```

Comportamiento:

- sin opciones: valida y genera `dist/`;
- `--check`: valida y verifica que `dist/` esté actualizado, sin modificarlo;
- `--strict`: convierte advertencias en errores;
- `--verbose`: muestra cada archivo procesado y estadísticas.

Salida exitosa esperada:

```text
✓ 5 lecturas válidas
✓ 5 secciones de guía válidas
✓ dist/guia.html
✓ dist/practica.html

Build completado: 0 errores, 0 advertencias.
```

---

## 16. Dependencias de Python

Se creará `pyproject.toml` para Python 3.11 o superior.

Dependencias permitidas:

```text
Jinja2
Markdown
PyYAML
jsonschema
```

Dependencias de desarrollo:

```text
pytest
```

Jinja2 debe usar autoescape para plantillas HTML.

No se añadirá una dependencia si la biblioteca estándar resuelve el problema de manera clara.

Preparación local:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
```

Pruebas:

```bash
python -m pytest
```

---

## 17. Paso a paso de implementación para Luna

Luna debe ejecutar las fases en el orden indicado. Cada fase tiene un criterio de terminación. No debe comenzar la migración masiva de contenido antes de que el parser y sus pruebas estén funcionando.

### Fase 0 — Proteger el estado actual

#### Tareas

1. Confirmar que los cuatro archivos actuales se pueden leer como UTF-8.
2. Calcular y registrar sus hashes SHA-256 en `MIGRATION_NOTES.md`.
3. Crear la estructura de carpetas, excepto `legacy/` si aún no se moverá nada.
4. Crear `.gitignore` con:

```text
.venv/
__pycache__/
.pytest_cache/
*.pyc
```

5. Si el directorio aún no utiliza Git, inicializarlo y crear un commit de referencia antes de migrar, siempre que el entorno permita commits.
6. No modificar los HTML auditados.

#### Criterio de terminación

- Los originales siguen intactos.
- Sus hashes están documentados.
- Existe la estructura base.

---

### Fase 1 — Crear el proyecto Python

#### Tareas

1. Crear `pyproject.toml`.
2. Crear el paquete `tools/`.
3. Implementar una CLI mínima en `tools/build.py`.
4. Crear `Diagnostic` y `SourceLocation` en `tools/models.py`.
5. Implementar la presentación uniforme de errores en `tools/diagnostics.py`.
6. Añadir una prueba que compruebe el código de salida con un error simulado.

#### Criterio de terminación

Estos comandos funcionan aunque todavía no generen HTML completo:

```bash
python3 -m tools.build --help
python -m pytest
```

---

### Fase 2 — Extraer el sistema visual compartido

#### Tareas

1. Tomar como base el bloque semántico más completo de la guía auditada.
2. Crear `tokens.css`, `phonetics.css` y `common.css`.
3. Mover estilos exclusivos a `guide.css` y `practice.css`.
4. Eliminar duplicaciones entre archivos fuente.
5. Mantener inicialmente los nombres de clases actuales para evitar cambios visuales.
6. Sustituir gradualmente los símbolos esenciales generados con CSS por texto real.
7. Crear `schema/phenomena.yml` y comprobar que cada marca referencia una clase existente.
8. Añadir estilos de foco visible y `prefers-reduced-motion`.

#### Criterio de terminación

- Las clases compartidas solo están definidas una vez en `src/styles/`.
- Todas las marcas del registro tienen una clase válida.
- No se ha cambiado todavía el contenido fonético.

---

### Fase 3 — Crear plantillas y JavaScript común

#### Tareas

1. Crear `base.html.j2` con cabecera, metadatos, estilos y scripts incrustables.
2. Crear `guia.html.j2` y `practica.html.j2` extendiendo o incluyendo la base.
3. Implementar pestañas accesibles en `common.js`.
4. Implementar tema y persistencia.
5. Implementar en `practice.js` los controles de IPA y estrés.
6. Eliminar la necesidad de manejadores inline.
7. Crear una página de prueba mínima con dos pestañas.

#### Criterio de terminación

- Las pestañas funcionan con ratón y teclado.
- El hash abre la pestaña correcta.
- El tema persiste al recargar.
- No existe `onclick` ni `onchange` en el HTML de prueba.

---

### Fase 4 — Implementar el parser fonético

#### Tareas

1. Implementar lectura de front matter YAML.
2. Implementar análisis de bloques `::: block`.
3. Implementar directivas `@phrase` y `@note`.
4. Implementar tokens `ORTOGRAFÍA{IPA}`.
5. Implementar segmentos `[marca:texto]` y `[marca1+marca2:texto]`.
6. Implementar escapes.
7. Implementar puntuación única.
8. Implementar linking mediante `~`.
9. Construir los objetos de `models.py` con posiciones de origen.
10. No renderizar HTML desde el parser.

#### Pruebas mínimas

Crear pruebas para:

- palabra simple;
- palabra con estrés en inglés e IPA;
- múltiples marcas;
- contracción con apóstrofo;
- puntuación;
- linking;
- diálogo;
- dos frases en un bloque;
- todos los escapes;
- delimitadores incompletos;
- etiqueta desconocida;
- token sin IPA.

#### Criterio de terminación

Todas las pruebas del parser pasan y cada error incluye archivo, línea y columna.

---

### Fase 5 — Implementar validación

#### Tareas

1. Crear `reading.schema.json` para metadatos.
2. Implementar validaciones cruzadas no expresables en JSON Schema.
3. Validar IDs y orden entre todos los archivos.
4. Validar marcas contra `phenomena.yml`.
5. Validar destino de marcas.
6. Validar tonos, pausas y `toneTarget`.
7. Añadir fixtures inválidos, uno por clase de error.
8. Asegurar que un error impide escribir en `dist/`.

#### Criterio de terminación

- Cada validación obligatoria de la sección 13 tiene al menos una prueba.
- `--strict` convierte advertencias en errores.

---

### Fase 6 — Implementar el renderizador de práctica

#### Tareas

1. Renderizar segmentos con clases tomadas del registro.
2. Renderizar `.wt`, `.el`, `.fl`, `.rp` y `.read-block`.
3. Renderizar puntuación en las dos líneas.
4. Renderizar linking desde el límite entre tokens.
5. Renderizar tonos y núcleo tonal.
6. Renderizar pausas, hablantes y notas.
7. Renderizar metadatos e instrucciones.
8. Ordenar lecturas por `order`.
9. Generar botones y paneles accesibles.
10. Crear snapshots de fragmentos representativos.

#### Criterio de terminación

Una lectura pequeña puede compilarse a HTML equivalente a la estructura actual sin JavaScript de renderizado.

---

### Fase 7 — Migrar las cinco lecturas

Migrar en este orden:

1. `daily-life.phon.md`;
2. `science.phon.md`;
3. `travel.phon.md`;
4. `story.phon.md`;
5. `dialogue.phon.md`.

#### Procedimiento por lectura

1. Copiar metadatos desde el HTML auditado.
2. Crear los bloques y frases.
3. Transferir palabra por palabra la ortografía y el IPA.
4. Transferir todas las marcas semánticas.
5. Convertir `[link:⌣]` visual a límites `~`.
6. Mover la puntuación fuera del IPA.
7. Convertir entonación anidada a atributos de frase.
8. Convertir hablantes y notas a sus campos estructurados.
9. Ejecutar validación.
10. Comparar el texto visible, IPA y clases con el original.
11. Registrar cualquier corrección fonética propuesta en `MIGRATION_NOTES.md`; no corregirla silenciosamente durante la migración.

#### Comprobación obligatoria

Para cada lectura se debe comparar automáticamente:

- secuencia de palabras visibles;
- secuencia IPA visible;
- puntuación;
- número de bloques;
- hablantes;
- fenómenos marcados;
- tonos.

#### Criterio de terminación

Las cinco lecturas aparecen en la práctica generada y no se perdió ninguna palabra, nota o marca existente.

---

### Fase 8 — Migrar la guía

#### Tareas

1. Comparar `guia_completa_ingles_v3.md` con la guía HTML auditada.
2. Crear una tabla de diferencias en `MIGRATION_NOTES.md`.
3. Dividir el contenido en los cinco archivos de `content/guide/`.
4. Conservar tablas, ejemplos y notas.
5. Mantener el marcado semántico mediante HTML inline permitido.
6. Convertir estilos inline en clases.
7. Crear el parser/validador de guía.
8. Renderizar la guía con la plantilla compartida.
9. Confirmar que todas las secciones y pestañas actuales están presentes.

#### Regla para discrepancias

- Conservar provisionalmente el contenido de la versión auditada.
- Documentar la alternativa del Markdown.
- No mezclar transcripciones distintas sin dejar registro.

#### Criterio de terminación

`dist/guia.html` contiene toda la teoría, ejemplos y tablas necesarias y ya no depende de editar una página HTML completa.

---

### Fase 9 — Build autónomo y fuentes offline

#### Tareas

1. Implementar inserción de CSS y JavaScript dentro de cada HTML final.
2. Añadir fuentes WOFF2 locales y sus licencias.
3. Incrustar las fuentes como data URI durante el build autónomo.
4. Mantener fallbacks seguros:

```css
font-family: "Source Serif 4", Georgia, serif;
font-family: "Source Code Pro", "DejaVu Sans Mono", monospace;
```

5. Confirmar que no quedan solicitudes a Google Fonts ni otros recursos externos.
6. Abrir los dos archivos usando `file://`.
7. Probar con conexión desactivada.

#### Criterio de terminación

Los dos HTML funcionan visual y funcionalmente sin conexión y pueden copiarse por separado.

---

### Fase 10 — Verificación final y transición

#### Tareas

1. Ejecutar:

```bash
python -m pytest
python3 -m tools.build --strict
python3 -m tools.build --check
```

2. Validar manualmente en una pantalla grande y una pantalla móvil.
3. Probar temas claro y oscuro.
4. Probar teclado y lector de pantalla básico.
5. Probar ocultar/revelar IPA.
6. Probar ocultar estrés.
7. Probar todas las pestañas y hashes.
8. Confirmar que el build es determinista: dos builds consecutivos producen los mismos hashes.
9. Añadir encabezado generado en los HTML:

```html
<!-- AUTO-GENERATED. Edita content/ y src/, no este archivo. -->
```

10. Solo entonces mover los archivos anteriores a `legacy/` conservando sus nombres originales.
11. Actualizar `README.md` y `CHANGELOG.md`.

#### Criterio de terminación

- Todas las pruebas pasan.
- No existen errores ni advertencias en modo estricto.
- Los HTML actuales están preservados en `legacy/`.
- Los únicos HTML de uso normal son `dist/guia.html` y `dist/practica.html`.

---

## 18. Pruebas de aceptación

La implementación completa se acepta cuando se cumplen todos estos puntos:

### Contenido

- [ ] Existen cinco lecturas.
- [ ] Cada palabra tiene IPA.
- [ ] La puntuación visible coincide automáticamente.
- [ ] Se conservaron hablantes, notas, pausas y entonación.
- [ ] La guía contiene todas sus secciones y tablas.
- [ ] No hay dos fuentes editables para el mismo contenido.

### Arquitectura

- [ ] `content/` no contiene páginas HTML completas.
- [ ] `dist/` se puede eliminar y reconstruir por completo.
- [ ] Los estilos fonéticos compartidos existen una sola vez en `src/`.
- [ ] El navegador no analiza Markdown.
- [ ] No existe `textos.compilados.js`.
- [ ] No existe `window.PHONETIC_TEXTS`.

### Funcionamiento

- [ ] Los HTML abren mediante `file://`.
- [ ] No necesitan conexión.
- [ ] Las preferencias sobreviven a una recarga.
- [ ] Las pestañas admiten teclado y hash.
- [ ] La práctica funciona sin errores de consola.
- [ ] La guía funciona sin errores de consola.

### Calidad

- [ ] `python -m pytest` pasa.
- [ ] `python3 -m tools.build --strict` pasa.
- [ ] `python3 -m tools.build --check` pasa.
- [ ] El build es determinista.
- [ ] Los diagnósticos indican archivo, línea y columna.
- [ ] Los archivos originales están preservados.

---

## 19. Flujo de mantenimiento después de la implementación

### Agregar una lectura

1. Copiar una lectura existente dentro de `content/readings/`.
2. Cambiar `id`, `order`, títulos y metadatos.
3. Escribir sus bloques y tokens.
4. Ejecutar:

```bash
python3 -m tools.build --strict
```

5. Abrir:

```text
dist/practica.html
```

No se modifica ninguna plantilla.

### Corregir una transcripción

1. Editar el `.phon.md` correspondiente.
2. Ejecutar pruebas y build.
3. Registrar la corrección en `CHANGELOG.md` si altera contenido ya publicado.

### Modificar un color o estilo

1. Editar `src/styles/`.
2. No tocar las lecturas.
3. Reconstruir ambos HTML.

### Agregar un fenómeno fonético

1. Añadirlo a `schema/phenomena.yml`.
2. Crear su clase en `phonetics.css`.
3. Añadir pruebas del parser y renderizador.
4. Documentarlo en la leyenda.
5. Usarlo en el contenido.

### Modificar la interfaz

1. Editar plantillas, CSS o JavaScript en `src/`.
2. Ejecutar pruebas.
3. Reconstruir `dist/`.

---

## 20. Principios que Luna debe respetar

1. Una sola fuente editable por contenido.
2. Separar contenido, presentación, comportamiento y compilación.
3. No editar archivos generados.
4. No corregir silenciosamente datos fonéticos durante una migración estructural.
5. Conservar posiciones de origen para todos los errores.
6. Representar la información esencial como texto real, no con CSS decorativo.
7. Escribir la puntuación una sola vez.
8. Representar linking como límite entre tokens.
9. Representar entonación en frases, no como parte accidental de un símbolo IPA.
10. Permitir varias marcas sobre un mismo segmento.
11. Escapar todo contenido antes de generar HTML.
12. Mantener funcionamiento offline y mediante `file://`.
13. Implementar primero pruebas y parser; migrar después.
14. Preservar los archivos auditados hasta demostrar paridad.
15. Favorecer una solución sencilla y explícita sobre abstracciones innecesarias.

---

## 21. Resultado esperado

Al terminar, el flujo normal será:

```text
EDITAR
  content/guide/*.md
  content/readings/*.phon.md
           │
           ▼
VALIDAR Y COMPILAR
  python3 -m tools.build --strict
           │
           ▼
PUBLICAR O COPIAR
  dist/guia.html
  dist/practica.html
```

La aplicación continuará siendo simple y portátil, pero el contenido dejará de estar atrapado dentro de cientos de elementos HTML escritos manualmente. La guía y la práctica compartirán el mismo lenguaje visual, las mismas reglas de validación y un proceso reproducible de generación.
