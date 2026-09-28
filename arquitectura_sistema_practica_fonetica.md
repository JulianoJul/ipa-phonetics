# Plan vigente — unificación y auditoría fonética

> Especificación de trabajo y registro de aceptación.
>
> Este documento reemplaza el plan inicial y conserva decisiones, criterios y estado de la
> implementación de:
>
> 1. publicar Guía y Práctica en un solo `dist/ipa.html` autónomo;
> 2. corregir la representación semántica de los procesos fonéticos;
> 3. auditar las cinco lecturas sin convertir realizaciones variables en reglas obligatorias.

## 1. Resultado final obligatorio

El producto para el usuario será un único archivo:

```text
dist/ipa.html
```

Debe cumplir todo lo siguiente:

- contener la Guía y la Práctica completas;
- abrir directamente mediante `file://`;
- no necesitar red, servidor ni recursos externos;
- incluir CSS, JavaScript, fuentes y contenido una sola vez;
- ofrecer una navegación principal **Guía / Práctica**;
- conservar las pestañas internas de la guía y de las cinco lecturas;
- admitir teclado, tema claro/oscuro, persistencia y hashes profundos;
- mantener los controles de mostrar IPA y estrés solo donde correspondan;
- ser el único HTML de producto generado y distribuido.

Los actuales `dist/guia.html` y `dist/practica.html` son referencias transitorias. Se conservarán
durante la comparación, pero al terminar dejarán de generarse y se retirarán de `dist/`.

## 2. Punto de partida

Ya existen y no deben reimplementarse desde cero:

- fuentes editables en `content/guide/` y `content/readings/`;
- parser de `.phon.md`;
- modelos, diagnósticos y validaciones;
- registro de fenómenos en `schema/phenomena.yml`;
- renderizado de guía y práctica;
- CSS, JavaScript y fuentes offline;
- pruebas automáticas y comprobación de paridad de la migración original;
- documentos HTML autónomos separados como referencia visual;
- documentación de discrepancias en `MIGRATION_NOTES.md`;
- generación de paquetes para revisión externa mediante `make ai-review`.

La implementación se hizo mediante refactorizaciones acotadas y pruebas de paridad para separar los
cambios fonéticos de los del shell HTML.

## 3. Línea base confirmada antes de la auditoría de las cinco prácticas

### 3.1 Cobertura explícita actual

El conteo siguiente se refiere a **marcas explícitas en las fuentes antes de esta implementación**, no
a todos los contextos donde una realización podría ocurrir. El resultado actualizado se conserva en
`MIGRATION_NOTES.md` y puede regenerarse con `make audit`:

| Fenómeno | Daily Life | Science | Travel | Story | Dialogue | Total |
|---|---:|---:|---:|---:|---:|---:|
| Flap T/D | 2 | 0 | 2 | 0 | 4 | **8** |
| Glotalización | 0 | 0 | 0 | 1 | 0 | **1** |
| Asimilación | 0 | 0 | 0 | 0 | 3 | **3** |
| Elisión | 0 | 0 | 0 | 0 | 0 | **0** |
| Yod omitida | 1 | 2 | 1 | 0 | 0 | **4** |
| Combinación consonántica | 0 | 0 | 0 | 0 | 0 | **0** |
| Linking | 21 | 17 | 12 | 13 | 11 | **74 límites** |

Conclusiones:

- flap, yod-dropping y linking tienen ejemplos reales suficientes;
- la asimilación existe, pero está concentrada en Dialogue;
- la glotalización aparece una sola vez;
- elisión y combinación consonántica figuran en la leyenda, pero no se practican explícitamente;
- la leyenda promete una cobertura didáctica mayor que la que ofrecen las lecturas.

### 3.2 Problemas semánticos confirmados

#### Leyenda de elisión incorrecta

La plantilla muestra `tʃ` para elisión porque comparte una rama por defecto con asimilación. `tʃ`
puede ser resultado de coalescencia, pero no representa una eliminación. La muestra debe comunicar
ausencia, por ejemplo:

```text
t̶ → ∅
```

#### Combinación no disponible como foco

`combination` existe como marca visual, pero no figura entre los valores de `focus`. Además, el
modelo actual la trata como propiedad de un segmento aunque la guía la describe principalmente
como relación entre consonantes de palabras adyacentes.

