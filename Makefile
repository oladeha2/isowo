start:
	docker-compose up

stop:
	docker-compose down

clean:
	docker-compose down -v

rebuild:
	docker-compose up --build

lint:
	uv run ruff check --fix

test:
	uv run pytest tests/unit -m unit -v

test-unit:
	uv run pytest tests/unit -m unit -v

test-integration:
	docker-compose up -d
	uv run pytest tests/integration -m integration -v
