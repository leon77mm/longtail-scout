"""Clearly-labeled MOCK payloads in CoinGecko onchain (GeckoTerminal) JSON shape.

Used only in --mock / demo mode so judges can run the full flow without an
API key. Every report generated from this data is stamped MOCK.
"""
from datetime import datetime, timedelta, timezone


def _iso(hours_ago):
    return (datetime.now(timezone.utc) - timedelta(hours=hours_ago)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


MOCK_TOKEN_ADDRESS = "DeMoCat1111111111111111111111111111111111111"


def mock_token():
    return {
        "data": {
            "id": "solana_" + MOCK_TOKEN_ADDRESS,
            "type": "token",
            "attributes": {
                "name": "DemoCat (MOCK)",
                "symbol": "DEMO",
                "address": MOCK_TOKEN_ADDRESS,
                "decimals": 6,
                "total_supply": "1000000000000000",
                "price_usd": "0.00042",
                "fdv_usd": "420000",
                "market_cap_usd": "310000",
                "total_reserve_in_usd": "38500",
                "volume_usd": {"h24": "96400"},
            },
        }
    }


def mock_token_info():
    return {
        "data": {
            "id": "solana_" + MOCK_TOKEN_ADDRESS,
            "type": "token_info",
            "attributes": {
                "gt_score": 62.5,
                "holders": {"count": 1843, "distribution_percentage": {"top_10": "38.2"}},
                "mint_authority": None,
                "freeze_authority": None,
                "is_honeypot": False,
            },
        }
    }


def mock_pools():
    return {
        "data": [
            {
                "id": "solana_mockpool1",
                "type": "pool",
                "attributes": {
                    "name": "DEMO / SOL",
                    "address": "MockPool11111111111111111111111111111111111",
                    "pool_created_at": _iso(31),
                    "reserve_in_usd": "34100",
                    "volume_usd": {"h24": "88200"},
                    "price_change_percentage": {"h24": "142.6"},
                    "transactions": {"h24": {"buys": 412, "sells": 356}},
                    "base_token_price_usd": "0.00042",
                },
            },
            {
                "id": "solana_mockpool2",
                "type": "pool",
                "attributes": {
                    "name": "DEMO / USDC",
                    "address": "MockPool22222222222222222222222222222222222",
                    "pool_created_at": _iso(9),
                    "reserve_in_usd": "4400",
                    "volume_usd": {"h24": "8200"},
                    "price_change_percentage": {"h24": "38.1"},
                    "transactions": {"h24": {"buys": 61, "sells": 74}},
                    "base_token_price_usd": "0.00041",
                },
            },
        ]
    }


def mock_new_pools():
    base = mock_pools()["data"]
    extra = [
        {
            "id": "solana_mockpool3",
            "type": "pool",
            "attributes": {
                "name": "RUGX / SOL",
                "address": "MockPool33333333333333333333333333333333333",
                "pool_created_at": _iso(0.7),
                "reserve_in_usd": "950",
                "volume_usd": {"h24": "210000"},
                "price_change_percentage": {"h24": "890.0"},
                "transactions": {"h24": {"buys": 980, "sells": 210}},
                "base_token_price_usd": "0.0011",
            },
        },
        {
            "id": "solana_mockpool4",
            "type": "pool",
            "attributes": {
                "name": "STEADY / SOL",
                "address": "MockPool44444444444444444444444444444444444",
                "pool_created_at": _iso(46),
                "reserve_in_usd": "128000",
                "volume_usd": {"h24": "54000"},
                "price_change_percentage": {"h24": "6.4"},
                "transactions": {"h24": {"buys": 388, "sells": 371}},
                "base_token_price_usd": "0.85",
            },
        },
    ]
    return {"data": extra + base}