#### Glotalización implícita y ambigua

La fuente actual de *out* guarda `[glottal:t]` y el renderizador añade `ʔ`. La información esencial
no está escrita de forma explícita en el IPA y no distingue:

- sustitución glotal: `/t/ → [ʔ]`;
- refuerzo glotal: `/t/ → [ʔt]`.

El renderizador no debe inventar ni recolocar símbolos fonéticos. La realización completa deberá
estar presente en la fuente.

#### Yod-dropping poco claro en la leyenda

La muestra actual usa `n`, aunque el fenómeno consiste en la ausencia de `/j/`. La leyenda debe
mostrar la yod omitida, por ejemplo `j̶`, sin depender de un superíndice generado decorativamente.

#### Combinación y linking no son lo mismo

`~` modela correctamente un límite enlazado. Una combinación de consonantes entre dos palabras
también pertenece al límite, pero necesita un fenómeno propio: ambas consonantes se conservan. No
se debe forzar esta relación dentro de uno de los dos tokens.

## 4. Política de auditoría fonética

Antes de modificar una transcripción, cada hallazgo debe clasificarse en una de estas categorías:

### 4.1 Realización ya escrita, marca ausente

El IPA ya contiene el resultado del proceso. Solo falta representarlo semánticamente.

Ejemplo:

```text
her{ər}
```

La pérdida de `/h/` ya ocurrió. La corrección puede marcar la letra omitida sin cambiar el IPA:

```text
[elision:h]er{[weak-form:ər]}
```

Estos casos se pueden corregir después de comprobar que la guía define el proceso de la misma forma.

### 4.2 Variante natural seleccionada

El contexto permite una realización común, pero la fuente todavía usa una pronunciación cuidadosa.
Cambiarla altera el contenido fonético y requiere decisión humana documentada.

Ejemplos posibles:

- `night in` y `light in` con flap entre palabras;
- `ten minutes` con asimilación `/n/ → [m]`;
- `last summer` y `best barbecue` con elisión de `/t/`;
- `want me`, `that practicing` o `at the` con alguna forma de glotalización.

No se aplicarán estas variantes automáticamente ni a todas las apariciones del mismo contexto.

### 4.3 Oportunidad fonética no seleccionada

El entorno permite un proceso, pero la lectura conservará la realización cuidadosa. Se registra como
oportunidad y no se marca como fenómeno realizado.

### 4.4 Regla para formas débiles

Una forma débil puede incluir elisión y ambas etiquetas pueden ser correctas, pero la interfaz no
debe saturar cada palabra funcional con todas las explicaciones posibles.

- `her{ər}`: el `/h/` está ausente; se marcará elisión cuando sea un objetivo didáctico.
- `and{ən}`: seguirá siendo `weak-form` por defecto; la elisión de `/d/` se añadirá solo en ejemplos
  seleccionados para practicar elisión.
- Las marcas múltiples deben indicar fenómenos realmente presentes, no posibilidades abstractas.

### 4.5 Trazabilidad obligatoria

Toda modificación fonética intencional se registrará en un manifiesto nuevo:

```text
audit/approved_changes.yml
```

Cada entrada contendrá:

```yaml
- reading: story
  block: 4
  text: night in
  before: naɪt ɪn
  after: naɪɾ ɪn
  phenomenon: flap
  category: selected-variant
  rationale: /t/ tras sílaba tónica y antes de vocal átona a través del límite
  status: approved
```

Estados permitidos:

```text
proposed
approved
rejected
```

Las pruebas de paridad no deben aceptar diferencias no incluidas en este manifiesto.

## 5. Modelo semántico objetivo

### 5.1 Registro único de fenómenos

`schema/phenomena.yml` seguirá siendo la fuente canónica, pero cada fenómeno declarará su alcance:

```yaml
phenomena:
  flap:
    scopes: [orthography, ipa]
    cssClass: sp-flap
    focusLabel: Flap T/D
    legend:
      text: ɾ
      explanation: /t/ o /d/ realizado como flap

  combination:
    scopes: [boundary]
    cssClass: sp-comb
    focusLabel: Combinación consonántica
    legend:
      text: kt
      explanation: consonantes distintas conservadas en el límite
```

El registro debe controlar:

