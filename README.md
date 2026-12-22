# A coin has been trading Tencent since 2022

English | [简体中文](README.zh-CN.md)

<picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/billpwchan/billpwchan/output/coin-m.svg"><img src="https://raw.githubusercontent.com/billpwchan/billpwchan/output/coin.svg" alt="Paper value of the coin's HK$1,000,000 in Tencent, before and after Hong Kong trading costs" width="100%"></picture>

This repo used to be called Auto-Green. Every hour it flipped a coin, and on heads it pushed an empty commit, so that my contribution graph would look busy.

In December 2026 I looked at the log again. It held 18,745 heads, each with a timestamp: years of orders from a trader with no opinion at all. So I gave the coin HK$1,000,000 of paper money and replayed them on Tencent.

| 8 Mar 2022 to 22 Dec 2026 | HK$ |
|---|---:|
| Start | 1,000,000 |
| What the coin had left, before costs | 690,327 |
| What it had left, after costs | **301,449** |
| Costs it paid | 468,735 |
| of which stamp duty | 339,016 |

One coin can be unlucky, so I flipped 5,000 more on the same days. Before costs, 48% of them made money, about what you'd expect from coins. After costs, 2% did.

## Try it on your stock

Python 3.9 or later, nothing to install.

```bash
git clone --depth 1 https://github.com/billpwchan/coin-trader && cd coin-trader
python3 try.py 0005.HK --lot 400
```

```text
0005.HK, 2021-12-22 to 2026-12-22, 1,000 coins, HK$1,000,000 each
  made money before costs   95.9%   median 1,605,560
  made money after costs     6.2%   median   634,668
  just holding it                    2,627,193
```

HSBC more than doubled in those five years, and 94% of the coins still lost money on it.

If your own strategy trades about as often as the coin, this is the bar it has to clear. [futu_algo](https://github.com/billpwchan/futu_algo) runs the same costs on real strategies.

## The rule

- **Until 9 December 2026:** at each Hong Kong open, count the heads since the last open. An odd number means hold Tencent until the next open; an even number means cash. I fixed the rule before I saw any result.
- **From 23 December 2026:** one flip a trading day. The coin is the [drand](https://drand.love) round published at 09:30 in Hong Kong. Heads holds, tails is cash. Each day is one commit here, by the bot, so it no longer paints my graph.

## Check it yourself

The old flips are this repo's own commit log, and the new ones are public randomness. This recomputes every row of [`ledger.csv`](ledger.csv) from the two:

```bash
git clone https://github.com/billpwchan/coin-trader && cd coin-trader
python3 check.py
```

The coin went into the workflow on 7 March 2022. Commits before that were hourly with no flip, so they don't count.

## What the numbers leave out

- No slippage and no dividends. Slippage would make the coin poorer.
- Orders fill at the opening price, on Yahoo's split-adjusted series, in lots of 100 shares.
- Costs are 0.03% commission (HK$3 minimum), a HK$15 platform fee, and Hong Kong's stamp duty, exchange, levy and settlement charges at the rates in force on each day.

Paper money, not investment advice. MIT licensed.
