.PHONY: install start stop test lint format seed clean backup restore docker-build docker-up docker-down

# Installation
install:
	./install.sh

# Start services
start:
	./start.sh

# Stop services
stop:
	-pkill -f "uvicorn main:app"
	-pkill -f "python -m http.server 3000"
	-pkill -f "mongod"

# Testing
test:
	python test_api.py

# Linting
lint:
	flake8 backend/ --count --select=E9,F63,F7,F82 --show-source --statistics

# Formatting
format:
	black backend/

# Database seeding
seed:
	python seed_db.py

# Cleanup
clean:
	rm -rf __pycache__
	rm -rf backend/__pycache__
	rm -rf .pytest_cache
	rm -rf uploads/*
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

# Backup
backup:
	./backup.sh

# Restore
restore:
	./restore.sh $(ARGS)

# Docker
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

# Help
help:
	@echo "Available commands:"
	@echo "  make install      - Install dependencies"
	@echo "  make start        - Start all services"
	@echo "  make stop         - Stop all services"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linter"
	@echo "  make format       - Format code"
	@echo "  make seed         - Seed database"
	@echo "  make clean        - Clean temporary files"
	@echo "  make backup       - Backup database"
	@echo "  make restore      - Restore database"
	@echo "  make docker-build - Build Docker images"
	@echo "  make docker-up    - Start Docker containers"
	@echo "  make docker-down  - Stop Docker containers"
