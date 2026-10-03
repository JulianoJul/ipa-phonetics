# IPA — Fonética del inglés americano

Herramientas para generar una guía de pronunciación y lecturas fonéticas offline. El proyecto produce un único HTML autónomo que se puede abrir directamente con `file://`:

- `dist/ipa.html` (Guía y Práctica en una sola aplicación)

## Requisitos

- Python 3.11 o superior.
- Dependencias del proyecto instaladas en un entorno virtual.

## Preparar el entorno

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Validar, compilar y probar

```bash
python -m pytest
python3 -m tools.build --strict
python3 -m tools.build --check
make audit
```

El build valida todas las fuentes antes de escribir resultados. Si encuentra errores, conserva intactos los HTML anteriores de `dist/`.

## Editar contenido

- Guía: `content/guide/*.md`
- Lecturas: `content/readings/*.phon.md`
- Fenómenos y clases disponibles: `schema/phenomena.yml`
- Variantes fonéticas aprobadas: `audit/approved_changes.yml`
- Plantillas, estilos y JavaScript: `src/`

Los archivos de `dist/` son generados. No se editan a mano.

### Formato de las lecturas

Cada archivo `.phon.md` comienza con metadatos YAML entre `---`; los campos obligatorios y sus valores están definidos en `schema/reading.schema.json`. El contenido se organiza en bloques `::: block ... :::` y frases introducidas por `@phrase`:

```text
::: block
@phrase tone=fall pauseBefore=short
walked{wɔːkt}~[combination]down{daʊn}.
:::
```

- Cada palabra se escribe `ORTOGRAFÍA{IPA}`. La puntuación va después de `}`.
- El IPA de cada token es su fragmento de la realización conectada, no una entrada de diccionario. En `sleep{sliːpː}~[gemination]plays{leɪz}`, [pː] es compartida y se escribe una sola vez a la izquierda; los glides de intrusión también se asignan a la izquierda. Los espacios entre fragmentos no representan pausas.
- Una marca dentro de la palabra usa `[marca:texto]`; se pueden combinar marcas con `+`. Por ejemplo, `[elision:h]er{[weak-form:ər]}` marca la /h/ omitida en la ortografía y la forma débil en el IPA.
- `~` une palabras contiguas y señala linking. Puede llevar una marca de límite, como `~[combination]` o `~[assimilation]`; una marca de límite no lleva `:texto`.
- `~[intrusion]` requiere [j] o [w] escrito al final del IPA de la palabra izquierda y una vocal inicial a la derecha. `~[gemination]` requiere consonantes idénticas y [Cː] escrito una sola vez en el IPA unido; la consonante de la palabra derecha se integra en esa articulación y no se repite en su columna IPA. `[unreleased-stop:t̚]` señala un cierre que se conserva sin liberación; nunca equivale a `[elision:t]`.
- `@phrase` admite `tone` (`none`, `fall`, `rise`, `fall-rise`, `level` o `high-rise`), `pauseBefore` (`none`, `short` o `medium`) y `toneTarget` (`last` o el índice de una palabra, desde 1). En bloques de diálogo se indica el hablante: `::: block speaker="Nombre"`.
- Los nombres de marcas y el alcance donde se permiten se definen en `schema/phenomena.yml`; el build valida la sintaxis y los datos.

`make audit` resume marcas por alcance y cobertura por lectura. El recuento sirve para detectar huecos, no sustituye una revisión fonética. Las variantes de pronunciación nuevas se documentan y requieren aprobación antes de incorporarse.

`make audit-boundaries` revisa **todos** los pares de palabras contiguas de las cinco lecturas y genera `audit/boundaries.md`, incluidas las transiciones de frase y bloque. Clasifica los bordes del IPA seleccionado y enumera las marcas sin añadirlas automáticamente. `combination` y las demás marcas son ejemplos didácticos seleccionados; `focus` solo recoge objetivos pedagógicos. La geminación exige [Cː] explícita sin duplicar C en el token siguiente; su origen se revisa fonéticamente, no comparando letras. En `audit/approved_changes.yml`, `supersededBy` enlaza una variante anterior con la selección aprobada posterior sin borrar el historial.

