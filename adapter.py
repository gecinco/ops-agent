"""Small, auditable Ollama adapter. No credentials or cloud fallback."""
import json
import os
import urllib.request

MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:4b")


def chat(messages, **options):
    body = dict(model=MODEL, messages=messages, stream=False, think=False,
                options={"temperature": 0, "num_predict": 400}, **options)
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.load(response)["message"]
    except (OSError, KeyError, ValueError) as exc:
        raise RuntimeError(f"Confira o Ollama local e o modelo {MODEL}. {exc}") from exc


def structured(messages, schema):
    return json.loads(chat(messages, format=schema)["content"])
