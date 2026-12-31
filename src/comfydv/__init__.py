import logging

from .circuit_breaker import CircuitBreaker
from .format_string import FormatString
from .llamacpp import LlamaCppClient
from .ollama import (
    ChatCompletion,
    LLMLoadModel,
    LLMModelSelector,
    LLMUnloadModel,
    OllamaClient,
    OllamaDebugHistory,
    OllamaHeaderBasicAuth,
    OllamaHeaderBearerToken,
    OllamaHeaderCustom,
    OllamaHistoryLength,
    OllamaOptionDisableThinking,
    OllamaOptionExtraBody,
    OllamaOptionMaxTokens,
    OllamaOptionRefusalRetry,
    OllamaOptionRepeatPenalty,
    OllamaOptionSeed,
    OllamaOptionTemperature,
    OllamaOptionTopK,
    OllamaOptionTopP,
)
from .random_choice import RandomChoice

logging.getLogger(__name__).addHandler(logging.NullHandler())

# Each node ID starts with this prefix. ComfyUI keeps one class for each node
# ID, and the pack that loads last wins, so a bare ID such as "FormatString"
# can replace, or be replaced by, a node of another pack (ADR-018).
NODE_ID_PREFIX = "DV_"

# Released ID (without the prefix) -> (class, display name). The released IDs
# are the ones in saved workflows; src/js/node_id_migration.js renames them.
# The display names do not change.
_NODES: dict[str, tuple[type, str]] = {
    "RandomChoice": (RandomChoice, "Random Choice"),
    "CircuitBreaker": (CircuitBreaker, "Circuit Breaker"),
    "FormatString": (FormatString, "Format String (Python f-strings)"),
    # LLM nodes (generic, ADR-007) — see comfydv.ollama.MIGRATION_MAP for
    # the pre-cutover Ollama-specific names these replace
    "OllamaClient": (OllamaClient, "Ollama Client"),
    "LlamaCppClient": (LlamaCppClient, "LlamaCpp Client"),
    "LLMModelSelector": (LLMModelSelector, "LLM Model Selector"),
    "LLMLoadModel": (LLMLoadModel, "LLM Load Model"),
    "LLMUnloadModel": (LLMUnloadModel, "LLM Unload Model"),
    "ChatCompletion": (ChatCompletion, "Chat Completion"),
    "OllamaOptionTemperature": (OllamaOptionTemperature, "Ollama Option — Temperature"),
    "OllamaOptionSeed": (OllamaOptionSeed, "Ollama Option — Seed"),
    "OllamaOptionMaxTokens": (OllamaOptionMaxTokens, "Ollama Option — Max Tokens"),
    "OllamaOptionTopP": (OllamaOptionTopP, "Ollama Option — Top P"),
    "OllamaOptionTopK": (OllamaOptionTopK, "Ollama Option — Top K"),
    "OllamaOptionRepeatPenalty": (
        OllamaOptionRepeatPenalty,
        "Ollama Option — Repeat Penalty",
    ),
    "OllamaOptionDisableThinking": (
        OllamaOptionDisableThinking,
        "Ollama Option — Disable Thinking",
    ),
    "OllamaOptionRefusalRetry": (
        OllamaOptionRefusalRetry,
        "Ollama Option — Refusal Retry",
    ),
    "OllamaOptionExtraBody": (OllamaOptionExtraBody, "Ollama Option — Extra Body"),
    "OllamaDebugHistory": (OllamaDebugHistory, "Ollama Debug History"),
    "OllamaHistoryLength": (OllamaHistoryLength, "Ollama History Length"),
    "OllamaHeaderBasicAuth": (OllamaHeaderBasicAuth, "Ollama Header — Basic Auth"),
    "OllamaHeaderBearerToken": (
        OllamaHeaderBearerToken,
        "Ollama Header — Bearer Token",
    ),
    "OllamaHeaderCustom": (OllamaHeaderCustom, "Ollama Header — Custom"),
}

NODE_CLASS_MAPPINGS = {
    NODE_ID_PREFIX + old_id: cls for old_id, (cls, _) in _NODES.items()
}
NODE_DISPLAY_NAME_MAPPINGS = {
    NODE_ID_PREFIX + old_id: name for old_id, (_, name) in _NODES.items()
}
# Prefixed ID -> the released ID that saved workflows can still contain.
LEGACY_NODE_IDS = {NODE_ID_PREFIX + old_id: old_id for old_id in _NODES}

WEB_DIRECTORY = "../js"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
