.PHONY: install lint format test clean run

install:
	pip install -r app/requirements.txt

lint:
	flake8 app --config=setup.cfg
	mypy app --config-file=mypy.ini

format:
	black app --line-length=100 --check
	isort app --check-only

test:
	pytest

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} +

run:
	python app/main.py
