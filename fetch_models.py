import json
import os
import re
import urllib.request
from datetime import datetime, timezone

API_URL = "https://openrouter.ai/api/v1/models"

PROVIDER_NAMES = {
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "google": "Google",
    "deepseek": "DeepSeek",
    "x-ai": "xAI",
    "meta-llama": "Meta Llama",
    "mistralai": "Mistral AI",
    "qwen": "Qwen",
    "cohere": "Cohere",
    "perplexity": "Perplexity",
    "amazon": "Amazon",
    "microsoft": "Microsoft",
    "nvidia": "NVIDIA",
}

PRIORITY = list(PROVIDER_NAMES.keys())


def clean_text(text, limit=240):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 3].rsplit(" ", 1)[0] + "..."


def main():
    req = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; AICostHub/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    items = raw.get("data", [])
    models = []
    seen = set()

    for item in items:
        model_id = (item.get("id") or "").strip()
        if "/" not in model_id:
            continue

        pricing = item.get("pricing") or {}
        try:
            p_in = float(pricing.get("prompt", -1))
            p_out = float(pricing.get("completion", -1))
        except (TypeError, ValueError):
            continue

        if p_in < 0 or p_out < 0:
            continue

        slug = re.sub(r"[^a-z0-9]+", "-", model_id.lower()).strip("-")
        if not slug or slug in seen:
            continue
        seen.add(slug)

        provider_slug = model_id.split("/", 1)[0].lower()
        provider = PROVIDER_NAMES.get(
            provider_slug, provider_slug.replace("-", " ").title()
        )
        full_name = (item.get("name") or model_id).strip()
        short_name = full_name.split(":", 1)[1].strip() if ":" in full_name else full_name

        in_1m = round(p_in * 1_000_000, 4)
        out_1m = round(p_out * 1_000_000, 4)
        is_free = in_1m == 0 and out_1m == 0

        models.append(
            {
                "id": model_id,
                "slug": slug,
                "provider_slug": provider_slug,
                "provider": provider,
                "name": full_name,
                "short_name": short_name,
                "context_length": int(item.get("context_length") or 0),
                "input_per_1m": in_1m,
                "output_per_1m": out_1m,
                "is_free": is_free,
                "description": clean_text(item.get("description", "")),
            }
        )

    def sort_key(m):
        p_rank = PRIORITY.index(m["provider_slug"]) if m["provider_slug"] in PRIORITY else 999
        return (1 if m["is_free"] else 0, p_rank, m["provider"].lower(), m["short_name"].lower())

    models.sort(key=sort_key)

    os.makedirs("data", exist_ok=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(models),
        "paid_count": sum(1 for m in models if not m["is_free"]),
        "free_count": sum(1 for m in models if m["is_free"]),
        "models": models,
    }

    with open(os.path.join("data", "models.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=True)

    print(f"OK! Saved {payload['count']} models (paid: {payload['paid_count']}, free: {payload['free_count']})")
    print("Sample top 5 models:")
    for m in models[:5]:
        print(f"  - {m['name']} | In: ${m['input_per_1m']}/1M | Out: ${m['output_per_1m']}/1M | Ctx: {m['context_length']:,}")


if __name__ == "__main__":
    main()