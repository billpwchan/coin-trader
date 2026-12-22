"""Recompute every row of ledger.csv: old draws from the commit log, new ones from the drand beacon."""
import datetime as dt
import sys

import coin
import replay


def main():
    rows = coin.read_ledger()
    old = [r for r in rows if r["draw"].endswith("heads")]
    fresh = replay.replay({dt.date.fromisoformat(r["date"]): float(r["price"]) for r in old}, replay.heads())
    bad = [r["date"] for a, r in zip(fresh, old) if a != r] + ([] if len(fresh) == len(old) else ["row count"])
    last = old[-1]
    for r in rows[len(old):]:
        day = dt.date.fromisoformat(r["date"])
        n, hold = coin.beacon(day)
        if coin.step(last, day, float(r["price"]), f"drand {n}", hold) != r:
            bad.append(r["date"])
        last = r
    if bad:
        sys.exit(f"{len(bad)} rows do not match: {bad[:5]}")
    print(f"{len(old):,} rows match the commit log, {len(rows) - len(old):,} match the drand beacon.")


if __name__ == "__main__":
    main()
