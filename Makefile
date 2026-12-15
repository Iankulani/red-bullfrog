# =====================
# RED-BULLFROG v1.0.0 - Makefile
# =====================
.PHONY: help install install-dev venv deps deps-check run clean test lint \
        format security build docker-build docker-run docker-stop \
        docker-logs docker-push docker-clean docs config dirs \
        all check-venv check-env

# ---------- CONFIG ----------
SHELL := /bin/bash
PYTHON := python3
VENV := venv
VENV_BIN := $(VENV)/bin
ifeq ($(OS),Windows_NT)
    VENV_BIN := $(VENV)/Scripts
    PYTHON := python
endif

PYTHON_BIN := $(VENV_BIN)/python
PIP := $(VENV_BIN)/pip
PYTEST := $(VENV_BIN)/pytest

APP := red_bullfrog.py
REQUIREMENTS := requirements.txt
DOCKER_IMAGE := red-bullfrog
DOCKER_TAG := latest
DOCKER_CONTAINER := red-bullfrog-app

# ---------- HELP ----------
help:
	@echo ""
	@echo "🐸 RED-BULLFROG v1.0.0 - Makefile Targets"
	@echo "============================================"
	@echo ""
	@echo "  Installation:"
	@echo "    make install          - Full install (venv + deps + config)"
	@echo "    make install-dev      - Install with dev dependencies"
	@echo "    make venv             - Create virtual environment"
	@echo "    make deps             - Install Python dependencies"
	@echo "    make deps-check       - Verify installed dependencies"
	@echo ""
	@echo "  Running:"
	@echo "    make run              - Run RED-BULLFROG"
	@echo "    make run-web          - Run web interface only"
	@echo ""
	@echo "  Development:"
	@echo "    make test             - Run tests"
	@echo "    make lint             - Run linters"
	@echo "    make format           - Format code"
	@echo "    make security         - Run security checks"
	@echo ""
	@echo "  Docker:"
	@echo "    make docker-build     - Build Docker image"
	@echo "    make docker-run       - Run in Docker"
	@echo "    make docker-stop      - Stop Docker container"
	@echo "    make docker-logs      - View Docker logs"
	@echo "    make docker-clean     - Remove Docker artifacts"
	@echo ""
	@echo "  Maintenance:"
	@echo "    make clean            - Clean temporary files"
	@echo "    make config           - Show configuration"
	@echo "    make dirs             - Create directories"
	@echo ""

# ---------- INSTALLATION ----------
all: install

install: check-env venv deps deps-check dirs config
	@echo ""
	@echo "✅ RED-BULLFROG installation complete!"
	@echo ""
	@echo "Run with: make run"
	@echo ""

install-dev: install
	@echo "📦 Installing dev dependencies..."
	@$(PIP) install pytest pytest-cov flake8 black bandit safety
	@echo "✅ Dev dependencies installed"

check-env:
	@echo "🔍 Checking environment..."
	@$(PYTHON) --version
	@echo "✅ Environment OK"

venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "📦 Creating virtual environment..."; \
		$(PYTHON) -m venv $(VENV); \
		$(PIP) install --upgrade pip setuptools wheel; \
		echo "✅ Virtual environment created"; \
	else \
		echo "ℹ️  Virtual environment already exists"; \
	fi

check-venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "❌ Virtual environment not found. Run 'make install' first."; \
		exit 1; \
	fi

deps: check-venv
	@echo "📦 Installing Python dependencies..."
	@$(PIP) install -r $(REQUIREMENTS)
	@echo "✅ Dependencies installed"

deps-check: check-venv
	@echo "🔍 Checking dependencies..."
	@$(PYTHON_BIN) requirements-check.py

dirs:
	@echo "📁 Creating directories..."
	@mkdir -p .red_bullfrog red_bullfrog_reports red_bullfrog_temp
	@mkdir -p red_bullfrog_reports/scans red_bullfrog_reports/blocked
	@mkdir -p red_bullfrog_reports/graphics red_bullfrog_reports/static
	@mkdir -p red_bullfrog_reports/templates red_bullfrog_reports/uploads
	@echo "✅ Directories created"

config: dirs
	@if [ ! -f ".red_bullfrog/config.json" ]; then \
		echo "⚙️  Creating default configuration..."; \
		$(PYTHON_BIN) setup.py >/dev/null 2>&1 || true; \
		echo "✅ Configuration created"; \
	else \
		echo "ℹ️  Configuration already exists"; \
	fi

