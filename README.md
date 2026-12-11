<a name="en"></a>

# A Machine Learning–Based Cross-Sectional Model and Quantitative Trading Strategy for Cryptocurrencies

*QuantNet Tree100 | Historical backtests and a retrospective on retiring the live strategy*

[简体中文 ↓](#zh-cn)

This is a research archive of the **original frozen Tree100 model** used for live trading. It shares the weights and rules of a strategy that was profitable for a period. It does not provide order placement, trading authorization, or live deployment. The project has ended, and I do not recommend deploying new capital with these weights or rules.

## Model, universe, and ranking

- **Original model training period:** June 1, 2022, 00:00 to January 1, 2025, 00:00 UTC (start inclusive, end exclusive).
- [Input features](model/features-121.json): 121 numerical fields in the listed order, with the original missing-value handling. Symbol and decision time identify each row; neither is a model feature. Each cross-section uses only data available at the decision time, not values filled in later.
- [Fixed universe of 126 symbols](model/cohort-126.json): This was the frozen universe for later research and operation. BTCUSDT was included in ranking, benchmarking, and risk checks, but was not eligible for new live positions. The first three half-year backtests used the historical, time-varying universe rather than applying the later 126-symbol list retroactively.
- [Inference weights](model/tree100-weights.json.gz): An ensemble of 100 models, each with 400 trees. The inference format contains only split features, thresholds, branches, missing-value directions, and leaf values. It does not include the training metadata from the original model files. See the [verification record](model/verification.json).
- The ensemble outputs 100 raw scores per symbol. For each model, apply Softmax (T=0.05) across symbols at that decision time. Average the resulting probabilities across the 100 models for each symbol. The average is the long score; its negative is the short score. The same directional scores govern entry and retention. Ties are broken by symbol name.
- [Offline inference](infer.py): Run `python infer.py cross_section.npz` on a fixed-universe NPZ containing the numerical matrix `features`, ordered `feature_names`, and row-aligned `symbols`. It returns four directional scores and rankings without credentials. It does not fetch market data or compute features.

## Trading rules and risk controls

- **Research backtest:** Evaluate the cross-section every four hours. Entry candidates are the top 1% in each direction, rounded up. There are at most two slots per direction. The default notional for a new slot is 0.5 times current equity, subject to available portfolio capacity. Positions are not automatically closed and replaced with the top two at every decision.
- **TB30 and 16-hour protection:** A funded position is protected from ranking-based exits for 16 hours from the original entry decision. Expiry does not force a close. After expiry, falling outside the top 30% on the relevant side triggers a rank exit. Virtual shadow positions use no capital and do not receive the 16-hour protection. A directional stop can leave a shadow position until a later rank decision releases the slot.
- **Short-side acceleration stop:** On closed five-minute bars, check whether price has risen at least 10% from the short entry. Check at activation and then every 60 minutes. A directional exit requires all three conditions: the asset rose over the most recent hour; its most recent hourly return exceeds the previous hour's return; and that acceleration exceeds average BTC and ETH acceleration by at least 3 percentage points. Observation and execution are separate: the research backtest executes at the next completed one-minute price.
- **Leverage protection:** If a minute observation shows gross notional above 3 times equity, the research version schedules a reduction for the next minute. A price jump can push leverage above 3 times temporarily. This is not a continuous hard cap, and liquidation is not simulated.

## Research backtests

Each interval starts independently with 100 USDT and no positions, then runs continuously through the end of the interval. Ending equity is marked to market without assuming all positions are closed. **Results include a 15 bp round-trip cost (7.5 bp per side) and perpetual futures funding.** Maximum drawdown is calculated from minute-level equity.

| Backtest period | Net return | Max drawdown | Ending equity |
|---|---:|---:|---:|
| 2025 H1 | +31.98% | −38.14% | 131.98 USDT |
| 2025 H2 | +122.90% | −49.45% | 222.90 USDT |
| 2026 H1 | +493.70% | −29.58% | 593.70 USDT |
| July 1–December 3, 2026 (UTC, including December 3) | +128.22% | −28.83% | 228.22 USDT |

The exact final interval is `[2026-07-01 00:00, 2026-12-04 00:00)` UTC, ending at 08:00 on December 4 in Beijing. It is **out of sample relative to the frozen model's training period**. I also ran the strategy live during part of this period, with round-the-clock deployment on a cloud server. The table reports backtest returns, not live returns.

The [full results](backtests/results.json) list exact dates, costs, ending equity, and artifact hashes. Each interval includes minute equity, fills, decisions, risk checks, and funding records. Run `python verify_backtests.py` to verify these artifacts, costs, and results. This archive does not include all raw historical data or the feature reconstruction pipeline, so this command does not rerun the backtests from scratch.

## Live trading, shutdown, and retirement

The screenshot below is Binance's **November 2026 Daily PNL** view. It shows account P&L for the last few days before live trading was switched off.

![Binance account daily P&L in November 2026, excerpt before live trading was switched off](live/november-daily-pnl.png)

After the shutdown policy triggered, I disabled live trading and moved to **shadow tracking**: no orders were placed, but signals and model outputs continued to be recorded. Two weeks later, after reviewing the shadow results, I concluded that the model and strategy were no longer suitable to run and retired them.

---

<a name="zh-cn"></a>

# 基于机器学习的加密货币横截面模型及量化交易策略

*QuantNet Tree100｜历史回测与实盘退役复盘*

[English ↑](#en)

这是一份研究存档。曾用于实盘的**原冻结 Tree100 版本**。仅公开曾一段时间具有收益能力的模型权重与交易策略,不提供下单、交易授权或实盘部署功能。本项目已结束，不建议把这些权重及规则用于新资金。

## 模型、币池与排序

- **原版模型训练期**：2022 年 6 月 1 日 00:00 至 2025 年 1 月 1 日 00:00（UTC，含起点、不含截止点）。
- [输入特征](model/features-121.json)：按文件顺序输入 121 个数值字段，支持原有缺失值语义。交易对与决策时间是行键，不是模型特征。每个截面只使用决策时点已可用的数据；不得用后来补齐的字段冒充当时可用数据。
- [固定 126 币池](model/cohort-126.json)：这是后期研究和运行时采用的冻结池。BTCUSDT 参与排序、基准比较及风控，实盘禁开 BTCUSDT 新仓。早期三个半年历史回放使用各时点保留的历史动态币池，并非把后期 126 个交易对硬套到早期历史。
- [推理权重](model/tree100-weights.json.gz)：100 个树模型，每个 400 棵树。推理格式仅包含分裂特征、阈值、分支和缺失值方向以及叶值；不包含原始模型文件的训练元数据。[校验记录](model/verification.json)
- 输出为每币 100 个原始分数。每个模型先在同一币种截面上独立做 Softmax（T=0.05），再对 100 组概率按币取平均。多头分数为该均值，空头分数为其负数；入场和留存使用同一方向分数。同分按交易对名排序。
- [离线推理入口](infer.py)：接受固定币池截面的 NPZ（`features` 为数值矩阵、`feature_names` 为注册表顺序、`symbols` 为行对应的交易对，均不需凭据），生成四个方向字段及排名。用法：`python infer.py cross_section.npz`。它不负责采集行情或构造特征。

## 交易与风控

- **研究回测**：每 4 小时做一次横截面决策。入场候选为各方向前 1%（向上取整），各最多两个策略槽位，默认新槽位名义额为当时权益的 0.5 倍，按组合可用额度约束。买卖不是简单地每轮清仓换前两名。
- **TB30 与 16 小时保护**：真实仓从原入场决策点起算 16 小时，保护期只限制排名退出；到期不强制平仓。保护期外跌出本方向前 30% 才触发排名退出。虚拟影子仓不占用资金，没有 16 小时排名保护；方向性止损后可转为影子，直至排名释放槽位。
- **空头加速度风控**：以已收盘的 5 分钟观测检查是否相对入场价逆向上涨至少 10%。自触发时点起检查并按 60 分钟节奏复核；仅当个币近一小时上涨、其自身一小时收益相对上一小时加速为正，且扣掉 BTC、ETH 平均加速度后至少为 3 个百分点，才触发方向性退出。检查与成交分开，研究回测按下一根已完成分钟价执行。
- **杠杆保护**：研究版在分钟观测到总名义额超过权益的 3 倍时，安排下一分钟减仓。价格跳变可能让杠杆暂时超过 3 倍，这不是连续硬上限，也不模拟清算。

## 研究回测

每段独立以 100 USDT 空仓开始，段内连续运行，期末按市值估值，不假设全部平仓。**已计双边合计 15 bp 成本（买卖各 7.5 bp）和合约资金费率**。最大回撤按分钟净值计算。

| 回测区间 | 净收益 | 最大回撤 | 期末权益 |
|---|---:|---:|---:|
| 2025 H1 | +31.98% | −38.14% | 131.98 USDT |
| 2025 H2 | +122.90% | −49.45% | 222.90 USDT |
| 2026 H1 | +493.70% | −29.58% | 593.70 USDT |
| 2026-07-01 至 2026-12-03（UTC，含 12 月 3 日） | +128.22% | −28.83% | 228.22 USDT |

最后一段精确区间为 `[2026-07-01 00:00, 2026-12-04 00:00)` UTC，终点为北京时间 12 月 4 日 08:00。它是相对冻结模型训练的**样本外回测**，我在期间开启了实盘,并部署在云端服务器7*24运行

[完整回测表](backtests/results.json)含精确时间、成本、终值以及回测产物哈希。四个区间目录包含分钟净值、成交、决策、风控与资金费率明细。`python verify_backtests.py` 用这些明细核验发布数据、成本及结果；本次不提供全部历史原始行情和特征重建管线，不能用此命令从零重跑完整历史。

## 实盘、停机与退役

下图为币安交易所 **2026 年 11 月 Daily PNL** 页面，展示关闭实盘交易前最后几天的账户日盈亏。

![2026 年 11 月交易所账户日盈亏，最终停机前片段](live/november-daily-pnl.png)

由于触发停机策略，实盘已经关闭，后续转为**影子盘追踪**不再下单,但持续记录实盘信号与模型输出。2周后,结合后续影子盘表现，我最终判定这套模型与策略不再适合继续运行，已按失效退役处理。
