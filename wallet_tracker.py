#!/usr/bin/env python3
"""Simple Solana wallet tracker.

Fetches all transactions for a wallet address and prints token balance changes.
"""

import json
import time
import urllib.request

RPC_URL = "https://api.mainnet-beta.solana.com"
WALLET_ADDRESS = "PUT_WALLET_ADDRESS_HERE"

# Set to a positive integer to stop after this many signatures (useful for testing).
MAX_SIGNATURES = None

# How many signatures to request per RPC call (max 1000).
SIGNATURE_BATCH_SIZE = 1000

# Sleep between RPC calls to be polite with rate limits.
SLEEP_SECONDS = 0.2


def rpc_request(method, params):
    """Send a JSON-RPC request to the Solana RPC endpoint."""
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = urllib.request.Request(RPC_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())


def fetch_all_signatures(address):
    """Fetch all transaction signatures for the address using pagination."""
    signatures = []
    before = None

    while True:
        params = [address, {"limit": SIGNATURE_BATCH_SIZE}]
        if before:
            params[1]["before"] = before

        result = rpc_request("getSignaturesForAddress", params)
        batch = result.get("result", [])
        if not batch:
            break

        signatures.extend(batch)
        before = batch[-1]["signature"]

        if MAX_SIGNATURES and len(signatures) >= MAX_SIGNATURES:
            return signatures[:MAX_SIGNATURES]

        time.sleep(SLEEP_SECONDS)

    return signatures


def build_token_balance_map(token_balances):
    """Convert token balance list into a map keyed by mint+owner."""
    balance_map = {}
    for entry in token_balances or []:
        mint = entry.get("mint")
        owner = entry.get("owner")
        ui_amount = entry.get("uiTokenAmount", {}).get("uiAmount") or 0
        key = (mint, owner)
        balance_map[key] = ui_amount
    return balance_map


def print_balance_changes(signature_info, transaction):
    """Print SOL and SPL token balance changes for a transaction."""
    meta = transaction.get("meta") or {}
    if not meta:
        return

    pre_balances = meta.get("preBalances", [])
    post_balances = meta.get("postBalances", [])
    account_keys = transaction.get("transaction", {}).get("message", {}).get("accountKeys", [])

    if account_keys:
        print("  SOL balance changes (lamports):")
        for idx, key in enumerate(account_keys):
            pre = pre_balances[idx] if idx < len(pre_balances) else 0
            post = post_balances[idx] if idx < len(post_balances) else 0
            delta = post - pre
            if delta != 0:
                print(f"    {key}: {delta:+}")

    pre_tokens = build_token_balance_map(meta.get("preTokenBalances"))
    post_tokens = build_token_balance_map(meta.get("postTokenBalances"))

    token_keys = set(pre_tokens.keys()) | set(post_tokens.keys())
    if token_keys:
        print("  Token balance changes (UI amount):")
        for key in sorted(token_keys):
            pre = pre_tokens.get(key, 0)
            post = post_tokens.get(key, 0)
            delta = post - pre
            if delta != 0:
                mint, owner = key
                print(f"    mint={mint} owner={owner}: {delta:+}")

    status = "ok" if meta.get("err") is None else f"error={meta.get('err')}"
    print(f"  status: {status}")


def main():
    if WALLET_ADDRESS == "PUT_WALLET_ADDRESS_HERE":
        raise SystemExit("Please set WALLET_ADDRESS to a real Solana wallet address.")

    signatures = fetch_all_signatures(WALLET_ADDRESS)
    print(f"Found {len(signatures)} transactions for {WALLET_ADDRESS}.")

    for entry in signatures:
        signature = entry.get("signature")
        if not signature:
            continue

        transaction_result = rpc_request(
            "getTransaction",
            [
                signature,
                {
                    "encoding": "json",
                    "maxSupportedTransactionVersion": 0,
                },
            ],
        )
        transaction = transaction_result.get("result")
        if not transaction:
            continue

        block_time = transaction.get("blockTime")
        print(f"\nSignature: {signature} (blockTime={block_time})")
        print_balance_changes(entry, transaction)

        time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    main()
