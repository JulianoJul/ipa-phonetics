# Changelog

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