- clave estable;
- etiqueta didáctica;
- alcance permitido: ortografía, IPA, límite o frase;
- clase CSS;
- muestra de leyenda explícita;
- explicación accesible;
- mínimos de cobertura, cuando proceda.

La leyenda se generará desde esos datos. No tendrá condicionales que asignen símbolos por defecto.

### 5.2 Segmento, límite y frase

Los fenómenos deben almacenarse donde ocurren:

| Alcance | Ejemplos |
|---|---|
| Ortografía | letra elidida, letra asociada a flap o yod omitida |
| IPA | `[ɾ]`, `[ʔ]`, `[ʔt]`, `[tʃ]`, `[dʒ]`, cluster interno `/kt/` |
| Límite | linking, combinación consonántica, asimilación entre palabras |
| Frase | entonación y núcleo tonal |

`combination` pasará a ser un fenómeno de límite. Si se desea enseñar un grupo dentro de una sola
palabra, se añadirá una clave distinta, `cluster`, para no mezclar ambos conceptos.

### 5.3 Sintaxis de límites

Se mantendrá `~` como forma corta de linking:

```text
wakes{weɪks}~up{ʌp}
```

Se añadirá una anotación opcional al límite:

```text
walked{wɔːkt}~[combination]down{daʊn}
ten{tɛm}~[assimilation]minutes{ˈmɪnɪts}
```

El modelo interno sustituirá `boundary_after: str` por una estructura equivalente a:

```text
Boundary
  connected: bool
  phenomena: list[str]
  location: SourceLocation
```

Reglas:

- las claves del límite deben existir y permitir alcance `boundary`;
- no se puede marcar `combination` si falta un token a cualquiera de los lados;
- la transcripción debe conservar explícitamente los sonidos que la combinación afirma conservar;
- la asimilación del límite debe coincidir con el IPA resultante escrito en los tokens;
- un límite puede tener más de un fenómeno solo si no son contradictorios;
- la puntuación o una pausa bloquean marcas de continuidad incompatibles.

### 5.4 Elisión explícita

La ausencia no se representará con un carácter inventado por CSS. Se marcará la grafía o el segmento
de referencia que no se realiza, mientras el IPA mostrará el resultado real:

```text
[elision:h]er{[weak-form:ər]}
las[elision:t]{læs} summer{ˈsʌmər}
```

La leyenda mostrará texto real y accesible:

```text
t̶ → ∅  Elisión
```

### 5.5 Glotalización explícita

Se separarán dos marcas:

```text
glottal-replacement
glottal-reinforcement
```

Ejemplos de forma, sujetos a revisión fonética antes de usarse en contenido:

```text
what{wʌ[glottal-replacement:ʔ]}
out{aʊ[glottal-reinforcement:ʔt]}
```

El renderizador dejará de añadir `ʔ`. Solo estilizará símbolos existentes en la fuente.

El `focus` visible puede agrupar ambas marcas bajo `glottalization`, pero los datos conservarán el
subtipo exacto.

## 6. Auditoría concreta por lectura

### 6.1 Daily Life

Cambios de marca con realización ya presente:

- *off her*: marcar la `/h/` elidida de *her*;
- *stretches her arms*: marcar la `/h/` elidida;
- *is her favorite*: marcar la `/h/` elidida.

Decisiones que requieren aprobación:

- evaluar *ten minutes* como ejemplo de asimilación `/n/ → [m]`;
- decidir si una aparición de *and* `/ən/` se usará también como ejemplo de elisión de `/d/`;
- actualizar `focus` e instrucciones solo si el fenómeno queda explícito en la lectura.

### 6.2 Science

No se cambiará una pronunciación solo para equilibrar estadísticas.

Decisiones que requieren aprobación:

- *that practicing* puede admitir glotalización de `/t/`, pero hoy es una oportunidad, no una
  realización escrita;
- las apariciones de *and* `/ən/` seguirán como formas débiles salvo que se seleccione una para
  enseñar elisión;
- la lectura puede conservar su foco actual si ninguna variante adicional se aprueba.

### 6.3 Travel

Decisiones que requieren aprobación:

