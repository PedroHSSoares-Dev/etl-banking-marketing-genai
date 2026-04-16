"""
ETL Pipeline: Banking Data → Personalized Marketing Messages via Gemini

Pipeline completo que:
1. Extract:   busca todos os usuários da API de banco sintético
2. Transform: gera mensagens personalizadas com Gemini (cache + rate limit)
3. Load:      atualiza cada usuário na API com a mensagem gerada
4. Validate:  verifica cobertura e consistência do pipeline
"""

import json
import os
import time
import logging
from pathlib import Path
from typing import Literal
from collections import Counter

import httpx
from pydantic import BaseModel
from google import genai
from google.genai import types, errors
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("etl")

URL_API = os.getenv("URL_API", "http://localhost:8000")
PROMPT_PATH = Path("prompts/marketing.md")
CACHE_FILE = Path("cache_messages.json")
MODEL = "gemini-2.5-flash-lite"
RATE_LIMIT_DELAY = 4.5  # segundos entre chamadas (free tier: 15 RPM)


# Schema do structured output do Gemini
class MarketingMessage(BaseModel):
    segment: str
    reasoning: str
    channel: Literal["whatsapp", "push", "sms"]
    message: str
    cta: str


# ═══════════════════════════════════════════
# CACHE
# ═══════════════════════════════════════════

def load_cache() -> dict:
    """Carrega o cache de mensagens geradas em sessões anteriores."""
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    return {}


def save_cache(cache: dict) -> None:
    """Persiste o cache em disco após cada nova geração."""
    CACHE_FILE.write_text(
        json.dumps(cache, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


# ═══════════════════════════════════════════
# EXTRACT
# ═══════════════════════════════════════════

def extract_users() -> list[dict]:
    """Busca todos os usuários da API em uma única chamada."""
    response = httpx.get(f"{URL_API}/users", timeout=10)
    response.raise_for_status()
    return response.json()


# ═══════════════════════════════════════════
# TRANSFORM
# ═══════════════════════════════════════════

def transform_user(
    client: genai.Client,
    user: dict,
    system_prompt: str,
    cache: dict,
) -> dict:
    """
    Gera mensagem de marketing personalizada via Gemini para um usuário.

    Retorna do cache se o usuário já foi processado anteriormente.
    Campos sensíveis (número de conta, cartão, agência) são omitidos
    do payload enviado ao modelo.
    """
    user_id = str(user["id"])
    if user_id in cache:
        return cache[user_id]

    # Payload seguro: exclui dados sensíveis antes de enviar ao LLM
    safe_user = {
        "name": user["name"],
        "account": {
            "balance": user["account"]["balance"],
            "limit": user["account"]["limit"],
        },
        "card": {"limit": user["card"]["limit"]},
        "features": user["features"],
        "news": user["news"],
    }

    response = client.models.generate_content(
        model=MODEL,
        contents=f"{system_prompt}\n\nUser data: {json.dumps(safe_user, ensure_ascii=False)}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=MarketingMessage,
        ),
    )

    result = response.parsed.model_dump()
    cache[user_id] = result
    save_cache(cache)
    return result


# ═══════════════════════════════════════════
# LOAD
# ═══════════════════════════════════════════

def load_marketing_msg(user_id: int, marketing_msg: dict) -> dict:
    """
    Atualiza o usuário na API com a mensagem de marketing gerada.

    A API usa índice 0-based na URL, mas os IDs gerados pelo Faker
    são 1-based. A conversão (user_id - 1) garante o mapeamento correto.

    O campo 'message' retornado pelo Gemini é mapeado para 'content',
    que é o nome do campo no schema da API.
    """
    api_index = user_id - 1  # IDs 1-based → índice 0-based da URL
    payload = {
        "channel": marketing_msg["channel"],
        "content": marketing_msg["message"],
    }
    response = httpx.patch(
        f"{URL_API}/users/{api_index}/marketing-msg",
        json=payload,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


# ═══════════════════════════════════════════
# VALIDATE
# ═══════════════════════════════════════════

def validate_pipeline(cache: dict) -> None:
    """
    Valida cobertura e consistência entre o cache local e o estado da API.
    Exibe: % de usuários processados, distribuição por canal e por segmento.
    """
    try:
        response = httpx.get(f"{URL_API}/users", timeout=10)
        response.raise_for_status()
        users = response.json()
    except httpx.HTTPError as e:
        log.error(f"Validação abortada — erro ao buscar usuários: {e}")
        return

    total = len(users)
    with_msg = [u for u in users if u.get("marketing_msg")]
    coverage = len(with_msg) / total * 100 if total else 0

    channel_counts = Counter(u["marketing_msg"]["channel"] for u in with_msg)
    segment_counts = Counter(
        cache[str(u["id"])]["segment"]
        for u in with_msg
        if str(u["id"]) in cache
    )

    log.info("─" * 52)
    log.info(f"Cobertura : {len(with_msg)}/{total} usuários ({coverage:.0f}%)")
    log.info(f"Canais    : {dict(channel_counts)}")
    log.info(f"Segmentos : {dict(segment_counts)}")
    log.info("─" * 52)


# ═══════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════

def main() -> None:
    log.info("Iniciando pipeline ETL...")

    client = genai.Client()
    system_prompt = PROMPT_PATH.read_text(encoding="utf-8")
    cache = load_cache()

    # ── Extract ──────────────────────────────
    users = extract_users()
    log.info(f"📥 Extract: {len(users)} usuários carregados")

    # ── Transform + Load ─────────────────────
    stats: dict[str, int] = {"success": 0, "cached": 0, "failed": 0}

    for i, user in enumerate(users, 1):
        uid = user["id"]
        was_cached = str(uid) in cache

        try:
            msg = transform_user(client, user, system_prompt, cache)
            load_marketing_msg(uid, msg)

            if was_cached:
                stats["cached"] += 1
                log.info(f"↻ [{i}/{len(users)}] User {uid} ({msg['segment']}) [cache]")
            else:
                stats["success"] += 1
                log.info(f"✓ [{i}/{len(users)}] User {uid} ({msg['segment']}) → {msg['channel']}")
                time.sleep(RATE_LIMIT_DELAY)

        except errors.ClientError as e:
            if e.code == 429:
                log.warning(
                    f"⚠ Rate limit atingido no user {uid}. "
                    "Aguarde e re-execute — o cache preserva o progresso."
                )
                break
            stats["failed"] += 1
            log.error(f"✗ User {uid}: {e}")
        except httpx.HTTPError as e:
            stats["failed"] += 1
            log.error(f"✗ User {uid} erro de API: {e}")

    # ── Resultado ────────────────────────────
    log.info(
        f"📤 Pipeline: {stats['success']} novos, "
        f"{stats['cached']} do cache, {stats['failed']} falhas"
    )

    # ── Validate ─────────────────────────────
    validate_pipeline(cache)


if __name__ == "__main__":
    main()
