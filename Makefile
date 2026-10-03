.DEFAULT_GOAL := help

PYTHON ?= python3
AI_REVIEW_FILE ?= revision_ia.md
AI_CONTENT_REVIEW_FILE ?= revision_contenido_ia.md
AI_CODE_REVIEW_FILE ?= revision_codigo_ia.md

.PHONY: help ai-review-all ai-review-content ai-review-code audit audit-boundaries

help:
	@echo "Objetivos disponibles:"
	@echo "  make ai-review-all     Empaqueta el proyecto completo para revisión por una IA"
	@echo "  make ai-review-content Empaqueta solo guía, prácticas y guía de leyendas"
	@echo "  make ai-review-code    Empaqueta código, pruebas y esquema técnico, sin contenido editorial"
	@echo "  make audit           Resume fenómenos y focos de las cinco lecturas"
	@echo "  make audit-boundaries Inventaría todos los límites en audit/boundaries.md"
	@echo "  AI_REVIEW_FILE=...         Cambia la ruta del paquete completo"
	@echo "  AI_CONTENT_REVIEW_FILE=... Cambia la ruta del paquete de contenido"
	@echo "  AI_CODE_REVIEW_FILE=...    Cambia la ruta del paquete de código"

ai-review-all:
	$(PYTHON) tools/export_ai_review.py --profile full --output "$(AI_REVIEW_FILE)"

ai-review-content:
	$(PYTHON) tools/export_ai_review.py --profile content --output "$(AI_CONTENT_REVIEW_FILE)"

ai-review-code:
	$(PYTHON) tools/export_ai_review.py --profile code --output "$(AI_CODE_REVIEW_FILE)"

audit:
	$(PYTHON) -m tools.audit_phonetics --strict

audit-boundaries:
	$(PYTHON) -m tools.audit_phonetics --strict --boundaries --output audit/boundaries.md
