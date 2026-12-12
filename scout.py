#!/usr/bin/env python3
"""LongTail Scout CLI + local web demo. Python 3.10+, zero dependencies.

Examples:
  python3 scout.py check <SOLANA_MINT>            # live (key via env, else keyless fallback)
  python3 scout.py check --mock                   # demo memo, no network
  python3 scout.py scout --min-liquidity 10000    # scan new Solana pools
  python3 scout.py scout --mock
  python3 scout.py serve --port 8000              # web demo at http://127.0.0.1:8000

API key (never commit it):
  export COINGECKO_API_KEY=CG-...
  export COINGECKO_PLAN=pro    # Analyst/Lite/Pro key; omit for Demo key
"""
import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.client import CoinGeckoClient, CoinGeckoError
from agent.mock_data import MOCK_TOKEN_ADDRESS
from agent.report import check_token, memo_markdown, scout, scout_markdown

WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")


def _client(args):
    return CoinGeckoClient(mock=getattr(args, "mock", False))


def cmd_check(args):
    address = args.address or MOCK_TOKEN_ADDRESS
    result = check_token(_client(args), address)
    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(memo_markdown(result))
    return 0


def cmd_scout(args):
    result = scout(_client(args), min_liquidity=args.min_liquidity, limit=args.limit)
    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(scout_markdown(result))
    return 0


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="text/html; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        mock = qs.get("mock", ["0"])[0] == "1"
        try:
            if parsed.path == "/":
                with open(os.path.join(WEB_DIR, "index.html"), encoding="utf-8") as fh:
                    self._send(200, fh.read())
            elif parsed.path == "/api/check":
                address = qs.get("address", [MOCK_TOKEN_ADDRESS])[0].strip()
                result = check_token(CoinGeckoClient(mock=mock), address)
                self._send(200, json.dumps({"memo": memo_markdown(result),
                                             "score": result["overall_score"],
                                             "verdict": result["verdict"],
                                             "mock": result["mock"]}),
                           "application/json")
            elif parsed.path == "/api/scout":
                min_liq = float(qs.get("min_liquidity", ["5000"])[0])
                result = scout(CoinGeckoClient(mock=mock), min_liquidity=min_liq)
                self._send(200, json.dumps({"brief": scout_markdown(result),
                                             "mock": result["mock"]}),
                           "application/json")
            else:
                self._send(404, "not found", "text/plain")
        except (CoinGeckoError, ValueError) as e:
            self._send(502, json.dumps({"error": str(e)}), "application/json")

    def log_message(self, fmt, *a):  # keep console clean
        sys.stderr.write("[web] " + (fmt % a) + "\n")


def cmd_serve(args):
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"LongTail Scout demo: http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def main():
    parser = argparse.ArgumentParser(description="LongTail Scout - Solana token due-diligence agent")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check", help="due-diligence memo for one Solana token mint")
    p.add_argument("address", nargs="?", help="Solana token mint address")
    p.add_argument("--mock", action="store_true", help="use labeled mock data (no network)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("scout", help="scan new Solana pools, ranked by risk score")
    p.add_argument("--min-liquidity", type=float, default=5000)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--mock", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_scout)

    p = sub.add_parser("serve", help="run the local web demo")
    p.add_argument("--port", type=int, default=8000)
    p.set_defaults(func=cmd_serve)

    args = parser.parse_args()
    try:
        return args.func(args)
    except CoinGeckoError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        print("Tip: set COINGECKO_API_KEY, or run with --mock for the offline demo.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
