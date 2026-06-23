# VitalsCare Backend

Backend de gestão de clínica médica. Projeto de estudo para demonstração de arquitetura
hexagonal (Clean Architecture) com Django + DRF + PostgreSQL.

---

## Arquitetura

```
HTTP Request
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│ PRESENTATION  (DRF views, serializers, urls)             │
│  • Traduz HTTP → Command/Query DTO                       │
│  • Chama use case. Serializa resposta.                   │
└──────────────────────────┬──────────────────────────────┘
                           │ calls
                           ▼
┌─────────────────────────────────────────────────────────┐
│ APPLICATION  (use cases, DTOs)                           │
│  • Orquestra domínio. Zero regra de negócio própria.     │
│  • Injeta repositórios via construtor (DI).              │
└──────────────────────────┬──────────────────────────────┘
                           │ calls (via interface)
                           ▼
┌─────────────────────────────────────────────────────────┐
│ DOMAIN  (entities, value objects, services, events)      │
│  • Zero imports Django. Python puro.                     │
│  • Repository interfaces (ABCs) definidas aqui.          │
│  • Domain events emitidos pelas entidades.               │
└──────────────────────────┬──────────────────────────────┘
                           │ implemented by
                           ▼
┌─────────────────────────────────────────────────────────┐
│ INFRASTRUCTURE  (Django ORM models, repo implementations)│
│  • Mappers ORM ↔ entidade de domínio.                    │
│  • Único ponto que conhece banco de dados.               │
└─────────────────────────────────────────────────────────┘
```

### Patterns aplicados

| Pattern | Onde |
|---|---|
| **Repository** | `domain/repositories.py` (interface) + `infrastructure/repositories.py` (impl) |
| **Factory** | `Appointment.schedule()`, `Doctor.create()`, `Patient.create()` |
| **Domain Events (Observer)** | `entity.record_event()` / `pull_events()` — AppointmentScheduled, AppointmentCancelled |
| **Dependency Injection** | Use cases recebem repos via construtor; views usam factory functions |
| **Strategy** (ponto de extensão) | `_build_schedule_use_case()` nas views — swap de notification channel sem tocar use case |
| **Mapper** | `infrastructure/mappers.py` — ORM model ↔ domain entity |

---

## Pré-requisitos

- Docker 24+ e Docker Compose v2
- Python 3.12 (apenas para rodar testes localmente sem Docker)

---

## Subir o ambiente

```bash
# 1. Copiar variáveis de ambiente
cp .env.example .env

# 2. Subir todos os serviços (PostgreSQL + LocalStack + Django)
docker compose up --build

# A aplicação sobe em http://localhost:8000
# Migrações rodam automaticamente no entrypoint do serviço web.
```

### Comandos úteis

```bash
# Rodar apenas o banco e localstack (útil para rodar testes localmente)
docker compose up db localstack -d

# Aplicar migrações manualmente
docker compose exec web python src/manage.py migrate

# Criar novas migrações após alterar models
docker compose exec web python src/manage.py makemigrations

# Acessar shell Django
docker compose exec web python src/manage.py shell
```

---

## Rodar testes

### Setup local (sem Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Ajustar DB_HOST=localhost no .env
```

### Testes unitários (sem banco — rápidos)

```bash
pytest tests/unit/ -m unit -v
```

### Testes de integração (requer PostgreSQL rodando)

```bash
# Subir apenas o banco
docker compose up db -d

pytest tests/integration/ -m integration -v
```

### Todos os testes com cobertura

```bash
pytest --cov=src --cov-report=term-missing
```

### Linter

```bash
ruff check src/ tests/
black --check src/ tests/
```

---

## Endpoints — scheduling

| Método | URL | Descrição |
|--------|-----|-----------|
| `POST` | `/api/v1/scheduling/appointments/` | Criar agendamento |
| `POST` | `/api/v1/scheduling/appointments/{id}/cancel/` | Cancelar agendamento |
| `GET` | `/api/v1/scheduling/doctors/{id}/agenda/?date=YYYY-MM-DD` | Agenda do médico na data |

### POST /api/v1/scheduling/appointments/

**Request:**
```json
{
  "doctor_id": "uuid",
  "patient_id": "uuid",
  "start_time": "2026-06-22T09:00:00Z",
  "end_time": "2026-06-22T10:00:00Z"
}
```

**Response 201:**
```json
{
  "id": "uuid",
  "doctor_id": "uuid",
  "patient_id": "uuid",
  "start_time": "2026-06-22T09:00:00Z",
  "end_time": "2026-06-22T10:00:00Z",
  "status": "SCHEDULED",
  "cancellation_reason": ""
}
```

**Erros:**
- `400` — dados inválidos (start >= end)
- `404` — médico ou paciente não encontrado
- `409` — conflito de horário ou médico indisponível

### POST /api/v1/scheduling/appointments/{id}/cancel/

**Request:**
```json
{ "reason": "Paciente solicitou cancelamento" }
```

**Erros:**
- `404` — agendamento não encontrado
- `409` — agendamento não está em status SCHEDULED

### GET /api/v1/scheduling/doctors/{id}/agenda/?date=2026-06-22

**Response 200:** lista de `AppointmentDTO`

---

## Estrutura de pastas

```
src/
├── config/                 Django settings, urls, wsgi/asgi
├── shared/                 Base entity, DomainEvent, exceções base
└── modules/
    └── scheduling/
        ├── domain/         entities, value_objects, repositories (ABC),
        │                   services, events, exceptions
        ├── application/    use_cases/, dtos.py
        ├── infrastructure/ models.py (ORM), repositories.py, mappers.py, migrations/
        └── presentation/   serializers.py, views.py, urls.py

tests/
├── factories.py            factory_boy para domínio e ORM
├── conftest.py             fixtures compartilhadas
├── unit/scheduling/        testes rápidos, sem banco
└── integration/scheduling/ testes com banco e API
```

---

## Próximos passos (fora do escopo deste run)

- [ ] Bounded context `patients` (CRUD de pacientes)
- [ ] Bounded context `doctors` (CRUD de médicos, gestão de disponibilidade)
- [ ] Autenticação JWT (SimpleJWT)
- [ ] Entrega de domain events via SQS (LocalStack)
- [ ] Pattern Strategy completo para notificações (email, SMS, push)
- [ ] Paginação e filtros na agenda
- [ ] OpenAPI / Swagger (drf-spectacular)
- [ ] Deploy pipeline no Azure DevOps
