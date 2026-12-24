.PHONY: install test run seed lint
install:
	python -m pip install -e '.[dev]'
test:
	pytest --cov=sentinelmesh --cov-report=term-missing
run:
	uvicorn sentinelmesh.api.main:app --reload
seed:
	python scripts/seed_demo.py
lint:
	ruff check .
