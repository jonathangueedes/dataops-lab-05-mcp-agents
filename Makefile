SHELL := /bin/bash
.DEFAULT_GOAL := help
.RECIPEPREFIX := >

.PHONY: help venv up test lint clean

help: ## Show this help
> @grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

venv: .venv/.installed

.venv/.installed: requirements.txt
> python3 -m venv .venv
> .venv/bin/pip install --quiet --upgrade pip
> .venv/bin/pip install --quiet -r requirements.txt
> @touch .venv/.installed

up: venv ## No services: the MCP lab runs in-process
> @echo "MCP lab runs in-process. Use 'make test'."

test: venv ## Run gateway tests and agent evaluations
> .venv/bin/pytest -q tests evals

lint: venv ## Validate Python syntax
> .venv/bin/python -m compileall -q servers gateway agents tests evals
> echo "lint OK"

clean:
> rm -rf .venv .runtime
