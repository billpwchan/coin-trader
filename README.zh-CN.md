# 一枚硬币从 2022 年开始炒腾讯

[English](README.md) | 简体中文

<picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/billpwchan/billpwchan/output/coin-m.svg"><img src="https://raw.githubusercontent.com/billpwchan/billpwchan/output/coin.svg" alt="硬币的 100 万港元纸上本金：扣成本前后的走势" width="100%"></picture>

这个仓库原来叫 Auto-Green。它每小时掷一次硬币，掷到正面就推一个空提交，好让我的 GitHub 绿格子看起来很勤快。

2026 年 12 月我回头翻它的提交记录，里面有 18,745 次正面，每次都有时间。这等于一个毫无主见的交易员好几年的下单记录。于是我给了它 100 万港元的纸上本金，让它照着这些记录去炒腾讯。

| 2022-03-08 至 2026-12-22 | 港元 |
|---|---:|
| 本金 | 1,000,000 |
| 不算成本，剩下 | 690,327 |
| 算上成本，剩下 | **301,449** |
| 一共付出的成本 | 468,735 |
| 其中印花税 | 339,016 |

一枚硬币可能只是运气差，所以我在同样的日子里又掷了 5,000 枚。不算成本，48% 赚钱，和抛硬币差不多。算上成本，只剩 2%。

## 换成你的股票试试

Python 3.9 以上，不用装任何东西。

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

汇丰这五年涨了一倍多，还是有 94% 的硬币在它身上亏了钱。

如果你的策略交易得和这枚硬币差不多频繁，这就是它要跨过的线。想用同一套成本算真正的策略，用 [futu_algo](https://github.com/billpwchan/futu_algo)。

## 规则

- **2026 年 12 月 9 日以前：** 每次港股开盘，数上一次开盘以来有几次正面。单数就持有腾讯到下次开盘，双数就空仓。规则在看到结果之前就定好了。
- **2026 年 12 月 23 日起：** 每个交易日只掷一次，用香港时间 09:30 公布的那一轮 [drand](https://drand.love) 公开随机数。正面持有，反面空仓。每天在这里留一个提交，由 bot 提交，不再刷我的绿格子。

## 自己核对

旧的结果就是这个仓库的提交记录，新的结果是公开随机数。下面这条命令会用这两样把 [`ledger.csv`](ledger.csv) 的每一行重算一遍：

```bash
git clone https://github.com/billpwchan/coin-trader && cd coin-trader
python3 check.py
```

硬币是 2022 年 3 月 7 日才加进 workflow 的。更早的提交每小时一次，没有掷硬币，所以不算。

## 没算进去的

- 没算滑点和股息。算上滑点，硬币会更穷。
- 按开盘价成交，价格用 Yahoo 的拆股调整价，每手 100 股。
- 成本包括 0.03% 佣金（最低 3 港元）、15 港元平台费，以及当天生效的印花税、交易费、征费和结算费。

纸上交易，不构成投资建议。MIT 许可。
