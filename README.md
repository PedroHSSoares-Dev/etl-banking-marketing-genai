# ETL Pipeline: Banking → Personalized Marketing with GenAI

> Pipeline de ETL que demonstra fundamentos de engenharia de dados integrados com IA generativa, usando Python, FastAPI, Docker e Google Gemini para gerar mensagens de marketing personalizadas a partir de dados bancários sintéticos.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED.svg)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-orange.svg)

## Sumário

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Stack Técnica](#stack-técnica)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Como Executar](#como-executar)
- [Exemplos de Uso](#exemplos-de-uso)
- [Decisões de Design](#decisões-de-design)
- [Próximos Passos](#próximos-passos)

## Visão Geral

Projeto acadêmico do bootcamp **TOTVS - Fundamentos de Engenharia de Dados e Machine Learning** (DIO) que implementa um pipeline ETL completo integrando uma API de dados sintéticos a um modelo de linguagem (Google Gemini) para geração de conteúdo personalizado.

**Objetivo:** dado um conjunto de usuários com perfis bancários (saldo, limites, features ativas), gerar automaticamente mensagens de marketing relevantes e personalizadas, segmentadas por perfil.

## Arquitetura

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   EXTRACT    │ ──► │  TRANSFORM   │ ──► │     LOAD     │
│              │     │              │     │              │
│  GET /users  │     │ Gemini API   │     │ PATCH /users │
│  (FastAPI +  │     │ + Pydantic   │     │ /{id}/msg    │
│   Docker)    │     │ + Cache JSON │     │              │
└──────────────┘     └──────────────┘     └──────────────┘
       ▲                                           │
       └───────────────────────────────────────────┘
                    (dados atualizados)
```

### Fluxo

1. **Extract:** API FastAPI containerizada gera N usuários sintéticos com dados bancários realistas (distribuição de saldo estratificada, agências fixas, features correlacionadas ao perfil)
2. **Transform:** para cada usuário, um prompt contextualizado é enviado ao Gemini, que retorna JSON estruturado via Pydantic schema com segmento, canal ideal e mensagem personalizada
3. **Load:** o resultado é persistido de volta na API, enriquecendo o registro do usuário com o campo `marketing_msg`

## Stack Técnica

| Camada | Tecnologia | Versão |
|--------|------------|--------|
| Backend API | FastAPI + Uvicorn | 0.109 |
| Containerização | Docker + docker-compose | — |
| Data Generation | Faker (pt_BR) | 22.5 |
| LLM | Google Gemini 2.5 Flash-Lite | — |
| Structured Output | Pydantic | 2.5 |
| HTTP Client | httpx | 0.27+ |
| Config | python-dotenv | 1.0+ |
| Análise | pandas + matplotlib | — |

## Estrutura do Projeto

```
.
├── API/                        # API FastAPI de banco sintético
│   ├── app/
│   │   ├── main.py             # Endpoints REST
│   │   ├── models.py           # Schemas Pydantic
│   │   ├── generator.py        # Gerador Faker com perfis realistas
│   │   ├── database.py         # Storage in-memory
│   │   └── config.py           # Constantes (TOTAL_USERS, SEED)
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
├── prompts/
│   └── marketing.md            # System prompt do Gemini
├── notebooks/
│   └── etl_dio_totvs.ipynb     # Notebook exploratório original
├── pipeline.py                 # Script ETL standalone
├── requirements.txt            # Dependências do pipeline
├── .env.example
└── README.md
```

## Como Executar

### Pré-requisitos

- Python 3.11+
- Docker e docker-compose
- Chave de API do [Google AI Studio](https://aistudio.google.com/app/apikey)

### 1. Clone o repositório

```bash
git clone https://github.com/PedroHSSoares-Dev/etl-banking-marketing-genai.git
cd etl-banking-marketing-genai
```

### 2. Configure variáveis de ambiente

```bash
cp .env.example .env
# Edite .env e adicione sua GEMINI_API_KEY
```

### 3. Suba a API

```bash
cd API
docker-compose up --build
```

A API estará acessível em:
- Swagger UI: http://localhost:8000/docs
- Endpoint de users: http://localhost:8000/users

### 4. Instale as dependências do pipeline

```bash
# De volta à raiz do projeto
cd ..
pip install -r requirements.txt
```

### 5. Execute o pipeline

```bash
python pipeline.py
```

Ou abra o notebook exploratório:

```bash
jupyter lab notebooks/etl_dio_totvs.ipynb
```

## Exemplos de Uso

### Input — dado bruto do usuário

```json
{
  "id": 5,
  "name": "Lunna Vargas",
  "account": { "balance": 37570.69, "limit": 5000 },
  "card": { "limit": 16588.09 },
  "features": ["investimentos", "cashback", "pix", "cartao_virtual", "ted", "internacional", "seguros"],
  "news": ["Atualize seu cadastro"]
}
```

### Output — mensagem personalizada gerada

```json
{
  "segment": "High Net Worth",
  "channel": "whatsapp",
  "message": "Lunna, com seu saldo de R$ 37.570, você tem acesso ao nosso atendimento Private para cuidar do seu patrimônio. Só precisamos que você atualize seu cadastro para liberar os benefícios exclusivos de gestão. Vamos começar?",
  "cta": "Atualizar cadastro"
}
```

### Output do pipeline

```
2026-04-16 10:00:01 | INFO | Iniciando pipeline ETL...
2026-04-16 10:00:01 | INFO | 📥 Extract: 10 usuários carregados
2026-04-16 10:00:06 | INFO | ✓ [1/10] User 1 (Dormant) → push
2026-04-16 10:00:11 | INFO | ✓ [2/10] User 2 (Emerging) → whatsapp
2026-04-16 10:00:11 | INFO | ↻ [3/10] User 3 (Active Middle) [cache]
...
2026-04-16 10:00:45 | INFO | 📤 Pipeline: 8 novos, 2 do cache, 0 falhas
2026-04-16 10:00:45 | INFO | ────────────────────────────────────────────────────
2026-04-16 10:00:45 | INFO | Cobertura : 10/10 usuários (100%)
2026-04-16 10:00:45 | INFO | Canais    : {'whatsapp': 8, 'push': 2}
2026-04-16 10:00:45 | INFO | Segmentos : {'Dormant': 1, 'Emerging': 2, 'Active Middle': 3, 'High Net Worth': 1, ...}
```

## Decisões de Design

### Dados sintéticos realistas, não aleatórios

A geração de saldos segue distribuição estratificada (40% baixa, 35% média, 20% alta, 5% premium) espelhando realidade bancária. Features são correlacionadas ao saldo — usuários premium têm mais produtos ativos —, evitando o "uncanny valley" de dados puramente aleatórios.

### Structured output com Pydantic

O Gemini é configurado com `response_mime_type="application/json"` e `response_schema=MarketingMessage`, garantindo que o retorno sempre respeite o schema sem necessidade de parsing manual ou regex para limpar markdown.

### Cache local para economia de quota

Dado o limite do free tier do Gemini (15 RPM, ~1000 RPD), o pipeline implementa cache persistente em JSON: usuários já processados não são reenviados ao LLM. Isso torna re-execuções durante desenvolvimento efetivamente gratuitas e reduz o tempo total proporcionalmente à taxa de cache.

### Rate limiting proativo

Sleep de 4.5s entre chamadas garante que o limite de 15 RPM não seja violado, evitando erros 429. Em caso de rate limit mesmo assim, o pipeline interrompe preservando o cache — o progresso não é perdido.

### Separação clara de responsabilidades

A API não tem consciência do LLM — é pura camada de dados. O LLM não tem consciência da API — só recebe JSON seguro (sem dados sensíveis) e retorna JSON. O pipeline orquestra os dois. Essa separação permite evoluir cada camada independentemente.

## Próximos Passos

- [ ] Substituir cache JSON por Redis para ambientes concorrentes
- [ ] Implementar retry com exponential backoff via `tenacity`
- [ ] Adicionar testes unitários com `pytest`
- [ ] Migrar armazenamento in-memory da API para SQLite/PostgreSQL
- [ ] Processamento paralelo com `asyncio` (respeitando rate limit)
- [ ] Dashboard em tempo real com Streamlit
- [ ] CI/CD via GitHub Actions

## Autor

**Pedro Soares** — Data Science @ FIAP | Data Intern @ WorkWise Consulting

- LinkedIn: [pedrohssoares](https://www.linkedin.com/in/pedrohssoares/)
- Portfolio: [pedro-soares.netlify.app](https://pedro-soares.netlify.app/)

## Licença

MIT
