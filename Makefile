.PHONY: help install dev dev-backend dev-frontend test test-backend test-frontend build clean

PY := backend/.venv/bin/python
PYTEST := backend/.venv/bin/pytest

help:
	@echo "Lineup Lab targets:"
	@echo "  make install         — set up backend venv + frontend node_modules"
	@echo "  make dev             — run backend on :8000 and frontend on :5173"
	@echo "  make test            — run backend pytest and frontend vitest"
	@echo "  make test-backend    — backend tests only"
	@echo "  make test-frontend   — frontend tests only"
	@echo "  make build           — production build of the frontend"
	@echo "  make clean           — remove build artifacts and caches"

install:
	cd backend && python3 -m venv .venv && .venv/bin/pip install --upgrade pip && .venv/bin/pip install -e ".[dev]"
	cd frontend && npm install

dev:
	@echo "Starting backend on :8000 and frontend on :5173..."
	@$(MAKE) -j 2 dev-backend dev-frontend

dev-backend:
	cd backend && .venv/bin/uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

test: test-backend test-frontend

test-backend:
	cd backend && .venv/bin/pytest

test-frontend:
	cd frontend && npm test

build:
	cd frontend && npm run build

clean:
	rm -rf backend/.venv backend/*.egg-info backend/.pytest_cache
	rm -rf frontend/node_modules frontend/dist
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