- *last summer*: candidato claro para elisión de `/t/` en cluster ante consonante;
- *best barbecue*: segundo candidato de elisión de `/t/`;
- *walked* `/wɔːkt/`: candidato para `cluster` interno `/kt/`;
- *walked down*, *drive from* y *York to*: candidatos para `combination` en el límite si ambas
  consonantes se conservan en la realización elegida.

No se marcará una combinación solo porque dos consonantes estén escritas: debe corresponder al IPA
y a una lectura continua aprobada.

### 6.4 Story

Cambios de marca con realización ya presente:

- *tell her*: marcar la `/h/` elidida de *her*.

Decisiones que requieren aprobación:

- *night in* y *light in*: candidatos a flap entre palabras; si se seleccionan, reemplazar `/t/`
  por `[ɾ]` explícito y conservar la relación de linking;
- *looked* `/lʊkt/`: candidato para `cluster` interno `/kt/`;
- *out the window*: revisar el único caso glotal actual y decidir entre `[ʔ]` y `[ʔt]`; eliminar
  la inserción automática del renderizador y escribir la realización completa en la fuente.

### 6.5 Dialogue

Las tres asimilaciones existentes (*did you*, *D'you*, *don't you*) y los cuatro flaps se conservarán.

Decisiones que requieren aprobación:

- *want me*: candidato a glotalización, no obligación;
- *coming to* y otros encuentros consonánticos: candidatos para combinación de límite;
- no añadir procesos si vuelven ilegible una lectura de nivel A2–B1.

## 7. Objetivos de cobertura

Después de la auditoría, cada elemento de **Consonantes y procesos** debe corresponder a ejemplos
localizables en Práctica.

Objetivo inicial:

| Fenómeno | Cobertura mínima |
|---|---|
| Flap T/D | conservar al menos 8 ejemplos |
| Glotalización | al menos 2 ejemplos; si se aprueban variantes, uno de sustitución y uno de refuerzo |
| Asimilación | al menos 3 ejemplos y, de ser fonéticamente aprobado, presencia en 2 lecturas |
| Elisión | al menos 3 ejemplos explícitos en 2 lecturas |
| Yod-dropping | conservar al menos 4 ejemplos |
| Combinación de límite | al menos 3 ejemplos en 2 lecturas |
| Cluster interno | al menos 2 ejemplos si se incorpora como fenómeno independiente |
| Linking | sin mínimo adicional; ya está ampliamente representado |

Los mínimos son criterios didácticos, no una instrucción para inventar pronunciaciones. Si una meta no
puede cumplirse con realizaciones naturales y aprobadas, se documentará la excepción en vez de forzarla.

## 8. Leyenda objetivo

La leyenda de Consonantes y procesos se generará desde el registro y deberá comunicar como mínimo:

```text
ɾ          Flap T/D
ʔ / ʔt     Glotalización: sustitución / refuerzo
tʃ / dʒ    Asimilación o coalescencia
t̶ → ∅      Elisión
j̶          Yod omitida
kt         Cluster consonántico
C⌣C        Combinación en el límite
⌣          Linking
```

Requisitos:

- las muestras serán datos del esquema, no casos codificados en Jinja;
- ningún fenómeno heredará el símbolo de otro por una rama por defecto;
- la información esencial será texto real copiable y accesible;
- color y tachado serán ayudas redundantes, no la única señal;
- las etiquetas distinguirán cluster interno y combinación entre palabras;
- las muestras deberán tener contraste suficiente en tema claro y oscuro.

## 9. Aplicación HTML unificada

### 9.1 Plantillas

Estructura objetivo:

```text
src/templates/
├── base.html.j2       # único doctype, html, head y body
├── app.html.j2        # shell y navegación Guía / Práctica
├── guia.html.j2       # fragmento, nunca documento completo
└── practica.html.j2   # fragmento, nunca documento completo
```

`guia.html.j2` y `practica.html.j2` no podrán emitir:

- `<!doctype>`;
- `<html>`, `<head>` o `<body>`;
- CSS, JavaScript o fuentes duplicadas.

### 9.2 Navegación

Habrá tres grupos independientes:

1. navegación principal: Guía / Práctica;
2. pestañas internas de la Guía;
3. pestañas internas de Práctica.

Todos los IDs tendrán prefijos globalmente únicos. Un hash profundo activará los dos niveles:

```text
#guide/phonics
#guide/entonacion
#practice/daily-life
#practice/dialogue
```

