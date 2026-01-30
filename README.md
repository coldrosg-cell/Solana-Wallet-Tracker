# Solana Wallet Tracker (Beginner Friendly)

This project is a **single Python file** that pulls every transaction for a Solana wallet address and prints out:
- SOL (lamports) balance changes
- SPL token balance changes

It is intentionally simple so you can read and understand it as a beginner.

## Files (Plain-English Explanation)

### `wallet_tracker.py`
This is the whole project. It:
1. Talks to a public Solana RPC server (`https://api.mainnet-beta.solana.com`).
2. Fetches **all transaction signatures** for a wallet address.
3. Downloads each transaction.
4. Compares **before vs. after** balances to print what changed.

## How to Run

1. Make sure you have **Python 3.9+** installed.
2. Open `wallet_tracker.py` and replace:

```python
WALLET_ADDRESS = "PUT_WALLET_ADDRESS_HERE"
```

with a real Solana wallet address.

3. Run it:

```bash
python3 wallet_tracker.py
```

### Optional Tweaks
- Set `MAX_SIGNATURES` if you only want to inspect a small number of transactions while testing.
- Increase or decrease `SLEEP_SECONDS` if you hit rate limits.

## Notes
- The script uses only Python's built-in libraries (`urllib`, `json`, `time`) so you do **not** need to install extra packages.
