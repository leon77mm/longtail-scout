# LongTail Scout — Solana Token Due-Diligence Agent

> Superteam **Long Tail** hackathon (CoinGecko API on Solana) · **AI Agents** track
> Built during the hackathon window (Dec 2026).

Paste a Solana token mint → get an auditable due-diligence memo in seconds:
liquidity, pool age, holder concentration, mint/freeze authority, honeypot
flag, volume/liquidity churn, buy/sell pressure — scored by transparent
rules, with **every figure tied to the CoinGecko endpoint it came from**.
Or let the agent scout brand-new Solana pools and rank them by risk.

Most new Solana tokens go to zero. Traders don't need another price chart;
they need a fast, honest answer to *"what could kill this token, and what's
the evidence?"* LongTail Scout writes that memo.

## Quick start (zero dependencies, Python 3.10+)

```bash
git clone <this-repo>
cd long-tail-hackathon

# 1) Offline demo — bundled, clearly-labeled MOCK data, no key, no network
python3 scout.py check --mock
python3 scout.py scout --mock

# 2) Live data with a CoinGecko API key (Analyst plan from the hackathon)
export COINGECKO_API_KEY=CG-your_key_here
export COINGECKO_PLAN=pro          # Analyst/Lite/Pro key; omit for a Demo key
python3 scout.py check <SOLANA_TOKEN_MINT>
python3 scout.py scout --min-liquidity 10000

# 3) Web demo
python3 scout.py serve --port 8000   # http://127.0.0.1:8000
```

No key at all? Live mode falls back to the keyless public GeckoTerminal API
(same JSON shapes, strict rate limit), so the demo still runs end-to-end.

**Never commit an API key.** Keys are read from environment variables only;
`.env*` is git-ignored.

## What it does

| Command | Output |
|---|---|
| `check <mint>` | Due-diligence memo: verdict score 0–100, key figures, token-level flags, per-pool flags, data sources |
| `scout` | New Solana pools (last 48h) filtered by liquidity, ranked safest-first with flags |
| `serve` | Local web UI for both of the above |
| `--json` | Machine-readable output for bots / pipelines |

### Risk model (transparent, rule-based)

Token level (55% of score): honeypot flag, mint/freeze authority still
active, top-10 holder concentration, holder count, GT Score.
Best pool (45%): liquidity depth, pool age, 24h volume ÷ liquidity churn
(wash-trading pattern), vertical price moves, sell-share of trades.
Missing API fields produce an explicit `unknown` flag — the agent never
invents a number. Mock output is stamped **MOCK** in the header.

## How CoinGecko data is used (core of the product)

| Endpoint | Used for |
|---|---|
| `GET /onchain/networks/solana/tokens/{mint}?include=top_pools` | price, market cap, FDV, total liquidity, 24h volume |
| `GET /onchain/networks/solana/tokens/{mint}/info` | GT Score, holder count, top-10 distribution, mint/freeze authority, honeypot |
| `GET /onchain/networks/solana/tokens/{mint}/pools` | per-pool liquidity, age, volume, price change, buys/sells |
| `GET /onchain/networks/solana/new_pools?include=base_token,dex` | autonomous new-pool scouting |

Key handling: `COINGECKO_PLAN=pro` → `pro-api.coingecko.com` +
`x-cg-pro-api-key` (Analyst plan); otherwise Demo key on
`api.coingecko.com` + `x-cg-demo-api-key`.

## How Solana is used

Everything is Solana-native: token mints, DEX pools (Raydium / Orca /
Meteora / Pump.fun etc. as indexed by CoinGecko onchain), Solana-specific
safety signals (mint & freeze authority), and new-pool discovery on the
`solana` network.

## Architecture

```
scout.py            CLI + stdlib web server (no framework)
agent/client.py     CoinGecko onchain client: pro / demo / keyless / mock
agent/risk.py       Transparent scoring rules (pure functions, unit-tested)
agent/report.py     Memo & scout-brief builders (Markdown + JSON)
agent/mock_data.py  Labeled sample payloads in real API shape
web/index.html      Single-file demo UI
tests/              Offline unit tests (mock flow + risk rules)
```

## Tests

```bash
python3 -m unittest discover tests -v
```

## Live evidence (verified 2026-12-14)

Tested live against the CoinGecko **Analyst plan** (hackathon access) on
2026-12-14 — not mock data:

- `check` on Wrapped SOL
  (`So11111111111111111111111111111111111111112`) → **84/100, LOWER RISK**,
  with real holders, GT Score, mint/freeze authority and per-pool flags.
  Full output: [`examples/live-analyst-check.txt`](examples/live-analyst-check.txt)
- `scout --min-liquidity 10000` → live new-pool brief ranked safest-first.
  Full output: [`examples/live-scout-2026-12-14.txt`](examples/live-scout-2026-12-14.txt)
- Earlier keyless GeckoTerminal fallback runs:
  [`examples/live-keyless-check.txt`](examples/live-keyless-check.txt),
  [`examples/live-keyless-scout.txt`](examples/live-keyless-scout.txt)

**Live demo:** https://leon77mm.github.io/longtail-scout/web/static-demo.html
(browser-direct, no install)
**Demo video (79s):** https://youtu.be/GwA3mjcWXjI

## Roadmap

- Watchlist mode: re-check saved mints on a schedule, diff the memo, alert
  only on material change (liquidity pulled, authority changed, top-10 up).
- Telegram/Discord bot front-end over the same `--json` core.
- Analyst-plan `top_holders` endpoint for exact holder distribution.

## Disclaimer

Rule-based screening for research, **not financial advice**. Scores describe
observable risk signals at query time; always verify on-chain before trading.
