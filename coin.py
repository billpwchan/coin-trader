"""The rule, the Hong Kong costs and the bookkeeping. Standard library only."""
import bisect
import csv
import datetime as dt
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEDGER = ROOT / "ledger.csv"
HK = dt.timezone(dt.timedelta(hours=8))
SYMBOL, LOT, START = "0700.HK", 100, 1_000_000.0
COLS = ["date", "draw", "hold", "side", "price", "shares", "cash", "cost", "costs_paid", "nav",
        "free_shares", "free_cash", "nav_before_costs"]

# (from, stamp duty, trading fee, tariff per trade, SFC levy, AFRC levy, settlement, its minimum, its maximum)
RATES = [
    (dt.date(1990, 1, 1), .001, .00005, .5, .000027, 0, .00002, 2, 100),
    (dt.date(2021, 8, 1), .0013, .00005, .5, .000027, 0, .00002, 2, 100),
    (dt.date(2022, 1, 1), .0013, .00005, .5, .000027, .0000015, .00002, 2, 100),
    (dt.date(2023, 1, 1), .0013, .0000565, 0, .000027, .0000015, .00002, 2, 100),
    (dt.date(2023, 11, 17), .001, .0000565, 0, .000027, .0000015, .00002, 2, 100),
    (dt.date(2025, 6, 30), .001, .0000565, 0, .000027, .0000015, .000042, 0, math.inf),
]
SINCE = [r[0] for r in RATES]


def rates(day):
    return RATES[max(bisect.bisect_right(SINCE, day) - 1, 0)][1:]


def cents(v):
    return max(.01, math.floor(round(v * 100, 6) + .5) / 100) if v > 0 else 0.0


def cost(value, r):
    """One order: broker (0.03%, at least HK$3, plus a HK$15 platform fee), stamp duty rounded up to the
    dollar, exchange fee, two levies and settlement."""
    stamp, fee, tariff, sfc, afrc, settle, low, high = r
    return (round(max(value * .0003, 3), 2) + 15 + math.ceil(value * stamp - 1e-9) + cents(value * fee) + tariff
            + cents(value * sfc) + cents(value * afrc) + cents(min(max(value * settle, low), high)))


def lots(cash, price, lot=LOT):
    return int(cash * .995 / price // lot * lot)


def step(last, day, price, draw, hold):
    """Trade one open. `last` is yesterday's ledger row; returns today's."""
    r = rates(day)
    shares, cash, paid, fee = int(last["shares"]), float(last["cash"]), float(last["costs_paid"]), 0.0
    side = "HOLD" if shares else "CASH"
    if hold and not shares and (n := lots(cash, price)):
        fee = cost(n * price, r)
        cash, shares, side = cash - n * price - fee, n, "BUY"
    elif not hold and shares:
        fee = cost(shares * price, r)
        cash, shares, side = cash + shares * price - fee, 0, "SELL"
    free, fcash = int(last["free_shares"]), float(last["free_cash"])
    if hold and not free:
        free = lots(fcash, price)
        fcash -= free * price
    elif not hold and free:
        fcash, free = fcash + free * price, 0
    vals = [day.isoformat(), draw, int(hold), side, f"{price:.4f}", shares, f"{cash:.2f}", f"{fee:.2f}", f"{paid + fee:.2f}",
            f"{cash + shares * price:.2f}", free, f"{fcash:.2f}", f"{fcash + free * price:.2f}"]
    return dict(zip(COLS, map(str, vals)))


OPENING = dict(shares="0", cash=str(START), costs_paid="0", free_shares="0", free_cash=str(START))


def read_ledger():
    with LEDGER.open(newline="") as f:
        return list(csv.DictReader(f))


def write_ledger(rows):
    with LEDGER.open("w", newline="") as f:
        w = csv.DictWriter(f, COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except OSError:
            if attempt == 2:
                raise


def opens(symbol=SYMBOL, span="1mo"):
    """Split-adjusted opening prices by Hong Kong date."""
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?range={span}&interval=1d")["chart"]["result"][0]
    px = r["indicators"]["quote"][0]["open"]
    return {dt.datetime.fromtimestamp(t, HK).date(): round(o, 4) for t, o in zip(r["timestamp"], px) if o}


def beacon(day):
    """The drand round published at 09:30 in Hong Kong: public, signed, and fixed before anyone sees it."""
    t = dt.datetime(day.year, day.month, day.day, 9, 30, tzinfo=HK).timestamp()
    n = int((t - 1595431050) // 30) + 1
    return n, bool(int(get(f"https://api.drand.sh/public/{n}")["randomness"], 16) & 1)