Al abrir `#practice/dialogue`, la aplicación debe:

1. activar la vista Práctica;
2. activar Dialogue;
3. actualizar `aria-selected`, `tabindex` y `hidden` correctamente;
4. conservar navegación con flechas, Home y End dentro del grupo activo.

### 9.3 Build y transición

`tools/build.py` renderizará en memoria un solo documento y lo escribirá de forma atómica:

```text
dist/ipa.html
```

Durante el desarrollo:

1. mantener los dos HTML actuales como referencias;
2. generar también `ipa.html` sin borrar las referencias;
3. comparar contenido e interacciones;
4. aceptar la salida integrada;
5. dejar de generar `guia.html` y `practica.html`;
6. retirar esos dos artefactos de `dist/`;
7. actualizar README, CHANGELOG y comandos visibles.

## 10. Validación y auditoría automática

Se añadirá `tools/audit_phonetics.py` para producir una tabla por lectura y fenómeno.

Debe contar por separado:

- marcas de ortografía;
- marcas de IPA;
- fenómenos de límite;
- focos declarados;
- lecturas que contienen cada fenómeno.

Validaciones nuevas:

1. toda clave usada existe en el registro;
2. la clave permite el alcance donde se usa;
3. todo `focus` existe, incluido `combination`, `cluster` y `glottalization` si se incorporan;
4. un foco declarado sin ejemplos produce error o advertencia estricta;
5. un fenómeno relevante presente pero no declarado en `focus` produce advertencia revisable;
6. las muestras de leyenda existen y no están vacías;
7. glotalización contiene `ʔ` explícito en la fuente;
8. elisión marca un segmento de referencia y la realización no lo conserva accidentalmente;
9. combinación de límite tiene tokens válidos a ambos lados;
10. IDs y relaciones ARIA son únicos en el HTML integrado;
11. el HTML final no contiene recursos externos ni enlaces a los HTML retirados;
12. un build con error no reemplaza `dist/ipa.html`.

La salida de auditoría esperada será similar a:

```text
Fenómeno       Daily  Science  Travel  Story  Dialogue  Total  Lecturas
flap               2        0       2      2         4     10         4
elision             3        0       2      1         0      6         3
...
```

El conteo no sustituye la revisión fonética: solo detecta ausencia, concentración y regresiones.

## 11. Pruebas necesarias

### Parser y modelo

- límite `~` existente;
- límite anotado `~[combination]`;
- límite anotado `~[assimilation]`;
- múltiples fenómenos compatibles en un límite;
- fenómeno de segmento usado erróneamente en un límite;
- fenómeno de límite usado erróneamente en un segmento;
- límite sin token izquierdo o derecho;
- ubicación exacta del diagnóstico.

### Renderizado fonético

- elisión con texto real y significado accesible;
- yod omitida representada como `/j/` omitida;
- sustitución `[ʔ]` y refuerzo `[ʔt]` sin símbolos generados por el renderizador;
- combinación de límite distinta de linking;
- leyenda generada enteramente desde el registro;
- ninguna muestra de leyenda compartida por fallback accidental.

### Auditoría de contenido

- conteos por lectura y fenómeno;
- foco sin ejemplo;
- cobertura mínima;
- diferencias fonéticas permitidas solo por `audit/approved_changes.yml`;
- las 331 palabras originales siguen presentes salvo cambios aprobados de realización o marcado.

### HTML integrado

- exactamente un doctype, `html`, `head` y `body`;
- exactamente una copia de CSS, JavaScript y fuentes;
- IDs globalmente únicos;
- todos los `aria-controls` y `aria-labelledby` válidos;
- una pestaña activa por grupo;
- hashes profundos de guía y práctica;
- controles IPA/estrés limitados a Práctica;
- apertura `file://` sin solicitudes de red;
- temas claro y oscuro;
- vista móvil y escritorio;
- build determinista y atómico.

## 12. Estado de implementación

