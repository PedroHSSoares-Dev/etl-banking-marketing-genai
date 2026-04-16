import os

TOTAL_USERS: int = int(os.getenv("TOTAL_USERS", 10))
SEED: int = 42

AGENCIES = ["0001", "0042", "0157", "0289", "0333", "0401", "0512", "0678"]

FEATURES_POOL = [
    "pix",
    "ted",
    "doc",
    "investimentos",
    "seguros",
    "cashback",
    "cartao_virtual",
    "internacional",
]

NEWS_POOL = [
    "Nova campanha de cashback disponível",
    "Atualize seu cadastro",
    "Novo limite de crédito disponível para você",
    "Confira as novidades do seu cartão virtual",
    "Proteção de conta ativada com sucesso",
    "Promoção exclusiva para clientes premium",
    "Seu extrato do mês está disponível",
    "Transfira via Pix sem tarifas",
    "Invista com rendimento acima da Selic",
    "Seguro de vida com desconto especial",
]
