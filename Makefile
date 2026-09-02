.PHONY: help build up down restart logs migrate makemigrations createsuperuser seed test shell clean lint

help:
	@echo "Available commands:"
	@echo "  build            - Build docker images"
	@echo "  up               - Start docker containers"
	@echo "  down             - Stop docker containers"
	@echo "  restart          - Restart docker containers"
	@echo "  logs             - Show docker logs"
	@echo "  migrate          - Run Django migrations"
	@echo "  makemigrations   - Make Django migrations"
	@echo "  createsuperuser  - Create a superuser"
	@echo "  seed             - Seed demo data"
	@echo "  test             - Run tests"
	@echo "  shell            - Open Django shell"
	@echo "  clean            - Remove compiled python files"
	@echo "  lint             - Run linting"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

migrate:
	docker-compose exec django python manage.py migrate

makemigrations:
	docker-compose exec django python manage.py makemigrations

createsuperuser:
	docker-compose exec django python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin@example.com', 'admin', 'password')"

seed:
	docker-compose exec django python manage.py seed_demo_data

test:
	docker-compose exec django pytest

shell:
	docker-compose exec django python manage.py shell

clean:
	find . -name "*.pyc" -exec rm -f {} \;
	find . -name "__pycache__" -exec rm -rf {} \;

lint:
	flake8 .