En **Práctica → Ajustes de lectura** están juntos los controles para mostrar IPA, marcar el acento, ampliar el IPA y elegir entre la vista interlineal (palabra e IPA juntos) o toda la lectura ortográfica seguida de toda la transcripción IPA. Las preferencias se guardan localmente. Al pasar el ratón, enfocar o tocar una palabra en cualquier vista, aparece una ficha offline con su transcripción y las marcas explícitas aplicadas (o la indicación de que no hay marcas); se cierra con Escape o al tocar fuera.

La selección de lectura aparece primero; la simbología y los objetivos detallados se despliegan cuando se necesitan. El IPA parte de 16 px con la configuración normal del navegador, también en móvil, y admite ampliación hasta el 200%. Las tablas de la guía tienen desplazamiento horizontal propio y acceso por teclado. Los controles siguen funcionando cuando el navegador bloquea el almacenamiento, aunque entonces las preferencias no se conservan al recargar.

## Offline y tipografías

CSS, JavaScript, contenido y subsets WOFF2 se incrustan durante la generación. Las licencias SIL Open Font License están en `src/fonts/`. No se requieren Google Fonts, `fetch()` ni servidor local.

## Preparar paquetes para revisión por IA

### Proyecto completo: código y contenido

```bash
make ai-review-all
```

Genera `revision_ia.md` con código, contenido, configuración, pruebas y documentación; añade `legacy/` si está disponible. Excluye los binarios y el HTML generado.

### Solo contenido editorial

```bash
make ai-review-content
```

Genera `revision_contenido_ia.md` con las cinco secciones de la Guía, las cinco prácticas y `content/legend_guide.md`. Puedes cambiar la ruta con `AI_CONTENT_REVIEW_FILE=/ruta/archivo.md`. Este paquete está pensado para revisar corrección, coherencia y correspondencia entre las lecturas y las leyendas.

### Solo código y configuración técnica

```bash
make ai-review-code
```

Genera `revision_codigo_ia.md` con `src/`, `tools/`, `tests/`, `schema/`, `Makefile` y `pyproject.toml`. Excluye la guía editorial, las prácticas, los manifiestos de auditoría y el producto compilado.

Los tres paquetes se ignoran en Git. Puedes cambiar sus rutas con `AI_REVIEW_FILE`, `AI_CONTENT_REVIEW_FILE` y `AI_CODE_REVIEW_FILE`, respectivamente.

## Diseño de interfaz con Impeccable (OpenCode)

Impeccable está instalado solo para este proyecto en `.opencode/`, sin hooks automáticos. Abre OpenCode desde esta carpeta y usa estos comandos en el chat, no en Bash:

```text
/impeccable init
/impeccable audit src/
/impeccable critique la interfaz de la guía y la práctica
/impeccable polish la interfaz, conservando el contenido fonético y el funcionamiento offline
```

`init` prepara el contexto del producto; `audit` y `critique` revisan sin aplicar cambios. Para mejoras, trabaja sobre `src/` y regenera el HTML con el build habitual. No edites `dist/` a mano ni cambies las transcripciones IPA como parte de un ajuste visual.

La instalación usa el CLI oficial (`npx impeccable install --providers=opencode --scope=project --no-hooks`). El ejecutable local de Impeccable se ignora en Git; la skill y sus referencias se pueden versionar. No se han modificado las dependencias de Python ni la interfaz durante la configuración.

## Migración

Los documentos previos no se distribuyen como producto. Si se dispone de una copia local en `legacy/`, los scripts `tools/migrate_legacy.py` y `tools/migrate_guide.py` son utilidades puntuales para repetir la extracción; no forman parte del build normal.

El estado, los hashes originales y las discrepancias de contenido detectadas están en **Registro de migración**, en `CHANGELOG.md`.
