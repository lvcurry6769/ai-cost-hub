import html
import json
import os
import shutil
from collections import defaultdict

SITE_NAME = "AI Cost Hub"
SITE_URL = os.environ.get("SITE_URL", "https://ai-cost-hub.aicost-dev.workers.dev").rstrip("/")
ADSENSE_ID = os.environ.get("ADSENSE_ID", "").strip()
CF_BEACON_TOKEN = os.environ.get("CF_BEACON_TOKEN", "c7434e447a054ff09ce8c4a33c88ce50").strip()
DIST = "dist"

PROV_COLORS = {
    "openai": "#10b981",
    "anthropic": "#f59e0b",
    "google": "#3b82f6",
    "deepseek": "#06b6d4",
    "x-ai": "#e2e8f0",
    "meta-llama": "#8b5cf6",
    "mistralai": "#f97316",
    "qwen": "#ec4899",
    "cohere": "#14b8a6",
    "amazon": "#eab308",
    "nvidia": "#84cc16",
    "perplexity": "#22d3ee",
}

THEME_INIT_SCRIPT = (
    "<script>"
    "(function(){try{var t=localStorage.getItem('ach_theme');"
    "if(!t){t='dark';}"
    "document.documentElement.dataset.theme=t;}catch(e){}})();"
    "</script>"
)

BRAND_SVG = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/></svg>'
)


def esc(s):
    return html.escape(str(s or ""), quote=True)


def prov_color(slug):
    return PROV_COLORS.get(slug, "#64748b")


def fmt_usd(v):
    if v == 0:
        return "$0"
    if v < 0.01:
        return "$" + f"{v:.6f}".rstrip("0").rstrip(".")
    return "$" + f"{v:.4f}".rstrip("0").rstrip(".")


def fmt_ctx(n):
    if not n:
        return "N/A"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}".rstrip("0").rstrip(".") + "M"
    if n >= 1_000:
        return f"{round(n / 1000):,}K"
    return f"{n:,}"


def write_file(rel_path, content):
    full = os.path.join(DIST, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def json_ld_tag(obj):
    raw = json.dumps(obj, ensure_ascii=True).replace("</", "<\\/")
    return f'<script type="application/ld+json">{raw}</script>'


def breadcrumb_ld(items):
    return json_ld_tag({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": name,
                "item": f"{SITE_URL}{path}",
            }
            for i, (name, path) in enumerate(items)
        ],
    })


def layout(title, desc, canonical_path, body, updated_date, ld_json="", extra_head=""):
    canon = f"{SITE_URL}{canonical_path}"
    ads_head = ""
    if ADSENSE_ID:
        ads_head = (
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(ADSENSE_ID)}" '
            'crossorigin="anonymous"></script>'
        )
    cf_beacon = ""
    if CF_BEACON_TOKEN:
        cf_beacon = (
            "<!-- Cloudflare Web Analytics -->"
            "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
            f"data-cf-beacon='{{\"token\": \"{esc(CF_BEACON_TOKEN)}\"}} '"
            "></script><!-- End Cloudflare Web Analytics -->"
        ).replace(" '", "'")
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="google-site-verification" content="2Jo86FLrmYrD8iFdqa15raYBWKmQNKpD5K9Y9A_dd0E">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{esc(canon)}">
  <meta property="og:site_name" content="{esc(SITE_NAME)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{esc(canon)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  {extra_head}
  {THEME_INIT_SCRIPT}
  <link rel="stylesheet" href="/assets/style.css">
  {ads_head}
  {ld_json}
