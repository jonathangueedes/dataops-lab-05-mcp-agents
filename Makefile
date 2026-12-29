SHELL := /bin/bash
.DEFAULT_GOAL := help
.RECIPEPREFIX := >

.PHONY: help venv up console test lint clean

help: ## Show this help
> @grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

venv: .venv/.installed

.venv/.installed: requirements.txt
> python3 -m venv .venv
> .venv/bin/pip install --quiet --upgrade pip
> .venv/bin/pip install --quiet -r requirements.txt
> @touch .venv/.installed

up: venv ## No services required for offline tests; use 'make console' for the local Governance UI
> @echo "MCP lab runs in-process. Use 'make test' or 'make console' (http://127.0.0.1:8090)."

console: venv ## Start the local MCP Governance & Audit Console on http://127.0.0.1:8090
> .venv/bin/python -m gateway.console

test: venv ## Run gateway tests and agent evaluations
> .venv/bin/pytest -q tests evals

lint: venv ## Validate Python syntax
> .venv/bin/python -m compileall -q servers gateway agents tests evals
> echo "lint OK"

clean:
> rm -rf .venv .runtime