# ---------- RUNNING ----------
run: check-venv
	@echo "🚀 Starting RED-BULLFROG..."
	@$(PYTHON_BIN) $(APP)

run-web: check-venv
	@echo "🌐 Starting web interface..."
	@$(PYTHON_BIN) $(APP) --web

# ---------- TESTING ----------
test: check-venv
	@echo "🧪 Running tests..."
	@if [ -d "tests" ]; then \
		$(PYTEST) tests/ -v --cov=. --cov-report=term; \
	else \
		echo "⚠️  No tests directory found"; \
		$(PYTHON_BIN) -c "import red_bullfrog; print('✅ Module imports OK')"; \
	fi

# ---------- LINTING & FORMATTING ----------
lint: check-venv
	@echo "🔍 Running linters..."
	@$(VENV_BIN)/flake8 --max-line-length=120 --ignore=E501,W503,E203 $(APP) || true
	@echo "✅ Lint complete"

format: check-venv
	@echo "🎨 Formatting code..."
	@$(VENV_BIN)/black --line-length=100 $(APP) || true
	@echo "✅ Format complete"

# ---------- SECURITY ----------
security: check-venv
	@echo "🔒 Running security checks..."
	@$(VENV_BIN)/bandit -r . -f txt || true
	@echo "🔒 Checking dependencies..."
	@$(VENV_BIN)/safety check -r $(REQUIREMENTS) || true
	@echo "✅ Security checks complete"

# ---------- DOCKER ----------
docker-build:
	@echo "🐳 Building Docker image..."
	@docker build -t $(DOCKER_IMAGE):$(DOCKER_TAG) .
	@docker build -t $(DOCKER_IMAGE):latest .
	@echo "✅ Docker image built"

docker-run: docker-build
	@echo "🐳 Running Docker container..."
	@docker run -d \
		--name $(DOCKER_CONTAINER) \
		-p 5000:5000 \
		-v $(PWD)/red_bullfrog_reports:/app/red_bullfrog_reports \
		-v $(PWD)/.red_bullfrog:/app/.red_bullfrog \
		$(DOCKER_IMAGE):$(DOCKER_TAG)
	@echo "✅ Container started"
	@echo "   Web interface: http://localhost:5000"
	@echo "   Logs: make docker-logs"

docker-stop:
	@echo "🛑 Stopping Docker container..."
	@docker stop $(DOCKER_CONTAINER) 2>/dev/null || true
	@docker rm $(DOCKER_CONTAINER) 2>/dev/null || true
	@echo "✅ Container stopped"

docker-logs:
	@docker logs -f $(DOCKER_CONTAINER)

docker-push: docker-build
	@echo "📤 Pushing Docker image..."
	@docker push $(DOCKER_IMAGE):$(DOCKER_TAG)
	@echo "✅ Image pushed"

docker-clean:
	@echo "🧹 Cleaning Docker artifacts..."
	@docker stop $(DOCKER_CONTAINER) 2>/dev/null || true
	@docker rm $(DOCKER_CONTAINER) 2>/dev/null || true
	@docker rmi $(DOCKER_IMAGE):$(DOCKER_TAG) 2>/dev/null || true
	@docker rmi $(DOCKER_IMAGE):latest 2>/dev/null || true
	@echo "✅ Docker artifacts cleaned"

# ---------- CLEANUP ----------
clean:
	@echo "🧹 Cleaning temporary files..."
	@rm -rf red_bullfrog_temp/* 2>/dev/null || true
	@rm -rf __pycache__ 2>/dev/null || true
	@rm -rf *.pyc 2>/dev/null || true
	@rm -rf .pytest_cache 2>/dev/null || true
	@rm -rf .coverage coverage.xml 2>/dev/null || true
	@rm -rf bandit-report.json 2>/dev/null || true
	@echo "✅ Cleanup complete"

clean-all: clean docker-clean
	@echo "🧹 Removing virtual environment..."
	@rm -rf $(VENV) 2>/dev/null || true
	@echo "🧹 Removing generated reports..."
	@rm -rf red_bullfrog_reports/* 2>/dev/null || true
	@echo "✅ Full cleanup complete"
