"""5,000 other coins on the same days, prices and rule. How many end above where they started?"""
import datetime as dt
import json
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

import coin

N = 5000


def walk(bits, days, lot=coin.LOT, costs=True):
    cash, shares = coin.START, 0
    for i, (price, r) in enumerate(days):
        hold = bits >> i & 1
        if hold and not shares:
            n = coin.lots(cash, price, lot)
            if n:
                cash -= n * price + (coin.cost(n * price, r) if costs else 0)
                shares = n
        elif not hold and shares:
            cash += shares * price - (coin.cost(shares * price, r) if costs else 0)
            shares = 0
    return cash + shares * days[-1][0]


def batch(job):
    seeds, days, lot = job
    out = []
    for s in seeds:
        bits = random.Random(s).getrandbits(len(days))
        out.append((walk(bits, days, lot, False), walk(bits, days, lot, True)))
    return out


def crowd(prices, n=N, lot=coin.LOT):
    """prices: [(date, open)]. Seeds are 0..n-1, so the same prices always give the same answer."""
    days = [(p, coin.rates(d)) for d, p in prices]
    with ProcessPoolExecutor() as pool:
        res = [x for part in pool.map(batch, [(range(a, min(a + 100, n)), days, lot) for a in range(0, n, 100)]) for x in part]
    free, paid = [a for a, _ in res], [b for _, b in res]
    return dict(coins=n, opens=len(days), before=sum(x > coin.START for x in free) / n, after=sum(x > coin.START for x in paid) / n,
                median_before=round(statistics.median(free)), median_after=round(statistics.median(paid)), finals=paid)


def summary():
    rows = coin.read_ledger()
    prices = [(dt.date.fromisoformat(r["date"]), float(r["price"])) for r in rows]
    c = crowd(prices)
    z, traded, stamp = rows[-1], 0, 0
    for prev, r in zip([coin.OPENING] + rows, rows):
        if r["side"] in ("BUY", "SELL"):
            traded += 1
            value = (int(r["shares"]) or int(prev["shares"])) * float(r["price"])
            stamp += -int(-(value * coin.rates(dt.date.fromisoformat(r["date"]))[0] - 1e-9) // 1)
    return dict(since=rows[0]["date"], to=z["date"], heads=sum(int(r["draw"].split()[0]) for r in rows if r["draw"].endswith("heads")),
                opens=len(rows), orders=traded, before_costs=round(float(z["nav_before_costs"])), after_costs=round(float(z["nav"])),
                costs_paid=round(float(z["costs_paid"])), stamp_duty=stamp, holding_tencent=round(coin.START * prices[-1][1] / prices[0][1]),
                beats=round(sum(x < float(z["nav"]) for x in c["finals"]) / c["coins"], 3), crowd={k: v for k, v in c.items() if k != "finals"})


if __name__ == "__main__":
    s = summary()
    (coin.ROOT / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    json.dump(s, sys.stdout, indent=1)
