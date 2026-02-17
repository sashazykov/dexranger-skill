#!/usr/bin/env python3
"""Fetch and parse token data from DEX Ranger (dexranger.com).

Usage:
    python3 dexranger_check.py <chain> <token_address> [--json] [--raw]

Chains: ETH, SOL, BSC, TON

Examples:
    python3 dexranger_check.py ETH 0xdac17f958d2ee523a2206206994597c13d831ec7
    python3 dexranger_check.py SOL EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
    python3 dexranger_check.py ETH 0xdac17f958d2ee523a2206206994597c13d831ec7 --json
"""

import json
import re
import subprocess
import sys
import tempfile


def fetch_token_page(chain: str, address: str) -> str:
    url = f"https://dexranger.com/{chain}/{address}/"
    result = subprocess.run(
        ["curl", "-sL", url],
        capture_output=True, text=True, timeout=30
    )
    return result.stdout


def parse_token_data(html: str) -> dict | None:
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
    for s in scripts:
        unescaped = s.replace('\\"', '"').replace('\\\\', '\\')
        match = re.search(
            r'"data":(\{"id":\d+.*?"currentBlockChain":\{[^}]+\}\})',
            unescaped
        )
        if match:
            return json.loads(match.group(1))
    return None


def detect_error(html: str) -> str | None:
    text = html.replace('\\"', '"').lower()
    if 'not for the requested chain' in text:
        return "Token address found but not on the requested chain. Try a different chain."
    if 'no tokens found' in text:
        return "Token not found."
    return None


def format_summary(data: dict) -> str:
    score = data.get("score", 0)
    if score >= 80:
        rating = "GOOD"
    elif score >= 50:
        rating = "WARNING"
    else:
        rating = "DANGER"

    lines = [
        f"Token: {data['name']} ({data['symbol']})",
        f"Chain: {data['chain']} ({data.get('blockchain', {}).get('name', '')})",
        f"Trust Score: {score}/100 ({rating})",
        f"Price: ${data.get('price', 'N/A')}",
        f"Market Cap: ${data.get('market_cap', 'N/A')}",
        f"Total Liquidity: ${data.get('total_liquidity', 'N/A')}",
        f"DEXes: {data.get('dex_count', 'N/A')}",
        f"Total Supply: {data.get('total_supply', 'N/A')}",
        f"Decimals: {data.get('decimals', 'N/A')}",
        f"Updated: {data.get('updated_at', 'N/A')}",
    ]

    # Verification status (ETH/BSC)
    if data.get("verified") is not None:
        lines.append(f"Verified: {'Yes' if data['verified'] else 'No'}")

    # Warnings
    warnings = data.get("warnings", [])
    if warnings:
        lines.append(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            lines.append(f"  - {w}")

    # Red flags
    red_flags = data.get("red_flags", [])
    if red_flags:
        lines.append(f"\nRed Flags ({len(red_flags)}):")
        for rf in red_flags:
            lines.append(f"  - {rf}")

    # Contract flags (ETH/BSC)
    contract_flags = [
        "mint", "rebase", "burn", "withdraw", "transfer",
        "pause", "unpause", "transferownership", "emergencywithdraw",
        "setfees", "blacklist"
    ]
    flag_values = {k: data[k] for k in contract_flags if k in data}
    if flag_values:
        lines.append("\nContract Flags:")
        for k, v in flag_values.items():
            lines.append(f"  {k}: {'Yes' if v else 'No'}")

    # SOL-specific fields
    sol_flags = ["mint_authority", "freeze_authority", "mutable", "transfer_fee_config"]
    sol_values = {k: data[k] for k in sol_flags if k in data}
    if sol_values:
        lines.append("\nSolana Flags:")
        for k, v in sol_values.items():
            lines.append(f"  {k}: {'Yes' if v else 'No'}")

    # Social links
    socials = data.get("social_links", {})
    if socials and any(socials.values()):
        lines.append("\nSocial Links:")
        for k, v in socials.items():
            if v:
                lines.append(f"  {k}: {v}")

    # Top holders
    holders = data.get("top5_holders") or []
    if holders:
        lines.append("\nTop 5 Holders:")
        for h in holders:
            lines.append(f"  {h.get('address', '?')}: {h.get('percentage', '?')}%")

    # Whitepaper
    if data.get("wp_link"):
        lines.append(f"\nWhitepaper: {data['wp_link']}")
    if data.get("wp_summary"):
        lines.append(f"WP Summary: {data['wp_summary']}")

    # CoinGecko
    if data.get("coingecko_id"):
        lines.append(f"CoinGecko: https://www.coingecko.com/en/coins/{data['coingecko_id']}")

    lines.append(f"\nDEX Ranger: https://dexranger.com/{data['chain']}/{data['address']}/")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    chain = sys.argv[1].upper()
    address = sys.argv[2]
    output_json = "--json" in sys.argv
    output_raw = "--raw" in sys.argv

    if chain not in ("ETH", "SOL", "BSC", "TON"):
        print(f"Error: Unsupported chain '{chain}'. Use ETH, SOL, BSC, or TON.")
        sys.exit(1)

    html = fetch_token_page(chain, address)

    if not html:
        print("Error: Failed to fetch page from dexranger.com")
        sys.exit(1)

    data = parse_token_data(html)

    if data is None:
        error = detect_error(html)
        if error:
            print(f"Error: {error}")
        else:
            print("Error: Token not found or could not parse data.")
        sys.exit(1)

    if output_json or output_raw:
        if not output_raw:
            # Remove bulky trade_activity for cleaner JSON output
            data.pop("trade_activity", None)
        print(json.dumps(data, indent=2))
    else:
        print(format_summary(data))


if __name__ == "__main__":
    main()
