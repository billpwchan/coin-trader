"""One flip a trading day. Heads: hold Tencent until the next open. Tails: cash."""
import datetime as dt

import coin


def sentence(prev, r):
    n = int(r["shares"]) or int(prev["shares"])
    did = {"BUY": f'bought {n:,} at {float(r["price"]):.2f}', "SELL": f'sold {n:,} at {float(r["price"]):.2f}',
           "HOLD": "still holding", "CASH": "still in cash"}[r["side"]]
    return f'{"Heads" if r["hold"] == "1" else "Tails"}: {did}. HK${float(r["nav"]):,.0f} left.'


def main():
    rows, prices, today = coin.read_ledger(), coin.opens(), dt.datetime.now(coin.HK)
    ready = [d for d in prices if d.isoformat() > rows[-1]["date"] and (d < today.date() or today.time() > dt.time(9, 31))]
    if not ready:
        return print("No new open, no flip.")
    lines = []
    for day in sorted(ready):
        n, hold = coin.beacon(day)
        rows.append(coin.step(rows[-1], day, prices[day], f"drand {n}", hold))
        lines.append(sentence(rows[-2], rows[-1]))
    coin.write_ledger(rows)
    (coin.ROOT / "message.txt").write_text(lines[-1] + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
