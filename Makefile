.DEFAULT_GOAL := help

PYTHON ?= python3
AI_REVIEW_FILE ?= revision_ia.md

.PHONY: help ai-review ai-review-full audit

help:
	@echo "Objetivos disponibles:"
	@echo "  make ai-review       Genera un resumen compacto para pedir revisión a una IA"
	@echo "  make ai-review-full  Incluye también las pruebas y legacy/ si está disponible"
	@echo "  make audit           Resume fenómenos y focos de las cinco lecturas"
	@echo "  AI_REVIEW_FILE=...   Cambia la ruta del archivo generado"

ai-review:
	$(PYTHON) tools/export_ai_review.py --profile compact --output "$(AI_REVIEW_FILE)"

ai-review-full:
	$(PYTHON) tools/export_ai_review.py --profile full --output "$(AI_REVIEW_FILE)"

audit:
	$(PYTHON) -m tools.audit_phonetics --strict
