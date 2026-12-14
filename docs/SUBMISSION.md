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
- Live demo: https://leon77mm.github.io/longtail-scout/web/static-demo.html (verified live 2026-12-14; Pages root renders README, use this path)
- Repo link: https://github.com/leon77mm/longtail-scout
- Superteam profile: https://superteam.fun/earn/t/leon77mm
- Demo video (≤3 min): https://youtu.be/GwA3mjcWXjI (unlisted, voiced 79s)
- X post (build in public, tag @coingecko_api @superteam): <link>

## Submission checklist
- [x] Superteam Earn account registered (@leon77mm, verified 2026-12-13)
- [ ] CoinGecko Analyst key claimed (email arrived 2026-12-13, free to 2026-12-31) & tested live (user provides via secure entry/env, never in repo/chat logs)
- [x] GitHub repo public and pushed (main, commit ab37877, verified 2026-12-13); README render / no-keys-in-history recheck before submitting
- [ ] Verify X username "Leon" on the Superteam profile is the user's own account; fix it if not (ownership unverified)
- [ ] Correct the Superteam profile URL given on the CoinGecko API claim form (it used handle "leon"; actual handle is leon77mm) if the submission form asks for it
- [x] Demo video rendered locally 2026-12-13: `demo-video.mp4` (92s, captioned EN, silent track, real keyless-fallback data labeled on screen; rebuild via `docs/make_demo_video.py`) — still needs upload (YouTube/Loom/X) and the link pasted above
- [x] Voiced version rendered 2026-12-14: `demo-video-voiced.mp4` (79s, 1280×720, EN voiceover aligned per slide + captions, audio verified non-silent) — user picked voiced version, uploaded unlisted to YouTube https://youtu.be/GwA3mjcWXjI (verified live 2026-12-14)
- [ ] X post draft ready to copy: "Built LongTail Scout for the @superteam Long Tail hackathon 🛡️ Paste a Solana mint → auditable risk memo: liquidity, pool age, holder concentration, mint/freeze authority, honeypot — every figure sourced from @coingecko_api onchain data, missing data marked unknown, never guessed. It also scouts new pools and ranks them by risk. Zero dependencies, runs in one command: github.com/leon77mm/longtail-scout" — user posts from own X account (confirm handle first, see X-username item above)
- [ ] Form filled with description above + links, user confirms fields, submitted before deadline (target: evening of 2026-12-15 CST, not at the wire)
