# Demo video script (≤3 minutes, EN voiceover + 中文对照)

Record screen: terminal + browser side by side. Speak EN lines (or AI TTS);
中文为对照理解，不必念。

## 0:00–0:25 Hook
EN: "Every day, thousands of new tokens launch on Solana. Most go to zero.
You have minutes to decide — so I built an agent that does the due
diligence for you. This is LongTail Scout."
中文：Solana 每天上线成千上万新代币，多数归零。你只有几分钟判断——所以我做了这个替你尽调的 Agent。

## 0:25–1:15 Token check (live or mock, say which)
[Terminal: `python3 scout.py check <mint>` — or `--mock` if no key yet;
 if mock, say "demo data, clearly labeled" on camera.]
EN: "Paste a mint. The agent queries CoinGecko's onchain API — token data,
token info, and every pool — and writes a memo: a risk score, the key
figures, and each red flag with the metric and threshold behind it.
Liquidity, pool age, top-10 holder concentration, mint and freeze
authority, honeypot flag. Every number names its source endpoint.
Missing data is marked unknown — never invented."
中文：粘贴 mint，Agent 查 CoinGecko onchain 接口生成简报：风险分、关键数据、每条红旗的指标和阈值，数据来源逐条标注，缺失标 unknown 不编造。

## 1:15–2:00 New-pool scout
[Terminal: `python3 scout.py scout --min-liquidity 10000`]
EN: "It also scouts on its own: scan newly created Solana pools, filter by
liquidity, score each one, rank safest first. The dangerous ones don't get
hidden — their flags are spelled out, like volume two hundred times the
liquidity, or a pool that's forty minutes old."
中文：它还能自主扫描新池，按流动性过滤、打分排序，危险池的红旗直接写明。

## 2:00–2:40 Web demo + architecture
[Browser: localhost demo, run one check; flash README architecture.]
EN: "Same core, friendly face: a local web demo. Zero dependencies —
Python standard library only — so judges can run it in one command.
CoinGecko data is the core of every answer; Solana is the only network."
中文：同一核心的网页演示，零依赖，一条命令跑起来。

## 2:40–3:00 Close
EN: "LongTail Scout: honest, sourced, fast due diligence for the long tail
of Solana. Thanks for watching."
中文：LongTail Scout——为 Solana 长尾代币做诚实、可溯源的快速尽调。谢谢观看。
