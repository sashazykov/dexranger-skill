---
name: dexranger
description: Check crypto tokens for rug pull risk and scams using DEX Ranger. Use when the user wants to check a token's trust score, safety, warnings, or red flags on Ethereum (ETH), Solana (SOL), BSC, or TON. Also use when the user provides a token contract address and wants to know if it's safe, a scam, or a rug pull.
---

# DEX Ranger Token Checker

Check any token on ETH, SOL, BSC, or TON for rug pull risk via [dexranger.com](https://dexranger.com). No API key required.

## Usage

Run the bundled script:

```bash
python3 scripts/dexranger_check.py <CHAIN> <TOKEN_ADDRESS>
python3 scripts/dexranger_check.py <CHAIN> <TOKEN_ADDRESS> --json
python3 scripts/dexranger_check.py <CHAIN> <TOKEN_ADDRESS> --raw
```

- Default output: human-readable summary
- `--json`: structured JSON (excludes bulky trade_activity)
- `--raw`: full JSON including trade_activity

## Chain Detection

If the user provides only a token address, infer the chain:

- Starts with `0x` → try `ETH`, then `BSC`
- Base58 string (32-44 chars) → `SOL`
- Starts with `EQ` or `UQ` → `TON`

When unsure, try chains in order: `SOL` → `ETH` → `BSC` → `TON`.

## Trust Score

| Score | Rating | Meaning |
|-------|--------|---------|
| 80-100 | GOOD | Low risk |
| 50-79 | WARNING | Moderate risk, warning factors |
| 0-49 | DANGER | High risk, red flags |

## Key Response Fields

- `score`: Trust score 0-100
- `warnings`: Moderate risk factors (e.g., "Pause/Unpause function present")
- `red_flags`: High risk factors
- `price`, `market_cap`, `total_liquidity`: Market data
- `verified`: Contract verified (ETH/BSC only)
- ETH/BSC flags: `mint`, `burn`, `pause`, `blacklist`, `setfees`, `transferownership`, `emergencywithdraw`
- SOL flags: `mint_authority`, `freeze_authority`, `mutable`, `transfer_fee_config`
- `social_links`, `top5_holders`, `wp_link`, `coingecko_id`

## Presenting Results

When presenting to the user, highlight:

1. Token name, symbol, and chain
2. Trust score with rating (GOOD/WARNING/DANGER)
3. Any warnings or red flags (these are the most important)
4. Key market data (price, liquidity, market cap)
5. Notable contract flags that are enabled (pause, mint, blacklist, etc.)
6. Link to the full report: `https://dexranger.com/{CHAIN}/{ADDRESS}/`
