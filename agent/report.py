"""Build due-diligence memos and new-pool scout briefs.

Every figure in the output names its source endpoint. Mock runs are stamped
MOCK in the header so sample output can never be mistaken for live data.
"""
from datetime import datetime, timezone

from . import risk


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _money(v):
    v = _f(v)
    if v is None:
        return "n/a"
    if v != 0 and abs(v) < 0.01:
        return f"${v:.8f}".rstrip("0")
    return f"${v:,.2f}" if v < 10 else f"${v:,.0f}"


def check_token(client, address):
    token_payload, src_token = client.token(address)
    info_payload, src_info = client.token_info(address)
    pools_payload, src_pools = client.token_pools(address)

    t = (token_payload.get("data") or {}).get("attributes") or {}
    info = (info_payload.get("data") or {}).get("attributes") or {}
    pools = pools_payload.get("data") or []

    pool_results = []
    for p in pools:
        attrs = p.get("attributes") or {}
        s, flags = risk.score_pool(attrs)
        pool_results.append({"attrs": attrs, "score": s, "flags": flags})
    pool_results.sort(key=lambda r: _f(r["attrs"].get("reserve_in_usd")) or 0, reverse=True)

    info_score, info_flags = risk.score_token_info(info)
    best_pool_score = pool_results[0]["score"] if pool_results else 0
    # Token safety weighs more than the single best pool.
    overall = round(0.55 * info_score + 0.45 * best_pool_score)

    return {
        "address": address,
        "mock": client.mock,
        "source_label": client.source_label if not client.mock else "MOCK sample data",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "token": t,
        "info": info,
        "pools": pool_results,
        "info_score": info_score,
        "info_flags": info_flags,
        "overall_score": overall,
        "verdict": risk.verdict(overall),
        "sources": [src_token, src_info, src_pools],
    }


def memo_markdown(r):
    t, info = r["token"], r["info"]
    holders = info.get("holders") or {}
    dist = holders.get("distribution_percentage") or {}
    lines = []
    stamp = " **[MOCK DATA - demo only]**" if r["mock"] else ""
    lines.append(f"# Token Due-Diligence Memo{stamp}")
    lines.append("")
    lines.append(f"**{t.get('name', 'Unknown')} ({t.get('symbol', '?')})**  ")
    lines.append(f"Mint: `{r['address']}`  ")
    lines.append(f"Generated: {r['generated_at']} | Source: {r['source_label']}")
    lines.append("")
    lines.append(f"## Verdict: {r['overall_score']}/100 - {r['verdict']}")
    lines.append("")
    lines.append("## Key figures (CoinGecko onchain, Solana)")
    lines.append(f"- Price: {_money(t.get('price_usd'))}")
    lines.append(f"- Market cap: {_money(t.get('market_cap_usd'))} | FDV: {_money(t.get('fdv_usd'))}")
    lines.append(f"- Total liquidity (reserve): {_money(t.get('total_reserve_in_usd'))}")
    lines.append(f"- 24h volume: {_money((t.get('volume_usd') or {}).get('h24'))}")
    lines.append(f"- Holders: {holders.get('count', 'n/a')} | Top-10 share: {dist.get('top_10', 'n/a')}%")
    lines.append(f"- GT Score: {info.get('gt_score', 'n/a')}/100")
    lines.append(f"- Mint authority: {info.get('mint_authority') or 'revoked/none'} | "
                 f"Freeze authority: {info.get('freeze_authority') or 'revoked/none'} | "
                 f"Honeypot: {info.get('is_honeypot')}")
    lines.append("")
    lines.append(f"## Token-level flags (score {r['info_score']}/100)")
    if r["info_flags"]:
        for f in r["info_flags"]:
            lines.append(f"- [{f['level'].upper()}] {f['text']} ({f['points']} pts)")
    else:
        lines.append("- None triggered.")
    lines.append("")
    lines.append("## Pools (by liquidity)")
    for pr in r["pools"]:
        a = pr["attrs"]
        age = risk.pool_age_hours(a)
        age_txt = f"{age:.1f}h" if age is not None else "n/a"
        lines.append(f"### {a.get('name', 'pool')} - score {pr['score']}/100")
        lines.append(f"- Pool: `{a.get('address', '')}` | Age: {age_txt} | "
                     f"Liquidity: {_money(a.get('reserve_in_usd'))} | "
                     f"24h volume: {_money((a.get('volume_usd') or {}).get('h24'))} | "
                     f"24h change: {(a.get('price_change_percentage') or {}).get('h24', 'n/a')}%")
        for f in pr["flags"]:
            lines.append(f"  - [{f['level'].upper()}] {f['text']} ({f['points']} pts)")
        if not pr["flags"]:
            lines.append("  - No flags triggered.")
    if not r["pools"]:
        lines.append("- No pools returned by API.")
    lines.append("")
    lines.append("## Data sources")
    for s in dict.fromkeys(r["sources"]):
        lines.append(f"- {s}")
    lines.append("")
    lines.append("> Rule-based screening, not financial advice. Verify on-chain before any trade.")
    return "\n".join(lines) + "\n"


def scout(client, min_liquidity=5000, limit=10):
    payload, src = client.new_pools()
    rows = []
    for p in payload.get("data") or []:
        a = p.get("attributes") or {}
        reserve = _f(a.get("reserve_in_usd")) or 0
        if reserve < min_liquidity:
            continue
        s, flags = risk.score_pool(a)
        rows.append({"attrs": a, "score": s, "flags": flags})
    rows.sort(key=lambda r: r["score"], reverse=True)
    return {
        "mock": client.mock,
        "source_label": client.source_label if not client.mock else "MOCK sample data",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "min_liquidity": min_liquidity,
        "rows": rows[:limit],
        "source": src,
    }


def scout_markdown(r):
    stamp = " **[MOCK DATA - demo only]**" if r["mock"] else ""
    lines = [f"# Solana New-Pool Scout Brief{stamp}", "",
             f"Generated: {r['generated_at']} | Source: {r['source_label']} | "
             f"Filter: liquidity >= ${r['min_liquidity']:,.0f}", ""]
    if not r["rows"]:
        lines.append("No new pools passed the liquidity filter.")
    for i, row in enumerate(r["rows"], 1):
        a = row["attrs"]
        age = risk.pool_age_hours(a)
        age_txt = f"{age:.1f}h" if age is not None else "n/a"
        lines.append(f"## {i}. {a.get('name', 'pool')} - score {row['score']}/100 "
                     f"({risk.verdict(row['score'])})")
        lines.append(f"- Pool: `{a.get('address', '')}` | Age: {age_txt} | "
                     f"Liquidity: {_money(a.get('reserve_in_usd'))} | "
                     f"24h volume: {_money((a.get('volume_usd') or {}).get('h24'))} | "
                     f"24h change: {(a.get('price_change_percentage') or {}).get('h24', 'n/a')}%")
        for f in row["flags"]:
            lines.append(f"  - [{f['level'].upper()}] {f['text']} ({f['points']} pts)")
        if not row["flags"]:
            lines.append("  - No flags triggered.")
        lines.append("")
    lines.append(f"Data source: {r['source']}")
    lines.append("> Rule-based screening, not financial advice.")
    return "\n".join(lines) + "\n"