</head>
<body>
  <header class="site-header">
    <div class="wrap nav">
      <a class="brand" href="/">
        <span class="brand-mark">{BRAND_SVG}</span>
        <span>AI<span>Cost</span>Hub</span>
      </a>
      <div class="nav-right">
        <nav class="nav-links" aria-label="Main navigation">
          <a href="/">Calculator</a>
          <a href="/#pricing-table">Models</a>
          <a href="/#comparisons">Compare</a>
          <a href="/about/">About</a>
        </nav>
        <button type="button" id="theme-toggle" class="theme-btn" aria-label="Toggle theme">☀ <span class="t-lbl">Light</span></button>
      </div>
    </div>
  </header>
  <main class="wrap">
    {body}
  </main>
  <footer>
    <div class="wrap footer-inner">
      <div>
        <strong>{SITE_NAME}</strong> &middot; Automated daily LLM API pricing tracker &amp; token cost calculator.
        Updated {esc(updated_date)} UTC.
      </div>
      <div class="footer-links">
        <a href="/">Home</a>
        <a href="/about/">About &amp; Methodology</a>
        <a href="/privacy/">Privacy Policy</a>
        <a href="/llms.txt">llms.txt</a>
      </div>
    </div>
  </footer>
  <script src="/assets/app.js" defer></script>
{cf_beacon}
</body>
</html>
"""


def presets_html():
    return """<div class="chip-row-label">Workload Presets</div>
    <div class="presets">
      <button type="button" class="preset-btn" data-preset="800,300,100">Small App (100/day)</button>
      <button type="button" class="preset-btn active" data-preset="2000,600,1000">SaaS Chatbot (1K/day)</button>
      <button type="button" class="preset-btn" data-preset="8000,1500,5000">RAG / Agent (5K/day)</button>
      <button type="button" class="preset-btn" data-preset="30000,2000,200">Long Doc (200/day)</button>
    </div>"""


def calc_outputs_html():
    return """<div class="grid-4" style="margin-top:16px;">
      <div class="stat"><div class="k">Per Request</div><div class="v" data-out-req>$0.00</div></div>
      <div class="stat"><div class="k">Daily Cost</div><div class="v" data-out-day>$0.00</div></div>
      <div class="stat highlight"><div class="k">Monthly (30d)</div><div class="v" data-out-month>$0.00</div></div>
      <div class="stat"><div class="k">Yearly (365d)</div><div class="v" data-out-year>$0.00</div></div>
    </div>
    <div class="split-box">
      <div class="split-head">
        <strong>Monthly Cost Breakdown (Input vs Output)</strong>
        <span>Live ratio</span>
      </div>
      <div class="split-bar">
        <div class="split-in" data-split-in-bar style="width:50%;"></div>
        <div class="split-out" data-split-out-bar style="width:50%;"></div>
      </div>
      <div class="split-legend">
        <span class="legend-item"><span class="sw sw-in"></span><span data-split-in-lbl>Input: $0.00/mo</span></span>
        <span class="legend-item"><span class="sw sw-out"></span><span data-split-out-lbl>Output: $0.00/mo</span></span>
      </div>
    </div>"""


def pick_featured_models(models, limit=8):
    top_provs = ["openai", "anthropic", "google", "deepseek", "x-ai", "meta-llama", "mistralai", "qwen"]
    skip_words = ("batch", "audio", "image", "embed", "guard", "moderation", "free", "online")
    featured = []
    for p in top_provs:
        for m in models:
            if m["provider_slug"] != p or m["is_free"]:
                continue
            if m["input_per_1m"] <= 0 or m["output_per_1m"] <= 0:
                continue
            if any(w in m["slug"] for w in skip_words):
                continue
            if m["context_length"] < 32000:
                continue
            featured.append(m)
            break
        if len(featured) >= limit:
            break
    return featured


def pick_compare_pairs(models, max_pairs=60):
    top_provs = ["openai", "anthropic", "google", "deepseek", "x-ai", "meta-llama", "mistralai", "qwen"]
    skip_words = ("batch", "audio", "image", "embed", "guard", "moderation", "free", "online")
    picked = []
    per_prov = defaultdict(int)
    for p in top_provs:
        for m in models:
            if m["provider_slug"] != p or m["is_free"]:
                continue
            if m["input_per_1m"] <= 0 or m["output_per_1m"] <= 0:
                continue
            if any(w in m["slug"] for w in skip_words):
                continue
            if m["context_length"] < 32000:
                continue
            picked.append(m)
            per_prov[p] += 1
            if per_prov[p] >= 2:
                break

    pairs = []
    for i in range(len(picked)):
        for j in range(i + 1, len(picked)):
            a, b = picked[i], picked[j]
            if a["provider_slug"] == b["provider_slug"]:
                continue
            pairs.append((a, b))
            if len(pairs) >= max_pairs:
                return pairs
    return pairs


def build():
    with open(os.path.join("data", "models.json"), "r", encoding="utf-8") as f:
        data = json.load(f)

    models = data["models"]
    updated_at = data["updated_at"]
    updated_date = updated_at[:10]
    ad_slot = '<div class="ad-slot"></div>' if ADSENSE_ID else ""

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "assets"), exist_ok=True)
    shutil.copyfile(os.path.join("templates", "style.css"), os.path.join(DIST, "assets", "style.css"))
    shutil.copyfile(os.path.join("templates", "app.js"), os.path.join(DIST, "assets", "app.js"))

    by_provider = defaultdict(list)
    for m in models:
        by_provider[m["provider_slug"]].append(m)

    featured_models = pick_featured_models(models, limit=8)
    pairs = pick_compare_pairs(models, max_pairs=60)
    model_pairs = defaultdict(list)
    for a, b in pairs:
        slug_cmp = f"{a['slug']}-vs-{b['slug']}"
        model_pairs[a["slug"]].append((slug_cmp, a, b))
        model_pairs[b["slug"]].append((slug_cmp, a, b))

    urls = []

    # 1) Home page
    options_html = "\n".join(
        f'<option value="{esc(m["slug"])}" data-in="{m["input_per_1m"]}" data-out="{m["output_per_1m"]}" data-label="{esc(m["name"])}">'
        f'{esc(m["name"])} ({fmt_usd(m["input_per_1m"])} / {fmt_usd(m["output_per_1m"])} per 1M)</option>'
        for m in models
    )
    quick_model_chips = "\n".join(
        f'<button type="button" class="qm-btn" data-pick-slug="{esc(m["slug"])}">'
        f'<span class="prov-dot" style="background:{prov_color(m["provider_slug"])};"></span>{esc(m["short_name"])}</button>'
        for m in featured_models
    )
    prov_options = "\n".join(
        f'<option value="{esc(ps)}">{esc(ms[0]["provider"])} ({len(ms)})</option>'
        for ps, ms in sorted(by_provider.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    )
    quick_filter_provs = [
        ("", "All"),
        ("__free__", "Free Only"),
    ] + [
        (ps, by_provider[ps][0]["provider"])
        for ps in ["openai", "anthropic", "google", "deepseek", "x-ai", "meta-llama", "mistralai", "qwen"]
        if ps in by_provider
    ]
    quick_filters_html = "\n".join(
        f'<button type="button" class="qf-btn{" active" if val == "" else ""}" data-qf="{esc(val)}">{esc(lbl)}</button>'
        for val, lbl in quick_filter_provs
    )

    rows_html = []
    for idx, m in enumerate(models):
        in_str = '<span class="badge-free">Free</span>' if m["is_free"] else fmt_usd(m["input_per_1m"])
        out_str = '<span class="badge-free">Free</span>' if m["is_free"] else fmt_usd(m["output_per_1m"])
        search_key = f"{m['name']} {m['id']} {m['provider']}".lower()
        pcol = prov_color(m["provider_slug"])
        rows_html.append(
            f'<tr data-rank="{idx}" data-search="{esc(search_key)}" data-provider="{esc(m["provider_slug"])}" '
            f'data-free="{"1" if m["is_free"] else "0"}" data-in="{m["input_per_1m"]}" '
            f'data-out="{m["output_per_1m"]}" data-ctx="{m["context_length"]}">'
            f'<td><a class="model-name" href="/models/{esc(m["slug"])}/">{esc(m["short_name"])}</a>'
            f'<div><span class="prov-sub"><span class="prov-dot" style="background:{pcol};"></span>{esc(m["provider"])}</span></div></td>'
            f'<td class="num">{in_str}</td>'
            f'<td class="num">{out_str}</td>'
            f'<td class="num">{fmt_ctx(m["context_length"])}</td>'
            f'<td><a class="calc-link" href="/models/{esc(m["slug"])}/">Calculate &rarr;</a></td>'
            f'</tr>'
        )

    cmp_cards = "\n".join(
        f'<a class="link-card" href="/compare/{esc(a["slug"])}-vs-{esc(b["slug"])}/">'
        f'<strong>{esc(a["short_name"])} vs {esc(b["short_name"])}</strong>'
        f'<small>{esc(a["provider"])} vs {esc(b["provider"])}</small></a>'
        for a, b in pairs[:18]
    )
    prov_cards = "\n".join(
        f'<a class="link-card" href="/providers/{esc(ps)}/">'
        f'<div class="lc-top"><span class="prov-dot" style="background:{prov_color(ps)};"></span><strong>{esc(ms[0]["provider"])}</strong></div>'
        f'<small>{len(ms)} models tracked &rarr;</small></a>'
        for ps, ms in sorted(by_provider.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:18]
    )

    home_body = f"""
    <div class="hero">
      <div class="eyebrow"><span class="pulse-dot"></span>Auto-refreshed daily &middot; {esc(updated_date)} UTC</div>
      <h1>AI &amp; LLM API <span class="grad">Cost Calculator</span> ({updated_date[:4]})</h1>
      <p class="sub">Compare live input/output token pricing and forecast monthly spend across <strong>{len(models)} AI models</strong> from OpenAI, Anthropic, Google, DeepSeek, Meta, and more.</p>
      <div class="meta-bar">
        <span class="pill accent">{len(models)} Total Models</span>
        <span class="pill">{data['paid_count']} Paid</span>
        <span class="pill good">{data['free_count']} Free</span>
        <span class="pill">{len(pairs)} Comparisons</span>
      </div>
    </div>

    <section class="card calc-card" data-calc="single">
      <div class="card-head">
        <h2>Quick API Cost Estimator</h2>
        <button type="button" class="copy-btn" data-copy-calc>Copy estimate</button>
      </div>
      <div class="chip-row-label">Popular Models</div>
      <div class="quick-models">{quick_model_chips}</div>
      {presets_html()}
      <div class="grid-2" style="margin-bottom:14px;">
        <div>
          <label for="home-model">Select AI Model ({len(models)} available)</label>
          <select id="home-model" data-model-select>{options_html}</select>
        </div>
        <div>
          <label for="home-req">Requests per Day</label>
          <input id="home-req" type="number" min="0" value="1000" data-req-day>
        </div>
      </div>
      <div class="grid-2">
        <div>
          <label for="home-in">Avg Input Tokens / Request</label>
          <input id="home-in" type="number" min="0" value="2000" data-in-tok>
        </div>
        <div>
          <label for="home-out">Avg Output Tokens / Request</label>
          <input id="home-out" type="number" min="0" value="600" data-out-tok>
        </div>
      </div>
      {calc_outputs_html()}
    </section>

    {ad_slot}

    <section class="card" id="pricing-table">
      <div class="card-head">
        <h2>All LLM API Pricing Table (<span id="visible-count">{len(models)}</span> models)</h2>
        <span class="pill">Click headers to sort</span>
      </div>
      <div class="quick-filters">{quick_filters_html}</div>
      <div class="table-controls">
        <input id="filter-search" type="search" placeholder="Search model, ID, or provider (e.g. gpt, claude, gemini, deepseek)...">
        <select id="filter-provider" aria-label="Filter by provider">
          <option value="">All Providers</option>
          <option value="__free__">Free Models Only</option>
          {prov_options}
        </select>
        <select id="filter-sort" aria-label="Sort models">
          <option value="default">Sort: Featured</option>
          <option value="in_asc">Input Price: Low to High</option>
          <option value="in_desc">Input Price: High to Low</option>
          <option value="out_asc">Output Price: Low to High</option>
          <option value="out_desc">Output Price: High to Low</option>
          <option value="ctx_desc">Context: Largest First</option>
          <option value="ctx_asc">Context: Smallest First</option>
        </select>
      </div>
      <div class="table-wrap collapsed" id="table-wrap">
        <table id="models-table">
          <thead>
            <tr>
              <th>Model</th>
              <th class="num" data-sort-col="in">Input / 1M <span class="sort-ind">↕</span></th>
              <th class="num" data-sort-col="out">Output / 1M <span class="sort-ind">↕</span></th>
              <th class="num" data-sort-col="ctx">Context <span class="sort-ind">↕</span></th>
              <th>Calculator</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
            <tr id="empty-row" hidden><td colspan="5" style="text-align:center;color:var(--text-3);padding:28px;">No models match your search filter.</td></tr>
          </tbody>
        </table>
      </div>
      <div class="table-footer-bar">
        <button type="button" id="toggle-table-height" class="expand-btn">Expand all {len(models)} models &darr;</button>
      </div>
    </section>

    <section id="comparisons">
      <h2>Popular Model Cost Comparisons</h2>
      <div class="link-grid">{cmp_cards}</div>
    </section>

    <section>
      <h2>Browse by AI Provider</h2>
      <div class="link-grid">{prov_cards}</div>
    </section>

    <section class="card" id="faq">
      <h2>How LLM API Token Pricing Works (FAQ)</h2>
      <div class="faq-list">
        <details class="faq-item" open>
          <summary>How do I calculate monthly AI API costs?</summary>
          <p>Most LLM APIs bill separately for input (prompt) tokens and output (completion) tokens per 1 million tokens. Monthly cost is <code>((Input Tokens &times; Input Rate + Output Tokens &times; Output Rate) / 1,000,000) &times; Requests per Day &times; 30</code>.</p>
        </details>
        <details class="faq-item">
          <summary>Roughly how many words is 1 million tokens?</summary>
          <p>In English, 1 token is roughly 0.75 words (about 4 characters), so 1 million tokens equals approximately 750,000 words. Source code, JSON, and non-English scripts generally use more tokens per word.</p>
        </details>
        <details class="faq-item">
          <summary>How often are model prices updated on {SITE_NAME}?</summary>
          <p>Our automated pipeline refreshes pricing and context window specifications across all {len(models)} tracked models every 24 hours. Last refresh: {esc(updated_date)} UTC.</p>
        </details>
      </div>
    </section>
    """
    home_ld = "\n  ".join([
        json_ld_tag({
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": SITE_NAME,
            "url": SITE_URL + "/",
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "All",
            "description": f"Live LLM API pricing table and token cost calculator covering {len(models)} AI models.",
        }),
        json_ld_tag({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "How do I calculate monthly LLM API costs?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Multiply daily input and output tokens by their respective per-1M token rates, divide by 1,000,000, and multiply by 30 days.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "How many words is 1 million tokens?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "In English text, 1 million tokens is approximately 750,000 words, or about 4 characters per token.",
                    },
                },
                {
                    "@type": "Question",
                    "name": f"How often are AI model prices updated on {SITE_NAME}?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": f"Pricing across all {len(models)} tracked models is refreshed automatically every 24 hours.",
                    },
                },
            ],
        }),
    ])
    write_file(
        "index.html",
        layout(
            f"AI & LLM API Cost Calculator — {len(models)} Models Compared ({updated_date[:4]})",
            f"Compare live API token pricing and calculate monthly costs across {len(models)} AI models from OpenAI, Anthropic, Google, DeepSeek, and more.",
            "/",
            home_body,
            updated_date,
            home_ld,
        ),
    )
    urls.append(("/", "1.0"))

    paid_sorted = sorted(
        [m for m in models if not m["is_free"] and (m["input_per_1m"] + m["output_per_1m"]) > 0],
        key=lambda x: x["input_per_1m"] + 3 * x["output_per_1m"],
    )

    # 2) Individual model pages
    for m in models:
        slug = m["slug"]
        in_p = m["input_per_1m"]
        out_p = m["output_per_1m"]
        blended = in_p + 3 * out_p
        est_1m = 0.75 * in_p + 0.25 * out_p
        pcol = prov_color(m["provider_slug"])

        vol_rows = []
        for label, tot in [("100K tokens", 100_000), ("1M tokens", 1_000_000), ("10M tokens", 10_000_000), ("100M tokens", 100_000_000)]:
            c_in = (tot * 0.75 / 1_000_000) * in_p
            c_out = (tot * 0.25 / 1_000_000) * out_p
            vol_rows.append(
                f"<tr><td>{label}</td><td class='num'>{fmt_usd(c_in)}</td>"
                f"<td class='num'>{fmt_usd(c_out)}</td><td class='num'><strong>{fmt_usd(c_in + c_out)}</strong></td></tr>"
            )

        alts = [x for x in paid_sorted if x["slug"] != slug and (x["input_per_1m"] + 3 * x["output_per_1m"]) <= blended]
        if len(alts) < 6:
            alts = [x for x in paid_sorted if x["slug"] != slug][:6]
        else:
            alts = alts[-6:]

        alt_cards = "\n".join(
            f'<a class="link-card" href="/models/{esc(x["slug"])}/">'
            f'<div class="lc-top"><span class="prov-dot" style="background:{prov_color(x["provider_slug"])};"></span><strong>{esc(x["short_name"])}</strong></div>'
            f'<small>{esc(x["provider"])} &middot; {fmt_usd(x["input_per_1m"])} / {fmt_usd(x["output_per_1m"])} per 1M</small></a>'
            for x in alts
        )

        cmp_section = ""
        if model_pairs.get(slug):
            links = "\n".join(
                f'<a class="link-card" href="/compare/{esc(cs)}/">'
                f'<strong>{esc(a["short_name"])} vs {esc(b["short_name"])}</strong>'
                f'<small>Side-by-side monthly cost calculator &rarr;</small></a>'
                for cs, a, b in model_pairs[slug][:6]
            )
            cmp_section = f"<section><h2>Compare {esc(m['short_name'])}</h2><div class='link-grid'>{links}</div></section>"

        desc_p = f"<p class='sub'>{esc(m['description'])}</p>" if m["description"] else ""
        price_summary = "Free tier ($0 / 1M tokens)" if m["is_free"] else f"{fmt_usd(in_p)} input / {fmt_usd(out_p)} output per 1M tokens"

        body = f"""
        <div class="breadcrumb"><a href="/">Home</a> <span>/</span> <a href="/providers/{esc(m['provider_slug'])}/">{esc(m['provider'])}</a> <span>/</span> <span>{esc(m['short_name'])}</span></div>
        <h1>{esc(m['name'])} API Pricing &amp; Cost Calculator</h1>
        {desc_p}
        <div class="meta-bar">
          <span class="pill good">Input: {fmt_usd(in_p)} / 1M</span>
          <span class="pill accent">Output: {fmt_usd(out_p)} / 1M</span>
          <span class="pill">Context: {fmt_ctx(m['context_length'])}</span>
          <span class="pill"><span class="prov-dot" style="background:{pcol};"></span>{esc(m['id'])}</span>
        </div>

        <section class="card calc-card" data-calc="single" data-in="{in_p}" data-out="{out_p}" data-model-name="{esc(m['name'])}">
          <div class="card-head">
            <h2>Calculate {esc(m['short_name'])} API Cost</h2>
            <button type="button" class="copy-btn" data-copy-calc>Copy estimate</button>
          </div>
          {presets_html()}
          <div class="grid-3">
            <div>
              <label for="m-in">Input Tokens / Request</label>
              <input id="m-in" type="number" min="0" value="2000" data-in-tok>
            </div>
            <div>
              <label for="m-out">Output Tokens / Request</label>
              <input id="m-out" type="number" min="0" value="600" data-out-tok>
            </div>
            <div>
              <label for="m-req">Requests / Day</label>
              <input id="m-req" type="number" min="0" value="1000" data-req-day>
            </div>
          </div>
          {calc_outputs_html()}
        </section>

        {ad_slot}

        <section class="card">
          <h2>Estimated Cost by Token Volume (75% Input / 25% Output)</h2>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Total Monthly Volume</th><th class="num">Input Cost</th><th class="num">Output Cost</th><th class="num">Estimated Total</th></tr>
              </thead>
              <tbody>{"".join(vol_rows)}</tbody>
            </table>
          </div>
        </section>

        {cmp_section}

        <section>
          <h2>Cheaper &amp; Comparable Alternatives</h2>
          <div class="link-grid">{alt_cards}</div>
        </section>
        """
        path = f"/models/{slug}/"
        ld = "\n  ".join([
            breadcrumb_ld([
                ("Home", "/"),
                (m["provider"], f"/providers/{m['provider_slug']}/"),
                (m["short_name"], path),
            ]),
            json_ld_tag({
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"How much does {m['name']} API cost?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"{m['name']} costs {price_summary} with a {fmt_ctx(m['context_length'])} context window as of {updated_date}.",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": f"How much is 1 million tokens on {m['name']}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Assuming a 75% input / 25% output mix, 1 million tokens on {m['name']} costs approximately {fmt_usd(est_1m)}.",
                        },
                    },
                ],
            }),
        ])
        write_file(
            f"models/{slug}/index.html",
            layout(
                f"{m['name']} API Pricing & Cost Calculator ({updated_date[:4]})",
                f"{m['name']} API costs {price_summary}. Use our free interactive calculator to estimate daily and monthly token spend.",
                path,
                body,
                updated_date,
                ld,
            ),
        )
        urls.append((path, "0.8"))

    # 3) Provider hub pages
    for ps, ms in by_provider.items():
        pname = ms[0]["provider"]
        pcol = prov_color(ps)
        p_rows = "\n".join(
            f'<tr><td><a class="model-name" href="/models/{esc(m["slug"])}/">{esc(m["short_name"])}</a></td>'
            f'<td class="num">{fmt_usd(m["input_per_1m"])}</td>'
            f'<td class="num">{fmt_usd(m["output_per_1m"])}</td>'
            f'<td class="num">{fmt_ctx(m["context_length"])}</td>'
            f'<td><a class="calc-link" href="/models/{esc(m["slug"])}/">Calculate &rarr;</a></td></tr>'
            for m in ms
        )
        p_body = f"""
        <div class="breadcrumb"><a href="/">Home</a> <span>/</span> <span>{esc(pname)}</span></div>
        <h1><span class="prov-dot" style="background:{pcol};width:12px;height:12px;margin-right:10px;vertical-align:middle;"></span>{esc(pname)} API Pricing ({len(ms)} Models)</h1>
        <p class="sub">Complete list of {esc(pname)} models with live input/output token pricing per 1 million tokens, updated {esc(updated_date)}.</p>
        <section class="card">
          <div class="table-wrap">
            <table>
              <thead><tr><th>Model</th><th class="num">Input / 1M</th><th class="num">Output / 1M</th><th class="num">Context</th><th>Calculator</th></tr></thead>
              <tbody>{p_rows}</tbody>
            </table>
          </div>
        </section>
        """
        path = f"/providers/{ps}/"
        p_ld = breadcrumb_ld([("Home", "/"), (pname, path)])
        write_file(
            f"providers/{ps}/index.html",
            layout(
                f"{pname} API Pricing — All {len(ms)} Models ({updated_date[:4]})",
                f"Compare live API token costs across all {len(ms)} {pname} AI models. Updated daily.",
                path,
                p_body,
                updated_date,
                p_ld,
            ),
        )
        urls.append((path, "0.7"))

    # 4) Side-by-side comparison pages
    for a, b in pairs:
        cs = f"{a['slug']}-vs-{b['slug']}"
        a_blend = 0.75 * a["input_per_1m"] + 0.25 * a["output_per_1m"]
        b_blend = 0.75 * b["input_per_1m"] + 0.25 * b["output_per_1m"]
        if a_blend < b_blend:
            cheaper_note = f"{a['short_name']} is cheaper on a 75/25 input/output mix ({fmt_usd(a_blend)} vs {fmt_usd(b_blend)} per 1M tokens)."
        elif b_blend < a_blend:
            cheaper_note = f"{b['short_name']} is cheaper on a 75/25 input/output mix ({fmt_usd(b_blend)} vs {fmt_usd(a_blend)} per 1M tokens)."
        else:
            cheaper_note = f"{a['short_name']} and {b['short_name']} have the same blended cost ({fmt_usd(a_blend)} per 1M tokens)."

        c_body = f"""
        <div class="breadcrumb"><a href="/">Home</a> <span>/</span> <a href="/#comparisons">Compare</a> <span>/</span> <span>{esc(a['short_name'])} vs {esc(b['short_name'])}</span></div>
        <h1>{esc(a['short_name'])} vs {esc(b['short_name'])} API Cost Comparison</h1>
        <p class="sub">Compare live token pricing, context windows, and projected monthly API spend between {esc(a['name'])} and {esc(b['name'])}.</p>

        <section class="card calc-card" data-calc="compare"
          data-a-in="{a['input_per_1m']}" data-a-out="{a['output_per_1m']}" data-a-name="{esc(a['short_name'])}"
          data-b-in="{b['input_per_1m']}" data-b-out="{b['output_per_1m']}" data-b-name="{esc(b['short_name'])}">
          <div class="card-head">
            <h2>Monthly Cost Difference Calculator</h2>
            <button type="button" class="copy-btn" data-copy-compare>Copy comparison</button>
          </div>
          {presets_html()}
          <div class="grid-3">
            <div><label>Input Tokens / Request</label><input type="number" min="0" value="2000" data-in-tok></div>
            <div><label>Output Tokens / Request</label><input type="number" min="0" value="600" data-out-tok></div>
            <div><label>Requests / Day</label><input type="number" min="0" value="1000" data-req-day></div>
          </div>
          <div class="grid-3" style="margin-top:16px;">
            <div class="stat"><div class="k">{esc(a['short_name'])} / Month</div><div class="v" data-a-month>$0.00</div></div>
            <div class="stat"><div class="k">{esc(b['short_name'])} / Month</div><div class="v" data-b-month>$0.00</div></div>
            <div class="stat highlight"><div class="k">Cost Winner</div><div class="v" style="font-size:1.02rem;" data-verdict>-</div></div>
          </div>
          <div class="cmp-bars">
            <div>
              <div class="cmp-row-meta"><strong>{esc(a['short_name'])}</strong><span data-a-bar-val>$0.00/mo</span></div>
              <div class="cmp-track"><div class="cmp-fill-a" data-a-bar style="width:0%;"></div></div>
            </div>
            <div>
              <div class="cmp-row-meta"><strong>{esc(b['short_name'])}</strong><span data-b-bar-val>$0.00/mo</span></div>
              <div class="cmp-track"><div class="cmp-fill-b" data-b-bar style="width:0%;"></div></div>
            </div>
          </div>
        </section>

        {ad_slot}

        <section class="card">
          <h2>Pricing &amp; Spec Breakdown</h2>
          <p class="sub" style="margin-top:0;">{esc(cheaper_note)}</p>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Metric</th><th>{esc(a['name'])}</th><th>{esc(b['name'])}</th></tr></thead>
              <tbody>
                <tr><td>Provider</td><td><a href="/providers/{esc(a['provider_slug'])}/">{esc(a['provider'])}</a></td><td><a href="/providers/{esc(b['provider_slug'])}/">{esc(b['provider'])}</a></td></tr>
                <tr><td>Input / 1M Tokens</td><td class="num" style="text-align:left;">{fmt_usd(a['input_per_1m'])}</td><td class="num" style="text-align:left;">{fmt_usd(b['input_per_1m'])}</td></tr>
                <tr><td>Output / 1M Tokens</td><td class="num" style="text-align:left;">{fmt_usd(a['output_per_1m'])}</td><td class="num" style="text-align:left;">{fmt_usd(b['output_per_1m'])}</td></tr>
                <tr><td>Context Window</td><td class="num" style="text-align:left;">{fmt_ctx(a['context_length'])}</td><td class="num" style="text-align:left;">{fmt_ctx(b['context_length'])}</td></tr>
                <tr><td>Dedicated Calculator</td><td><a class="calc-link" href="/models/{esc(a['slug'])}/">Open calculator &rarr;</a></td><td><a class="calc-link" href="/models/{esc(b['slug'])}/">Open calculator &rarr;</a></td></tr>
              </tbody>
            </table>
          </div>
        </section>
        """
        path = f"/compare/{cs}/"
        c_ld = "\n  ".join([
            breadcrumb_ld([
                ("Home", "/"),
                (f"{a['short_name']} vs {b['short_name']}", path),
            ]),
            json_ld_tag({
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"Which API is cheaper, {a['short_name']} or {b['short_name']}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"{cheaper_note} {a['short_name']} is {fmt_usd(a['input_per_1m'])}/{fmt_usd(a['output_per_1m'])} per 1M input/output tokens, while {b['short_name']} is {fmt_usd(b['input_per_1m'])}/{fmt_usd(b['output_per_1m'])}.",
                        },
                    }
                ],
            }),
        ])
        write_file(
            f"compare/{cs}/index.html",
            layout(
                f"{a['short_name']} vs {b['short_name']} API Pricing & Cost Calculator",
                f"Side-by-side API token cost comparison between {a['name']} and {b['name']}. Calculate monthly savings instantly.",
                path,
                c_body,
                updated_date,
                c_ld,
            ),
        )
        urls.append((path, "0.75"))

    # 5) About & Privacy pages
    about_body = f"""
    <div class="breadcrumb"><a href="/">Home</a> <span>/</span> <span>About</span></div>
    <h1>About {SITE_NAME}</h1>
    <div class="card">
      <p>{SITE_NAME} is an automated, independent, free reference tool designed for developers, founders, and AI engineers to estimate and compare Large Language Model (LLM) API token costs.</p>
      <h2>Methodology</h2>
      <p>Model pricing and context window specifications are synchronized automatically every 24 hours from publicly available model catalog endpoints. All cost projections use the standard formula: <code>(Input Tokens / 1,000,000 &times; Input Rate) + (Output Tokens / 1,000,000 &times; Output Rate)</code>.</p>
      <p>Actual provider invoices may vary due to prompt caching discounts, batch API pricing, regional tiers, or recent rate changes. Always verify mission-critical budgets with official provider billing dashboards.</p>
    </div>
    """
    write_file(
        "about/index.html",
        layout(
            f"About {SITE_NAME}",
            f"Methodology and data sources behind {SITE_NAME}.",
            "/about/",
            about_body,
            updated_date,
            breadcrumb_ld([("Home", "/"), ("About", "/about/")]),
        ),
    )
    urls.append(("/about/", "0.4"))

    if ADSENSE_ID:
        privacy_extra = """
      <h2>Advertising &amp; Analytics</h2>
      <p>This site may display third-party advertisements (such as Google AdSense) and use aggregated, privacy-friendly traffic analytics. Third-party ad networks may use cookies to serve ads based on prior visits to this or other websites. Users can opt out of personalized advertising through Google Ads Settings.</p>"""
    else:
        privacy_extra = f"""
      <h2>Non-Commercial &amp; Privacy-First Analytics</h2>
      <p>{SITE_NAME} is operated as a free, non-commercial informational reference tool. We do not display advertisements, run third-party ad trackers, or sell user data.</p>"""

    privacy_body = f"""
    <div class="breadcrumb"><a href="/">Home</a> <span>/</span> <span>Privacy Policy</span></div>
    <h1>Privacy Policy</h1>
    <div class="card">
      <p>Last updated: {esc(updated_date)}</p>
      <p>{SITE_NAME} performs all API cost calculations locally in your web browser. We do not collect, store, or transmit the numbers or prompts you enter into the calculators.</p>{privacy_extra}
    </div>
    """
    write_file(
        "privacy/index.html",
        layout(
            f"Privacy Policy — {SITE_NAME}",
            f"Privacy policy for {SITE_NAME}.",
            "/privacy/",
            privacy_body,
            updated_date,
            breadcrumb_ld([("Home", "/"), ("Privacy Policy", "/privacy/")]),
        ),
    )
    urls.append(("/privacy/", "0.3"))

    # 6) 404 page
    not_found_body = """
    <h1>Page Not Found (404)</h1>
    <div class="card">
      <p>The model or comparison page you requested could not be found. Models are updated daily as providers release or retire endpoints.</p>
      <p><a class="calc-link" href="/">&larr; Return to AI Cost Calculator</a></p>
    </div>
    """
    write_file(
        "404.html",
        layout(
            f"Page Not Found — {SITE_NAME}",
            f"Return to {SITE_NAME} LLM API cost calculator.",
            "/404.html",
            not_found_body,
            updated_date,
            extra_head='<meta name="robots" content="noindex">',
        ),
    )

    # 7) llms.txt for AI search engines
    llms_lines = [
        f"# {SITE_NAME}",
        "",
        f"> Automated daily LLM API pricing tracker and token cost calculator covering {len(models)} AI models. Updated {updated_date} UTC.",
        "",
        "## Core Pages",
        f"- [Main Calculator & Full Pricing Table]({SITE_URL}/)",
        f"- [About & Methodology]({SITE_URL}/about/)",
        f"- [XML Sitemap]({SITE_URL}/sitemap.xml)",
        "",
        "## Featured Models (Input / Output per 1M tokens)",
    ]
    for m in models[:40]:
        llms_lines.append(
            f"- [{m['name']}]({SITE_URL}/models/{m['slug']}/): "
            f"{fmt_usd(m['input_per_1m'])} input / {fmt_usd(m['output_per_1m'])} output, {fmt_ctx(m['context_length'])} context"
        )
    llms_lines += ["", "## Top Comparisons"]
    for a, b in pairs[:20]:
        llms_lines.append(
            f"- [{a['short_name']} vs {b['short_name']}]({SITE_URL}/compare/{a['slug']}-vs-{b['slug']}/)"
        )
    write_file("llms.txt", "\n".join(llms_lines) + "\n")

    # 8) sitemap.xml & robots.txt
    sm_items = "\n".join(
        f"  <url><loc>{esc(SITE_URL + path)}</loc><lastmod>{updated_date}</lastmod><priority>{prio}</priority></url>"
        for path, prio in urls
    )
    write_file(
        "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sm_items}\n</urlset>\n",
    )
    write_file("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"BUILD OK! Generated {len(urls)} pages + llms.txt + 404.html in '{DIST}/'")
    print(f"  - Models: {len(models)} | Providers: {len(by_provider)} | Comparisons: {len(pairs)}")


if __name__ == "__main__":
    build()