.PHONY: build run test docker-up docker-down
build:
	docker build -t sis-bsitproj:latest .
run:
	python -m api.src.api.app
test:
	pytest -q
docker-up:
	docker-compose up --build -d
docker-down:
	docker-compose down
