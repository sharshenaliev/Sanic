build:
	docker compose up -d --build

test:
	docker compose exec app pytest tests -vv

stop:
	docker compose down
