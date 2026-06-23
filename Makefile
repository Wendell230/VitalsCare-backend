.PHONY: help \
	dev-shell dev-migrate dev-makemigrations dev-makemigrations-merge \
	dev-build dev-run dev-test dev-test-unit dev-test-integration \
	dev-bash dev-down dev-logs dev-criar-tenant dev-listar-tenants \
	dev-migrate-tenant dev-createsuperuser \
	prod-shell prod-migrate prod-makemigrations prod-makemigrations-merge \
	prod-build prod-run prod-test prod-test-unit prod-test-integration \
	prod-bash prod-down prod-logs prod-criar-tenant prod-listar-tenants \
	prod-migrate-tenant prod-createsuperuser

YELLOW := \033[1;33m
GREEN  := \033[1;32m
NC     := \033[0m

help:
	@echo "$(YELLOW)VitalsCare Backend — Makefile$(NC)"
	@echo "$(GREEN)Uso:$(NC) make [ambiente]-[comando] [args]"
	@echo ""
	@echo "$(GREEN)Ambientes:$(NC)  dev | prod"
	@echo ""
	@echo "$(GREEN)Comandos disponíveis:$(NC)"
	@echo "  $(YELLOW)shell$(NC)                 - Django shell interativo"
	@echo "  $(YELLOW)migrate$(NC)               - Aplicar migrações"
	@echo "  $(YELLOW)makemigrations$(NC)        - Criar novas migrações"
	@echo "  $(YELLOW)makemigrations-merge$(NC)  - Merge de migrações conflitantes"
	@echo "  $(YELLOW)build$(NC)                 - Build dos containers Docker"
	@echo "  $(YELLOW)run$(NC)                   - Subir a API"
	@echo "  $(YELLOW)test$(NC)                  - Rodar todos os testes"
	@echo "  $(YELLOW)test-unit$(NC)             - Testes unitários (sem banco, rápido)"
	@echo "  $(YELLOW)test-integration$(NC)      - Testes de integração (com banco)"
	@echo "  $(YELLOW)bash$(NC)                  - Bash dentro do container"
	@echo "  $(YELLOW)down$(NC)                  - Parar e remover containers"
	@echo "  $(YELLOW)logs$(NC)                  - Ver logs da API em tempo real"
	@echo "  $(YELLOW)createsuperuser$(NC)       - Criar superusuário Django"
	@echo "  $(YELLOW)criar-tenant$(NC)          - Criar novo tenant (args: schema_name nome)"
	@echo "  $(YELLOW)listar-tenants$(NC)        - Listar todos os tenants cadastrados"
	@echo "  $(YELLOW)migrate-tenant$(NC)        - Migrar schemas dos tenants (arg: schema)"
	@echo ""
	@echo "$(GREEN)Exemplos:$(NC)"
	@echo "  make dev-run"
	@echo "  make dev-test-unit"
	@echo "  make dev-criar-tenant schema_name=clinica_abc nome=\"Clínica ABC\""
	@echo "  make prod-migrate"
	@echo ""

# ── Development ───────────────────────────────────────────────────────────────
dev-shell:
	@./scripts/exec_commands.sh 1 1

dev-migrate:
	@./scripts/exec_commands.sh 1 2

dev-makemigrations:
	@./scripts/exec_commands.sh 1 3

dev-makemigrations-merge:
	@./scripts/exec_commands.sh 1 4

dev-build:
	@./scripts/exec_commands.sh 1 5

dev-run:
	@./scripts/exec_commands.sh 1 6

dev-test:
	@./scripts/exec_commands.sh 1 7

dev-test-unit:
	@./scripts/exec_commands.sh 1 8

dev-test-integration:
	@./scripts/exec_commands.sh 1 9

dev-bash:
	@./scripts/exec_commands.sh 1 10

dev-down:
	@./scripts/exec_commands.sh 1 11

dev-criar-tenant:
	@./scripts/exec_commands.sh 1 12 $(filter-out $@,$(MAKECMDGOALS))

dev-listar-tenants:
	@./scripts/exec_commands.sh 1 13

dev-migrate-tenant:
	@./scripts/exec_commands.sh 1 14 $(filter-out $@,$(MAKECMDGOALS))

dev-createsuperuser:
	@./scripts/exec_commands.sh 1 15

dev-logs:
	@./scripts/exec_commands.sh 1 16

# ── Production ────────────────────────────────────────────────────────────────
prod-shell:
	@./scripts/exec_commands.sh 2 1

prod-migrate:
	@./scripts/exec_commands.sh 2 2

prod-makemigrations:
	@./scripts/exec_commands.sh 2 3

prod-makemigrations-merge:
	@./scripts/exec_commands.sh 2 4

prod-build:
	@./scripts/exec_commands.sh 2 5

prod-run:
	@./scripts/exec_commands.sh 2 6

prod-test:
	@./scripts/exec_commands.sh 2 7

prod-test-unit:
	@./scripts/exec_commands.sh 2 8

prod-test-integration:
	@./scripts/exec_commands.sh 2 9

prod-bash:
	@./scripts/exec_commands.sh 2 10

prod-down:
	@./scripts/exec_commands.sh 2 11

prod-criar-tenant:
	@./scripts/exec_commands.sh 2 12 $(filter-out $@,$(MAKECMDGOALS))

prod-listar-tenants:
	@./scripts/exec_commands.sh 2 13

prod-migrate-tenant:
	@./scripts/exec_commands.sh 2 14 $(filter-out $@,$(MAKECMDGOALS))

prod-createsuperuser:
	@./scripts/exec_commands.sh 2 15

prod-logs:
	@./scripts/exec_commands.sh 2 16

# Absorve argumentos extras passados como targets
%:
	@:
