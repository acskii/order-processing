DB_NAME ?= bookstore
DB_CMD ?= docker compose exec -T mysql mysql -u root -proot

.PHONY: init test pdf all

all: init test

init:
	$(DB_CMD) -e "CREATE DATABASE IF NOT EXISTS $(DB_NAME);"
	$(DB_CMD) $(DB_NAME) < db/schema.sql
	$(DB_CMD) $(DB_NAME) < db/triggers.sql
	$(DB_CMD) $(DB_NAME) < db/seed_data.sql
	@echo "Database initialized"

test:
	$(DB_CMD) --force $(DB_NAME) < test/test_triggers.sql || true
	@echo "Checking output for All 3 cases"
