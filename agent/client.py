"""CoinGecko onchain API client (Solana), stdlib only.

Modes:
  mock  -> bundled, clearly-labeled sample payloads (no network)
  live  -> CoinGecko API. Key from COINGECKO_API_KEY env var:
             COINGECKO_PLAN=pro   Analyst/Lite/Pro key -> pro-api.coingecko.com
                                  header x-cg-pro-api-key
             COINGECKO_PLAN=demo  Demo key (default)   -> api.coingecko.com
                                  header x-cg-demo-api-key
           No key -> keyless public GeckoTerminal API (same JSON shapes,
           strict rate limit), so a judge can still try it live.

Never hard-code a key. Keys are read from the environment only.
"""
import json
import os
import urllib.error
import urllib.request

from . import mock_data

NETWORK = "solana"


class CoinGeckoError(RuntimeError):
    pass


class CoinGeckoClient:
    def __init__(self, mock=False, api_key=None, plan=None, timeout=20):
        self.mock = mock
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.plan = (plan or os.environ.get("COINGECKO_PLAN", "demo")).lower()
        self.timeout = timeout
        if self.api_key and self.plan == "pro":
            self.base = "https://pro-api.coingecko.com/api/v3/onchain"
            self.header = ("x-cg-pro-api-key", self.api_key)
            self.source_label = "CoinGecko Pro API (Analyst plan)"
        elif self.api_key:
            self.base = "https://api.coingecko.com/api/v3/onchain"
            self.header = ("x-cg-demo-api-key", self.api_key)
            self.source_label = "CoinGecko Demo API"
        else:
            # GeckoTerminal public API: same shapes, paths without /onchain prefix.
            self.base = "https://api.geckoterminal.com/api/v2"
            self.header = None
            self.source_label = "GeckoTerminal public API (keyless fallback, rate-limited)"

    def _get(self, path):
        url = self.base + path
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        if self.header:
            req.add_header(self.header[0], self.header[1])
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            raise CoinGeckoError(f"HTTP {e.code} for {path}: {body}") from e
        except Exception as e:  # network, DNS, timeout
            raise CoinGeckoError(f"Request failed for {path}: {e}") from e

    # --- endpoints -------------------------------------------------------
    def token(self, address):
        if self.mock:
            return mock_data.mock_token(), "MOCK data (bundled sample)"
        path = f"/networks/{NETWORK}/tokens/{address}?include=top_pools"
        return self._get(path), f"GET {path}"

    def token_info(self, address):
        """GT Score, holders, mint/freeze authority, honeypot flag."""
        if self.mock:
            return mock_data.mock_token_info(), "MOCK data (bundled sample)"
        path = f"/networks/{NETWORK}/tokens/{address}/info"
        return self._get(path), f"GET {path}"

    def token_pools(self, address):
        if self.mock:
            return mock_data.mock_pools(), "MOCK data (bundled sample)"
        path = f"/networks/{NETWORK}/tokens/{address}/pools"
        return self._get(path), f"GET {path}"

    def new_pools(self, page=1):
        if self.mock:
            return mock_data.mock_new_pools(), "MOCK data (bundled sample)"
        path = f"/networks/{NETWORK}/new_pools?include=base_token,dex&page={page}"
        return self._get(path), f"GET {path}"
