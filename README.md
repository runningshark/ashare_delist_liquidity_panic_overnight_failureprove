# ashare_delist_liquidity_panic_overnight_failureprove

**跌破 1 元抄底、博保壳、千股跌停抄底、只拿隔夜、情绪高潮回避、千股跌停回避：A股第四轮的 6 条失败。** 属于 [A股量化失败合集 ashare-failure-archive](https://github.com/runningshark/ashare-failure-archive)。

同一轮的 D03（待观察）、D04（通过）按合集的规矩不公开。

| # | 编号 | 规则 | 结论 | 关键数字 | 档案 |
|---|---|---|---|---|---|
| 39 | D01 | 跌破 1 元：收盘价第一次跌到 1 元以下的那天收盘买，持有 20 个交易日 | 确认失败（显著为负） | 每笔超出随手进场 −16.04%（t = −4.93）；训练段 / 验证段 t −1.19 / −4.89 | [详情](reports/D01_below_one_yuan_first.md) |
| 40 | D02 | 博保壳：收盘价连续第 10 个交易日低于 1 元的那天收盘买，持有 20 个交易日 | 确认失败（显著为负） | 每笔超出随手进场 −17.21%（t = −5.54）；训练段 / 验证段 t nan / −5.42 | [详情](reports/D02_below_one_yuan_10days.md) |
| 43 | D05 | 千股跌停次日抄底：股票池里收在跌停的比例 ≥ 5% 的那天收盘买中证1000，持有 5 个交易日 | 确认失败（不显著） | 择时超额 +2.87%/年（t = 0.90）；训练段 / 验证段 t 0.01 / 2.08；平移检验 p = 0.030 | [详情](reports/D05_panic_limit_down_buy_index.md) |
| 44 | D06 | 只拿隔夜：每天收盘买沪深300、第二天开盘卖 | 确认失败（显著为负） | 扣成本后对沪深300 回归的超额 −40.76%/年（t = −18.53）；训练段 / 验证段 t −15.55 / −11.19 | [详情](reports/D06_overnight_only_csi300.md) |
| 45 | D07 | 情绪高潮回避：一直持有中证1000，收在涨停的比例 ≥ 5% 的那天收盘卖出，空仓 5 个交易日 | 确认失败（为负） | 择时超额 −0.27%/年（t = −0.08）；训练段 / 验证段 t 0.18 / −1.34；平移检验 p = 0.524 | [详情](reports/D07_euphoria_avoid.md) |
| 46 | D08 | 千股跌停回避：一直持有中证1000，收在跌停的比例 ≥ 5% 的那天收盘卖出，空仓 5 个交易日 | 确认失败（为负） | 择时超额 −3.31%/年（t = −1.03）；训练段 / 验证段 t −0.12 / −2.15；平移检验 p = 0.970 | [详情](reports/D08_panic_avoid.md) |

- 总览：[FAILURE_REPORT.md](FAILURE_REPORT.md)；档案：[reports/](reports/)；登记和代码在 `r4/`（引擎沿用前三轮：`r4/engine1.py`、`r4/r2.py`、`r4/r3.py`）
- 数据约 570 MB，不随仓库转发，`py verify.py` 第一次运行时自动下载固定版本并核对 SHA-256

```bash
git clone https://github.com/runningshark/ashare_delist_liquidity_panic_overnight_failureprove
cd ashare_delist_liquidity_panic_overnight_failureprove
pip install numpy pandas
py verify.py
```

不构成任何投资建议。