| Fase | Estado | Resultado |
|---|---|---|
| A — Auditoría y decisiones | Completa | Línea base en `audit/current_coverage.yml`; variantes aprobadas y propuestas trazadas en `audit/approved_changes.yml`. |
| B — Modelo semántico | Completa | `Boundary`, alcances validados, combinación en límite, cluster independiente y dos subtipos glotales. |
| C — Leyenda explícita | Completa | Muestras y explicaciones en `schema/phenomena.yml`; el renderizador no inserta símbolos IPA. |
| D — Marcas ya realizadas | Completa | Cuatro elisiones de `/h/` en *her* marcadas sin cambiar su IPA. |
| E — Variantes seleccionadas | Completa | Cambios aprobados escritos en IPA; *and* con elisión de `/d/` y *that practicing* siguen `proposed`. |
| F — Aplicación unificada | Completa | `dist/ipa.html` es la única salida; referencias separadas retiradas después de la prueba de paridad. |
| G — Validación y cierre | En verificación final | Pruebas, build estricto, `--check`, auditoría y empaquetado IA ejecutables; la revisión visual manual requiere un navegador conectado. |

La verificación de JavaScript con teclado, tema y rutas profundas se hizo en un entorno de prueba; en esta sesión no había navegador de escritorio conectado para revisar visualmente `file://`.

## 13. Criterios de aceptación

### Producto

- [x] `dist/ipa.html` es el único HTML de producto.
- [x] Guía y Práctica están completas dentro del mismo archivo.
- [x] El archivo no depende de red ni de recursos externos y está preparado para `file://`.
- [x] CSS y JavaScript están incluidos una vez; cada fuente WOFF2 se incrusta una vez.
- [x] Las salidas separadas ya no se generan.

### Fonética

- [x] La leyenda no muestra `tʃ` para elisión.
- [x] Yod-dropping muestra la ausencia de `/j/`.
- [x] Sustitución glotal y refuerzo glotal son distinguibles.
- [x] Ningún `ʔ` esencial es añadido por CSS o por una heurística del renderizador.
- [x] `combination` está modelado como fenómeno de límite.
- [x] Cluster interno y combinación entre palabras no se confunden.
- [x] Las cuatro elisiones de `/h/` ya realizadas están auditadas.
- [x] Toda variante aplicada está aprobada y documentada; las demás constan como propuestas.
- [x] Cada elemento de Consonantes y procesos tiene ejemplos reales y objetivos de cobertura automatizados.

### Calidad y accesibilidad

- [x] El parser informa archivo, línea y columna para la sintaxis nueva.
- [x] Los focos y alcances se validan contra el registro.
- [x] La auditoría automática detecta pérdida y concentración de fenómenos.
- [x] IDs y relaciones ARIA son válidos en todo el documento.
- [x] Navegación principal e interna funcionan con teclado y hash profundo.
- [x] Color, tachado y subrayado no son la única señal de significado.
- [x] `python -m pytest` pasa.
- [x] `python3 -m tools.build --strict` pasa.
- [x] `python3 -m tools.build --check` pasa.
- [x] Dos builds consecutivos producen el mismo hash.

Pendiente de revisión ajena a la compilación: una comprobación visual interactiva en navegador real y revisión externa del paquete generado.

## 14. Principios no negociables

1. No corregir fonética de forma silenciosa.
2. No marcar una posibilidad como si fuera una realización efectivamente transcrita.
3. No cambiar pronunciaciones solo para mejorar un contador.
4. Mantener una sola fuente editable para cada contenido.
5. Representar información esencial como texto o datos explícitos, nunca solo con CSS.
6. Modelar fenómenos en su alcance real: segmento, límite o frase.
7. Mantener la solución sencilla, offline y sin framework de JavaScript.
8. No editar manualmente archivos de `dist/`.
9. No retirar las referencias actuales hasta demostrar paridad del HTML integrado.
10. Conservar trazabilidad de todo cambio respecto de la migración original.

## 15. Flujo final esperado

```text
EDITAR
  content/guide/*.md
  content/readings/*.phon.md
  schema/phenomena.yml
  audit/approved_changes.yml
             │
             ▼
VALIDAR Y AUDITAR
  python -m pytest
  python3 -m tools.audit_phonetics --strict
             │
             ▼
COMPILAR
  python3 -m tools.build --strict
             │
             ▼
PUBLICAR O COPIAR
  dist/ipa.html
```

La implementación estará terminada cuando la leyenda describa fielmente lo que se practica, cada
realización fonética sea explícita y trazable, y Guía y Práctica se distribuyan juntas en un único
archivo autónomo.
