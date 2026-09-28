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

La sintaxis de lectura está especificada en `arquitectura_sistema_practica_fonetica.md`. Cada palabra usa `ORTOGRAFÍA{IPA}`; los fenómenos de límite se anotan, por ejemplo, `~[combination]` o `~[assimilation]`. Las marcas, el linking, la entonación, las pausas y los diálogos se validan durante el build.

`make audit` resume marcas por alcance y cobertura por lectura. El recuento sirve para detectar huecos, no sustituye una revisión fonética. Las variantes de pronunciación nuevas se documentan y requieren aprobación antes de incorporarse.

## Offline y tipografías

CSS, JavaScript, contenido y subsets WOFF2 se incrustan durante la generación. Las licencias SIL Open Font License están en `src/fonts/`. No se requieren Google Fonts, `fetch()` ni servidor local.

## Preparar un paquete para pedir opiniones a una IA

```bash
make ai-review
```

Esto genera `revision_ia.md`, un solo archivo Markdown con la arquitectura, el contenido actual, las herramientas y una solicitud de revisión sugerida. El perfil resumido **no incluye `tests/` ni `legacy/`**, y omite HTML generado y fuentes binarias. Puedes subir `revision_ia.md` a la IA que prefieras.

Para incluir también las pruebas y, si existe, `legacy/`:

```bash
make ai-review-full
```

Puedes elegir otra ruta de salida con `make ai-review AI_REVIEW_FILE=/ruta/archivo.md`. El paquete se genera localmente y se ignora en Git para no publicar una copia redundante del proyecto.

## Migración

Los documentos previos no se distribuyen como producto. Si se dispone de una copia local en `legacy/`, los scripts `tools/migrate_legacy.py` y `tools/migrate_guide.py` son utilidades puntuales para repetir la extracción; no forman parte del build normal.

El estado, los hashes originales y las discrepancias de contenido detectadas están en `MIGRATION_NOTES.md`.
