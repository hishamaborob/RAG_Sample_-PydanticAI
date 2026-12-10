COMPOSE := docker compose -f docker-compose.yml
PYTHON ?= ../.venv/bin/python

.PHONY: up down logs bootstrap-db verify

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

bootstrap-db:
	DYNAMODB_ENDPOINT_URL=http://localhost:8000 $(PYTHON) ../scripts/bootstrap_dynamodb.py

verify:
	$(COMPOSE) config --quiet
	$(PYTHON) -m compileall -q ../packages ../scripts
