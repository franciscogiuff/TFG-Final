.PHONY: up down seed logs build-json extend-json reset

## Start all services
up:
	cp -n .env.example .env || true
	docker compose up --build -d

## Stop all services
down:
	docker compose down

## Regenera JSON (build completo) y re-ejecuta el contenedor de seed
seed:
	docker compose run --rm seed

## Ensamblar solo synthetic_data.json en local (sin Docker)
build-json:
	python3 data/build_synthetic_data.py

## Deprecado: usar build_json o el servicio seed
extend-json: build-json
	@echo "Usa 'make build-json' o 'make up' (el contenedor seed ya aplica capas completas)."

## View backend logs
logs:
	docker compose logs -f backend

## Full reset: stop, delete volumes, restart; el up arranca el seed con las BDs
reset:
	docker compose down -v
	$(MAKE) up
