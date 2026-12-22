"""Let the coins loose on any Hong Kong stock.

    python3 try.py 0005.HK --lot 400
"""
import argparse

import coin
import crowd

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="How many of 1,000 coins make money on a Hong Kong stock, before and after costs?")
    p.add_argument("symbol", help="Yahoo symbol, such as 0700.HK or 9988.HK (ordinary shares: ETFs pay no stamp duty)")
    p.add_argument("--lot", type=int, default=100, help="board lot (default 100)")
    p.add_argument("--years", type=int, default=5, choices=(1, 2, 5, 10))
    p.add_argument("--coins", type=int, default=1000)
    a = p.parse_args()
    px = sorted(coin.opens(a.symbol, f"{a.years}y").items())
    c = crowd.crowd(px, a.coins, a.lot)
    print(f"{a.symbol}, {px[0][0]} to {px[-1][0]}, {c['coins']:,} coins, HK$1,000,000 each")
    print(f"  made money before costs  {c['before']:6.1%}   median {c['median_before']:>9,}")
    print(f"  made money after costs   {c['after']:6.1%}   median {c['median_after']:>9,}")
    print(f"  just holding it                    {coin.START * px[-1][1] / px[0][1]:>9,.0f}")
