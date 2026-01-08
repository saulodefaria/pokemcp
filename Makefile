.PHONY: help venv install run python-path docker-build docker-run

PYTHON_BIN ?= python3
VENV ?= .venv
PYTHON ?= $(VENV)/bin/python
PIP ?= $(PYTHON) -m pip

IMAGE ?= pokeapi-mcp:local
CACHE_DIR ?= $(HOME)/.cache/pokeapi-mcp

help:
	@echo "pokeapi-mcp"
	@echo ""
	@echo "Targets:"
	@echo "  install       Create venv and install (editable)"
	@echo "  run           Run the MCP server locally over stdio"
	@echo "  python-path   Print absolute path to .venv python (for mcp.json)"
	@echo "  docker-build  Build Docker image ($(IMAGE))"
	@echo "  docker-run    Run MCP server in Docker over stdio (mounts cache)"
	@echo ""
	@echo "Variables:"
	@echo "  PYTHON_BIN=<python3.11>  VENV=.venv  IMAGE=$(IMAGE)  CACHE_DIR=$(CACHE_DIR)"

venv:
	$(PYTHON_BIN) -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -e .

run:
	$(PYTHON) -m pokeapi_mcp

python-path:
	@echo "$(abspath $(PYTHON))"

docker-build:
	docker build -t $(IMAGE) .

docker-run:
	mkdir -p "$(CACHE_DIR)"
	docker run --rm -i \
		-e POKEAPI_CACHE_DIR=/cache \
		-v "$(CACHE_DIR)":/cache \
		$(IMAGE)

