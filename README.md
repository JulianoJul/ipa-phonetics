# IPA — Fonética del inglés americano

Herramientas para generar una guía de pronunciación y lecturas fonéticas offline. El proyecto produce dos HTML autónomos que se pueden abrir directamente con `file://`:

- `dist/guia.html`
- `dist/practica.html`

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
```

El build valida todas las fuentes antes de escribir resultados. Si encuentra errores, conserva intactos los HTML anteriores de `dist/`.

## Editar contenido

- Guía: `content/guide/*.md`
- Lecturas: `content/readings/*.phon.md`
- Fenómenos y clases disponibles: `schema/phenomena.yml`
- Plantillas, estilos y JavaScript: `src/`

Los archivos de `dist/` son generados. No se editan a mano.

La sintaxis de lectura está especificada en `arquitectura_sistema_practica_fonetica.md`. Cada palabra usa `ORTOGRAFÍA{IPA}`; las marcas, el linking, la entonación, las pausas y los diálogos se validan durante el build.

## Offline y tipografías

CSS, JavaScript, contenido y subsets WOFF2 se incrustan durante la generación. Las licencias SIL Open Font License están en `src/fonts/`. No se requieren Google Fonts, `fetch()` ni servidor local.

## Migración

Los documentos previos están conservados en `legacy/`. Los scripts `tools/migrate_legacy.py` y `tools/migrate_guide.py` son utilidades puntuales para repetir la extracción desde los originales; no forman parte del build normal.

El estado, los hashes originales y las discrepancias de contenido detectadas están en `MIGRATION_NOTES.md`.
