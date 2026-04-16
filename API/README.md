# API

API REST com dados bancários sintéticos gerados com **Faker pt_BR**, containerizada com Docker.

## Stack

- Python 3.11 · FastAPI · Faker · Pydantic · Uvicorn · Docker

## Subir o projeto

```bash
docker-compose up --build
```

Acesse o Swagger UI em: **http://localhost:8000/docs**

## Alterar quantidade de usuários

**Opção 1 — variável de ambiente (sem rebuild):**

```bash
TOTAL_USERS=200 docker-compose up
```

ou edite o `docker-compose.yml`:

```yaml
environment:
  - TOTAL_USERS=200
```

**Opção 2 — editar `app/config.py`:**

```python
TOTAL_USERS = 200
```

> Os dados são gerados com `SEED=42`, portanto são sempre reproduzíveis ao reiniciar.

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Redireciona para `/docs` |
| GET | `/health` | Health check |
| GET | `/users` | Lista todos os usuários |
| GET | `/users/{id}` | Retorna usuário por ID (0-based) |
| POST | `/users` | Cria novo usuário (payload parcial aceito) |
| PUT | `/users/{id}` | Atualiza usuário existente (merge parcial) |
| PATCH | `/users/{id}/marketing-msg` | Atualiza somente a mensagem de marketing |
| DELETE | `/users/{id}` | Remove usuário |

## Exemplos curl

```bash
# Health check
curl http://localhost:8000/health

# Listar todos
curl http://localhost:8000/users

# Buscar por ID
curl http://localhost:8000/users/0

# Criar usuário (payload mínimo — resto preenchido com Faker)
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "João Silva"}'

# Criar usuário completo
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Maria Souza",
    "account": {"number": "00101-1", "agency": "0001", "balance": 5000.00, "limit": 2500.0},
    "card": {"number": "4111 1111 1111 1111", "limit": 10000.0},
    "features": ["pix", "ted"],
    "news": ["Bem-vinda à API!"]
  }'

# Atualizar usuário (merge parcial — campos omitidos são preservados)
curl -X PUT http://localhost:8000/users/0 \
  -H "Content-Type: application/json" \
  -d '{"name": "Nome Atualizado"}'

# Definir mensagem de marketing via PUT
curl -X PUT http://localhost:8000/users/5 \
  -H "Content-Type: application/json" \
  -d '{"marketing_msg": {"channel": "whatsapp", "content": "Oferta especial para você!"}}'

# Atualizar somente a mensagem de marketing (PATCH)
curl -X PATCH http://localhost:8000/users/5/marketing-msg \
  -H "Content-Type: application/json" \
  -d '{"channel": "whatsapp", "content": "Lunna, com R$ 37.570 na sua conta..."}'

# Remover usuário
curl -X DELETE http://localhost:8000/users/0
```

## Schema de um usuário

```json
{
  "name": "Ana Beatriz Ferreira",
  "account": {
    "number": "00001-1",
    "agency": "0042",
    "balance": 4523.17,
    "limit": 2500.0
  },
  "card": {
    "number": "4532 1234 5678 9012",
    "limit": 9000.0
  },
  "features": ["pix", "ted", "cashback"],
  "news": ["Nova campanha de cashback disponível"],
  "marketing_msg": {
    "channel": "whatsapp",
    "content": "Ana, aproveite R$ 500 de cashback este mês!"
  }
}
```

> Usuários que ainda não receberam mensagem têm `"marketing_msg": null`. O campo é preenchido pelo pipeline ETL externo via `PUT /users/{id}` ou `PATCH /users/{id}/marketing-msg`.

## Distribuição de saldo

| Tier | Proporção | Faixa de saldo | Limite conta |
|------|-----------|----------------|--------------|
| Baixo | 40% | R$ 0 – R$ 1.000 | R$ 0 ou R$ 500 |
| Médio | 35% | R$ 1.000 – R$ 10.000 | R$ 1.000 ou R$ 2.500 |
| Alto | 20% | R$ 10.000 – R$ 30.000 | R$ 5.000 |
| Premium | 5% | R$ 30.000 – R$ 50.000 | R$ 5.000 |
