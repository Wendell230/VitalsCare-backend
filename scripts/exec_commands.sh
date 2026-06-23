#!/bin/bash

set -e

ENV_PARAM=$1
COMMAND_PARAM=$2
shift 2 2>/dev/null || true
ADDITIONAL_ARGS="$@"

# ── Colors ────────────────────────────────────────────────────────────────────
YELLOW='\033[1;33m'
GREEN='\033[1;32m'
RED='\033[0;31m'
NC='\033[0m'

get_environment() {
    if [[ -n "$ENV_PARAM" ]]; then
        echo "$ENV_PARAM"
        return
    fi

    echo -e "${YELLOW}Como você deseja executar o comando?${NC}"
    echo "1) Desenvolvimento"
    echo "2) Produção"
    read -p "Escolha (1 ou 2): " ENV_CHOICE
    echo "$ENV_CHOICE"
}

get_command() {
    if [[ -n "$COMMAND_PARAM" ]]; then
        echo "$COMMAND_PARAM"
        return
    fi

    echo -e "${YELLOW}Selecione o comando:${NC}"
    echo "  1)  shell              - Django shell"
    echo "  2)  migrate            - Aplicar migrações"
    echo "  3)  makemigrations     - Criar migrações"
    echo "  4)  makemigrations-merge - Merge de migrações conflitantes"
    echo "  5)  build              - Build dos containers"
    echo "  6)  run                - Subir a API"
    echo "  7)  test               - Rodar testes"
    echo "  8)  test-unit          - Testes unitários (sem banco)"
    echo "  9)  test-integration   - Testes de integração (com banco)"
    echo "  10) bash               - Bash no container"
    echo "  11) down               - Parar e remover containers"
    echo "  12) criar-tenant       - Criar novo tenant (schema_name nome)"
    echo "  13) listar-tenants     - Listar todos os tenants"
    echo "  14) migrate-tenant     - Migrar schemas de tenants"
    echo "  15) criar-superuser    - Criar superusuário público"
    echo "  16) logs               - Ver logs da API"
    read -p "Escolha: " CMD_CHOICE
    echo "$CMD_CHOICE"
}

# ── Environment setup ─────────────────────────────────────────────────────────
ENV=$(get_environment)

case $ENV in
    1)
        ENV_FILE=".envs/.env.dev"
        TARGET="development"
        echo -e "${GREEN}[dev]${NC} Iniciando ambiente de desenvolvimento..."
        ;;
    2)
        ENV_FILE=".envs/.env.prod"
        TARGET="production"
        echo -e "${RED}[prod]${NC} Iniciando ambiente de produção..."
        ;;
    *)
        echo -e "${RED}Opção inválida. Use 1 (dev) ou 2 (prod).${NC}"
        exit 1
        ;;
esac

if [ ! -f "$ENV_FILE" ]; then
    echo -e "${RED}Arquivo '$ENV_FILE' não encontrado. Rode: cp .env.example $ENV_FILE${NC}"
    exit 1
fi

DC="docker compose --env-file $ENV_FILE"
API_SERVICE="vitalscare_api"

# ── Command dispatch ──────────────────────────────────────────────────────────
COMMAND=$(get_command)

case $COMMAND in
    1)
        CMD="$DC exec $API_SERVICE python src/manage.py shell"
        ;;
    2)
        CMD="$DC exec $API_SERVICE python src/manage.py migrate --noinput"
        ;;
    3)
        # Roda no host: o container não-root não tem permissão de escrever no volume
        echo -e "${YELLOW}[makemigrations]${NC} Rodando no host (venv local) — DB_HOST=localhost..."
        set -a && source "$ENV_FILE" && set +a
        DB_HOST=localhost PYTHONPATH=src python src/manage.py makemigrations
        exit $?
        ;;
    4)
        echo -e "${YELLOW}[makemigrations --merge]${NC} Rodando no host (venv local) — DB_HOST=localhost..."
        set -a && source "$ENV_FILE" && set +a
        DB_HOST=localhost PYTHONPATH=src python src/manage.py makemigrations --merge
        exit $?
        ;;
    5)
        CMD="$DC build"
        ;;
    6)
        CMD="$DC up $API_SERVICE"
        ;;
    7)
        CMD="$DC exec $API_SERVICE pytest tests/ -v"
        ;;
    8)
        CMD="$DC exec $API_SERVICE pytest tests/unit/ -m unit --no-cov -v"
        ;;
    9)
        CMD="$DC exec $API_SERVICE pytest tests/integration/ -m integration -v"
        ;;
    10)
        CMD="$DC exec $API_SERVICE bash"
        ;;
    11)
        CMD="$DC down"
        ;;
    12)
        if [[ -n "$ADDITIONAL_ARGS" ]]; then
            ARGS="$ADDITIONAL_ARGS"
        else
            read -p "schema_name (ex: clinica_abc): " SCHEMA
            read -p "Nome da clínica (ex: Clínica ABC): " NOME
            ARGS="$SCHEMA \"$NOME\""
        fi
        CMD="$DC exec $API_SERVICE python src/manage.py criar_tenant $ARGS"
        ;;
    13)
        CMD="$DC exec $API_SERVICE python src/manage.py listar_tenants"
        ;;
    14)
        if [[ -n "$ADDITIONAL_ARGS" ]]; then
            ARGS="$ADDITIONAL_ARGS"
        else
            read -p "Schema do tenant (deixe vazio para todos): " SCHEMA
            ARGS="${SCHEMA:+--schema $SCHEMA}"
        fi
        CMD="$DC exec $API_SERVICE python src/manage.py migrate_schemas $ARGS"
        ;;
    15)
        CMD="$DC exec $API_SERVICE python src/manage.py createsuperuser"
        ;;
    16)
        CMD="$DC logs -f $API_SERVICE"
        ;;
    *)
        echo -e "${RED}Comando '$COMMAND' não reconhecido.${NC}"
        exit 1
        ;;
esac

echo -e "\n${YELLOW}Executando:${NC} $CMD\n"
eval "$CMD"

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}Comando executado com sucesso.${NC}"
else
    echo -e "\n${RED}Erro ao executar o comando.${NC}"
    exit 1
fi
