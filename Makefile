.PHONY: install dev lint format test db seed run docker-run clean

install:        ## Install runtime dependencies
	pip install -r requirements.txt

dev: install    ## Install runtime + developer tools
	pip install pytest ruff

lint:           ## Check code style
	ruff check .

format:         ## Auto-fix style issues
	ruff check . --fix

test:           ## Run the offline test suite
	pytest -q

db:             ## Start PostgreSQL in Docker
	docker compose up -d db

seed:           ## Create tables and load the sample CSVs
	python feed_db.py

run:            ## Start the interactive assistant
	python main.py

docker-run:     ## Run the assistant inside Docker
	docker compose run --rm app

clean:          ## Remove caches and generated files
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache *_graph.png
