"""Transparent, rule-based risk scoring.

Every flag carries the metric, the threshold and the data source, so the
memo is auditable line by line. No black-box model, no invented numbers:
missing fields produce an explicit "unknown" flag instead of a guess.
"""
from datetime import datetime, timezone


def _f(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def pool_age_hours(pool_attrs, now=None):
    ts = pool_attrs.get("pool_created_at")
    if not ts:
        return None
    try:
        created = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    now = now or datetime.now(timezone.utc)
    return max(0.0, (now - created).total_seconds() / 3600.0)


def score_pool(attrs):
    """Score one pool 0-100 (higher = safer). Returns (score, flags)."""
    score = 100
    flags = []

    reserve = _f(attrs.get("reserve_in_usd"))
    volume = _f((attrs.get("volume_usd") or {}).get("h24"))
    change = _f((attrs.get("price_change_percentage") or {}).get("h24"))
    tx = (attrs.get("transactions") or {}).get("h24") or {}
    buys, sells = _f(tx.get("buys")), _f(tx.get("sells"))
    age_h = pool_age_hours(attrs)

    def flag(level, text, points):
        nonlocal score
        score -= points
        flags.append({"level": level, "text": text, "points": -points})

    if reserve is None:
        flag("unknown", "Liquidity (reserve_in_usd) not reported by API", 10)
    elif reserve < 2_000:
        flag("critical", f"Liquidity only ${reserve:,.0f} (< $2k): exit may be impossible", 35)
    elif reserve < 10_000:
        flag("high", f"Thin liquidity ${reserve:,.0f} (< $10k)", 22)
    elif reserve < 50_000:
        flag("medium", f"Modest liquidity ${reserve:,.0f} (< $50k)", 10)

    if age_h is None:
        flag("unknown", "Pool creation time not reported", 5)
    elif age_h < 2:
        flag("critical", f"Pool is {age_h:.1f}h old (< 2h): no track record", 25)
    elif age_h < 24:
        flag("high", f"Pool is {age_h:.1f}h old (< 24h)", 15)
    elif age_h < 72:
        flag("medium", f"Pool is {age_h:.0f}h old (< 3 days)", 6)

    if reserve and volume is not None:
        ratio = volume / reserve if reserve else 0
        if ratio > 20:
            flag("high", f"24h volume is {ratio:.0f}x liquidity: wash-trading / churn pattern", 18)
        elif ratio > 8:
            flag("medium", f"24h volume is {ratio:.1f}x liquidity: very hot, unstable", 8)
        elif ratio < 0.05:
            flag("medium", f"24h volume only {ratio:.2f}x liquidity: near-dead pool", 8)

    if change is not None:
        if change > 300:
            flag("high", f"Price +{change:.0f}% in 24h: vertical move, dump risk", 15)
        elif change > 100:
            flag("medium", f"Price +{change:.0f}% in 24h: extended", 7)
        elif change < -50:
            flag("high", f"Price {change:.0f}% in 24h: possible rug / collapse", 15)

    if buys is not None and sells is not None and (buys + sells) > 20:
        sell_share = sells / (buys + sells)
        if sell_share > 0.65:
            flag("medium", f"Sells are {sell_share:.0%} of 24h trades: distribution pressure", 8)

    return max(0, score), flags


def score_token_info(info_attrs):
    """Score token-level safety signals. Returns (score, flags)."""
    score = 100
    flags = []

    def flag(level, text, points):
        nonlocal score
        score -= points
        flags.append({"level": level, "text": text, "points": -points})

    # Live API returns "yes"/"no"/"unknown" strings (or an authority address);
    # mock data uses bool/None. Normalize both.
    honeypot = info_attrs.get("is_honeypot")
    if honeypot is True or (isinstance(honeypot, str) and honeypot.lower() == "yes"):
        flag("critical", "Honeypot flag set by CoinGecko/GT: selling may be blocked", 60)
    elif isinstance(honeypot, str) and honeypot.lower() == "unknown":
        flag("unknown", "Honeypot status unknown per CoinGecko/GT", 5)

    def authority_active(v):
        if not v:
            return False
        return not (isinstance(v, str) and v.lower() in ("no", "none", "revoked"))

    if authority_active(info_attrs.get("mint_authority")):
        flag("high", "Mint authority still active: supply can be inflated", 20)
    if authority_active(info_attrs.get("freeze_authority")):
        flag("high", "Freeze authority still active: wallets can be frozen", 20)

    holders = info_attrs.get("holders") or {}
    dist = holders.get("distribution_percentage") or {}
    top10 = _f(dist.get("top_10"))
    if top10 is None:
        flag("unknown", "Top-10 holder concentration not reported", 8)
    elif top10 > 60:
        flag("critical", f"Top 10 holders own {top10:.1f}% (> 60%): dump risk", 30)
    elif top10 > 40:
        flag("high", f"Top 10 holders own {top10:.1f}% (> 40%)", 18)
    elif top10 > 25:
        flag("medium", f"Top 10 holders own {top10:.1f}% (> 25%)", 8)

    count = _f(holders.get("count"))
    if count is not None and count < 200:
        flag("high", f"Only {count:.0f} holders (< 200)", 12)

    gt = _f(info_attrs.get("gt_score"))
    if gt is not None and gt < 40:
        flag("high", f"GT Score {gt:.0f}/100 (< 40)", 15)
    elif gt is not None and gt < 60:
        flag("medium", f"GT Score {gt:.0f}/100 (< 60)", 6)

    return max(0, score), flags


def verdict(score):
    if score >= 75:
        return "LOWER RISK (still verify manually)"
    if score >= 55:
        return "MEDIUM RISK - size small, set exit rules first"
    if score >= 35:
        return "HIGH RISK - most such tokens go to zero"
    return "EXTREME RISK - do not touch without new evidence"
