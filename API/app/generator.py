import random
from faker import Faker
from app.config import AGENCIES, FEATURES_POOL, NEWS_POOL, SEED, TOTAL_USERS
from app.models import Account, Card, User

fake = Faker("pt_BR")


def _balance_tier() -> str:
    """Return a balance tier based on realistic distribution."""
    roll = random.random()
    if roll < 0.40:
        return "low"
    elif roll < 0.75:
        return "medium"
    elif roll < 0.95:
        return "high"
    return "premium"


def _generate_balance(tier: str) -> float:
    if tier == "low":
        return round(random.uniform(0, 1_000), 2)
    elif tier == "medium":
        return round(random.uniform(1_000, 10_000), 2)
    elif tier == "high":
        return round(random.uniform(10_000, 30_000), 2)
    return round(random.uniform(30_000, 50_000), 2)


def _generate_account_limit(tier: str) -> float:
    if tier == "low":
        return random.choice([0.0, 500.0])
    elif tier == "medium":
        return random.choice([1_000.0, 2_500.0])
    return 5_000.0


def _generate_card_limit(balance: float) -> float:
    max_limit = min(balance * 4, 20_000.0)
    if max_limit <= 0:
        return 0.0
    return round(random.uniform(0, max_limit), 2)


def _account_number(index: int) -> str:
    base = str(index).zfill(5)
    digit = index % 10
    return f"{base}-{digit}"


def _generate_features(tier: str) -> list:
    if tier == "premium":
        k = random.randint(5, len(FEATURES_POOL))
    elif tier == "high":
        k = random.randint(3, 6)
    elif tier == "medium":
        k = random.randint(2, 4)
    else:
        k = random.randint(0, 2)
    return random.sample(FEATURES_POOL, k)


def _generate_news() -> list:
    k = random.randint(0, 3)
    return random.sample(NEWS_POOL, k)


def generate_user(index: int) -> User:
    tier = _balance_tier()
    balance = _generate_balance(tier)

    account = Account(
        number=_account_number(index),
        agency=random.choice(AGENCIES),
        balance=balance,
        limit=_generate_account_limit(tier),
    )

    card = Card(
        number=fake.credit_card_number(card_type=None),
        limit=_generate_card_limit(balance),
    )

    return User(
        id=index,
        name=fake.name(),
        account=account,
        card=card,
        features=_generate_features(tier),
        news=_generate_news(),
    )


def generate_all_users() -> list[User]:
    Faker.seed(SEED)
    random.seed(SEED)
    return [generate_user(i + 1) for i in range(TOTAL_USERS)]
