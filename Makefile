.PHONY: help install test lint format example replicate clean

help:
	@echo "Targets:"
	@echo "  install     pip install -e '.[dev]'"
	@echo "  test        pytest -q"
	@echo "  lint        ruff check fcdam tests"
	@echo "  format      black fcdam tests"
	@echo "  example     python examples/basic_usage.py"
	@echo "  replicate   python examples/replicate_paper.py"
	@echo "  clean       remove build artifacts and caches"

install:
	pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check fcdam tests

format:
	black fcdam tests

example:
	python examples/basic_usage.py

replicate:
	python examples/replicate_paper.py

clean:
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache .coverage htmlcov
	find . -name '__pycache__' -type d -exec rm -rf {} +
