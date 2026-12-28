"""
Résolution du fournisseur LLM et appel de complétion de chat.

Groq, DeepSeek et OpenAI exposent tous l'API compatible OpenAI : un seul client
(SDK `openai`) suffit, seuls l'URL de base, la clé et le modèle changent.

Côté serveur, Groq passe en premier parce que son offre gratuite couvre l'usage
courant ; DeepSeek puis OpenAI ne servent que si aucune clé Groq n'est configurée.
"""

import logging
import os
from dataclasses import dataclass
from typing import Optional

from openai import (
    APIConnectionError, APITimeoutError, AuthenticationError, OpenAI, OpenAIError, RateLimitError,
)

logger = logging.getLogger(__name__)

# Le navigateur abandonne à 120 s : délai et nouvel essai compris, on répond avant.
_REQUEST_TIMEOUT_SECONDS = 50
_MAX_RETRIES = 1


@dataclass(frozen=True)
class LlmProvider:
    name: str
    api_key: str
    base_url: str
    model: str


@dataclass(frozen=True)
class _ProviderSpec:
    key_env: str
    base_url_env: str
    model_env: str
    default_base_url: str
    default_model: str


_PROVIDER_SPECS = {
    "groq": _ProviderSpec(
        key_env="GROQ_API_KEY",
        base_url_env="GROQ_BASE_URL",
        model_env="GROQ_MODEL",
        default_base_url="https://api.groq.com/openai/v1",
        default_model="openai/gpt-oss-120b",
    ),
    "deepseek": _ProviderSpec(
        key_env="DEEPSEEK_API_KEY",
        base_url_env="DEEPSEEK_BASE_URL",
        model_env="DEEPSEEK_MODEL",
        default_base_url="https://api.deepseek.com",
        default_model="deepseek-chat",
    ),
    "openai": _ProviderSpec(
        key_env="OPENAI_API_KEY",
        base_url_env="OPENAI_BASE_URL",
        model_env="OPENAI_MODEL",
        default_base_url="https://api.openai.com/v1",
        default_model="gpt-4o",
    ),
}

_SERVER_PRIORITY = ("groq", "deepseek", "openai")


class LlmNotConfiguredError(ValueError):
    """Aucune clé exploitable : ni clé fournie par l'utilisateur, ni clé serveur."""


class LlmRequestError(RuntimeError):
    """Le fournisseur a refusé ou n'a pas pu traiter la requête."""


def _build_provider(name: str, api_key: str) -> LlmProvider:
    spec = _PROVIDER_SPECS[name]
    return LlmProvider(
        name=name,
        api_key=api_key,
        base_url=os.getenv(spec.base_url_env) or spec.default_base_url,
        model=os.getenv(spec.model_env) or spec.default_model,
    )


def resolve_llm_provider(
    custom_api_key: Optional[str] = None,
    requested_provider: Optional[str] = None,
) -> LlmProvider:
    """
    Choisit le fournisseur LLM à utiliser pour une requête.

    Args:
        custom_api_key: clé apportée par l'utilisateur (BYOK). Prioritaire si présente.
        requested_provider: fournisseur associé à cette clé (`groq`, `deepseek`,
            `openai`). Ignoré sans clé utilisateur ; `openai` par défaut avec clé.

    Returns:
        Le fournisseur résolu, avec URL de base et modèle (surchargeables par
        variables d'environnement `<FOURNISSEUR>_BASE_URL` / `<FOURNISSEUR>_MODEL`).

    Raises:
        LlmNotConfiguredError: fournisseur demandé inconnu, ou aucune clé serveur.
    """
    if custom_api_key:
        name = (requested_provider or "openai").lower()
        if name not in _PROVIDER_SPECS:
            raise LlmNotConfiguredError(f"Fournisseur IA inconnu : '{name}'.")
        return _build_provider(name, custom_api_key)

    for name in _SERVER_PRIORITY:
        server_key = os.getenv(_PROVIDER_SPECS[name].key_env)
        if server_key:
            return _build_provider(name, server_key)

    raise LlmNotConfiguredError(
        "Aucune clé IA configurée côté serveur. Renseignez GROQ_API_KEY "
        "(gratuit sur console.groq.com) dans backend/.env."
    )


def _explain_failure(error: OpenAIError, provider_name: str) -> str:
    """Message pour l'utilisateur, selon ce qu'il peut faire."""
    if isinstance(error, AuthenticationError):
        return f"La clé IA {provider_name} est refusée. Vérifiez-la, ou créez-en une nouvelle."
    if isinstance(error, RateLimitError):
        return f"Le service IA {provider_name} est saturé ou le crédit est épuisé. Réessayez dans une minute."
    if isinstance(error, APITimeoutError):
        return "Le service IA met trop de temps à répondre. Réessayez, ou simplifiez la description."
    if isinstance(error, APIConnectionError):
        return "Le service IA est injoignable. Vérifiez la connexion Internet."
    return f"Le service IA {provider_name} n'a pas pu traiter la demande. Réessayez."


def request_chat_completion(provider: LlmProvider, messages: list) -> str:
    """Envoie une conversation au fournisseur et retourne le texte de la réponse."""
    client = OpenAI(
        api_key=provider.api_key,
        base_url=provider.base_url,
        timeout=_REQUEST_TIMEOUT_SECONDS,
        max_retries=_MAX_RETRIES,
    )
    try:
        response = client.chat.completions.create(model=provider.model, messages=messages)
    except OpenAIError as error:
        # Le texte du fournisseur peut contenir un extrait de la clé : il reste dans les journaux.
        logger.warning("Appel IA %s (%s) en échec : %s", provider.name, provider.model, error)
        raise LlmRequestError(_explain_failure(error, provider.name)) from error

    content = response.choices[0].message.content if response.choices else None
    if not content:
        raise LlmRequestError(f"Réponse vide de {provider.name} ({provider.model}).")
    return content
