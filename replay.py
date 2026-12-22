"""Rebuild the years when the coin was an hourly cron job, from this repository's own commit log.

    python3 replay.py            print where the coin ended up
    python3 replay.py --write    start ledger.csv over from the log
"""
import bisect
import datetime as dt
import subprocess
import sys

import coin

# The coin went into the workflow on this day (see `git log -- .github`). Before it, every hour committed.
FIRST = dt.datetime(2022, 3, 7, 22, 24, 7, tzinfo=coin.HK)
# The cron job stopped on 9 December 2026. No heads is an even number, so the coin sat in cash until
# the daily flip took over on the 23rd.
LAST = dt.date(2026, 12, 22)


def heads():
    out = subprocess.run(["git", "-C", str(coin.ROOT), "log", "--format=%aI", "--grep=^\\[UPDATE\\] Auto Commit$"],
                         capture_output=True, text=True, check=True).stdout.split()
    times = sorted(dt.datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(coin.HK) for t in out)
    return [t for t in times if t > FIRST]


def replay(prices, times):
    rows, last, seen = [], coin.OPENING, 0
    for day in sorted(prices):
        bell = dt.datetime(day.year, day.month, day.day, 9, 30, tzinfo=coin.HK)
        if bell <= FIRST or day > LAST:
            continue
        n = bisect.bisect_left(times, bell)
        last = coin.step(last, day, prices[day], f"{n - seen} heads", (n - seen) % 2 == 1)
        rows.append(last)
        seen = n
    return rows


if __name__ == "__main__":
    write = "--write" in sys.argv
    if write:
        prices = coin.opens(span="10y")
    else:
        prices = {dt.date.fromisoformat(r["date"]): float(r["price"]) for r in coin.read_ledger() if r["draw"].endswith("heads")}
    times = heads()
    rows = replay(prices, times)
    if write:
        coin.write_ledger(rows)
    a, z = rows[0], rows[-1]
    print(f'{len(times):,} heads, {len(rows):,} opens, {a["date"]} to {z["date"]}, {sum(r["side"] in ("BUY", "SELL") for r in rows)} orders')
    print(f'before costs {float(z["nav_before_costs"]):,.0f}   after costs {float(z["nav"]):,.0f}   costs paid {float(z["costs_paid"]):,.0f}')
