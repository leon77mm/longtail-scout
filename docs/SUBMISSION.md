# Submission draft — Superteam Long Tail (AI Agents track)

Deadline: 2026-12-15 23:59 UTC = 2026-12-16 07:59 CST.

## Project name
LongTail Scout — Solana Token Due-Diligence Agent

## One-liner
Paste a Solana mint, get an auditable risk memo in seconds — liquidity,
pool age, holder concentration, mint/freeze authority — every figure sourced
from CoinGecko onchain data.

## Description (paste into Superteam form)
Most new Solana tokens go to zero, and traders have minutes, not hours, to
decide. LongTail Scout is an AI agent that does the due diligence for you.

Give it a Solana token mint and it queries CoinGecko's onchain API (token
data, token info, pools) and writes a structured memo: a 0–100 risk score,
the key figures, and every red flag it found — thin liquidity, brand-new
pool, top-10 holders owning most of the supply, mint/freeze authority still
active, honeypot flag, volume/liquidity churn that smells like wash trading,
vertical price moves, sell pressure. Each flag shows the metric, the
threshold and the points deducted, and the memo lists the exact API
endpoints behind every number. Missing data is reported as "unknown", never
guessed.

The agent also scouts autonomously: it scans newly created Solana pools,
filters by a liquidity floor, scores each one, and returns a ranked brief —
safest first, with the dangerous ones' flags spelled out.

It runs anywhere with zero dependencies (Python stdlib only): CLI for
power users and bots (`--json` output), plus a local web demo. A labeled
mock mode lets anyone run the full flow offline; live mode uses a CoinGecko
Analyst/Demo key from the environment, with a keyless GeckoTerminal fallback.

Built during the Long Tail hackathon window. CoinGecko onchain data is the
core of every answer; Solana is the only network.

## Track
AI Agents with CoinGecko Data

## Links to fill before submitting
- Live demo / repo link: <GitHub repo URL after push>
- Demo video (≤3 min): <YouTube/Loom/X link>
- X post (build in public, tag @coingecko_api @superteam): <link>

## Submission checklist
- [ ] Superteam Earn account registered (user)
- [ ] CoinGecko Analyst key claimed & tested live (user provides via env, never in repo/chat logs)
- [ ] GitHub repo public, README renders, no keys in history
- [ ] Demo video recorded/uploaded (script: docs/VIDEO_SCRIPT.md)
- [ ] Form filled with description above + links, submitted before deadline
