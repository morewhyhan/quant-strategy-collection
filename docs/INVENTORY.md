# 从 GitHub 量化仓里抽出的策略清单

生成时间：2026-12-06。数据来自对 318,913 个非 fork 仓库的扫描（起点：freqtrade/freqtrade 与 freqtrade/freqtrade-strategies 的 fork 关系图，三层）。

## 一、总量

| 项 | 数量 |
| --- | ---: |
| 扫描仓库 | 318,913 |
| 含策略的仓库 | 298 |
| 策略条目 | 4667 |
| 去重后唯一实现 | **1813** |
| A 档（无旧 API、依赖可解析） | 696 |
| B 档（旧 API，改名即可） | 848 |
| C 档（有无法解析 import） | 269 |

## 二、口径说明（先读这一段）

- **策略**：含 IStrategy 子类，且同时有 populate_indicators 与入场函数（populate_entry_trend 或旧版 populate_buy_trend）。三个都有才算，缺一个记为片段，不进主表。
- **去重**：按文件正文的 sha 指纹，同一条策略被搬进多个仓时只保留 star 最高的那一份。
- **A/B/C 档**：A = 没有无法解析的 import 且不是旧 API；B = 只有旧 API 问题（把 populate_buy_trend / populate_sell_trend 改成 populate_entry_trend / populate_exit_trend，逻辑不动即可跑）；C = 有无法解析 import，要先补依赖。
- **注意**：A 档只代表结构上能加载，不代表已经在你的数据上验证过。要确认赚钱必须自己回测。

## 三、评分口径（总分 100）

| 维度 | 分项 | 满分 |
| --- | --- | ---: |
| 可复现 60 | 有 backtest-result 15 / 参数 JSON 10 / README 区间 8 / README 数据来源 4 / 依赖全可解析 8 / 本条参数数 (<=5, x1.6) / 本条指标数 (<=5, x1.4) | 60 |
| 清晰 20 | 指标数 (<=6) + 参数数 (<=6) + 有止损 2 + 有 ROI 2 + 非旧 API 4 | 20 |
| 结果 20 | 有回测文件 8 / README 区间 5 / README 数据来源 3 / 指标数 (<=4) | 20 |

## 四、主表（按总分排序，前 300 条）

| # | 分 | 可复现 | 清晰 | 结果 | 档 | 类名 | 仓库 | 文件:行 | 参数 | 指标 | 缺什么 |
| ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | ---: | ---: | --- |
| 1 | 100 | 60 | 20 | 20 | A | SupertrendStrategy_Advanced | jinzheng8115/freqtrade-crypto-system | user_data/strategies/SupertrendStrategy_Advanced.py:17 | 9 | 7 |  |
| 2 | 100 | 60 | 20 | 20 | A | SupertrendStrategy_Smart | jinzheng8115/freqtrade-crypto-system | strategies/SupertrendStrategy_Smart.py:17 | 7 | 6 |  |
| 3 | 99 | 60 | 19 | 20 | A | SupertrendFuturesStrategyV4 | jinzheng8115/freqtrade-crypto-system | strategies/SupertrendFuturesStrategyV4.py:16 | 6 | 5 |  |
| 4 | 99 | 60 | 19 | 20 | A | AdaptiveStrategy | jinzheng8115/freqtrade-crypto-system | user_data/strategies/AdaptiveStrategy.py:10 | 6 | 5 |  |
| 5 | 99 | 60 | 19 | 20 | A | CombinedStrategy | jinzheng8115/freqtrade-crypto-system | user_data/strategies/CombinedStrategy.py:11 | 6 | 5 |  |
| 6 | 99 | 60 | 19 | 20 | A | SupertrendStrategy | jinzheng8115/freqtrade-crypto-system | user_data/strategies/SupertrendStrategy.py:17 | 6 | 5 |  |
| 7 | 87 | 52 | 20 | 15 | A | AlexBattleTankKillerV36 | fangkuai455645/freq_aws | user_data/strategies/AlexBattleTankKillerV36.py:44 | 71 | 6 | README无区间 |
| 8 | 87 | 52 | 20 | 15 | A | TrendRiderStrategy | darkvolg/Trading | FreqtradeBot/user_data/strategies/TrendRiderStrategy.py:25 | 9 | 7 | README无区间 |
| 9 | 87 | 52 | 20 | 15 | A | TrendRiderStrategyPublic | darkvolg/Trading | FreqtradeBot/user_data/strategies/TrendRiderStrategy_public.py:25 | 9 | 7 | README无区间 |
| 10 | 86 | 52 | 19 | 15 | A | AlexNexusForgeV7 | fangkuai455645/freq_aws | user_data/strategies/AlexNexusForgeV7.py:463 | 88 | 5 | README无区间 |
| 11 | 86 | 52 | 19 | 15 | A | AlexBattleTankProV2 | fangkuai455645/freq_aws | user_data/strategies/AlexBattleTankPro.py:44 | 42 | 5 | README无区间 |
| 12 | 84 | 51 | 18 | 15 | A | ZaratustraDCA5 | fangkuai455645/freq_aws | user_data/strategies/ZaratustraDCA5.py:61 | 12 | 4 | README无区间 |
| 13 | 83 | 50 | 18 | 15 | A | FreqaiExampleHybridStrategy | LazyPigPig/freqtrade-grid | freqtrade/templates/FreqaiExampleHybridStrategy.py:16 | 4 | 8 | README无区间 |
| 14 | 83 | 50 | 18 | 15 | A | FreqaiExampleHybridStrategy | versedpro/freqtrade-bot | freqtrade/templates/FreqaiExampleHybridStrategy.py:16 | 4 | 8 | README无区间 |
| 15 | 83 | 50 | 18 | 15 | A | FreqaiExampleHybridStrategy | fangkuai455645/freq_aws | freqtrade/templates/FreqaiExampleHybridStrategy.py:15 | 4 | 8 | README无区间 |
| 16 | 83 | 50 | 18 | 15 | A | FreqaiExampleHybridStrategy | terra-rebirth/freqtrade | freqtrade/templates/FreqaiExampleHybridStrategy.py:16 | 4 | 8 | README无区间 |
| 17 | 80 | 48 | 20 | 12 | A | ReinforcedSmoothScalp | TrickBaker/freqtrade-repos | user_data/strategies/ReinforcedSmoothScalp.py:14 | 18 | 8 | README无区间 |
| 18 | 80 | 48 | 20 | 12 | A | AdvancedFuturesStrategy | ACodePorter/freqtrade-future | user_data/strategies/AdvancedFuturesStrategy.py:36 | 7 | 9 | README无区间 |
| 19 | 80 | 49 | 17 | 14 | A | wtc | marcellinamichie291/trading_bot_server1 | freqtrade/user_data/strategies/wtc.py:31 | 12 | 3 | README无区间 |
| 20 | 79 | 48 | 19 | 12 | A | RossCameronFuturesStrategy | ACodePorter/freqtrade-future | user_data/strategies/RossCameronFuturesStrategy.py:25 | 7 | 5 | README无区间 |
| 21 | 79 | 48 | 19 | 12 | A | FuturesAIRiskStrategy | ACodePorter/freqtrade-future | user_data/strategies/FuturesAIRiskStrategy.py:25 | 6 | 5 | README无区间 |
| 22 | 78 | 47 | 16 | 15 | A | FreqaiExampleStrategy | versedpro/freqtrade-bot | freqtrade/templates/FreqaiExampleStrategy.py:15 | 2 | 7 | README无区间 |
| 23 | 78 | 47 | 16 | 15 | A | FreqaiExampleStrategy | 999suntin/freqtrade | freqtrade/templates/FreqaiExampleStrategy.py:15 | 2 | 7 | README无区间 |
| 24 | 78 | 47 | 16 | 15 | A | FreqaiExampleStrategy | superduong/ALIN | freqtrade/templates/FreqaiExampleStrategy.py:17 | 2 | 7 | README无区间 |
| 25 | 77 | 45 | 20 | 12 | A | Cenderawasih_30m_1d | stash86/MultiMA_TSL | user_data/strategies/Cenderawasih/Cenderawasih_30m_1d.py:64 | 36 | 6 | 无回测记录 |
| 26 | 77 | 45 | 20 | 12 | A | VolatilityRotationMR | HanGuWon/algorithm_trading | user_data/strategies/VolatilityRotationMR.py:26 | 21 | 6 | 无回测记录 |
| 27 | 77 | 45 | 20 | 12 | A | TrendRiderStrategy | darkvolg/trendrider-strategy | TrendRiderStrategy.py:25 | 9 | 7 | 无回测记录 |
| 28 | 77 | 48 | 16 | 13 | A | SmartTA | marcellinamichie291/trading_bot_server1 | freqtrade/user_data/strategies/SmartTA.py:10 | 12 | 2 | README无区间 |
| 29 | 77 | 48 | 16 | 13 | A | SmartTA | terrencstaciralphlindgr/trading_bot_dev | freqtrade/user_data/strategies/SmartTA.py:10 | 12 | 2 | README无区间 |
| 30 | 76 | 45 | 19 | 12 | A | Cenderawasih_30m | stash86/MultiMA_TSL | user_data/strategies/Cenderawasih/Cenderawasih_30m.py:63 | 24 | 5 | 无回测记录 |
| 31 | 76 | 48 | 16 | 12 | B | ReinforcedSmoothScalp | IvanLetteri/AITA---Strategies | reinforced-smooth-scalp-berlinguyinca/ReinforcedSmoothScalp.py:14 | 18 | 8 | 旧API、README无区间 |
| 32 | 76 | 46 | 18 | 12 | A | FreqaiExampleHybridStrategy | ericchegncn/CK_Quant | freqtrade/templates/FreqaiExampleHybridStrategy.py:15 | 4 | 8 | README无区间 |
| 33 | 74 | 44 | 18 | 12 | A | Matoa | stash86/MultiMA_TSL | user_data/strategies/Matoa/Matoa.py:36 | 21 | 4 | 无回测记录 |
| 34 | 74 | 44 | 18 | 12 | A | Cenderawasih_3_kucoin | stash86/MultiMA_TSL | user_data/strategies/Cenderawasih_kucoin/Cenderawasih_3_kucoin.py:40 | 15 | 4 | 无回测记录 |
| 35 | 73 | 45 | 16 | 12 | B | MultiMA_TSL3 | stash86/MultiMA_TSL | user_data/strategies/MultiMA_TSL.py:50 | 76 | 9 | 无回测记录、旧API |
| 36 | 73 | 45 | 16 | 12 | B | MultiMA_TSL4b | stash86/MultiMA_TSL | user_data/strategies/MultiMA_TSL/MultiMA_TSL4b.py:56 | 60 | 8 | 无回测记录、旧API |
| 37 | 73 | 46 | 15 | 12 | A | GodStraNew | marcellinamichie291/trading_bot_server1 | freqtrade/user_data/strategies/GodStraNew.py:460 | 24 | 1 | README无区间 |
| 38 | 73 | 44 | 14 | 15 | A | FreqaiExampleStrategy | LazyPigPig/freqtrade-grid | freqtrade/templates/FreqaiExampleStrategy.py:15 | 0 | 7 | 参数写死、README无区间 |
| 39 | 73 | 44 | 14 | 15 | A | FreqaiExampleStrategy | fangkuai455645/freq_aws | freqtrade/templates/FreqaiExampleStrategy.py:14 | 0 | 7 | 参数写死、README无区间 |
| 40 | 73 | 44 | 14 | 15 | A | FreqaiExampleStrategy | terra-rebirth/freqtrade | freqtrade/templates/FreqaiExampleStrategy.py:15 | 0 | 7 | 参数写死、README无区间 |
| 41 | 72 | 46 | 14 | 12 | A | WTDMIPRICEDCAStrategyFuture | LazyPigPig/freqtrade-grid | user_data/strategies/ADX_PRICE_WTDCA_Strategy_Future.py:23 | 5 | 1 | README无区间 |
| 42 | 71 | 43 | 16 | 12 | A | FreqaiExampleStrategy | TrickBaker/freqtrade-repos | user_data/strategies/FreqaiExampleStrategy.py:15 | 2 | 7 | README无区间 |
| 43 | 71 | 43 | 16 | 12 | A | demo | itbaduc/ft_strategy | core/user_data/strategies/demo.py:39 | 2 | 7 | README无区间 |
| 44 | 70 | 44 | 16 | 10 | A | hyperstrategy | justinbomber/freq_stgy | user_data/strategies/hyper_stgy.py:23 | 10 | 2 | README无区间 |
| 45 | 70 | 44 | 15 | 11 | A | CKQPublicTemplate | ericchegncn/CK_Quant | desktop/resources/ckq_public_template.py:16 | 4 | 3 | README无区间 |
| 46 | 70 | 45 | 13 | 12 | A | GRIDDMIPRICEStrategyFutureV2Both | LazyPigPig/freqtrade-grid | user_data/strategies/ADX_PRICE_DCA_Strategy_Future_Both.py:24 | 4 | 1 | README无区间 |
| 47 | 70 | 45 | 13 | 12 | A | GRIDDMIPRICEStrategyFutureV2Long | LazyPigPig/freqtrade-grid | user_data/strategies/ADX_PRICE_DCA_Strategy_Future_Long.py:24 | 4 | 1 | README无区间 |
| 48 | 70 | 45 | 13 | 12 | A | GRIDDMIPRICEStrategyFutureV2Short | LazyPigPig/freqtrade-grid | user_data/strategies/ADX_PRICE_DCA_Strategy_Future_Short.py:24 | 4 | 1 | README无区间 |
| 49 | 70 | 45 | 13 | 12 | A | Zeus | marcellinamichie291/trading_bot_server1 | freqtrade/user_data/strategies/Zeus.py:26 | 4 | 1 | README无区间 |
| 50 | 70 | 43 | 12 | 15 | A | Strategy004 | marcellinamichie291/trading_bot_server1 | freqtrade/user_data/strategies/Strategy004.py:12 | 0 | 4 | 参数写死、README无区间 |
| 51 | 69 | 38 | 19 | 12 | A | DailyBuyStrategy3_5_JPA | mkajnar/FreqAI_DAILY | DailyBuyStrategy3_5_JPA_TEMPLATE.py:15 | 14 | 5 | README无区间 |
| 52 | 69 | 41 | 19 | 9 | A | EV | 14790897/freqtrade-strategy | user_data/strategies/EV.py:24 | 9 | 5 | 无回测记录 |
| 53 | 69 | 38 | 19 | 12 | A | NostalgiaForInfinityV56 | sparkitup88/FQ_NFI | NostalgiaForInfinityV56.py:25 | 9 | 5 | README无区间 |
| 54 | 69 | 41 | 19 | 9 | A | E0V1E | 14790897/freqtrade-strategy | user_data/strategies/E0V1E.py:16 | 7 | 5 | 无回测记录 |
| 55 | 68 | 45 | 12 | 11 | B | DemaSmaCrossoverHopt | IvanLetteri/AITA---Strategies | demasmacrossover/DemaSmaCrossoverHopt.py:14 | 5 | 3 | 旧API、README无区间 |
| 56 | 67 | 40 | 18 | 9 | A | NASOSv5_mod4_E0V1E | 14790897/freqtrade-strategy | user_data/strategies/NASOSv5_mod4_E0V1E.py:39 | 22 | 4 | 无回测记录 |
| 57 | 67 | 37 | 18 | 12 | A | Cenderawasih_3 | nvmh0103/trading-bot | user_data/strategies/cavendish.py:40 | 14 | 4 | README无区间 |
| 58 | 67 | 35 | 20 | 12 | A | MiMoStrategy | denny8023/Freqtrade-MiMo-strategy | strategies/MiMoStrategy.py:38 | 8 | 9 | 无回测记录 |
| 59 | 67 | 35 | 20 | 12 | A | MiMoStrategyBaseline | denny8023/Freqtrade-MiMo-strategy | strategies/MiMoStrategyBaseline.py:38 | 8 | 9 | 无回测记录 |
| 60 | 67 | 41 | 16 | 10 | A | BollingerMeanReversion | DucTran2511/crypto-trading-lab | user_data/strategies/BollingerMeanReversion.py:21 | 7 | 2 | 无回测记录 |
| 61 | 67 | 41 | 16 | 10 | A | ATRAdaptiveMeanReversion | DucTran2511/crypto-trading-lab | user_data/strategies/ATRAdaptiveMeanReversion.py:17 | 6 | 2 | 无回测记录 |
| 62 | 67 | 41 | 16 | 10 | A | MultiTimeframeTrend | DucTran2511/crypto-trading-lab | user_data/strategies/MultiTimeframeTrend.py:16 | 6 | 2 | 无回测记录 |
| 63 | 66 | 38 | 16 | 12 | B | MultiMA_TSL4b | nvmh0103/trading-bot | user_data/strategies/multiMA.py:56 | 60 | 8 | 旧API、README无区间 |
| 64 | 66 | 44 | 12 | 10 | B | SupertrendHopt | IvanLetteri/AITA---Strategies | supertrend-soriano/SupertrendHopt.py:38 | 12 | 2 | 旧API、README无区间 |
| 65 | 66 | 44 | 12 | 10 | B | Supertrend | IvanLetteri/AITA---Strategies | supertrend-soriano/Supertrend_commented.py:27 | 12 | 2 | 旧API、README无区间 |
| 66 | 66 | 42 | 15 | 9 | A | mabStra | IvanLetteri/AITA---Strategies | mabstra-azizi/mabStra.py:15 | 10 | 1 | README无区间 |
| 67 | 66 | 40 | 14 | 12 | A | ReinforcedQuickie | TrickBaker/freqtrade-repos | user_data/strategies/ReinforcedQuickie.py:19 | 0 | 7 | 参数写死、README无区间 |
| 68 | 66 | 40 | 14 | 12 | A | FreqaiExampleStrategy | ericchegncn/CK_Quant | freqtrade/templates/FreqaiExampleStrategy.py:14 | 0 | 7 | 参数写死、README无区间 |
| 69 | 66 | 40 | 14 | 12 | A | AlphaOne | gundomi/laniakea | user_volumes/ankur/strategies/AlphaOne.py:6 | 0 | 7 | 参数写死、README无区间 |
| 70 | 66 | 42 | 14 | 10 | A | Heracles | IvanLetteri/AITA---Strategies | heracles-azizi/Heracles.py:28 | 4 | 2 | README无区间 |
| 71 | 66 | 42 | 14 | 10 | A | S1TrendFollow | toolazytoname/Sentinel | deploy/user_data/strategies/S1TrendFollow.py:101 | 4 | 2 | README无区间 |
| 72 | 66 | 42 | 14 | 10 | A | DualHalfTrendStrategy | Jason767445898/Atrade | user_data/backtest_results/backtest-result-2026-02-16_09-43-13/backtest-result-2026-02-16_09-43-13_DualHalfTrendStrategy.py:39 | 4 | 2 | README无区间 |
| 73 | 66 | 41 | 8 | 17 | B | BinHV45_stash | TheoBrigitte/freqtrade | strategies/BinHV45/BinHV45_stash.py:23 | 3 | 1 | 旧API |
| 74 | 66 | 41 | 11 | 14 | A | ReinforcedAverageStrategy | marcellinamichie291/trading_bot_server1 | freqtrade/user_data/strategies/ReinforcedAverageStrategy.py:14 | 0 | 3 | 参数写死、README无区间 |
| 75 | 66 | 38 | 10 | 18 | A | AdxSmas | TheoBrigitte/freqtrade | strategies/berlinguyinca/1h/AdxSmas.py:11 | 0 | 2 | 参数写死 |
| 76 | 66 | 38 | 10 | 18 | A | AwesomeMacd | TheoBrigitte/freqtrade | strategies/berlinguyinca/1h/AwesomeMacd.py:11 | 0 | 2 | 参数写死 |
| 77 | 66 | 38 | 10 | 18 | A | BbandRsi | TheoBrigitte/freqtrade | strategies/berlinguyinca/1h/BbandRsi.py:11 | 0 | 2 | 参数写死 |
| 78 | 66 | 38 | 10 | 18 | A | MACDStrategy_crossed | TheoBrigitte/freqtrade | strategies/MACDStrategy/MACDStrategy_crossed.py:13 | 0 | 2 | 参数写死 |
| 79 | 66 | 38 | 10 | 18 | A | MultiRSI | TheoBrigitte/freqtrade | strategies/berlinguyinca/MultiRSI.py:9 | 0 | 2 | 参数写死 |
| 80 | 64 | 37 | 20 | 7 | A | BollingerSqueezeScalpStrategy | marcosrioj/cryptotrader | user_data/strategies/BollingerSqueezeScalpStrategy.py:11 | 9 | 6 | 无回测记录、README无区间 |
| 81 | 63 | 38 | 17 | 8 | A | NASOSv5_mod3 | 14790897/freqtrade-strategy | user_data/strategies/originale/NASOSv5_mod3.py:38 | 18 | 3 | 无回测记录 |
| 82 | 63 | 37 | 19 | 7 | A | EMAScalpingStrategy | marcosrioj/cryptotrader | user_data/strategies/EMAScalpingStrategy.py:13 | 8 | 5 | 无回测记录、README无区间 |
| 83 | 63 | 36 | 12 | 15 | C | NostalgiaForInfinityX7 | wangc-joker/nfi-alpha-strategy | generated/parity_tmp/backtest-result-2026-04-25_09-45-21/backtest-result-2026-04-25_09-45-21_NostalgiaForInfinityX7.py:68 | 0 | 12 | 缺依赖、参数写死、README无区间 |
| 84 | 63 | 38 | 17 | 8 | A | EL | 14790897/freqtrade-strategy | user_data/strategies/originale/ElliotV8_original_ichiv3.py:44 | 8 | 3 | 无回测记录 |
| 85 | 63 | 38 | 17 | 8 | A | PullbackTrendReclaim | Michalo303/eurusd-agent-bot | crypto_freqtrade/user_data/strategies/PullbackTrendReclaim.py:12 | 8 | 3 | 无回测记录 |
| 86 | 63 | 38 | 16 | 9 | A | AIEnhancedStrategy | mfzhang/20251011-btc-trading-system | services/freqtrade-integration/strategy.py:20 | 4 | 4 | 无回测记录 |
| 87 | 63 | 39 | 14 | 10 | A | MACDVolume | DucTran2511/crypto-trading-lab | user_data/strategies/MACDVolume.py:15 | 4 | 2 | 无回测记录 |
| 88 | 63 | 39 | 14 | 10 | A | RSITrend | DucTran2511/crypto-trading-lab | user_data/strategies/RSITrend.py:16 | 4 | 2 | 无回测记录 |
| 89 | 63 | 39 | 12 | 12 | A | justinstrategy | justinbomber/freq_stgy | user_data/strategies/justin_stgy.py:24 | 0 | 4 | 参数写死、README无区间 |
| 90 | 62 | 40 | 10 | 12 | B | STRATEGY_BB_PLAY | prynix/freqbot | user_data/strategies/STRATEGY_BB_PLAY.py:16 | 0 | 7 | 旧API、参数写死、README无区间 |
| 91 | 62 | 40 | 10 | 12 | B | STRATEGY_DEFAULT | prynix/freqbot | user_data/strategies/STRATEGY_DEFAULT.py:16 | 0 | 7 | 旧API、参数写死、README无区间 |
| 92 | 62 | 40 | 10 | 12 | B | STRATEGY_FBPORT_GITHUB | prynix/freqbot | user_data/strategies/STRATEGY_FBPORT_GITHUB.py:16 | 0 | 7 | 旧API、参数写死、README无区间 |
| 93 | 62 | 39 | 14 | 9 | A | EMACrossover | DucTran2511/crypto-trading-lab | user_data/strategies/EMACrossover.py:30 | 5 | 1 | 无回测记录 |
| 94 | 62 | 39 | 14 | 9 | A | BtcRegimeKurz | mfaupel95/OmniMAKS | Agenten/Handel/freqtrade/user_data/strategies/BtcRegimeKurz.py:55 | 5 | 1 | 无回测记录 |
| 95 | 62 | 40 | 10 | 12 | B | STRATEGY_003_RSI_MFI_FISHERRSI | prynix/freqbot | user_data/strategies/STRATEGY_003_RSI_MFI_FISHERRSI.py:16 | 0 | 6 | 旧API、参数写死、README无区间 |
| 96 | 62 | 37 | 13 | 12 | A | M3GainersTrend | t734070824/m3_freqtrade_deepseek_crypto_top | freqtrade/user_data/strategies/M3GainersTrend.py:106 | 0 | 5 | 无回测记录、参数写死 |
| 97 | 61 | 38 | 13 | 10 | A | WaveSupportStrategy | MBWu/learn_wave_trade | strategies/freqtrade/WaveSupportStrategy.py:26 | 3 | 2 | 无回测记录 |
| 98 | 61 | 38 | 13 | 10 | A | EmaCrossStrategy | mfaupel95/OmniMAKS | Agenten/Handel/freqtrade/user_data/strategies/ema_cross.py:47 | 3 | 2 | 无回测记录 |
| 99 | 61 | 39 | 12 | 10 | A | SimpleFuturesStrategy | ACodePorter/freqtrade-future | user_data/strategies/SimpleFuturesStrategy.py:24 | 2 | 2 | README无区间 |
| 100 | 61 | 39 | 12 | 10 | A | DragonSlackStrategy | itbaduc/ft_strategy | core/user_data/strategies/DragonSlackStrategy.py:14 | 2 | 2 | README无区间 |
| 101 | 60 | 37 | 16 | 7 | B | BB_RPB_TSL | liquidmind313/freqtrade_set | BB_RPB_TSL/BB_RPB_TSL.py:93 | 73 | 15 | 无回测记录、旧API、README无区间 |
| 102 | 60 | 37 | 16 | 7 | B | BB_RPB_TSL | jilv220/BB_RPB_TSL | BB_RPB_TSL.py:105 | 71 | 15 | 无回测记录、旧API、README无区间 |
| 103 | 60 | 37 | 16 | 7 | B | BB_RPB_TSL | liquidmind313/freqtrade-algos | BB_RPB_TSL.py:92 | 67 | 15 | 无回测记录、旧API、README无区间 |
| 104 | 60 | 37 | 16 | 7 | B | BB_RPB_TSL_BI | jilv220/BB_RPB_TSL | BB_RPB_TSL_BI.py:92 | 62 | 15 | 无回测记录、旧API、README无区间 |
| 105 | 60 | 31 | 20 | 9 | A | TrendRiderStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/TrendRiderStrategy.py:22 | 9 | 7 | 无回测记录 |
| 106 | 60 | 35 | 18 | 7 | A | DeepAlphaStrategy | stefanoviana/deepalpha | freqai-plugin/example_strategy.py:36 | 4 | 9 | 无回测记录、README无区间 |
| 107 | 60 | 38 | 14 | 8 | A | OrderFlowRealScalp | mancas21/BACKTEST | code/OrderFlowRealScalp.py:27 | 12 | 0 | 无回测记录、无指标 |
| 108 | 60 | 39 | 12 | 9 | A | S2MomentumRotation | toolazytoname/Sentinel | deploy/user_data/strategies/S2MomentumRotation.py:78 | 3 | 1 | README无区间 |
| 109 | 60 | 36 | 12 | 12 | A | M3FundingShort | t734070824/m3_freqtrade_deepseek_crypto_top | freqtrade/user_data/strategies/M3FundingShort.py:54 | 0 | 4 | 无回测记录、参数写死 |
| 110 | 59 | 35 | 17 | 7 | A | NiblitAiMaster | riddo9906/niblit-lean-algos | freqtrade_strategies/NiblitAiMaster.py:78 | 4 | 5 | 无回测记录、README无区间 |
| 111 | 59 | 39 | 8 | 12 | B | STRATEGY_004_ADX_STOCH | prynix/freqbot | user_data/strategies/STRATEGY_004_ADX_STOCH.py:16 | 0 | 4 | 旧API、参数写死、README无区间 |
| 112 | 59 | 39 | 8 | 12 | B | STRATEGY_005_FASTSTOCH_RSI | prynix/freqbot | user_data/strategies/STRATEGY_005_FASTSTOCH_RSI.py:16 | 0 | 4 | 旧API、参数写死、README无区间 |
| 113 | 59 | 37 | 11 | 11 | A | Simple | TrickBaker/freqtrade-repos | user_data/strategies/Simple.py:12 | 0 | 3 | 参数写死、README无区间 |
| 114 | 59 | 38 | 9 | 12 | A | SupertrendStrategy | darkvolg/Trading | FreqtradeBot/user_data/strategies/SupertrendStrategy.py:39 | 0 | 1 | 参数写死、README无区间 |
| 115 | 58 | 30 | 16 | 12 | C | MacheteV8bRallimod | nvmh0103/trading-bot | user_data/strategies/machete_v8.py:26 | 33 | 14 | 缺依赖、README无区间 |
| 116 | 58 | 33 | 16 | 9 | C | CryptoFrog | froggleston/cryptofrog-strategies | CryptoFrog.py:20 | 8 | 9 | 无回测记录、缺依赖 |
| 117 | 58 | 32 | 14 | 12 | C | NostalgiaForInfinityX | justinbomber/freq_stgy | user_data/strategies/NostalgiaForInfinityX.py:116 | 0 | 16 | 缺依赖、参数写死、README无区间 |
| 118 | 58 | 35 | 12 | 11 | B | ichiV1_hyperopt | nvmh0103/trading-bot | user_data/strategies/ichi_v1-hyperopt.py:26 | 5 | 3 | 旧API、README无区间 |
| 119 | 58 | 38 | 11 | 9 | A | DevilStra | TrickBaker/freqtrade-repos | user_data/strategies/DevilStrategy.py:535 | 2 | 1 | README无区间 |
| 120 | 58 | 38 | 11 | 9 | A | GptStrategy | ckelsel/freqtrade_result | strategies/GptStrategy.py:25 | 2 | 1 | README无区间 |
| 121 | 58 | 33 | 11 | 14 | C | AlphaRegimeStrategy | wangc-joker/nfi-alpha-strategy | strategies/AlphaRegimeStrategy.py:21 | 0 | 3 | 缺依赖、参数写死、README无区间 |
| 122 | 57 | 33 | 20 | 4 | A | BB_RPB_TSL | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/BB_RPB_TSL/user_data/strategies/BB_RPB_TSL.py:106 | 71 | 15 | 无回测记录、README无区间 |
| 123 | 57 | 33 | 20 | 4 | A | GeneStrategy | pixelvision-lab-code/GeneTrader | strategies/GeneStrategy.py:110 | 45 | 15 | 无回测记录、README无区间 |
| 124 | 57 | 33 | 20 | 4 | A | OsirisUltimateStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisUltimateStrategy.py:68 | 33 | 11 | 无回测记录、README无区间 |
| 125 | 57 | 33 | 20 | 4 | A | OsirisGoldDT | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisGoldDT.py:46 | 29 | 10 | 无回测记录、README无区间 |
| 126 | 57 | 33 | 20 | 4 | A | TankAiRevival | metinbarut/lstm | tankai_rev_lstm/user_data/strategies/TankAiRevivalFuturesNew.py:27 | 27 | 11 | 无回测记录、README无区间 |
| 127 | 57 | 33 | 20 | 4 | A | OsirisGold | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisGold.py:42 | 26 | 10 | 无回测记录、README无区间 |
| 128 | 57 | 33 | 20 | 4 | A | OsirisResearchStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisResearchStrategy.py:41 | 25 | 10 | 无回测记录、README无区间 |
| 129 | 57 | 33 | 20 | 4 | A | ExampleLSTMStrategy | slcsolutions/freqailstm | V6/AlexStrategyFinalV6.py:16 | 20 | 9 | 无回测记录、README无区间 |
| 130 | 57 | 33 | 20 | 4 | A | OsirisPhantomStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisPhantomStrategy.py:41 | 16 | 8 | 无回测记录、README无区间 |
| 131 | 57 | 33 | 20 | 4 | A | ElliotV5_SMA | thino-dev/Freqtrade_Strategies | ElliotV5_SMA/ElliotV5_SMA.py:177 | 7 | 15 | 无回测记录、README无区间 |
| 132 | 57 | 33 | 20 | 4 | A | AlexStrategyFinalV9 | 14790897/my-strategies | LSTM/AlexStrategyFinalV90.py:18 | 11 | 9 | 无回测记录、README无区间 |
| 133 | 57 | 33 | 20 | 4 | A | AlexStrategyFinalV10 | slcsolutions/freqailstm | V10/AlexStrategyFinalV10.py:30 | 14 | 6 | 无回测记录、README无区间 |
| 134 | 57 | 33 | 20 | 4 | A | AlexStrategyFinalV8Hyper | slcsolutions/freqailstm | V8/1HOUR/AlexStrategyFinalV8Hyper.py:15 | 11 | 9 | 无回测记录、README无区间 |
| 135 | 57 | 33 | 20 | 4 | A | AlexStrategyFinalV9Hyper | slcsolutions/freqailstm | V9/AlexStrategyFinalV90Hyper.py:61 | 11 | 9 | 无回测记录、README无区间 |
| 136 | 57 | 30 | 18 | 9 | A | Bandtastic | sofasurvivor/Freqtradestrategies | user_data/strategies/Bandtastic.py:21 | 16 | 4 | 无回测记录 |
| 137 | 57 | 33 | 20 | 4 | A | OsirisDayTradeStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisDayTradeStrategy.py:69 | 13 | 6 | 无回测记录、README无区间 |
| 138 | 57 | 33 | 20 | 4 | A | EverGetChandelierExit | Mandark-droid/EverGetChandelierExit | user_data/strategies/EverGetChandelierExit.py:56 | 7 | 6 | 无回测记录、README无区间 |
| 139 | 57 | 33 | 20 | 4 | A | EverGetChandelierExitSMAOffSet | Mandark-droid/EverGetChandelierExit | user_data/strategies/EverGetChandelierExitSMAOffSet.py:57 | 7 | 6 | 无回测记录、README无区间 |
| 140 | 57 | 34 | 17 | 6 | A | EmaCrossRsi | Jalgoz/trading-plan | strategies/EmaCrossRsi.py:31 | 6 | 3 | 无回测记录、README无区间 |
| 141 | 56 | 33 | 19 | 4 | A | WolfStrategyV1_simple | mkajnar/WolfStrategy | user_data/strategies/WolfStrategyV1_simple.py:30 | 19 | 5 | 无回测记录、README无区间 |
| 142 | 56 | 33 | 19 | 4 | A | WolfStrategyV1_v2 | mkajnar/WolfStrategy | user_data/strategies/WolfStrategyV1_v2.py:30 | 19 | 5 | 无回测记录、README无区间 |
| 143 | 56 | 30 | 17 | 9 | C | Alvinchen_15m131_FreqAI | paskaa/freqtrade_freqai | user_data/strategies/Alvinchen_15m131_FreqAI.py:78 | 3 | 15 | 无回测记录、缺依赖 |
| 144 | 56 | 33 | 19 | 4 | A | VolumeSurgeStrategy | 896779967/Hands-Deep-Freq | strategies/VolumeSurgeStrategy.py:46 | 13 | 5 | 无回测记录、README无区间 |
| 145 | 56 | 33 | 19 | 4 | A | E0V1E | 14790897/my-strategies | E0V1E/E0V1E.py:16 | 11 | 5 | 无回测记录、README无区间 |
| 146 | 56 | 33 | 19 | 4 | A | S9_MFT_Aggressive_TrendAcceleration | DatianLee/trading-strategies | user_data/strategies/S9_MFT_Aggressive_TrendAcceleration.py:11 | 7 | 5 | 无回测记录、README无区间 |
| 147 | 56 | 30 | 17 | 9 | A | FReinforcedStrategy | alisalavati/freq | user_data/strategies/futures/FReinforcedStrategy.py:27 | 5 | 4 | 无回测记录 |
| 148 | 56 | 30 | 17 | 9 | A | FReinforcedStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/futures/FReinforcedStrategy.py:27 | 5 | 4 | 无回测记录 |
| 149 | 56 | 33 | 14 | 9 | A | VolatilitySystemV13_Opt1 | jinyan20240606/trade-stgs | user_data/strategies/futures/VolatilitySystemV13_Opt1.py:21 | 0 | 7 | 无回测记录、参数写死 |
| 150 | 56 | 34 | 11 | 11 | B | Obelisk_Ichimoku_ZEMA_v1 | nvmh0103/trading-bot | user_data/strategies/obelisk_ichimoku.py:34 | 4 | 3 | 旧API、README无区间 |
| 151 | 56 | 33 | 14 | 9 | A | VolatilitySystemV5 | jinyan20240606/trade-stgs | user_data/strategies/futures/VolatilitySystemV5.py:21 | 0 | 6 | 无回测记录、参数写死 |
| 152 | 56 | 33 | 14 | 9 | A | VolatilitySystemV5_Opt2 | jinyan20240606/trade-stgs | user_data/strategies/futures/VolatilitySystemV5_Opt2.py:21 | 0 | 6 | 无回测记录、参数写死 |
| 153 | 56 | 33 | 14 | 9 | A | VolatilitySystemV7_E | jinyan20240606/trade-stgs | user_data/strategies/futures/VolatilitySystemV7_E.py:21 | 0 | 6 | 无回测记录、参数写死 |
| 154 | 56 | 34 | 11 | 11 | A | SignalStrategy | gejandco-cyber/geja | user_data/strategies/SignalStrategy.py:32 | 0 | 3 | 无回测记录、参数写死 |
| 155 | 56 | 34 | 11 | 11 | A | M3CarryDip | t734070824/m3_freqtrade_deepseek_crypto_top | freqtrade/user_data/strategies/M3CarryDip.py:55 | 0 | 3 | 无回测记录、参数写死 |
| 156 | 56 | 34 | 11 | 11 | A | M3CarryDipTurbo | t734070824/m3_freqtrade_deepseek_crypto_top | freqtrade/user_data/strategies/M3CarryDipTurbo.py:55 | 0 | 3 | 无回测记录、参数写死 |
| 157 | 56 | 34 | 11 | 11 | A | M3CarryLong | t734070824/m3_freqtrade_deepseek_crypto_top | freqtrade/user_data/strategies/M3CarryLong.py:55 | 0 | 3 | 无回测记录、参数写死 |
| 158 | 56 | 34 | 11 | 11 | A | M3DipRevert | t734070824/m3_freqtrade_deepseek_crypto_top | freqtrade/user_data/strategies/M3DipRevert.py:60 | 0 | 3 | 无回测记录、参数写死 |
| 159 | 56 | 37 | 8 | 11 | A | IStrategy | versedpro/freqtrade-bot | freqtrade/strategy/interface.py:32 | 0 | 0 | 参数写死、无指标、README无区间 |
| 160 | 56 | 37 | 8 | 11 | A | IStrategy | 999suntin/freqtrade | freqtrade/strategy/interface.py:32 | 0 | 0 | 参数写死、无指标、README无区间 |
| 161 | 56 | 37 | 8 | 11 | A | IStrategy | GucciThief/digital-ocean-freqtrade | freqtrade/strategy/interface.py:48 | 0 | 0 | 参数写死、无指标、README无区间 |
| 162 | 56 | 37 | 8 | 11 | A | IStrategy | terra-rebirth/freqtrade | freqtrade/strategy/interface.py:32 | 0 | 0 | 参数写死、无指标、README无区间 |
| 163 | 55 | 33 | 18 | 4 | A | BtcHybrid | Chshjohnnyhappy119/btc-strategy-lab | user_data/strategies/BtcHybrid.py:37 | 5 | 5 | 无回测记录、README无区间 |
| 164 | 55 | 33 | 18 | 4 | A | SupertrendSD | teguh11/botbot2 | user_data/strategies/SupertrendSD.py:62 | 5 | 5 | 无回测记录、README无区间 |
| 165 | 55 | 30 | 13 | 12 | A | ClucMay72018 | nvmh0103/trading-bot | user_data/strategies/clucMay.py:20 | 0 | 5 | 参数写死、README无区间 |
| 166 | 54 | 27 | 20 | 7 | A | GeneTrader_gen10_1734895087_6007 | imsatoshi/GeneTrader | daily_results/20241223/gen10/GeneTrader_gen10_1734895087_6007.py:110 | 45 | 15 | 无回测记录、README无区间 |
| 167 | 54 | 27 | 20 | 7 | A | GeneStrategy | imsatoshi/GeneTrader | strategies/GeneStrategy.py:110 | 45 | 15 | 无回测记录、README无区间 |
| 168 | 54 | 32 | 18 | 4 | A | CombinedBinHClucAndMADV9 | docugs/freqtrade_strat | user_data/strategies/CombinedBinHClucAndMADV9.py:68 | 24 | 4 | 无回测记录、README无区间 |
| 169 | 54 | 32 | 18 | 4 | A | WolfStrategyV1 | mkajnar/WolfStrategy | WolfStrategyV1.py:35 | 17 | 4 | 无回测记录、README无区间 |
| 170 | 54 | 27 | 20 | 7 | A | binance | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/e0v1e/binance.py:21 | 14 | 6 | 无回测记录、README无区间 |
| 171 | 54 | 32 | 18 | 4 | A | EMA3SRSI_mtf | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/Marty_EMA/user_data/strategies/EMA3RSI_mtf.py:33 | 13 | 4 | 无回测记录、README无区间 |
| 172 | 54 | 32 | 18 | 4 | A | MartyEMA | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/Marty_EMA/user_data/strategies/MartyEMA.py:33 | 13 | 4 | 无回测记录、README无区间 |
| 173 | 54 | 32 | 18 | 4 | A | BigWill | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/BigWill/user_data/strategies/BigWill.py:27 | 12 | 4 | 无回测记录、README无区间 |
| 174 | 54 | 32 | 10 | 12 | C | NostalgiaForInfinityNext | modidhaval112/freqtrade-bot-dry-run | ft_userdata/user_data/strategies/NostalgiaForInfinityNext.py:82 | 0 | 15 | 缺依赖、参数写死、README无区间 |
| 175 | 54 | 27 | 20 | 7 | A | KeltnerBounce_Shorts | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/Bounce/KeltnerBounce_Shorts.py:14 | 6 | 8 | 无回测记录、README无区间 |
| 176 | 54 | 27 | 20 | 7 | A | BollingerBounce_Shorts | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/Bounce/BollingerBounce_Shorts.py:14 | 7 | 7 | 无回测记录、README无区间 |
| 177 | 54 | 27 | 20 | 7 | A | KeltnerBounce | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/Bounce/KeltnerBounce.py:16 | 6 | 8 | 无回测记录、README无区间 |
| 178 | 54 | 27 | 20 | 7 | A | BollingerBounce | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/Bounce/BollingerBounce.py:17 | 7 | 7 | 无回测记录、README无区间 |
| 179 | 54 | 32 | 18 | 4 | A | SolidStrategy | ritehgaire/Freqtrade--Strategies | SolidStrategy.py:10 | 10 | 4 | 无回测记录、README无区间 |
| 180 | 54 | 32 | 18 | 4 | A | TRIX | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/TRIX/user_data/strategies/TRIX.py:38 | 9 | 4 | 无回测记录、README无区间 |
| 181 | 54 | 32 | 10 | 12 | C | NostalgiaForInfinityX | modidhaval112/freqtrade-bot-dry-run | ft_userdata/user_data/strategies/NostalgiaForInfinityX.py:104 | 0 | 12 | 缺依赖、参数写死、README无区间 |
| 182 | 54 | 33 | 16 | 5 | A | BelieveInCoin | ntsd/freqtrade-configs | strategies/BelieveInCoin.py:186 | 6 | 2 | 无回测记录、README无区间 |
| 183 | 54 | 32 | 10 | 12 | C | SmoothScalp | vrhom90/FTstrategy | smoothscalp.py:28 | 0 | 8 | 缺依赖、参数写死、README无区间 |
| 184 | 54 | 33 | 15 | 6 | A | OdelfPulse | Odelf18/odelf-bot | bot/user_data/strategies/OdelfPulse.py:17 | 4 | 3 | 无回测记录、README无区间 |
| 185 | 54 | 36 | 8 | 10 | A | MoonDevTradingAgent | mfaupel95/OmniMAKS | Agenten/Handel/freqtrade/user_data/strategies/MoonDevTradingAgent.py:53 | 2 | 2 | 无回测记录 |
| 186 | 54 | 36 | 10 | 8 | A | MyStrategy | ckelsel/freqtrade_result | strategies/my_strategy.py:25 | 2 | 0 | 无指标、README无区间 |
| 187 | 54 | 36 | 10 | 8 | A | PeakTroughStrategy | itbaduc/ft_strategy | core/user_data/backtest_results/backtest-result-2025-04-25_08-43-23/backtest-result-2025-04-25_08-43-23_PeakTroughStrategy.py:41 | 2 | 0 | 无指标、README无区间 |
| 188 | 53 | 33 | 16 | 4 | B | Comb_ho4_7_H9 | docugs/freqtrade_strat | user_data/strategies/Comb_ho4_7_H9.py:114 | 837 | 11 | 无回测记录、旧API、README无区间 |
| 189 | 53 | 33 | 16 | 4 | B | NostalgiaForInfinityV7_SMA | jilv220/freqtrade-stuff | NostalgiaForInfinityV7_SMA.py:44 | 809 | 6 | 无回测记录、旧API、README无区间 |
| 190 | 53 | 33 | 16 | 4 | B | Combined_NFIv7_SMA | phuchust/freqtrade_strategy | Combined_NFIv7_SMA.py:44 | 809 | 6 | 无回测记录、旧API、README无区间 |
| 191 | 53 | 33 | 16 | 4 | B | Combined_NFIv7_SMA | loewensteinph/ft_grafana | user_data/strategies/Combined_NFIv7_SMA.py:44 | 809 | 6 | 无回测记录、旧API、README无区间 |
| 192 | 53 | 33 | 16 | 4 | B | Combined_NFIv6_SMA | loewensteinph/ft_grafana | user_data/strategies/Combined_NFIv6_SMA.py:43 | 689 | 6 | 无回测记录、旧API、README无区间 |
| 193 | 53 | 33 | 16 | 4 | B | NostalgiaForInfinityV6 | loewensteinph/ft_grafana | user_data/strategies/NostalgiaForInfinityV6.py:43 | 689 | 6 | 无回测记录、旧API、README无区间 |
| 194 | 53 | 33 | 16 | 4 | B | NFI46Z | jorgerance/freqtrade_strategies | NFI46Z.py:43 | 291 | 7 | 无回测记录、旧API、README无区间 |
| 195 | 53 | 33 | 16 | 4 | B | NFI46Offset | jorgerance/freqtrade_strategies | NFI46Offset.py:43 | 279 | 6 | 无回测记录、旧API、README无区间 |
| 196 | 53 | 33 | 16 | 4 | B | NFI46OffsetHOA1 | jorgerance/freqtrade_strategies | NFI46OffsetHOA1.py:43 | 279 | 6 | 无回测记录、旧API、README无区间 |
| 197 | 53 | 33 | 16 | 4 | B | NFI46 | jorgerance/freqtrade_strategies | NFI46.py:43 | 263 | 6 | 无回测记录、旧API、README无区间 |
| 198 | 53 | 33 | 16 | 4 | B | BB_RPB_TSL | ShahAnuj2610/my-freqtrade | user_data/strategies/BB_RPB_TSL.py:105 | 76 | 15 | 无回测记录、旧API、README无区间 |
| 199 | 53 | 33 | 16 | 4 | B | NASOSRv6_private_Reinuvader_20211121 | ShahAnuj2610/my-freqtrade | user_data/strategies/NASOSRv6_private_Reinuvader_20211121.py:114 | 70 | 17 | 无回测记录、旧API、README无区间 |
| 200 | 53 | 33 | 16 | 4 | B | BB_RTR | jilv220/freqtrade-stuff | BB_RTR_dca.py:102 | 71 | 15 | 无回测记录、旧API、README无区间 |
| 201 | 53 | 33 | 16 | 4 | B | true_lambo | jilv220/freqtrade-stuff | true_lambo/true_lambo.py:66 | 72 | 11 | 无回测记录、旧API、README无区间 |
| 202 | 53 | 33 | 16 | 4 | B | BB_RTR | ShahAnuj2610/my-freqtrade | user_data/strategies/BB_RTR.py:93 | 64 | 13 | 无回测记录、旧API、README无区间 |
| 203 | 53 | 33 | 16 | 4 | B | BigZ04_TSL4 | phuchust/freqtrade_strategy | BigZ04_TSL4.py:65 | 45 | 6 | 无回测记录、旧API、README无区间 |
| 204 | 53 | 33 | 16 | 4 | B | MultiMA_TSL3 | ShahAnuj2610/my-freqtrade | user_data/strategies/MultiMA_TSL.py:35 | 40 | 8 | 无回测记录、旧API、README无区间 |
| 205 | 53 | 33 | 16 | 4 | B | BB_RPB_TSL_RNG | jilv220/freqtrade-stuff | BB_RPB_TSL_RNG.py:42 | 36 | 8 | 无回测记录、旧API、README无区间 |
| 206 | 53 | 33 | 16 | 4 | B | BB_RPB_TSL_RNG | phuchust/freqtrade_strategy | BB_RPB_TSL_RNG.py:42 | 36 | 8 | 无回测记录、旧API、README无区间 |
| 207 | 53 | 33 | 16 | 4 | B | EgolStrategy | enricogolfieri/yuccatrader | user_data/strategies/example_only/EgolStrategy.py:192 | 38 | 6 | 无回测记录、旧API、README无区间 |
| 208 | 53 | 33 | 16 | 4 | B | MultiMA_TSL3 | richardjozsa/ft_strategies | strategies/multmatsl.py:34 | 35 | 8 | 无回测记录、旧API、README无区间 |
| 209 | 53 | 33 | 16 | 4 | B | MultiMA_TSL3 | ritehgaire/Freqtrade--Strategies | MultiMA_TSL3.py:34 | 35 | 8 | 无回测记录、旧API、README无区间 |
| 210 | 53 | 33 | 16 | 4 | B | CombinedBinHAndClucV8XH | phuchust/freqtrade_strategy | CombinedBinHAndClucV8XH.py:55 | 34 | 6 | 无回测记录、旧API、README无区间 |
| 211 | 53 | 33 | 16 | 4 | B | CombinedBinHAndClucV8Hyper | ShahAnuj2610/my-freqtrade | user_data/strategies/CombinedBinHAndClucV8Hyper.py:53 | 33 | 6 | 无回测记录、旧API、README无区间 |
| 212 | 53 | 33 | 16 | 4 | B | CombinedBinHAndClucV8 | nmenescardi/some_freqtrade_stuff | strategies/04_CombinedBinHAndClucV8.py:53 | 33 | 6 | 无回测记录、旧API、README无区间 |
| 213 | 53 | 33 | 16 | 4 | B | CombinedBinHAndClucV8 | ChaseRun/CryptoBot | user_data/strategies/CombinedBinHAndClucV8.py:55 | 33 | 6 | 无回测记录、旧API、README无区间 |
| 214 | 53 | 33 | 16 | 4 | B | cipher | richardjozsa/ft_strategies | strategies/cipher.py:73 | 32 | 6 | 无回测记录、旧API、README无区间 |
| 215 | 53 | 33 | 16 | 4 | B | cipher5mgold | richardjozsa/ft_strategies | strategies/cipher5mwgold.py:73 | 29 | 6 | 无回测记录、旧API、README无区间 |
| 216 | 53 | 33 | 16 | 4 | B | HPStrategyTFJPAConfirmV1 | DerSalvador/freqtrade-k8s-helm-chart | strategies/stratetgy_123124312412.py:17 | 25 | 9 | 无回测记录、旧API、README无区间 |
| 217 | 53 | 33 | 16 | 4 | B | cipher1h | richardjozsa/ft_strategies | strategies/cipher1h.py:73 | 26 | 6 | 无回测记录、旧API、README无区间 |
| 218 | 53 | 33 | 16 | 4 | B | cipher5m | richardjozsa/ft_strategies | strategies/cipher5m.py:73 | 26 | 6 | 无回测记录、旧API、README无区间 |
| 219 | 53 | 33 | 16 | 4 | B | CombinedBinHAndClucV7_OPT | nmenescardi/some_freqtrade_stuff | strategies/01_CombinedBinHAndClucV7_OPT.py:53 | 20 | 6 | 无回测记录、旧API、README无区间 |
| 220 | 53 | 33 | 16 | 4 | B | HPStrategy | picasso999/HighProfitStrategy | user_data/strategies/HPStrategy.py:50 | 17 | 8 | 无回测记录、旧API、README无区间 |
| 221 | 53 | 33 | 16 | 4 | B | ClucHAnix_hhll | jilv220/freqtrade-stuff | ClucHAnix_hhll.py:27 | 16 | 7 | 无回测记录、旧API、README无区间 |
| 222 | 53 | 33 | 16 | 4 | B | ElliotV5HO | docugs/freqtrade_strat | user_data/strategies/ElliotV5HO.py:225 | 7 | 14 | 无回测记录、旧API、README无区间 |
| 223 | 53 | 33 | 16 | 4 | B | ElliotV5 | docugs/freqtrade_strat | user_data/strategies/ElliotV5.py:374 | 7 | 14 | 无回测记录、旧API、README无区间 |
| 224 | 53 | 34 | 13 | 6 | B | NASOSv5_mod1 | liquidmind313/freqtrade-algos | NASOSv5_mod1sl.py:38 | 18 | 3 | 无回测记录、旧API、README无区间 |
| 225 | 53 | 34 | 13 | 6 | B | NASOSv5 | liquidmind313/freqtrade_set | antipump/NASOSv5_antipump.py:53 | 14 | 3 | 无回测记录、旧API、README无区间 |
| 226 | 53 | 34 | 13 | 6 | B | wtc | serhankilicarslan/freqtrade-bot | user_data/strategies/wtc.py:31 | 12 | 3 | 无回测记录、旧API、README无区间 |
| 227 | 53 | 27 | 19 | 7 | A | E0V1EAI | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/e0v1e/E0V1EAI.py:13 | 5 | 9 | 无回测记录、README无区间 |
| 228 | 53 | 31 | 18 | 4 | A | FreqaiExampleHybridStrategy | danialmor/VERTEX | trading/freqtrade/freqtrade/templates/FreqaiExampleHybridStrategy.py:15 | 4 | 8 | 无回测记录、README无区间 |
| 229 | 53 | 31 | 18 | 4 | A | BigMacD | modster/freqtrade-macd | user_data/strategies/big-mac-d.py:20 | 4 | 7 | 无回测记录、README无区间 |
| 230 | 53 | 27 | 14 | 12 | A | MiMoStrategyAI | denny8023/Freqtrade-MiMo-strategy | strategies/MiMoStrategyAI.py:25 | 0 | 9 | 无回测记录、参数写死 |
| 231 | 52 | 29 | 16 | 7 | C | NostalgiaForInfinityNext | liquidmind313/freqtrade_set | NFi-731-BUSD/NostalgiaForInfinityNext.py:73 | 1179 | 14 | 无回测记录、缺依赖、README无区间 |
| 232 | 52 | 33 | 15 | 4 | B | NostalgiaForInfinityNext | jorgerance/freqtrade_strategies | NostalgiaForInfinityNext.py:43 | 648 | 5 | 无回测记录、旧API、README无区间 |
| 233 | 52 | 29 | 16 | 7 | C | BB_RPB_TSL_SMA_Tranz | liquidmind313/freqtrade-algos | BB_RPB_TSL_SMA_Tranz_TB.py:433 | 508 | 16 | 无回测记录、缺依赖、README无区间 |
| 234 | 52 | 29 | 16 | 7 | C | BB_RPB_TSL_SMA_Tranz_TB_MOD | liquidmind313/freqtrade-algos | BB_RPB_TSL_SMA_Tranz.py:354 | 481 | 15 | 无回测记录、缺依赖、README无区间 |
| 235 | 52 | 33 | 15 | 4 | B | NFI5MOHO_WIP | phuchust/freqtrade_strategy | NFI5MOHO_WIP.py:48 | 195 | 5 | 无回测记录、旧API、README无区间 |
| 236 | 52 | 33 | 15 | 4 | B | NFI5MOHO_WIP | ShahAnuj2610/my-freqtrade | user_data/strategies/NFI5MOHO_WIP.py:48 | 195 | 5 | 无回测记录、旧API、README无区间 |
| 237 | 52 | 33 | 15 | 4 | B | NFI5MOHO_WIP | docugs/freqtrade_strat | user_data/strategies/NFI5MOHO_WIP.py:48 | 195 | 5 | 无回测记录、旧API、README无区间 |
| 238 | 52 | 33 | 15 | 4 | B | NostalgiaForInfinityV5MultiOffsetAndHO2 | jorgerance/freqtrade_strategies | NostalgiaForInfinityV5MultiOffsetAndHO2.py:48 | 195 | 5 | 无回测记录、旧API、README无区间 |
| 239 | 52 | 29 | 16 | 7 | C | ClucHAnix_BB_RPB_MOD | liquidmind313/freqtrade_set | BB_RPB_TSL/ClucHAnix_BB_RPB_MOD2.py:28 | 47 | 8 | 无回测记录、缺依赖、README无区间 |
| 240 | 52 | 33 | 15 | 4 | B | BigZ04_TSL1 | docugs/freqtrade_strat | user_data/strategies/BigZ04_TSL1.py:57 | 36 | 5 | 无回测记录、旧API、README无区间 |
| 241 | 52 | 33 | 15 | 4 | B | MarketChyperHyperStrategy | ritehgaire/Freqtrade--Strategies | MarketChyperHyperStrategy.py:18 | 33 | 5 | 无回测记录、旧API、README无区间 |
| 242 | 52 | 33 | 15 | 4 | B | NostalgiaForInfinityV2_OPT | nmenescardi/some_freqtrade_stuff | strategies/08_NostalgiaForInfinityV2_OPT.py:50 | 11 | 5 | 无回测记录、旧API、README无区间 |
| 243 | 52 | 32 | 16 | 4 | A | Claude | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/claude/user_data/strategies/Claude.py:9 | 11 | 4 | 无回测记录、README无区间 |
| 244 | 52 | 33 | 15 | 4 | B | pmaxTest | jilv220/freqtrade-stuff | pmaxTest.py:15 | 5 | 9 | 无回测记录、旧API、README无区间 |
| 245 | 52 | 33 | 10 | 9 | B | Scalping | 14790897/freqtrade-strategy | user_data/strategies/Scalping.py:36 | 0 | 6 | 无回测记录、旧API、参数写死 |
| 246 | 52 | 36 | 6 | 10 | B | BigAmount | ckelsel/freqtrade_result | strategies/big_amount.py:19 | 0 | 2 | 旧API、参数写死、README无区间 |
| 247 | 52 | 36 | 6 | 10 | B | ma8 | ckelsel/freqtrade_result | strategies/ma8.py:19 | 0 | 2 | 旧API、参数写死、README无区间 |
| 248 | 52 | 36 | 6 | 10 | B | ma_roi | ckelsel/freqtrade_result | strategies/ma_roi.py:19 | 0 | 2 | 旧API、参数写死、README无区间 |
| 249 | 52 | 36 | 6 | 10 | B | sm_ema_4h | ckelsel/freqtrade_result | strategies/sm_ema_4h.py:19 | 0 | 2 | 旧API、参数写死、README无区间 |
| 250 | 52 | 34 | 9 | 9 | A | SimpleRL | gundomi/laniakea | user_volumes/ankur/strategies/SimpleRL.py:5 | 0 | 1 | 参数写死、README无区间 |
| 251 | 52 | 34 | 9 | 9 | A | ml | gundomi/laniakea | user_volumes/ankur_ml/strategies/ml.py:7 | 0 | 1 | 参数写死、README无区间 |
| 252 | 51 | 30 | 17 | 4 | A | RL_kdog_futures | kyrypto/kdog-freqai-strats | user_data/strategies/RL_kdog_futures.py:16 | 3 | 8 | 无回测记录、README无区间 |
| 253 | 51 | 31 | 14 | 6 | A | MacdMomentum | riddo9906/niblit-lean-algos | freqtrade_strategies/MacdMomentum.py:22 | 3 | 3 | 无回测记录、README无区间 |
| 254 | 51 | 31 | 14 | 6 | A | RsiMeanReversion | riddo9906/niblit-lean-algos | freqtrade_strategies/RsiMeanReversion.py:21 | 3 | 3 | 无回测记录、README无区间 |
| 255 | 50 | 32 | 14 | 4 | B | BigZ04 | loewensteinph/ft_grafana | user_data/strategies/BigZ04.py:54 | 30 | 4 | 无回测记录、旧API、README无区间 |
| 256 | 50 | 32 | 14 | 4 | B | CombinedBinHClucAndMADV9 | loewensteinph/ft_grafana | user_data/strategies/CombinedBinHClucAndMADV9.py:68 | 24 | 4 | 无回测记录、旧API、README无区间 |
| 257 | 50 | 32 | 14 | 4 | B | CombinedBinHClucAndMADV9 | nmenescardi/some_freqtrade_stuff | strategies/06_CombinedBinHAndClucV9.py:68 | 24 | 4 | 无回测记录、旧API、README无区间 |
| 258 | 50 | 32 | 14 | 4 | B | Bandtastic | TreborNamor/freqtrade_strategies | strategies/Bandtastic.py:22 | 16 | 4 | 无回测记录、旧API、README无区间 |
| 259 | 50 | 32 | 14 | 4 | B | CombinedBinHAndClucV6H | nmenescardi/some_freqtrade_stuff | strategies/05_CombinedBinHAndClucV6H.py:53 | 15 | 4 | 无回测记录、旧API、README无区间 |
| 260 | 50 | 32 | 14 | 4 | B | CombinedBinHAndClucV6H_OPT | nmenescardi/some_freqtrade_stuff | strategies/05_CombinedBinHAndClucV6H_OPT.py:53 | 15 | 4 | 无回测记录、旧API、README无区间 |
| 261 | 50 | 30 | 17 | 3 | A | MultiIndicatorAdaptiveStrategy | 896779967/Hands-Deep-Freq | strategies/MultiIndicatorAdaptiveStrategy.py:52 | 14 | 3 | 无回测记录、README无区间 |
| 262 | 50 | 32 | 14 | 4 | B | ClucHAnix_5m1 | phuchust/freqtrade_strategy | ClucHAnix_5mTB1.py:29 | 12 | 4 | 无回测记录、旧API、README无区间 |
| 263 | 50 | 27 | 16 | 7 | A | FSupertrendStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/futures/FSupertrendStrategy.py:22 | 12 | 2 | 无回测记录 |
| 264 | 50 | 30 | 17 | 3 | A | ElliotV5_SMA_mod1 | thino-dev/Freqtrade_Strategies | ElliotV5_SMA/ElliotV5_SMA_mod1.py:48 | 9 | 3 | 无回测记录、README无区间 |
| 265 | 50 | 30 | 17 | 3 | A | S1_HFT_Conservative_MicroTrend_Scalper | DatianLee/trading-strategies | user_data/strategies/S1_HFT_Conservative_MicroTrend_Scalper.py:17 | 9 | 3 | 无回测记录、README无区间 |
| 266 | 50 | 33 | 12 | 5 | B | SwingHighToSky | serhankilicarslan/freqtrade-bot | user_data/strategies/Swing-High-To-Sky.py:36 | 8 | 2 | 无回测记录、旧API、README无区间 |
| 267 | 50 | 30 | 17 | 3 | A | S10_LFT_Aggressive_RegimeSwitch_Trend | DatianLee/trading-strategies | user_data/strategies/S10_LFT_Aggressive_RegimeSwitch_Trend.py:11 | 7 | 3 | 无回测记录、README无区间 |
| 268 | 50 | 30 | 17 | 3 | A | S2_HFT_Aggressive_MeanReversion_Fade | DatianLee/trading-strategies | user_data/strategies/S2_HFT_Aggressive_MeanReversion_Fade.py:11 | 7 | 3 | 无回测记录、README无区间 |
| 269 | 50 | 30 | 17 | 3 | A | S3_MFT_Conservative_TrendPullback | DatianLee/trading-strategies | user_data/strategies/S3_MFT_Conservative_TrendPullback.py:11 | 7 | 3 | 无回测记录、README无区间 |
| 270 | 50 | 30 | 17 | 3 | A | S8_HFT_Progressive_Orderflow_Impulse | DatianLee/trading-strategies | user_data/strategies/S8_HFT_Progressive_Orderflow_Impulse.py:11 | 7 | 3 | 无回测记录、README无区间 |
| 271 | 50 | 30 | 17 | 3 | A | EmaStrategy | redace85/freq_trader_research | user_data/strategies/ema_strategy.py:34 | 7 | 3 | 无回测记录、README无区间 |
| 272 | 50 | 30 | 17 | 3 | A | KamaWeeklyStrategy | redace85/freq_trader_research | user_data/strategies/kama_weekly_strategy.py:34 | 7 | 3 | 无回测记录、README无区间 |
| 273 | 50 | 30 | 17 | 3 | A | QuantTrend | teguh11/botbot2 | user_data/strategies/QuantTrend.py:30 | 7 | 3 | 无回测记录、README无区间 |
| 274 | 50 | 30 | 17 | 3 | A | TrendRSI | gyc567/CryptoAggHarmonic | app/strategies/trend_rsi_strategy.py:50 | 6 | 3 | 无回测记录、README无区间 |
| 275 | 50 | 27 | 16 | 7 | A | SMAOffset_Hippocritical_dca | samgermain/thothmind-flask-server | SMAOffset_Hippocritical_dca.py:47 | 7 | 2 | 无回测记录 |
| 276 | 50 | 33 | 12 | 5 | B | SMAOffsetStrategy | dx0dy/trade-stuff-public | user_data/strategies/sma_offset_strategy.py:34 | 6 | 2 | 无回测记录、旧API、README无区间 |
| 277 | 50 | 29 | 14 | 7 | A | FreqaiExampleStrategy | wangc-joker/frq_ai | user_data/strategies/FreqaiExampleStrategy.py:14 | 0 | 7 | 无回测记录、参数写死、README无区间 |
| 278 | 50 | 35 | 7 | 8 | A | MoonDevTopMovers | mfaupel95/OmniMAKS | Agenten/Handel/freqtrade/user_data/strategies/MoonDevTopMovers.py:52 | 3 | 0 | 无回测记录、无指标 |
| 279 | 49 | 25 | 20 | 4 | C | MacheteV8b | coin-trade/strat_DavF27 | MacheteV8b.py:41 | 29 | 14 | 无回测记录、缺依赖、README无区间 |
| 280 | 49 | 25 | 20 | 4 | C | FreqAIHybridStrategy | vaskosmihaylov/freqtrade-strategy-lab | FreqAIHybridStrategy.py/FreqAIHybridStrategy.py:46 | 8 | 8 | 无回测记录、缺依赖、README无区间 |
| 281 | 49 | 27 | 15 | 7 | A | FAdxSmaStrategy | alisalavati/freq | user_data/strategies/futures/FAdxSmaStrategy.py:25 | 5 | 2 | 无回测记录 |
| 282 | 49 | 27 | 15 | 7 | A | FAdxSmaStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/futures/FAdxSmaStrategy.py:25 | 5 | 2 | 无回测记录 |
| 283 | 49 | 27 | 15 | 7 | A | FAdxSmaStrategy | ylxq008/strategies | user_data/strategies/futures/FAdxSmaStrategy.py:25 | 5 | 2 | 无回测记录 |
| 284 | 49 | 31 | 9 | 9 | A | PairTradingJansen | djienne/Pair_Trading_Jansen | freqtrade_live/user_data/strategies/PairTradingJansen.py:98 | 0 | 1 | 无回测记录、参数写死 |
| 285 | 48 | 25 | 14 | 9 | C | Alvinchen_v34_20 | paskaa/freqtrade_freqai | user_data/strategies/Alvinchen_v34_20.py:73 | 0 | 15 | 无回测记录、缺依赖、参数写死 |
| 286 | 48 | 29 | 12 | 7 | A | NFIAIWrapperStrategy | wangc-joker/frq_ai | user_data/strategies/NFIAIWrapperStrategy.py:29 | 0 | 11 | 无回测记录、参数写死、README无区间 |
| 287 | 48 | 28 | 16 | 4 | A | RL_kdog_spot | kyrypto/kdog-freqai-strats | user_data/strategies/RL_kdog_spot.py:17 | 2 | 7 | 无回测记录、README无区间 |
| 288 | 48 | 28 | 13 | 7 | C | ClucHAnix | liquidmind313/freqtrade_set | Clucha E01VE/ClucHAnix.py:21 | 5 | 4 | 无回测记录、缺依赖、README无区间 |
| 289 | 48 | 30 | 13 | 5 | A | EmaTripleCross | riddo9906/niblit-lean-algos | freqtrade_strategies/EmaTripleCross.py:21 | 3 | 2 | 无回测记录、README无区间 |
| 290 | 48 | 29 | 8 | 11 | C | IStrategy | superduong/ALIN | freqtrade/strategy/interface.py:33 | 0 | 0 | 缺依赖、参数写死、无指标、README无区间 |
| 291 | 48 | 29 | 8 | 11 | C | IStrategy | superduong/duongbot003 | freqtrade/strategy/interface.py:33 | 0 | 0 | 缺依赖、参数写死、无指标、README无区间 |
| 292 | 47 | 23 | 20 | 4 | A | NFI5MOHO_WIP | Haoyun8/Freqai11.py | NFI5MOHO_WIP.py:15 | 195 | 16 | 无回测记录、README无区间 |
| 293 | 47 | 23 | 20 | 4 | A | BB_RPB_TSL_BI | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/BB_RPB_TSL_BI.py:92 | 62 | 15 | 无回测记录、README无区间 |
| 294 | 47 | 23 | 20 | 4 | A | AlexBattleTankKillerV3 | jaredrsommer/freqtradestrategies | AlexBattleTankKillerV3.py:44 | 70 | 6 | 无回测记录、README无区间 |
| 295 | 47 | 26 | 14 | 7 | B | AWATRCT | HANSAFUNC/freqtrade_strategies | strategies/AWATRCT.py:176 | 48 | 4 | 无回测记录、旧API、README无区间 |
| 296 | 47 | 23 | 20 | 4 | A | AlexBTK_CT | jaredrsommer/freqtradestrategies | AlexBTK_CT.py:44 | 44 | 6 | 无回测记录、README无区间 |
| 297 | 47 | 23 | 20 | 4 | A | LorentzianClassification | jaredrsommer/freqtradestrategies | LorentzianClassification (2).py:10 | 32 | 6 | 无回测记录、README无区间 |
| 298 | 47 | 23 | 20 | 4 | A | TankAiRevival | jaredrsommer/freqtradestrategies | TankAiRevival.py:29 | 27 | 10 | 无回测记录、README无区间 |
| 299 | 47 | 23 | 20 | 4 | A | GKD_CT | jaredrsommer/freqtradestrategies | GKD_CT.py:24 | 25 | 10 | 无回测记录、README无区间 |
| 300 | 47 | 23 | 20 | 4 | A | GKD_C | jaredrsommer/freqtradestrategies | GKD_C.py:16 | 21 | 9 | 无回测记录、README无区间 |

## 五、其余 A 档（能直接加载，分数较低）

| # | 分 | 类名 | 仓库 | 文件:行 | 参数 | 指标 |
| ---: | ---: | --- | --- | --- | ---: | ---: |
| 301 | 46 | HausSpur | mfaupel95/OmniMAKS | Agenten/Handel/freqtrade/user_data/strategies/HausSpur.py:25 | 0 | 0 |
| 302 | 45 | UTWithSTCStrategy | catman77/algotrade_strategies | archieved/UTWithSTCStrategy.py:17 | 12 | 2 |
| 303 | 45 | ForexRobootSuperScalper | jaredrsommer/freqtradestrategies | ForexRobootSuperScalper (2).py:10 | 7 | 6 |
| 304 | 45 | KeltnerOptimizedV2 | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/KelterOptimizedV2.py:23 | 5 | 5 |
| 305 | 45 | BollingerSqueeze | riddo9906/niblit-lean-algos | freqtrade_strategies/BollingerSqueeze.py:24 | 2 | 2 |
| 306 | 45 | SupertrendAtr | riddo9906/niblit-lean-algos | freqtrade_strategies/SupertrendAtr.py:21 | 2 | 2 |
| 307 | 44 | eltoro1_4 | jaredrsommer/freqtradestrategies | eltoro1_4.py:44 | 72 | 4 |
| 308 | 44 | ultratank | jaredrsommer/freqtradestrategies | ultratank (copy).py:20 | 70 | 4 |
| 309 | 44 | dualwave | jaredrsommer/freqtradestrategies | dualwave.py:35 | 67 | 4 |
| 310 | 44 | eltoro1_4_simple | jaredrsommer/freqtradestrategies | eltoro1_4_simple.py:44 | 66 | 4 |
| 311 | 44 | kalthetank | jaredrsommer/freqtradestrategies | kalthetank (2).py:26 | 62 | 4 |
| 312 | 44 | TRIWAVE | jaredrsommer/freqtradestrategies | TRIWAVE.py:36 | 52 | 4 |
| 313 | 44 | BZ04HO2 | kowhi/flessner_freqtrade | user_data/strategies/bz04ho2.py:16 | 42 | 4 |
| 314 | 44 | HEW | jaredrsommer/freqtradestrategies | HEW.py:22 | 25 | 4 |
| 315 | 44 | MarkovRSIStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.MarkovRSI/MarkovRSIStrategy.py:14 | 14 | 4 |
| 316 | 44 | MarkovFastEMAStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.MarkovFastEMA/MarkovFastEMAStrategy.py:14 | 13 | 4 |
| 317 | 44 | MarkovVolumeStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.MarkovVolume/MarkovVolumeStrategy.py:14 | 13 | 4 |
| 318 | 44 | MarkovStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.Markov/MarkovStrategy.py:14 | 11 | 4 |
| 319 | 44 | GKD_FisherTransformMTF | jaredrsommer/freqtradestrategies | GKD_FisherTransformMTF.py:13 | 11 | 4 |
| 320 | 44 | Best5m | HANSAFUNC/freqtrade_strategies | strategies/Best5m.py:37 | 11 | 2 |
| 321 | 44 | EMACrossoverStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.EMACrossover/EMACrossoverStrategy.py:11 | 6 | 4 |
| 322 | 44 | SwingHighToSky | WKoniczynski/freqtrade_bot | user_data/strategies/swing_high_to_sky.py:30 | 8 | 2 |
| 323 | 44 | FenixTopProfit | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/Fenix/FenixTopProfit.py:18 | 3 | 4 |
| 324 | 44 | MACDVStrategy | thino-dev/Freqtrade_Strategies | MACDVStrategy.py:20 | 5 | 2 |
| 325 | 44 | KoreanStarterStrategy | CattonNyan/freqtrade-vibe-strategies | strategies/KoreanStarterStrategy.py:12 | 3 | 3 |
| 326 | 44 | S6_LFT_Progressive_Momentum_Rotation | DatianLee/trading-strategies | user_data/strategies/S6_LFT_Progressive_Momentum_Rotation.py:14 | 3 | 3 |
| 327 | 43 | QuickAdapterV3 | jerome-benoit/freqai-strategies | quickadapter/user_data/strategies/QuickAdapterV3.py:175 | 0 | 15 |
| 328 | 43 | QuickAdapterV3 | slcsolutions/freqailstm | V12/QuickAdapterV3.py:47 | 0 | 15 |
| 329 | 43 | QuickAdapterV3 | coffeecloudgit/freqai-strategies | quickadapter/user_data/strategies/QuickAdapterV3.py:48 | 0 | 15 |
| 330 | 43 | QuickAdapterV3 | vaskosmihaylov/freqai-foundry-strategies | quickadapter/user_data/strategies/QuickAdapterV3.py:78 | 0 | 15 |
| 331 | 43 | OsirisMultiScalp | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisMultiScalp.py:50 | 9 | 1 |
| 332 | 43 | StrategyScalpingFast2 | DerSalvador/freqtrade-k8s-helm-chart | strategies/StrategyScalpingFast2.py:12 | 0 | 8 |
| 333 | 43 | FreqaiExampleStrategy | danialmor/VERTEX | trading/freqtrade/freqtrade/templates/FreqaiExampleStrategy.py:14 | 0 | 7 |
| 334 | 43 | NiblitSignalStrategy | riddo9906/Niblit | niblit-lean-algos/algorithms/21_niblit_freqtrade/NiblitSignalStrategy.py:68 | 0 | 7 |
| 335 | 43 | SuperReversal_mtf | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/SuperReversal/user_data/strategies/SuperReversal_mtf.py:33 | 4 | 2 |
| 336 | 43 | FreqaiExampleHybridStrategy | HanishDhanwalkar/VisionTrade | fretrade_templates/FreqaiExampleHybridStrategy.py:14 | 4 | 2 |
| 337 | 43 | KNNStrategy | catman77/algotrade_strategies | archieved/knn_strategy.py:23 | 0 | 6 |
| 338 | 43 | Smaoffset_hov_roi_chgx_ftr | samgermain/thothmind-flask-server | Smaoffset_hov_roi_chgx_ftr.py:61 | 0 | 4 |
| 339 | 43 | MeanReversionFullHistoryBase | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/MeanReversionFullHistoryStrategy.py:19 | 0 | 3 |
| 340 | 43 | ha_strat | tjgeirk/freqport | bot1/strategies/ha_strat.py:10 | 0 | 3 |
| 341 | 43 | Break1h | astrafeng/CryptoQuantX | BreakoutCatcher/Break1h.py:23 | 0 | 2 |
| 342 | 43 | TrendCatcher | astrafeng/CryptoQuantX | TrendCatcher/TrendCatcher.py:23 | 0 | 2 |
| 343 | 42 | Claude | Lord1Egypt/atum | strategy-library/python/freqtrade/ynstf_Good-Freqtrade-Strategies/Claude.py:9 | 11 | 4 |
| 344 | 42 | KamaFama_2 | 14790897/my-strategies | negative example/kamafama/KamaFama_2.py:50 | 1 | 4 |
| 345 | 42 | TradeClaw | imsatoshi/TradeClaw | freqtrade/strategies/TradeClaw.py:19 | 0 | 5 |
| 346 | 42 | ScalpingFreqaiStrategy | stophobia/crypto-quant-lab | user_data/strategies/ScalpingFreqaiStrategy.py:9 | 0 | 5 |
| 347 | 42 | SmartVolumeSurge_Short | 896779967/Hands-Deep-Freq | strategies/SmartVolumeSurge_Short.py:12 | 0 | 5 |
| 348 | 42 | ExternalDecisionStrategy | Kyle-Kao2023/p1-overdrive-ns | adapters/freqtrade/ExternalDecisionStrategy.py:18 | 1 | 4 |
| 349 | 42 | UTBotStrategy | catman77/algotrade_strategies | archieved/UT_BOT_Strategy.py:22 | 0 | 5 |
| 350 | 42 | OsirisFunnelV3 | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisFunnelV3.py:29 | 0 | 5 |
| 351 | 42 | OsirisFunnelV3Trail | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisFunnelV3Trail.py:34 | 0 | 5 |
| 352 | 42 | VPA80 | n5trhmstc7-collab/freqtrade-vpa80 | strategies/VPA80.py:6 | 0 | 5 |
| 353 | 42 | MyMACDStrategy | MattYudha/Trading-bou----matt | user_data/strategies/MyMACDStrategy.py:25 | 2 | 1 |
| 354 | 41 | AIPoweredScalpingStrategyV1 | catman77/algotrade_strategies | ai_powered_scalping_strategy_v1.py:25 | 0 | 8 |
| 355 | 41 | ScalpingStrategy | catman77/algotrade_strategies | archieved/scalping_strategy.py:18 | 6 | 1 |
| 356 | 41 | FreqaiStrategy_v2 | mmartel86/freqtrade-setup | strategies/FreqaiStrategy_v2.py:9 | 0 | 7 |
| 357 | 41 | KineticEmpireStrategy | codebytelabs/KineticEmpire | src/kinetic_empire/strategy/kinetic_empire.py:25 | 0 | 3 |
| 358 | 40 | glassnodePolyStrategy | wtriantis/freqtrade_user_data | strategies/glassnodePolyStrat.py:21 | 40 | 0 |
| 359 | 40 | glassnodeBooleanStrategy | wtriantis/freqtrade_user_data | strategies/glassnodeStrat.py:26 | 40 | 0 |
| 360 | 40 | twinturboV8 | jaredrsommer/freqtradestrategies | twinturboV8.py:39 | 31 | 3 |
| 361 | 40 | cryptotankV2 | jaredrsommer/freqtradestrategies | cryptotankV2.py:18 | 30 | 3 |
| 362 | 40 | thetank4TV | jaredrsommer/freqtradestrategies | thetank4TV.py:20 | 26 | 3 |
| 363 | 40 | thetank2 | jaredrsommer/freqtradestrategies | thetank2.py:20 | 26 | 3 |
| 364 | 40 | WTHO | jaredrsommer/freqtradestrategies | WTHO.py:9 | 23 | 3 |
| 365 | 40 | glassnodeWeightedStrategy | wtriantis/freqtrade_user_data | strategies/glasssnodeWeightedStrat.py:24 | 20 | 0 |
| 366 | 40 | NASOS7 | kowhi/flessner_freqtrade | user_data/strategies/nasos7.py:26 | 17 | 3 |
| 367 | 40 | Multitimeframe | Stibra1/Multitimeframe_bot | Multitimeframe.py:5 | 12 | 3 |
| 368 | 40 | NASMAO | kowhi/flessner_freqtrade | user_data/strategies/nasmao.py:24 | 10 | 3 |
| 369 | 40 | wavetrend_rsi | jaredrsommer/freqtradestrategies | wavetrend_rsi.py:19 | 9 | 3 |
| 370 | 40 | V8ichi | Lord1Egypt/atum | strategy-library/python/freqtrade/ynstf_Good-Freqtrade-Strategies/V8ichi.py:44 | 8 | 3 |
| 371 | 40 | E8 | kowhi/flessner_freqtrade | user_data/strategies/e8.py:20 | 8 | 3 |
| 372 | 40 | GKD_FisherTransform | jaredrsommer/freqtradestrategies | GKD_FisherTransform.py:10 | 7 | 3 |
| 373 | 40 | Trump_LIM | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/Trump_LIM/user_data/strategies/Trump_LIM.py:35 | 9 | 0 |
| 374 | 40 | FibonacciEMATrendStrategy | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/Fibbo/FibonacciEMATrendStrategy.py:30 | 8 | 1 |
| 375 | 40 | wavetrend | jaredrsommer/freqtradestrategies | wavetrend.py:19 | 6 | 3 |
| 376 | 40 | OsirisPrimus | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisPrimus.py:36 | 9 | 0 |
| 377 | 40 | ARp | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/ARp/user_data/strategies/ARp.py:62 | 6 | 0 |
| 378 | 40 | INTERMARKET_M2 | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/INTERMARKET_M2/user_data/strategies/INTERMARKET_M2.py:146 | 4 | 1 |
| 379 | 40 | EmaCrossFlow | Chshjohnnyhappy119/btc-strategy-lab | user_data/strategies/EmaCrossFlow.py:32 | 4 | 1 |
| 380 | 40 | UniversalMACD | ritehgaire/Freqtrade--Strategies | UniversalMACD.py:21 | 4 | 1 |
| 381 | 40 | VWAPStrategy_14 | thino-dev/Freqtrade_Strategies | VWAPStrategy/VWAPStrategy_14.py:11 | 0 | 4 |
| 382 | 40 | SmartVolumeSurgeStrategy | 896779967/Hands-Deep-Freq | strategies/SmartVolumeSurgeStrategy.py:18 | 0 | 4 |
| 383 | 40 | TestSt | catman77/algotrade_strategies | archieved/FadxSmaStrategy.py:22 | 0 | 4 |
| 384 | 40 | SVMStrategy | catman77/algotrade_strategies | archieved/SVMStrategy.py:23 | 0 | 4 |
| 385 | 40 | OsirisFunnelStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisFunnelStrategy.py:32 | 0 | 4 |
| 386 | 40 | VPA70_NFI_PRO | n5trhmstc7-collab/freqtrade-vpa80 | strategies/VPA70_NFI_PRO.py:27 | 0 | 4 |
| 387 | 40 | MyCryptoStrategy | vishalkumar2106/trading-system-vishal | strategies/my_crypto_strategy.py:15 | 0 | 4 |
| 388 | 40 | OkxOrderFlowAScoreStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/OkxOrderFlowAScoreStrategy.py:15 | 0 | 2 |
| 389 | 40 | PineCostAwareFullHistoryBaseStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/PineCostAwareFullHistoryStrategy.py:43 | 0 | 2 |
| 390 | 40 | TradingViewSupertrendStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/TradingViewSupertrendStrategy.py:18 | 0 | 2 |
| 391 | 40 | SignalParityFuturesStrategy | HanGuWon/binance-crypto-scanning-bot | integrations/freqtrade/user_data/strategies/SignalParityFuturesStrategy.py:37 | 0 | 2 |
| 392 | 40 | FreqaiLightgbm | Jalgoz/trading-plan | strategies/FreqaiLightgbm.py:31 | 0 | 2 |
| 393 | 40 | OdelfTrend | Odelf18/odelf-bot | bot/user_data/strategies/OdelfTrend.py:16 | 0 | 2 |
| 394 | 40 | CMEFutures_ES_30m | fridary/algo-trading-academy | user_data/strategies/CMEFutures_ES_30m.py:6 | 0 | 2 |
| 395 | 40 | Forex_EURUSD_30m | fridary/algo-trading-academy | user_data/strategies/Forex_EURUSD_30m.py:6 | 0 | 2 |
| 396 | 40 | TrendFollow_AAPL_30m | fridary/algo-trading-academy | user_data/strategies/TrendFollow_AAPL_30m.py:5 | 0 | 2 |
| 397 | 39 | Ichi | kowhi/flessner_freqtrade | user_data/strategies/ichi.py:23 | 5 | 3 |
| 398 | 39 | IchiX | kowhi/flessner_freqtrade | user_data/strategies/ichix.py:23 | 5 | 3 |
| 399 | 39 | HEAD_SHOULDER | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/HEAD_SHOULDER/user_data/strategies/HEAD_SHOULDER.py:584 | 5 | 0 |
| 400 | 39 | KamaFama_2_20250115 | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/KamaFama/KamaFama_2_20250115.py:43 | 1 | 4 |
| 401 | 39 | OsirisPrometheusStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisPrometheusStrategy.py:132 | 5 | 0 |
| 402 | 39 | OsirisPrometheusV2Strategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisPrometheusV2Strategy.py:121 | 5 | 0 |
| 403 | 39 | LongBreakout60Exit30V1 | Bachhsunkid/agent-to-earn | user_data/strategies/live/long_breakout_60_exit_30.py:7 | 0 | 3 |
| 404 | 39 | Ichi | samgermain/thothmind-flask-server | Ichi.py:34 | 0 | 3 |
| 405 | 39 | Scalping | samgermain/thothmind-flask-server | Scalping.py:129 | 0 | 3 |
| 406 | 39 | RotacionMomentum24 | Artesania-Honuras/OpenBB | strategies/rotacion_momentum.py:66 | 0 | 1 |
| 407 | 39 | avellaneda | djienne/AVELLANEDA_MARKET_MAKING_FREQTRADE | user_data/strategies/avellaneda.py:21 | 0 | 0 |
| 408 | 39 | DecoBbDca_1 | Branly76/DecoBbDca | user_data/strategies/DecoBbDca_1.py:64 | 0 | 0 |
| 409 | 38 | ExampleLSTMStrategy_v1 | kowhi/Freqai-Strategy | strategies/ExampleLSTMStrategy_v1.py:26 | 2 | 8 |
| 410 | 38 | Oversold5m | marcosrioj/cryptosignal | user_data/strategies/Oversold5m.py:21 | 2 | 7 |
| 411 | 38 | Oversold1h | marcosrioj/cryptosignal | user_data/strategies/Oversold1h.py:21 | 2 | 7 |
| 412 | 38 | Pineapple | clutch70/freqtrade_public | strats/Pineapple.py:16 | 4 | 1 |
| 413 | 38 | SUPPORT_RESISTANCE | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/SUPPORT_RESISTANCE/user_data/strategies/SUPPORT_RESISTANCE.py:171 | 2 | 2 |
| 414 | 38 | MultiTimeframeAtrStrategy | CattonNyan/freqtrade-vibe-strategies | strategies/MultiTimeframeAtrStrategy.py:19 | 2 | 2 |
| 415 | 38 | VibeRsiStrategy | CattonNyan/freqtrade-vibe-strategies | strategies/VibeRsiStrategy.py:12 | 2 | 2 |
| 416 | 38 | MiniReversionStrategy | Cxleb001/avax-agentic-wealth-copilot | user_data/strategies/mini_reversion_strategy.py:53 | 2 | 2 |
| 417 | 38 | DevilStra | sofasurvivor/Freqtradestrategies | user_data/strategies/lookahead_bias/DevilStra.py:535 | 2 | 1 |
| 418 | 37 | CTIBS | jaredrsommer/freqtradestrategies | CTIBS.py:18 | 95 | 2 |
| 419 | 37 | Ichimoku_v12 | jaredrsommer/freqtradestrategies | Ichimoku_v12 (copy).py:28 | 32 | 2 |
| 420 | 37 | HurstCycleV5RSI | jaredrsommer/freqtradestrategies | HurstCycleV5RSI.py:36 | 22 | 2 |
| 421 | 37 | ImpulseV1 | jaredrsommer/freqtradestrategies | ImpulseV1.py:20 | 17 | 2 |
| 422 | 37 | FailureToReturnStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.FailureToReturn/FailureToReturnStrategy.py:24 | 16 | 2 |
| 423 | 37 | Supertrend | keithorange/HUGE_FreqTrade_Strategy_Collection | Supertrend.py:22 | 12 | 2 |
| 424 | 37 | IchiV1Strategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.IchiV1/IchiV1Strategy.py:15 | 10 | 2 |
| 425 | 37 | SwingHighToSky | keithorange/HUGE_FreqTrade_Strategy_Collection | SwingHighToSky.py:36 | 8 | 2 |
| 426 | 37 | SMAOffset_Hippocritical_dca | hippocritical/strategies | SMAOffset_Hippocritical_dca/SMAOffset_Hippocritical_dca.py:60 | 7 | 2 |
| 427 | 37 | RSI_BollingerStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.RSI_Bollinger/RSI_BollingerStrategy.py:13 | 6 | 2 |
| 428 | 37 | RSIEMA50Strategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.RSIEMA50/RSIEMA50Strategy.py:12 | 4 | 3 |
| 429 | 37 | IchiB | kowhi/flessner_freqtrade | user_data/strategies/ichib.py:23 | 4 | 3 |
| 430 | 37 | IchiT | kowhi/flessner_freqtrade | user_data/strategies/ichit.py:23 | 4 | 3 |
| 431 | 37 | IchiY | kowhi/flessner_freqtrade | user_data/strategies/ichiy.py:23 | 4 | 3 |
| 432 | 37 | SimpleRSI | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/SIMPLE_RSI/user_data/strategies/SimpleRSI.py:40 | 3 | 1 |
| 433 | 37 | CciMeanReversionStrategy | mlsys-io/PortfolioBench | strategy/CciMeanReversionStrategy.py:7 | 0 | 4 |
| 434 | 37 | KeltnerChannelStrategy | mlsys-io/PortfolioBench | strategy/KeltnerChannelStrategy.py:7 | 0 | 4 |
| 435 | 37 | EmaCrossFunding | Chshjohnnyhappy119/btc-strategy-lab | user_data/strategies/EmaCrossFunding.py:31 | 3 | 1 |
| 436 | 37 | OsirisXRSI_debug | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisXRSI_debug.py:25 | 3 | 1 |
| 437 | 36 | ichiV1 | obseries/freqtrade-strategy-ichiv1 | user_data/strategies/ichiV1.py:19 | 5 | 2 |
| 438 | 36 | ROCR100 | ASGDLO/stra | ROCR100.py:6 | 5 | 2 |
| 439 | 36 | MeanReversionATR | vhphan/freqtrade_user_data | strategies/MeanReversionATR.py:19 | 5 | 2 |
| 440 | 36 | FLAGS | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/FLAGS/user_data/strategies/FLAGS.py:880 | 4 | 0 |
| 441 | 36 | NadarayaWatson | devsmitra/trading | user_data/strategies/NadarayaWatson.py:12 | 0 | 3 |
| 442 | 36 | S7_Event_Volatility_Shock_Strategy | DatianLee/trading-strategies | user_data/strategies/S7_Event_Volatility_Shock_Strategy.py:14 | 0 | 3 |
| 443 | 36 | UTStrategy | catman77/algotrade_strategies | archieved/ut_strategy.py:22 | 0 | 3 |
| 444 | 36 | ichiV1 | coin-trade/strat_DavF27 | IchisV1.py:16 | 0 | 3 |
| 445 | 36 | SecondStrategy | jackma-00/ftuser | user_data/strategies/SecondStrategy/SecondStrategy.py:5 | 0 | 3 |
| 446 | 36 | OsirisSwing4H | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisSwing4H.py:22 | 0 | 3 |
| 447 | 36 | SonTrendFutures | sonhung/auto-trade | user_data/strategies/sample_strategy.py:8 | 0 | 3 |
| 448 | 36 | Strategy001_custom_exit | alisalavati/freq | user_data/strategies/Strategy001_custom_exit.py:13 | 0 | 2 |
| 449 | 36 | Gopro | samgermain/thothmind-flask-server | Gopro.py:15 | 0 | 2 |
| 450 | 36 | Low_BB | sofasurvivor/Freqtradestrategies | user_data/strategies/berlinguyinca/Low_BB.py:21 | 0 | 2 |
| 451 | 36 | LowAdxVolumeFullHistoryStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/LowAdxVolumeFullHistoryStrategy.py:12 | 0 | 1 |
| 452 | 36 | PineLongTrendTrackerStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/PineLongTrendTrackerStrategy.py:44 | 0 | 1 |
| 453 | 36 | PriceFlowContinuationStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/PriceFlowContinuationStrategy.py:13 | 0 | 1 |
| 454 | 36 | TimeframeBreakoutFullHistoryStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/TimeframeBreakoutFullHistoryStrategy.py:68 | 0 | 1 |
| 455 | 36 | TrendFollowingFullHistoryBaseStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/TrendFollowingFullHistoryStrategy.py:39 | 0 | 1 |
| 456 | 36 | VolatilitySystem | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/VolatilitySystem.py:21 | 0 | 1 |
| 457 | 36 | DefaultStrategy | buildermaleon/crypto-bots | freqtrade/user_data/strategies/DefaultStrategy.py:6 | 0 | 1 |
| 458 | 36 | StrategyContextoOpenBB | Artesania-Honuras/OpenBB | strategies/StrategyContextoOpenBB.py:30 | 0 | 0 |
| 459 | 36 | OpenInterestReference | EdgeLuck/freqtrade-open-interest | example_strategy.py:20 | 0 | 0 |
| 460 | 35 | EmaCross | Chshjohnnyhappy119/btc-strategy-lab | user_data/strategies/EmaCross.py:21 | 2 | 1 |
| 461 | 35 | OsirisShort | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisShort.py:18 | 2 | 1 |
| 462 | 35 | PatternRecognition | ritehgaire/Freqtrade--Strategies | PatternRecognition.py:21 | 2 | 1 |
| 463 | 34 | CofiBitStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | CofiBitStrategy.py:12 | 3 | 3 |
| 464 | 34 | LongSpotStrategy | wtriantis/freqtrade_user_data | strategies/LongSpotStrat.py:25 | 3 | 0 |
| 465 | 34 | mvrvStrategy | wtriantis/freqtrade_user_data | strategies/mvrvStrat.py:25 | 3 | 0 |
| 466 | 34 | DailyCandleStrategy | henryle97/freqtrade_strategy | user_data_daily/strategies/bullish_day_strategy.py:11 | 0 | 3 |
| 467 | 34 | SonicRStrategy | henryle97/freqtrade_strategy | user_data_h4/strategies/sonicr_strategy.py:17 | 0 | 3 |
| 468 | 34 | London_Asian_Breakout | luisSsalazar/algoritmos-freqtrade | user_data/strategies/London_Asian_Breakout.py:19 | 3 | 0 |
| 469 | 33 | grad | jaredrsommer/freqtradestrategies | grad (copy).py:21 | 23 | 1 |
| 470 | 33 | Proton | obseries/freqtrade-strategy-ichiv1 | user_data/strategies/proton.py:28 | 0 | 12 |
| 471 | 33 | GKD_BaselineAllMAs | jaredrsommer/freqtradestrategies | GKD_BaselineAllMAs (1).py:10 | 0 | 11 |
| 472 | 33 | GKD_Baseline | jaredrsommer/freqtradestrategies | GKD_Baseline.py:10 | 0 | 11 |
| 473 | 33 | PnF | jaredrsommer/freqtradestrategies | PnF (copy).py:29 | 8 | 1 |
| 474 | 33 | SmoothOperator | keithorange/HUGE_FreqTrade_Strategy_Collection | SmoothOperator.py:15 | 0 | 9 |
| 475 | 33 | MSO | jaredrsommer/freqtradestrategies | MSO.py:10 | 7 | 1 |
| 476 | 33 | SmoothScalp | keithorange/HUGE_FreqTrade_Strategy_Collection | SmoothScalp.py:18 | 0 | 8 |
| 477 | 33 | Candle2 | jaredrsommer/freqtradestrategies | 2Candle (3).py:10 | 6 | 1 |
| 478 | 33 | tacos1 | jaredrsommer/freqtradestrategies | tacos1.py:9 | 6 | 1 |
| 479 | 33 | TD | jaredrsommer/freqtradestrategies | TD.py:12 | 6 | 1 |
| 480 | 33 | ReinforcedQuickie | keithorange/HUGE_FreqTrade_Strategy_Collection | ReinforcedQuickie.py:19 | 0 | 7 |
| 481 | 33 | CCIStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | CCIStrategy.py:12 | 0 | 6 |
| 482 | 33 | MoneyFlowStrategy | mlsys-io/PortfolioBench | strategy/MoneyFlowStrategy.py:7 | 0 | 3 |
| 483 | 33 | WilliamsRStrategy | mlsys-io/PortfolioBench | strategy/WilliamsRStrategy.py:7 | 0 | 3 |
| 484 | 33 | AroonTrendStrategy | mlsys-io/PortfolioBench | strategy/AroonTrendStrategy.py:7 | 0 | 3 |
| 485 | 33 | TrixSignalStrategy | mlsys-io/PortfolioBench | strategy/TrixSignalStrategy.py:7 | 0 | 3 |
| 486 | 33 | MacdZeroCrossStrategy | mlsys-io/PortfolioBench | strategy/MacdZeroCrossStrategy.py:7 | 0 | 3 |
| 487 | 33 | BopTrendStrategy | mlsys-io/PortfolioBench | strategy/BopTrendStrategy.py:7 | 0 | 3 |
| 488 | 33 | PpoMomentumStrategy | mlsys-io/PortfolioBench | strategy/PpoMomentumStrategy.py:7 | 0 | 3 |
| 489 | 33 | TaSearchLevelG15m | ivanproskuryakov/ta-search | user_data/strategies/TaSearchLevelG15m.py:25 | 0 | 2 |
| 490 | 33 | TaSearchLevelH15m | ivanproskuryakov/ta-search | user_data/strategies/TaSearchLevelH15m.py:25 | 0 | 2 |
| 491 | 33 | TaSearchLevelJ15m | ivanproskuryakov/ta-search | user_data/strategies/TaSearchLevelJ15m.py:25 | 0 | 2 |
| 492 | 33 | Strategy001_custom_exit | DerSalvador/freqtrade-k8s-helm-chart | strategies/Strategy001_custom_exit.py:10 | 0 | 2 |
| 493 | 33 | CombinedBinHAndCluc | docugs/freqtrade_strat | user_data/strategies/CombinedBinHAndCluc.py:17 | 0 | 2 |
| 494 | 33 | LongZigZagStrategy | WaritDev/freqtrade-data-driven | user_data/strategies/long_zigzag_strategy.py:12 | 0 | 2 |
| 495 | 33 | TemplateStrategy | sc0Vu/freqlint | skills/freqlint/assets/strategy_template.py:17 | 0 | 2 |
| 496 | 33 | FreqaiExampleStrategy | HanishDhanwalkar/VisionTrade | fretrade_templates/FreqaiExampleStrategy.py:14 | 0 | 2 |
| 497 | 33 | LiquidationHunterFreq | cyberjunky/Bot-Trading | user_data/strategies/LiquidationHunterFreq.py:16 | 0 | 2 |
| 498 | 33 | FirstStrategy | jackma-00/ftuser | user_data/strategies/FirstStrategy/FirstStrategy.py:5 | 0 | 2 |
| 499 | 33 | ThirdStrategy | jackma-00/ftuser | user_data/strategies/ThirdStrategy/ThirdStrategy.py:5 | 0 | 2 |
| 500 | 33 | SimplePortfolio | kevenbazile/booki | SimplePortfolio.py:9 | 0 | 2 |
| 501 | 33 | EMASkipPump | otreewen2020/freqtrade-stragies-nw | EMASkipPump.py:12 | 0 | 2 |
| 502 | 33 | CounterMomentumFullHistoryBase | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/CounterMomentumFullHistoryStrategy.py:12 | 0 | 0 |
| 503 | 33 | DonchianCounterMomentumRegimeStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/DonchianCounterMomentumRegimeStrategy.py:13 | 0 | 0 |
| 504 | 33 | DonchianLogisticProspectiveStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/DonchianLogisticProspectiveStrategy.py:17 | 0 | 0 |
| 505 | 33 | DonchianLowAdxParticipationStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/DonchianLowAdxParticipationStrategy.py:18 | 0 | 0 |
| 506 | 33 | MultiTimeframeRegimeSwitchResearchStrategy | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/MultiTimeframeRegimeSwitchResearchStrategy.py:17 | 0 | 0 |
| 507 | 32 | DoubleMARLStrategy | adrmarabuco/projeto-deeplearning-2024.2 | lab/user_data/strategies/DoubleMARLStrategy.py:21 | 5 | 1 |
| 508 | 32 | ClucMay72018 | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/ClucMay72018.py:20 | 0 | 5 |
| 509 | 32 | ClucMay72018 | keithorange/HUGE_FreqTrade_Strategy_Collection | ClucMay72018.py:20 | 0 | 5 |
| 510 | 32 | Quickie | keithorange/HUGE_FreqTrade_Strategy_Collection | Quickie.py:12 | 0 | 5 |
| 511 | 32 | SimpleRSI_Shorts | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/SimpleRSI/SimpleRSI_Shorts.py:23 | 2 | 1 |
| 512 | 32 | ICT_NY_Killzone | luisSsalazar/algoritmos-freqtrade | user_data/strategies/ICT_NY_Killzone.py:15 | 1 | 1 |
| 513 | 32 | Strategy001 | alisalavati/freq | user_data/strategies/Strategy001.py:13 | 0 | 1 |
| 514 | 32 | FOttStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/futures/FOttStrategy.py:11 | 0 | 1 |
| 515 | 32 | VolatilitySystem | sofasurvivor/Freqtradestrategies | user_data/strategies/futures/VolatilitySystem.py:21 | 0 | 1 |
| 516 | 32 | TrendFollowingStrategy | ylxq008/strategies | user_data/strategies/futures/TrendFollowingStrategy.py:9 | 0 | 1 |
| 517 | 31 | FreqaiStrategy | kowhi/Freqai-Strategy | strategies/FreqaiStrategy.py:16 | 2 | 3 |
| 518 | 31 | PlottingStrategy | devknowscode/freqtrade-strategies | user_data/strategies/PlottingStrategy.py:40 | 2 | 3 |
| 519 | 31 | StarterStrategy | devknowscode/freqtrade-strategies | user_data/strategies/StarterStrategy.py:39 | 2 | 3 |
| 520 | 31 | FastMACDMemeStrategy | belugaming/freqtrade-fast | FastMACDMemeStrategy.py:10 | 3 | 2 |
| 521 | 31 | SafeEmaRsiStrategy | Lord1Egypt/atum | strategy-library/python/freqtrade/dieumerci8_freqtrade-strategy-builder/SafeEmaRsiStrategy.py:16 | 3 | 2 |
| 522 | 31 | keltnerhopt | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/keltnerhopt.py:29 | 3 | 2 |
| 523 | 31 | BBRSI4cust | keithorange/HUGE_FreqTrade_Strategy_Collection | BBRSI4cust.py:19 | 3 | 2 |
| 524 | 31 | IchimokuCloudBreakoutStrategy | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/ichiv1_plus/IchimokuCloudBreakoutStrategy.py:8 | 3 | 0 |
| 525 | 31 | PowerTower | mikdelac/freqtrade-strategies | strategies/power_tower.py:21 | 2 | 0 |
| 526 | 31 | WeeklyCandleStrategy | henryle97/freqtrade_strategy | user_data_weekly/strategies/bullish_week_strategy.py:11 | 0 | 2 |
| 527 | 31 | PriceFlowCrossVenueResearchBase | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/PriceFlowCrossVenueResearchStrategy.py:15 | 0 | 0 |
| 528 | 30 | haGradient | jaredrsommer/freqtradestrategies | haGradient (copy).py:22 | 44 | 0 |
| 529 | 30 | Diamond | Lord1Egypt/atum | strategy-library/python/freqtrade/Tsapu_T41-ML-brocolli/diamond.py:53 | 8 | 0 |
| 530 | 30 | Diamond | keithorange/HUGE_FreqTrade_Strategy_Collection | Diamond.py:53 | 8 | 0 |
| 531 | 30 | SMAO | kowhi/flessner_freqtrade | user_data/strategies/smao.py:15 | 6 | 0 |
| 532 | 30 | MultiMa | keithorange/HUGE_FreqTrade_Strategy_Collection | MultiMa.py:17 | 4 | 1 |
| 533 | 30 | PandasPivotsStable | adevrent/freqtrade_custom_strats | strats/pandaspivotsstable.py:19 | 0 | 4 |
| 534 | 30 | GPTScalping | devknowscode/freqtrade-strategies | user_data/strategies/GPTScalping.py:40 | 0 | 4 |
| 535 | 30 | Lainv35opt | xlciela/lain | lainvh.py:21 | 0 | 4 |
| 536 | 30 | DefaultStrategy | Lord1Egypt/atum | strategy-library/python/freqtrade/myownipgit_freqtrade-monitoring-stack/DefaultStrategy.py:8 | 0 | 4 |
| 537 | 30 | StarterStrategy_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/StarterStrategy_V01.py:20 | 0 | 4 |
| 538 | 30 | FullyDynamicStrategy | Lord1Egypt/atum | strategy-library/python/freqtrade/ynstf_Good-Freqtrade-Strategies/FullyDynamicStrategy.py:7 | 0 | 4 |
| 539 | 30 | EnhancedIndicatorStrategy | Lord1Egypt/atum | strategy-library/python/freqtrade/ynstf_Good-Freqtrade-Strategies/EnhancedIndicatorStrategy.py:6 | 0 | 4 |
| 540 | 30 | qrsi | jaredrsommer/freqtradestrategies | qrsi.py:7 | 0 | 4 |
| 541 | 30 | BinHV27 | keithorange/HUGE_FreqTrade_Strategy_Collection | BinHV27.py:19 | 0 | 4 |
| 542 | 30 | Scalp | keithorange/HUGE_FreqTrade_Strategy_Collection | Scalp.py:10 | 0 | 4 |
| 543 | 30 | Strategy004 | marcosrioj/cryptosignal | user_data/strategies/Strategy004.py:12 | 0 | 4 |
| 544 | 30 | Scalp | marcosrioj/cryptosignal | user_data/strategies/Scalp.py:11 | 0 | 4 |
| 545 | 30 | GnF_V2 | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/remiotore/GnF_V2.py:10 | 0 | 2 |
| 546 | 30 | BollingerBounceStrategy | mlsys-io/PortfolioBench | strategy/BollingerBounceStrategy.py:7 | 0 | 2 |
| 547 | 30 | ChaikinMoneyFlowStrategy | mlsys-io/PortfolioBench | strategy/ChaikinMoneyFlowStrategy.py:7 | 0 | 2 |
| 548 | 30 | GoldenCrossStrategy | mlsys-io/PortfolioBench | strategy/GoldenCrossStrategy.py:7 | 0 | 2 |
| 549 | 30 | FixedRiskRewardLoss | sofasurvivor/Freqtradestrategies | user_data/strategies/FixedRiskRewardLoss.py:20 | 0 | 1 |
| 550 | 29 | EnhancedCointPairsStrategy_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/EnhancedCointPairsStrategy_V01.py:39 | 5 | 0 |
| 551 | 29 | ahr999 | 14790897/my-strategies | AHR999/ahr999_freqtrade.py:24 | 0 | 1 |
| 552 | 29 | COPY_HL | djienne/COPY_WALLET_HYPERLIQUID | user_data/strategies/COPY_HL.py:32 | 1 | 0 |
| 553 | 29 | BaseStrategy | cyberjunky/freqtrade-cyber-bots | base_strategy.py:22 | 0 | 1 |
| 554 | 29 | ADXMomentum | tradingstrategy-ai/gmx-ccxt-freqtrade | user_data/strategies/ADXMomentum.py:6 | 0 | 1 |
| 555 | 29 | Simple | tradingstrategy-ai/gmx-ccxt-freqtrade | user_data/strategies/Simple.py:9 | 0 | 1 |
| 556 | 29 | Strategy001 | DerSalvador/freqtrade-k8s-helm-chart | strategies/Strategy001.py:10 | 0 | 1 |
| 557 | 29 | BaseBTCCointegrationStrategy | xxxxxwater/bnb-btc_strastegy | bnb_btc_strategy/freqtrade_strategy.py:23 | 0 | 1 |
| 558 | 29 | EmaEnsemble | Chshjohnnyhappy119/btc-strategy-lab | user_data/strategies/EmaEnsemble.py:32 | 0 | 1 |
| 559 | 29 | _Base | Chshjohnnyhappy119/btc-strategy-lab | user_data/strategies/EmaEnsembleVariants.py:19 | 0 | 1 |
| 560 | 29 | EMA200StrongCross | LuaySakr/zahma | freqtrade/strategies/EMA200StrongCross.py:27 | 0 | 1 |
| 561 | 29 | macd_strategy_long | The0ps/stuff | freq/macd.py:20 | 0 | 1 |
| 562 | 29 | macd_strategy | The0ps/stuff | freq/macd_short.py:20 | 0 | 1 |
| 563 | 29 | VolatilitySystem | catman77/algotrade_strategies | archieved/VolatilitySystem.py:21 | 0 | 1 |
| 564 | 29 | OsirisOmegaStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisOmegaStrategy.py:102 | 0 | 1 |
| 565 | 29 | TrendFollowingStrategy | ritehgaire/Freqtrade--Strategies | TrendFollowingStrategy.py:9 | 0 | 1 |
| 566 | 29 | BigTrader | tolgakaratas/freqtrade-devcontainer | user_data/strategies/BigTrader.py:71 | 0 | 1 |
| 567 | 29 | PriceFlowCapitalIntentResearchBase | xrunmasterx/freqtrade-cn | ft_userdata/user_data/strategies/PriceFlowCapitalIntentResearchStrategy.py:10 | 0 | 0 |
| 568 | 29 | DoesNothingStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/berlinguyinca/DoesNothingStrategy.py:7 | 0 | 0 |
| 569 | 29 | TDSequentialStrategy | sofasurvivor/Freqtradestrategies | user_data/strategies/berlinguyinca/TDSequentialStrategy.py:8 | 0 | 0 |
| 570 | 28 | HurstCycle7 | jaredrsommer/freqtradestrategies | HurstCycle7 (2).py:14 | 2 | 2 |
| 571 | 28 | MACDStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | MACDStrategy.py:11 | 2 | 2 |
| 572 | 28 | MACrossoverStrategy | WKoniczynski/freqtrade_bot | user_data/strategies/ma_crossover_strategy.py:7 | 0 | 2 |
| 573 | 28 | RSIStrategy | WKoniczynski/freqtrade_bot | user_data/strategies/rsi_strategy.py:6 | 0 | 2 |
| 574 | 27 | BinHV45Strategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.BinHV45/BinHV45Strategy.py:11 | 3 | 1 |
| 575 | 27 | MandelbrotFibonacciStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.MandelbrotFibonacci/MandelbrotFibonacciStrategy.py:11 | 3 | 1 |
| 576 | 27 | OTTPivotStrategy | ASGDLO/stra | OTTPivotStrategy.py:8 | 3 | 1 |
| 577 | 27 | SuperLeverageShortB | Lord1Egypt/atum | strategy-library/python/freqtrade/abweb3_Freqtrade-Strategies/SuperLeverageShortB.py:22 | 3 | 1 |
| 578 | 27 | FVGChannel | jaredrsommer/freqtradestrategies | FVGChannel.py:12 | 3 | 1 |
| 579 | 27 | VolumeSupertrendHybrid | prmts23/colorverse | VolumeSupertrendHybrid.py:101 | 3 | 1 |
| 580 | 27 | CsvSignalStrategy | skks11/freqtrade-scoring | strategies/CsvSignalStrategy.py:39 | 0 | 1 |
| 581 | 27 | CustomStoplossWithPSAR | sofasurvivor/Freqtradestrategies | user_data/strategies/CustomStoplossWithPSAR.py:18 | 0 | 0 |
| 582 | 26 | MultipleOTTStrategy | ASGDLO/stra | MOTT.py:7 | 4 | 0 |
| 583 | 26 | ROTT | ASGDLO/stra | ROTT.py:8 | 4 | 0 |
| 584 | 26 | HourBasedStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | HourBasedStrategy.py:20 | 4 | 0 |
| 585 | 26 | TenkanBollinger02 | reuniware/FreqTrade_Work | 202210-freqtrade-work/ETUDE001/strat-tenkan-bollinger-02.py:37 | 0 | 3 |
| 586 | 26 | STRAT002 | reuniware/FreqTrade_Work | 202210-freqtrade-work/ETUDE001/strat002.py:35 | 0 | 3 |
| 587 | 26 | KnifeCatcher | adevrent/freqtrade_custom_strats | strats/knifecatcher.py:19 | 0 | 3 |
| 588 | 26 | KnifeCatcherStable | adevrent/freqtrade_custom_strats | strats/knifecatcherstable.py:19 | 0 | 3 |
| 589 | 26 | Bb | the-smooth-operator/freqtrade-strategies | Bb.py:11 | 0 | 3 |
| 590 | 26 | ichiV1 | Lord1Egypt/atum | strategy-library/python/freqtrade/ynstf_Good-Freqtrade-Strategies/ichiV1.py:16 | 0 | 3 |
| 591 | 26 | GPTREV | jaredrsommer/freqtradestrategies | GPTREV.py:22 | 0 | 3 |
| 592 | 26 | NeuroV1 | jaredrsommer/freqtradestrategies | NeuroV1.py:72 | 0 | 3 |
| 593 | 26 | ReinforcedAverageStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | ReinforcedAverageStrategy.py:14 | 0 | 3 |
| 594 | 26 | Simple | keithorange/HUGE_FreqTrade_Strategy_Collection | Simple.py:12 | 0 | 3 |
| 595 | 26 | hlhb | keithorange/HUGE_FreqTrade_Strategy_Collection | hlhb.py:11 | 0 | 3 |
| 596 | 26 | HarmonicPatternsStrategy | prmts23/deneme | harmonic_patterns_strategy.py:294 | 0 | 3 |
| 597 | 26 | ZaratustraV31 | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/remiotore/ZaratustraV31.py:14 | 0 | 1 |
| 598 | 26 | Strategy001 | WKoniczynski/freqtrade_bot | user_data/strategies/strategy001.py:12 | 0 | 1 |
| 599 | 26 | Pingpong | tradingstrategy-ai/gmx-ccxt-freqtrade | user_data/strategies/pingpong.py:14 | 0 | 0 |
| 600 | 26 | RLAgentStrategy | coffeecloudgit/freqai-strategies | ReforceXY/user_data/strategies/RLAgentStrategy.py:15 | 0 | 0 |
| 601 | 26 | LiveExecutionCanaryStrategy | jojo232386/global-quant | user_data/strategies/LiveExecutionCanaryStrategy.py:14 | 0 | 0 |
| 602 | 26 | NiblitMicroDemo | riddo9906/Niblit | deploy/freqtrade-lab/NiblitMicroDemo.py:11 | 0 | 0 |
| 603 | 26 | ShortSharpeStrategy | wtriantis/freqtrade_user_data | strategies/SharpeShort.py:23 | 0 | 0 |
| 604 | 26 | ShortLongSharpeStrategy | wtriantis/freqtrade_user_data | strategies/SharpeShortLong.py:28 | 0 | 0 |
| 605 | 26 | BraleSharedStrategy | RockSecLab/brale-core | dockerfile/configs/brale_shared_strategy.py:13 | 0 | 0 |
| 606 | 26 | all_entry_strategy_long | The0ps/stuff | freq/all_entry_strategy_long.py:20 | 0 | 0 |
| 607 | 26 | OsirisDailyV1 | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisDailyV1.py:33 | 0 | 0 |
| 608 | 26 | AgentStrategy | olcayozz/crypto_trading_bot | services/freqtrade/user_data/strategies/AgentStrategy.py:14 | 0 | 0 |
| 609 | 25 | CustomADXStrategy | ASGDLO/stra | PHL2_YIGITBOX.py:7 | 3 | 1 |
| 610 | 25 | DCAScalping | devknowscode/freqtrade-strategies | user_data/strategies/DCAScalping.py:40 | 2 | 1 |
| 611 | 25 | DD | lovehedy24/TRADING | DD.py:20 | 2 | 1 |
| 612 | 25 | Donchian_Opt_MY | lovehedy24/TRADING | Donchian.py:28 | 2 | 1 |
| 613 | 25 | AverageStrategy | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/AverageStrategy.py:12 | 2 | 1 |
| 614 | 25 | PatternRecognition | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/PatternRecognition.py:21 | 2 | 1 |
| 615 | 25 | GoldHedgeZeroMACD | Lord1Egypt/atum | strategy-library/python/freqtrade/ingpawat_freqtrade-strategy-with-backtest/GoldHedgeZeroMACD.py:16 | 2 | 1 |
| 616 | 25 | AverageStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | AverageStrategy.py:12 | 2 | 1 |
| 617 | 24 | sma_rsi_atr | bleriot14/strategyies | sma_rsi_atr.py:20 | 0 | 3 |
| 618 | 24 | OmaGann | jaredrsommer/freqtradestrategies | OmaGann.py:21 | 3 | 0 |
| 619 | 24 | BollingerBandStrategy | WKoniczynski/freqtrade_bot | user_data/strategies/bollinger_band_strategy.py:6 | 0 | 1 |
| 620 | 24 | ArbiStrategy | yili1992/stablecoin_arbi | reference/ArbiStrategy.py:17 | 0 | 1 |
| 621 | 24 | FileLoadingStrategy | keithorange/FreqTradeCustomOrders | file_loading_strategy.py:17 | 0 | 0 |
| 622 | 24 | LorentizenStrategy | PyaeHeinTun/beta_bot | beta_bot/strategy/lorentizen_classification_strategy.py:20 | 0 | 0 |
| 623 | 24 | LorentizenStrategy | catman77/algotrade_strategies | lorentizen_classification_strategy.py:20 | 0 | 0 |
| 624 | 23 | StratEma7Ema25 | reuniware/FreqTrade_Work | 202210-freqtrade-work/GITHUB_reuniware_strat-ema20-ema100.py:37 | 0 | 2 |
| 625 | 23 | STRAT001B | reuniware/FreqTrade_Work | 202210-freqtrade-work/ETUDE001/strat001b.py:20 | 0 | 2 |
| 626 | 23 | StratIchimoku002 | reuniware/FreqTrade_Work | 202210-freqtrade-work/ETUDE001/strat-ichimoku-002.py:37 | 0 | 2 |
| 627 | 23 | PandasPivots | adevrent/freqtrade_custom_strats | strats/pandaspivots.py:19 | 0 | 2 |
| 628 | 23 | TrendFollow | adevrent/freqtrade_custom_strats | strats/trendfollow.py:19 | 0 | 2 |
| 629 | 23 | WaveTrend | adevrent/freqtrade_custom_strats | strats/wavetrend.py:19 | 0 | 2 |
| 630 | 23 | TemplateStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.TemplateStrategy/TemplateStrategy.py:7 | 0 | 2 |
| 631 | 23 | MyStrategy | Frank9932/freqtrade_strategies | b_/sample_strategy.py:6 | 0 | 2 |
| 632 | 23 | EMAVWAPStrategy_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/EMAVWAPStrategy_V01.py:29 | 0 | 2 |
| 633 | 23 | CombinedBinHAndCluc | Lord1Egypt/atum | strategy-library/python/freqtrade/govinda777_bot_freqtrade_strategies/CombinedBinHAndCluc.py:17 | 0 | 2 |
| 634 | 23 | Baseline4h | Lord1Egypt/atum | strategy-library/python/freqtrade/aplicy-com_guarded-trader/Baseline4h.py:53 | 0 | 2 |
| 635 | 23 | TrendFollowingStrategy | jaredrsommer/freqtradestrategies | TrendFollowingStrategy_4 (copy).py:9 | 0 | 2 |
| 636 | 23 | GKD_PFE | jaredrsommer/freqtradestrategies | GKD_PFE.py:9 | 0 | 2 |
| 637 | 23 | GKD_HurstExponent | jaredrsommer/freqtradestrategies | GKD_HurstExponent.py:14 | 0 | 2 |
| 638 | 23 | Strategy001_custom_exit | keithorange/HUGE_FreqTrade_Strategy_Collection | Strategy001_custom_exit.py:13 | 0 | 2 |
| 639 | 23 | CMCWinner | keithorange/HUGE_FreqTrade_Strategy_Collection | CMCWinner.py:14 | 0 | 2 |
| 640 | 23 | CombinedBinHAndCluc | keithorange/HUGE_FreqTrade_Strategy_Collection | CombinedBinHAndCluc.py:17 | 0 | 2 |
| 641 | 23 | EMASkipPump | keithorange/HUGE_FreqTrade_Strategy_Collection | EMASkipPump.py:12 | 0 | 2 |
| 642 | 23 | LookaheadStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | LookaheadStrategy.py:10 | 0 | 2 |
| 643 | 23 | Low_BB | keithorange/HUGE_FreqTrade_Strategy_Collection | Low_BB.py:21 | 0 | 2 |
| 644 | 23 | SignalTestStrategy | ryjiangx/public | SignalTestStrategy.py:8 | 0 | 2 |
| 645 | 23 | delist_shorter_strategy | hippocritical/delist_scraper | delist_shorter_strategy.py:12 | 0 | 0 |
| 646 | 23 | NewsHeliusBitqueryML | vaskosmihaylov/nfi-custom-strategies | user_data/strategies/NewsHeliusBitqueryML/NewsHeliusBitqueryML.py:18 | 0 | 0 |
| 647 | 23 | MacroSignalStrategy | fxmacrodata/examples | freqtrade/MacroSignalStrategy.py:59 | 0 | 0 |
| 648 | 22 | RLAgentStrategy | jerome-benoit/freqai-strategies | ReforceXY/user_data/strategies/RLAgentStrategy.py:52 | 0 | 0 |
| 649 | 22 | RLAgentStrategy | vaskosmihaylov/freqai-foundry-strategies | ReforceXY/user_data/strategies/RLAgentStrategy.py:21 | 0 | 0 |
| 650 | 21 | CHOP | ASGDLO/stra | CHOP.py:7 | 2 | 0 |
| 651 | 21 | PowerTower | keithorange/HUGE_FreqTrade_Strategy_Collection | PowerTower.py:21 | 2 | 0 |
| 652 | 19 | BTCEMAStrategy | reuniware/FreqTrade_Work | 202210-freqtrade-work/GITHUB_tjventurini_BTCEMAStrategy.py:21 | 0 | 1 |
| 653 | 19 | BTCEMAStrategyOptimized | reuniware/FreqTrade_Work | 202210-freqtrade-work/GITHUB_tjventurini_BTCEMAStrategyOptimized.py:21 | 0 | 1 |
| 654 | 19 | Argrelextrema | adevrent/freqtrade_custom_strats | strats/argrelextrema.py:19 | 0 | 1 |
| 655 | 19 | PivotBandStrategy | ASGDLO/stra | PivotBandStrategy.py:5 | 0 | 1 |
| 656 | 19 | PivotChaikinStrategy | ASGDLO/stra | PivotChaikinStrategy.py:5 | 0 | 1 |
| 657 | 19 | RectangleBottomStrategy | ASGDLO/stra | RectangleBottomStrategy.py:5 | 0 | 1 |
| 658 | 19 | TillsonT3Strategy | ASGDLO/stra | TillsonT3Strategy.py:6 | 0 | 1 |
| 659 | 19 | AdaptiveTrendStrategy_V02 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/AdaptiveTrendStrategy_V02.py:36 | 0 | 1 |
| 660 | 19 | AdaptiveTrendStrategy_V01_ShortOnly | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/AdaptiveTrendStrategy_V01_ShortOnly.py:25 | 0 | 1 |
| 661 | 19 | CointPairsStrategy_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/CointPairsStrategy_V01.py:38 | 0 | 1 |
| 662 | 19 | XSMomentumStrategy_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/XSMomentumStrategy_V01.py:45 | 0 | 1 |
| 663 | 19 | EliteScalper5m | Lord1Egypt/atum | strategy-library/python/freqtrade/jimmyfsm_KERRIGAN-Trading-Lab/EliteScalper5m.py:8 | 0 | 1 |
| 664 | 19 | C05EmaFlip4h | Lord1Egypt/atum | strategy-library/python/freqtrade/aplicy-com_guarded-trader/C05EmaFlip4h.py:23 | 0 | 1 |
| 665 | 19 | VolatilitySystem | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/VolatilitySystem.py:21 | 0 | 1 |
| 666 | 19 | LeahClock4 | Lord1Egypt/atum | strategy-library/python/freqtrade/Bederf_leah-freqtrade-strategies/LeahClock4.py:129 | 0 | 1 |
| 667 | 19 | Strategy001 | keithorange/HUGE_FreqTrade_Strategy_Collection | Strategy001.py:13 | 0 | 1 |
| 668 | 19 | ASDTSRockwellTrading | keithorange/HUGE_FreqTrade_Strategy_Collection | ASDTSRockwellTrading.py:13 | 0 | 1 |
| 669 | 19 | multi_tf | keithorange/HUGE_FreqTrade_Strategy_Collection | multi_tf.py:17 | 0 | 1 |
| 670 | 19 | FlowerPowerX | timuko/FlowerPowerX | user_data/strategies/FlowerPowerX.py:21 | 0 | 1 |
| 671 | 19 | MyIchimoku2 | vhphan/freqtrade_user_data | strategies/MyIchimoku2.py:15 | 0 | 1 |
| 672 | 17 | dema | bleriot14/tolga_dema | ft_userdata/user_data/strategies/dema.py:27 | 0 | 1 |
| 673 | 17 | FixedRiskRewardLoss | keithorange/HUGE_FreqTrade_Strategy_Collection | FixedRiskRewardLoss.py:20 | 0 | 1 |
| 674 | 16 | Holding | reuniware/FreqTrade_Work | 202210-freqtrade-work/ETUDE001/holding-strategy.py:41 | 0 | 0 |
| 675 | 16 | MessageTestStrategy | hrodrig/freqhub-strategies | strategies/FreqHub.Strategy.MessageTest/MessageTestStrategy.py:10 | 0 | 0 |
| 676 | 16 | CQSStrategy | obseries/freqtrade-cqs | CQSStrategy.py:17 | 0 | 0 |
| 677 | 16 | TrendChannelStrategy | ASGDLO/stra | TrendChannelStrategy.py:6 | 0 | 0 |
| 678 | 16 | A1_ROFI_V02 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/A1_ROFI_V02.py:39 | 0 | 0 |
| 679 | 16 | EnsembleDonchianStrategy_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/EnsembleDonchianStrategy_V01.py:37 | 0 | 0 |
| 680 | 16 | S1_FundingRateTiming_V01 | Lord1Egypt/atum | strategy-library/python/freqtrade/jtscwhitney_freqtrade-strategy-lab/S1_FundingRateTiming_V01.py:29 | 0 | 0 |
| 681 | 16 | ClassicGridTradingStrategy | Lord1Egypt/atum | strategy-library/python/freqtrade/AonaSuzutsuki_FreqtradeStrategies/ClassicGridTrading.py:30 | 0 | 0 |
| 682 | 16 | C01Tsmom1d | Lord1Egypt/atum | strategy-library/python/freqtrade/aplicy-com_guarded-trader/C01Tsmom1d.py:26 | 0 | 0 |
| 683 | 16 | H1ChannelBreakout | Lord1Egypt/atum | strategy-library/python/freqtrade/sebastianspicker_schrodingers-quant/H1ChannelBreakout.py:14 | 0 | 0 |
| 684 | 16 | HeikinAshiStrategySMA | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/HeikinAshiStrategySMA.py:21 | 0 | 0 |
| 685 | 16 | Leah_E015_Trend | Lord1Egypt/atum | strategy-library/python/freqtrade/Bederf_leah-freqtrade-strategies/Leah_E015_Trend.py:17 | 0 | 0 |
| 686 | 16 | LeahClock4_A2 | Lord1Egypt/atum | strategy-library/python/freqtrade/Bederf_leah-freqtrade-strategies/LeahClock4_A2.py:25 | 0 | 0 |
| 687 | 16 | VGMStrategy | jaredrsommer/VGM-Risk-Engine | freqtrade/vgm_strategy.py:28 | 0 | 0 |
| 688 | 16 | HilbertSineWave | jaredrsommer/freqtradestrategies | HilbertSineWave.py:20 | 0 | 0 |
| 689 | 16 | TwoCandle | jaredrsommer/freqtradestrategies | TwoCandle.py:6 | 0 | 0 |
| 690 | 16 | HSI | jaredrsommer/freqtradestrategies | HSI (2).py:6 | 0 | 0 |
| 691 | 16 | GodStra | keithorange/HUGE_FreqTrade_Strategy_Collection | GodStra.py:32 | 0 | 0 |
| 692 | 16 | AlwaysBuy | keithorange/HUGE_FreqTrade_Strategy_Collection | AlwaysBuy.py:5 | 0 | 0 |
| 693 | 16 | TDSequentialStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | TDSequentialStrategy.py:8 | 0 | 0 |
| 694 | 16 | Harmonic10kxStrategy | prmts23/deneme | harmonic_10kx_strategy_fixed.py:12 | 0 | 0 |
| 695 | 14 | CustomStoplossWithPSAR | keithorange/HUGE_FreqTrade_Strategy_Collection | CustomStoplossWithPSAR.py:18 | 0 | 0 |
| 696 | 12 | TrendBot42 | Lord1Egypt/atum | strategy-library/python/freqtrade/jimmyfsm_KERRIGAN-Trading-Lab/TrendBot42.py:4 | 0 | 0 |

## 六、B 档：旧 API，改名即可（共 848 条，前 300）

| # | 分 | 类名 | 仓库 | 文件:行 | 参数 | 指标 |
| ---: | ---: | --- | --- | --- | ---: | ---: |
| 1 | 76 | ReinforcedSmoothScalp | IvanLetteri/AITA---Strategies | reinforced-smooth-scalp-berlinguyinca/ReinforcedSmoothScalp.py:14 | 18 | 8 |
| 2 | 73 | MultiMA_TSL3 | stash86/MultiMA_TSL | user_data/strategies/MultiMA_TSL.py:50 | 76 | 9 |
| 3 | 73 | MultiMA_TSL4b | stash86/MultiMA_TSL | user_data/strategies/MultiMA_TSL/MultiMA_TSL4b.py:56 | 60 | 8 |
| 4 | 68 | DemaSmaCrossoverHopt | IvanLetteri/AITA---Strategies | demasmacrossover/DemaSmaCrossoverHopt.py:14 | 5 | 3 |
| 5 | 66 | MultiMA_TSL4b | nvmh0103/trading-bot | user_data/strategies/multiMA.py:56 | 60 | 8 |
| 6 | 66 | SupertrendHopt | IvanLetteri/AITA---Strategies | supertrend-soriano/SupertrendHopt.py:38 | 12 | 2 |
| 7 | 66 | Supertrend | IvanLetteri/AITA---Strategies | supertrend-soriano/Supertrend_commented.py:27 | 12 | 2 |
| 8 | 66 | Cenderawasih_2_kucoin | stash86/MultiMA_TSL | user_data/strategies/Cenderawasih_kucoin/Cenderawasih_2_kucoin.py:92 | 10 | 3 |
| 9 | 66 | BinHV45_stash | TheoBrigitte/freqtrade | strategies/BinHV45/BinHV45_stash.py:23 | 3 | 1 |
| 10 | 64 | powerxhopt | IvanLetteri/AITA---Strategies | rsi-stoch-macd/powerxhopt.py:16 | 2 | 4 |
| 11 | 63 | SimpleHopt | IvanLetteri/AITA---Strategies | simple-berlinguyinca/SimpleHopt.py:22 | 3 | 3 |
| 12 | 63 | vulcanhopt | IvanLetteri/AITA---Strategies | vulcan/VulcanHopt.py:16 | 3 | 3 |
| 13 | 62 | SmoothScalp | IvanLetteri/AITA---Strategies | smooth-scalp-berlinguyinca/SmoothScalp.py:18 | 0 | 8 |
| 14 | 62 | STRATEGY_BB_PLAY | prynix/freqbot | user_data/strategies/STRATEGY_BB_PLAY.py:16 | 0 | 7 |
| 15 | 62 | STRATEGY_DEFAULT | prynix/freqbot | user_data/strategies/STRATEGY_DEFAULT.py:16 | 0 | 7 |
| 16 | 62 | STRATEGY_FBPORT_GITHUB | prynix/freqbot | user_data/strategies/STRATEGY_FBPORT_GITHUB.py:16 | 0 | 7 |
| 17 | 62 | STRATEGY_003_RSI_MFI_FISHERRSI | prynix/freqbot | user_data/strategies/STRATEGY_003_RSI_MFI_FISHERRSI.py:16 | 0 | 6 |
| 18 | 61 | ADXMomentumHopt | IvanLetteri/AITA---Strategies | adxmomentum-berlinguyinca/ADXMomentumHopt.py:18 | 5 | 1 |
| 19 | 60 | BB_RPB_TSL | liquidmind313/freqtrade_set | BB_RPB_TSL/BB_RPB_TSL.py:93 | 73 | 15 |
| 20 | 60 | BB_RPB_TSL | jilv220/BB_RPB_TSL | BB_RPB_TSL.py:105 | 71 | 15 |
| 21 | 60 | BB_RPB_TSL | liquidmind313/freqtrade-algos | BB_RPB_TSL.py:92 | 67 | 15 |
| 22 | 60 | BB_RPB_TSL_BI | jilv220/BB_RPB_TSL | BB_RPB_TSL_BI.py:92 | 62 | 15 |
| 23 | 60 | keltnerhopt | IvanLetteri/AITA---Strategies | keltnerchannel-rsi/keltnerchannel-rsi.py:16 | 3 | 2 |
| 24 | 60 | SmaRsiHopt | IvanLetteri/AITA---Strategies | sma-rsi/SmaRsiHopt.py:14 | 3 | 2 |
| 25 | 59 | powerx | IvanLetteri/AITA---Strategies | rsi-stoch-macd/powerx.py:10 | 0 | 4 |
| 26 | 59 | Scalp | IvanLetteri/AITA---Strategies | scalp-berlinguyinca/Scalp.py:10 | 0 | 4 |
| 27 | 59 | STRATEGY_004_ADX_STOCH | prynix/freqbot | user_data/strategies/STRATEGY_004_ADX_STOCH.py:16 | 0 | 4 |
| 28 | 59 | STRATEGY_005_FASTSTOCH_RSI | prynix/freqbot | user_data/strategies/STRATEGY_005_FASTSTOCH_RSI.py:16 | 0 | 4 |
| 29 | 58 | ichiV1_hyperopt | nvmh0103/trading-bot | user_data/strategies/ichi_v1-hyperopt.py:26 | 5 | 3 |
| 30 | 58 | BinHV45_kanaxe | TheoBrigitte/freqtrade | strategies/BinHV45/BinHV45_kanaxe.py:21 | 0 | 1 |
| 31 | 56 | Obelisk_Ichimoku_ZEMA_v1 | nvmh0103/trading-bot | user_data/strategies/obelisk_ichimoku.py:34 | 4 | 3 |
| 32 | 55 | DemaSmaCrossover | IvanLetteri/AITA---Strategies | demasmacrossover/DemaSmaCrossover.py:10 | 0 | 3 |
| 33 | 55 | DemaSmaCrossoverPlot | IvanLetteri/AITA---Strategies | demasmacrossover/DemaSmaCrossoverPlot.py:10 | 0 | 3 |
| 34 | 55 | Simple | IvanLetteri/AITA---Strategies | simple-berlinguyinca/Simple.py:12 | 0 | 3 |
| 35 | 55 | vulcan | IvanLetteri/AITA---Strategies | vulcan/Vulcan.py:16 | 0 | 3 |
| 36 | 55 | hlhb | IvanLetteri/AITA---Strategies | hlhb-huck-loves-her-bucks/hlhb.py:11 | 0 | 3 |
| 37 | 55 | x_strat | IvanLetteri/AITA---Strategies | bb_riding/bollinger_talib-keep.py:11 | 0 | 3 |
| 38 | 55 | STRATEGY_002_STOCHASTIC_CDLHAMMER | prynix/freqbot | user_data/strategies/STRATEGY_002_STOCHASTIC_CDLHAMMER.py:16 | 0 | 3 |
| 39 | 54 | AdxSmasHopt | IvanLetteri/AITA---Strategies | adxsmas-berlinguyinca/AdxSmasHopt.py:14 | 1 | 2 |
| 40 | 54 | SmaCrossoverHopt | IvanLetteri/AITA---Strategies | golden-death-cross/SmaCrossoverHopt.py:15 | 2 | 1 |
| 41 | 54 | smamacdcrossover | IvanLetteri/AITA---Strategies | sma-macd-crossover/sma-macd-crossover.py:15 | 1 | 2 |
| 42 | 53 | Comb_ho4_7_H9 | docugs/freqtrade_strat | user_data/strategies/Comb_ho4_7_H9.py:114 | 837 | 11 |
| 43 | 53 | NostalgiaForInfinityV7_SMA | jilv220/freqtrade-stuff | NostalgiaForInfinityV7_SMA.py:44 | 809 | 6 |
| 44 | 53 | Combined_NFIv7_SMA | phuchust/freqtrade_strategy | Combined_NFIv7_SMA.py:44 | 809 | 6 |
| 45 | 53 | Combined_NFIv7_SMA | loewensteinph/ft_grafana | user_data/strategies/Combined_NFIv7_SMA.py:44 | 809 | 6 |
| 46 | 53 | Combined_NFIv6_SMA | loewensteinph/ft_grafana | user_data/strategies/Combined_NFIv6_SMA.py:43 | 689 | 6 |
| 47 | 53 | NostalgiaForInfinityV6 | loewensteinph/ft_grafana | user_data/strategies/NostalgiaForInfinityV6.py:43 | 689 | 6 |
| 48 | 53 | NFI46Z | jorgerance/freqtrade_strategies | NFI46Z.py:43 | 291 | 7 |
| 49 | 53 | NFI46Offset | jorgerance/freqtrade_strategies | NFI46Offset.py:43 | 279 | 6 |
| 50 | 53 | NFI46OffsetHOA1 | jorgerance/freqtrade_strategies | NFI46OffsetHOA1.py:43 | 279 | 6 |
| 51 | 53 | NFI46 | jorgerance/freqtrade_strategies | NFI46.py:43 | 263 | 6 |
| 52 | 53 | BB_RPB_TSL | ShahAnuj2610/my-freqtrade | user_data/strategies/BB_RPB_TSL.py:105 | 76 | 15 |
| 53 | 53 | NASOSRv6_private_Reinuvader_20211121 | ShahAnuj2610/my-freqtrade | user_data/strategies/NASOSRv6_private_Reinuvader_20211121.py:114 | 70 | 17 |
| 54 | 53 | BB_RTR | jilv220/freqtrade-stuff | BB_RTR_dca.py:102 | 71 | 15 |
| 55 | 53 | true_lambo | jilv220/freqtrade-stuff | true_lambo/true_lambo.py:66 | 72 | 11 |
| 56 | 53 | BB_RTR | ShahAnuj2610/my-freqtrade | user_data/strategies/BB_RTR.py:93 | 64 | 13 |
| 57 | 53 | BigZ04_TSL4 | phuchust/freqtrade_strategy | BigZ04_TSL4.py:65 | 45 | 6 |
| 58 | 53 | MultiMA_TSL3 | ShahAnuj2610/my-freqtrade | user_data/strategies/MultiMA_TSL.py:35 | 40 | 8 |
| 59 | 53 | BB_RPB_TSL_RNG | jilv220/freqtrade-stuff | BB_RPB_TSL_RNG.py:42 | 36 | 8 |
| 60 | 53 | BB_RPB_TSL_RNG | phuchust/freqtrade_strategy | BB_RPB_TSL_RNG.py:42 | 36 | 8 |
| 61 | 53 | EgolStrategy | enricogolfieri/yuccatrader | user_data/strategies/example_only/EgolStrategy.py:192 | 38 | 6 |
| 62 | 53 | MultiMA_TSL3 | richardjozsa/ft_strategies | strategies/multmatsl.py:34 | 35 | 8 |
| 63 | 53 | MultiMA_TSL3 | ritehgaire/Freqtrade--Strategies | MultiMA_TSL3.py:34 | 35 | 8 |
| 64 | 53 | CombinedBinHAndClucV8XH | phuchust/freqtrade_strategy | CombinedBinHAndClucV8XH.py:55 | 34 | 6 |
| 65 | 53 | CombinedBinHAndClucV8Hyper | ShahAnuj2610/my-freqtrade | user_data/strategies/CombinedBinHAndClucV8Hyper.py:53 | 33 | 6 |
| 66 | 53 | CombinedBinHAndClucV8 | nmenescardi/some_freqtrade_stuff | strategies/04_CombinedBinHAndClucV8.py:53 | 33 | 6 |
| 67 | 53 | CombinedBinHAndClucV8 | ChaseRun/CryptoBot | user_data/strategies/CombinedBinHAndClucV8.py:55 | 33 | 6 |
| 68 | 53 | cipher | richardjozsa/ft_strategies | strategies/cipher.py:73 | 32 | 6 |
| 69 | 53 | cipher5mgold | richardjozsa/ft_strategies | strategies/cipher5mwgold.py:73 | 29 | 6 |
| 70 | 53 | HPStrategyTFJPAConfirmV1 | DerSalvador/freqtrade-k8s-helm-chart | strategies/stratetgy_123124312412.py:17 | 25 | 9 |
| 71 | 53 | cipher1h | richardjozsa/ft_strategies | strategies/cipher1h.py:73 | 26 | 6 |
| 72 | 53 | cipher5m | richardjozsa/ft_strategies | strategies/cipher5m.py:73 | 26 | 6 |
| 73 | 53 | CombinedBinHAndClucV7_OPT | nmenescardi/some_freqtrade_stuff | strategies/01_CombinedBinHAndClucV7_OPT.py:53 | 20 | 6 |
| 74 | 53 | HPStrategy | picasso999/HighProfitStrategy | user_data/strategies/HPStrategy.py:50 | 17 | 8 |
| 75 | 53 | ClucHAnix_hhll | jilv220/freqtrade-stuff | ClucHAnix_hhll.py:27 | 16 | 7 |
| 76 | 53 | ElliotV5HO | docugs/freqtrade_strat | user_data/strategies/ElliotV5HO.py:225 | 7 | 14 |
| 77 | 53 | ElliotV5 | docugs/freqtrade_strat | user_data/strategies/ElliotV5.py:374 | 7 | 14 |
| 78 | 53 | NASOSv5_mod1 | liquidmind313/freqtrade-algos | NASOSv5_mod1sl.py:38 | 18 | 3 |
| 79 | 53 | NASOSv5 | liquidmind313/freqtrade_set | antipump/NASOSv5_antipump.py:53 | 14 | 3 |
| 80 | 53 | wtc | serhankilicarslan/freqtrade-bot | user_data/strategies/wtc.py:31 | 12 | 3 |
| 81 | 52 | NostalgiaForInfinityNext | jorgerance/freqtrade_strategies | NostalgiaForInfinityNext.py:43 | 648 | 5 |
| 82 | 52 | NFI5MOHO_WIP | phuchust/freqtrade_strategy | NFI5MOHO_WIP.py:48 | 195 | 5 |
| 83 | 52 | NFI5MOHO_WIP | ShahAnuj2610/my-freqtrade | user_data/strategies/NFI5MOHO_WIP.py:48 | 195 | 5 |
| 84 | 52 | NFI5MOHO_WIP | docugs/freqtrade_strat | user_data/strategies/NFI5MOHO_WIP.py:48 | 195 | 5 |
| 85 | 52 | NostalgiaForInfinityV5MultiOffsetAndHO2 | jorgerance/freqtrade_strategies | NostalgiaForInfinityV5MultiOffsetAndHO2.py:48 | 195 | 5 |
| 86 | 52 | NostalgiaForInfinityV4HO | jorgerance/freqtrade_strategies | NostalgiaForInfinityV4HO.py:43 | 139 | 5 |
| 87 | 52 | NostalgiaForInfinityV3 | ShahAnuj2610/my-freqtrade | user_data/strategies/NostalgiaForInfinityV3.py:37 | 79 | 5 |
| 88 | 52 | BigZ04_TSL3 | ShahAnuj2610/my-freqtrade | user_data/strategies/BigZ04_TSL3.py:58 | 41 | 5 |
| 89 | 52 | BigZ04_TSL1 | docugs/freqtrade_strat | user_data/strategies/BigZ04_TSL1.py:57 | 36 | 5 |
| 90 | 52 | MarketChyperHyperStrategy | ritehgaire/Freqtrade--Strategies | MarketChyperHyperStrategy.py:18 | 33 | 5 |
| 91 | 52 | NostalgiaForInfinityV2_OPT | nmenescardi/some_freqtrade_stuff | strategies/08_NostalgiaForInfinityV2_OPT.py:50 | 11 | 5 |
| 92 | 52 | pmaxTest | jilv220/freqtrade-stuff | pmaxTest.py:15 | 5 | 9 |
| 93 | 52 | StarRise | jilv220/freqtrade-stuff | StarRise.py:51 | 5 | 6 |
| 94 | 52 | Inverse | docugs/freqtrade_strat | user_data/strategies/Inverse.py:21 | 5 | 6 |
| 95 | 52 | Scalping | 14790897/freqtrade-strategy | user_data/strategies/Scalping.py:36 | 0 | 6 |
| 96 | 52 | sma_sl_absoluteprice | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_absoluteprice.py:25 | 0 | 2 |
| 97 | 52 | sma_sl_atr | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_atr.py:24 | 0 | 2 |
| 98 | 52 | sma_sl_atr_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_atr_fullcomment.py:24 | 0 | 2 |
| 99 | 52 | sma_sl_dcd | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_dcd.py:25 | 0 | 2 |
| 100 | 52 | sma_sl_dcd_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_dcd_fullcomment.py:25 | 0 | 2 |
| 101 | 52 | hilo_strat | IvanLetteri/AITA---Strategies | hilo-macd/hilo_strat.py:10 | 0 | 2 |
| 102 | 52 | SmaRsiCrossover | IvanLetteri/AITA---Strategies | sma-rsi/SmaRsiCrossover.py:10 | 0 | 2 |
| 103 | 52 | BigAmount | ckelsel/freqtrade_result | strategies/big_amount.py:19 | 0 | 2 |
| 104 | 52 | ma8 | ckelsel/freqtrade_result | strategies/ma8.py:19 | 0 | 2 |
| 105 | 52 | ma_roi | ckelsel/freqtrade_result | strategies/ma_roi.py:19 | 0 | 2 |
| 106 | 52 | sm_ema_4h | ckelsel/freqtrade_result | strategies/sm_ema_4h.py:19 | 0 | 2 |
| 107 | 51 | FrankenStrat | docugs/freqtrade_strat | user_data/strategies/FrankenStrat.py:76 | 5 | 5 |
| 108 | 51 | ichiV1_new_2 | nvmh0103/trading-bot | user_data/strategies/ichi_v1-new-2.py:27 | 0 | 5 |
| 109 | 51 | HiLoHopt | IvanLetteri/AITA---Strategies | hilo-macd/hilohopt.py:12 | 1 | 1 |
| 110 | 50 | BigZ04 | loewensteinph/ft_grafana | user_data/strategies/BigZ04.py:54 | 30 | 4 |
| 111 | 50 | BigZ07 | docugs/freqtrade_strat | user_data/strategies/BigZ07.py:57 | 30 | 4 |
| 112 | 50 | Solipsis5 | ShahAnuj2610/my-freqtrade | user_data/strategies/Solipsis_v5.py:43 | 25 | 4 |
| 113 | 50 | CombinedBinHClucAndMADV9 | loewensteinph/ft_grafana | user_data/strategies/CombinedBinHClucAndMADV9.py:68 | 24 | 4 |
| 114 | 50 | CombinedBinHClucAndMADV9 | nmenescardi/some_freqtrade_stuff | strategies/06_CombinedBinHAndClucV9.py:68 | 24 | 4 |
| 115 | 50 | NotAnotherSMAOffsetStrategy_uzi3 | docugs/freqtrade_strat | user_data/strategies/NotAnotherSMAOffsetStrategy_uzi3.py:43 | 20 | 4 |
| 116 | 50 | Bandtastic | TreborNamor/freqtrade_strategies | strategies/Bandtastic.py:22 | 16 | 4 |
| 117 | 50 | CombinedBinHAndClucV6H | ShahAnuj2610/my-freqtrade | user_data/strategies/CombinedBinHAndClucV6H.py:52 | 15 | 4 |
| 118 | 50 | CombinedBinHAndClucV6H | nmenescardi/some_freqtrade_stuff | strategies/05_CombinedBinHAndClucV6H.py:53 | 15 | 4 |
| 119 | 50 | CombinedBinHAndClucV6H_OPT | nmenescardi/some_freqtrade_stuff | strategies/05_CombinedBinHAndClucV6H_OPT.py:53 | 15 | 4 |
| 120 | 50 | ClucHAnix_5m | jilv220/freqtrade-stuff | ClucHAnix_5m.py:22 | 12 | 4 |
| 121 | 50 | SafeCluc | jilv220/freqtrade-stuff | SafeCluc.py:33 | 12 | 4 |
| 122 | 50 | SqueezeMomentum | jilv220/freqtrade-stuff | SqueezeMomentum.py:202 | 12 | 4 |
| 123 | 50 | ClucHAnix_5m1 | phuchust/freqtrade_strategy | ClucHAnix_5mTB1.py:29 | 12 | 4 |
| 124 | 50 | ClucHAnix_5m1 | ShahAnuj2610/my-freqtrade | user_data/strategies/ClucHAnix_5mTB1.py:29 | 12 | 4 |
| 125 | 50 | BBRSITV | phuchust/freqtrade_strategy | BBRSITV.py:32 | 11 | 4 |
| 126 | 50 | ClucHAnix | phuchust/freqtrade_strategy | ClucHAnix.py:19 | 10 | 4 |
| 127 | 50 | NotAnotherSMAOffsetStrategyModHO | docugs/freqtrade_strat | user_data/strategies/NotAnotherSMAOffsetStrategyModHO.py:99 | 8 | 4 |
| 128 | 50 | BBRSITV | jilv220/freqtrade-stuff | BBRSITV.py:32 | 6 | 4 |
| 129 | 50 | SwingHighToSky | serhankilicarslan/freqtrade-bot | user_data/strategies/Swing-High-To-Sky.py:36 | 8 | 2 |
| 130 | 50 | SMAOffsetStrategy | dx0dy/trade-stuff-public | user_data/strategies/sma_offset_strategy.py:34 | 6 | 2 |
| 131 | 50 | CustomStrategy | ckelsel/freqtrade_result | strategies/CustomStrategy.py:7 | 0 | 2 |
| 132 | 48 | ADXMomentum | IvanLetteri/AITA---Strategies | adxmomentum-berlinguyinca/ADXMomentum.py:10 | 0 | 1 |
| 133 | 48 | sma_sl_indicator | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_indicator.py:25 | 0 | 1 |
| 134 | 48 | sma_sl_indicator_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_indicator_fullcomment.py:25 | 0 | 1 |
| 135 | 48 | sma_sl_offset | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_offset.py:24 | 0 | 1 |
| 136 | 48 | sma_sl_offset_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_offset_fullcomment.py:24 | 0 | 1 |
| 137 | 48 | sma_sl_openprice | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_openprice.py:25 | 0 | 1 |
| 138 | 48 | sma_sl_openprice_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_openprice_fullcomment.py:25 | 0 | 1 |
| 139 | 48 | sma_sl_pair | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_pair.py:24 | 0 | 1 |
| 140 | 48 | sma_sl_pair_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_pair_fullcomment.py:24 | 0 | 1 |
| 141 | 48 | sma_sl_stepped | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_stepped.py:24 | 0 | 1 |
| 142 | 48 | sma_sl_stepped_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_stepped_fullcomment.py:24 | 0 | 1 |
| 143 | 48 | sma_sl_time | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_time.py:24 | 0 | 1 |
| 144 | 48 | sma_sl_time_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_time_fullcomment.py:24 | 0 | 1 |
| 145 | 48 | sma_sl_trail_fullcomment | IvanLetteri/AITA---Strategies | customstoploss_examples/sma_sl_trail_fullcomment.py:24 | 0 | 1 |
| 146 | 48 | SmaCrossover | IvanLetteri/AITA---Strategies | golden-death-cross/SmaCrossover.py:15 | 0 | 1 |
| 147 | 48 | HiLo | IvanLetteri/AITA---Strategies | hilo-macd/hilo.py:10 | 0 | 1 |
| 148 | 48 | bb_riding | IvanLetteri/AITA---Strategies | bb_riding/bb_riding.py:9 | 0 | 1 |
| 149 | 48 | STRATEGY_001_HEIKENASHI | prynix/freqbot | user_data/strategies/STRATEGY_001_HEIKENASHI.py:16 | 0 | 1 |
| 150 | 48 | STRATEGY_CORAL_AND_WAVETREND | prynix/freqbot | user_data/strategies/STRATEGY_CORAL_AND_WAVETREND.py:16 | 0 | 1 |
| 151 | 48 | STRATEGY_SMOOTHED | prynix/freqbot | user_data/strategies/STRATEGY_SMOOTHED.py:17 | 0 | 1 |
| 152 | 47 | AWATRCT | HANSAFUNC/freqtrade_strategies | strategies/AWATRCT.py:176 | 48 | 4 |
| 153 | 47 | CofiBitStrategy | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/CofiBitStrategy.py:12 | 3 | 3 |
| 154 | 46 | oldie | richardjozsa/ft_strategies | strategies/sniper_v1.py:18 | 32 | 3 |
| 155 | 46 | NASOSv4 | ShahAnuj2610/my-freqtrade | user_data/strategies/NASOSv4.py:64 | 22 | 3 |
| 156 | 46 | GodStraNew7 | ntsd/freqtrade-configs | legacy/btc/GodStraNew7/GodStraNew7.py:450 | 24 | 1 |
| 157 | 46 | GodStraNew | serhankilicarslan/freqtrade-bot | user_data/strategies/GodStraNew.py:460 | 24 | 1 |
| 158 | 46 | s_sniperhyper | richardjozsa/ft_strategies | strategies/sniper_s.py:18 | 22 | 3 |
| 159 | 46 | NASOSv5_mod3 | thino-dev/Freqtrade_Strategies | NASOSv5/NASOSv5_mod3.py:38 | 18 | 3 |
| 160 | 46 | NASOSv4 | docugs/freqtrade_strat | user_data/strategies/NASOSv4.py:59 | 17 | 3 |
| 161 | 46 | NASOS | richardjozsa/ft_strategies | strategies/nasos.py:53 | 14 | 3 |
| 162 | 46 | NASOSv5 | jilv220/freqtrade-stuff | NASOSv5.py:53 | 13 | 3 |
| 163 | 46 | SMAOffsetProtectOptV0 | ShahAnuj2610/my-freqtrade | user_data/strategies/SMAOffsetProtectOptV0.py:71 | 11 | 3 |
| 164 | 46 | RalliV1 | docugs/freqtrade_strat | user_data/strategies/RalliV1.py:48 | 11 | 3 |
| 165 | 46 | NotAnotherSMAOffsetStrategyHOv3 | docugs/freqtrade_strat | user_data/strategies/NotAnotherSMAOffsetStrategyHOv3_b.py:101 | 10 | 3 |
| 166 | 46 | NotAnotherSMAOffSetStrategy_V2 | docugs/freqtrade_strat | user_data/strategies/NotAnotherSMAOffSetStrategy_V2.py:46 | 10 | 3 |
| 167 | 46 | NotAnotherSMAOffSetStrategy_V2 | KIMQI001/trend_zone | SMAOffSetStrategy.py:46 | 10 | 3 |
| 168 | 46 | SuperMacd | enricogolfieri/yuccatrader | user_data/strategies/SuperMacd.py:26 | 9 | 3 |
| 169 | 46 | ElliotV8_original_ichiv3 | jilv220/freqtrade-stuff | ElliotV8_original_ichiv3.py:44 | 8 | 3 |
| 170 | 46 | ElliotV8_original_ichiv2 | docugs/freqtrade_strat | user_data/strategies/ElliotV8_original_ichiv2.py:44 | 8 | 3 |
| 171 | 46 | mabStra | serhankilicarslan/freqtrade-bot | user_data/strategies/mabStra.py:16 | 10 | 1 |
| 172 | 46 | ReinforcedAverageStrategy | enricogolfieri/yuccatrader | user_data/strategies/ReinforcedAverageStrategy.py:16 | 8 | 3 |
| 173 | 46 | ElliotV4ChangedWithtrailstoploss | docugs/freqtrade_strat | user_data/strategies/ElliotV4ChangedWithtrailstoploss.py:44 | 7 | 3 |
| 174 | 46 | SmoothOperator | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/SmoothOperator.py:15 | 0 | 9 |
| 175 | 46 | TheSimpleStrategy | enricogolfieri/yuccatrader | user_data/strategies/example_only/TheSimpleStrategy.py:13 | 6 | 3 |
| 176 | 46 | ReinforcedQuickie | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/ReinforcedQuickie.py:19 | 0 | 7 |
| 177 | 46 | BBStrategy | shahidfoy/freqtrade-bot-demo | ft_userdata/user_data/strategies/BBStrategy.py:16 | 0 | 7 |
| 178 | 46 | Heracles | serhankilicarslan/freqtrade-bot | user_data/strategies/Heracles.py:29 | 4 | 2 |
| 179 | 46 | CCIStrategy | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/CCIStrategy.py:12 | 0 | 6 |
| 180 | 46 | tripple_supertrend_1d | IvanLetteri/AITA---Strategies | supertrend-soriano/tripple_supertrend_1d.py:19 | 0 | 1 |
| 181 | 45 | ClucMay72018 | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/ClucMay72018.py:20 | 0 | 5 |
| 182 | 45 | Quickie | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/Quickie.py:12 | 0 | 5 |
| 183 | 45 | NostalgiaForInfinityX2 | obseries/freqtrade-strategy-leveraged | experimental/NostalgiaForInfinityX2.py:52 | 0 | 5 |
| 184 | 45 | YoyoActionStrategy | sittipol123/freqtrade_act_zone | strategies/yoyo_action_strategy.py:12 | 0 | 3 |
| 185 | 45 | YoyoActionZoneStrategy | sittipol123/freqtrade_act_zone | strategies/yoyo_action_zone_strategy.py:12 | 0 | 3 |
| 186 | 45 | ichiV1 | nvmh0103/trading-bot | user_data/strategies/ichi_v1.py:16 | 0 | 3 |
| 187 | 45 | ichiV1_finetune | nvmh0103/trading-bot | user_data/strategies/ichi_v2.py:16 | 0 | 3 |
| 188 | 45 | TechnicalExampleStrategy | guibvieira/freqtrade-crypto | user_data/strategies/TechnicalExampleStrategy.py:7 | 0 | 1 |
| 189 | 45 | GodStra | IvanLetteri/AITA---Strategies | godstra-Azizi/GodStra.py:32 | 0 | 0 |
| 190 | 45 | GodStra_annotated | IvanLetteri/AITA---Strategies | godstra-Azizi/GodStra_annotated.py:31 | 0 | 0 |
| 191 | 45 | TDSequentialStrategy | IvanLetteri/AITA---Strategies | tdsequential-berlinguyinca/TDSequentialStrategy.py:8 | 0 | 0 |
| 192 | 45 | bb_riding_strat | IvanLetteri/AITA---Strategies | bb_riding/bb_riding_strat.py:9 | 0 | 0 |
| 193 | 44 | GodStra_All_Indicator | ntsd/freqtrade-configs | legacy/btc/pre_train_all_indicator.py:492 | 24 | 1 |
| 194 | 44 | flawless_lambo | notoriousBLP/freqtrade_and_freqtrade_accessories | strategies/flawless_lambo.py:18 | 2 | 7 |
| 195 | 43 | NostalgiaForInfinityNext | yanding/harmonic-divergence-strategy | user_data/strategies/NostalgiaForInfinityV8.py:45 | 886 | 8 |
| 196 | 43 | NostalgiaForInfinityNext | Chae0220/txt_file | NostalgiaForInfinityNext.py:45 | 886 | 7 |
| 197 | 43 | Comb_ho4_7_H9 | trapatsas/freqtrade_stuff | user_data/strategies/Comb_ho4_7_H9.py:115 | 837 | 11 |
| 198 | 43 | NFI7HO | erdincyasar/freqtrade_kanaxe | stash/NFI7HO.py:115 | 837 | 11 |
| 199 | 43 | NFI7MOHO | keithorange/HUGE_FreqTrade_Strategy_Collection | NFI7MOHO.py:44 | 825 | 6 |
| 200 | 43 | NostalgiaForInfinityV7_SMAv2_1 | ASGDLO/freqtrade_stuff_strategies | NostalgiaForInfinityV7_SMAv2_1 (1).py:44 | 809 | 6 |
| 201 | 43 | NostalgiaForInfinityV7_SMAv2 | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityV7_SMAv2.py:44 | 809 | 6 |
| 202 | 43 | Combined_NFIv7_SMA_bAdBoY_20211204 | keithorange/HUGE_FreqTrade_Strategy_Collection | Combined_NFIv7_SMA_bAdBoY_20211204.py:44 | 809 | 6 |
| 203 | 43 | Combined_NFIv7_SMA_Rallipanos_20210707 | keithorange/HUGE_FreqTrade_Strategy_Collection | Combined_NFIv7_SMA_Rallipanos_20210707.py:44 | 809 | 6 |
| 204 | 43 | MyStratV1 | marcosrioj/cryptosignal | user_data/strategies/freqtrade-stuff/test.py:13 | 809 | 6 |
| 205 | 43 | NostalgiaForInfinityV7 | twinslabnet/stra | NostalgiaForInfinityV7.py:44 | 809 | 6 |
| 206 | 43 | NFI7HO2 | Chae0220/txt_file | NFI7HO2.py:44 | 749 | 6 |
| 207 | 43 | Combined_NFIv6_SMA | Chae0220/txt_file | Combined_NFIv6_SMA.py:43 | 689 | 6 |
| 208 | 43 | NostalgiaForInfinityV6HO | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityV6HO.py:43 | 689 | 6 |
| 209 | 43 | NFINextMOHO | keithorange/HUGE_FreqTrade_Strategy_Collection | NFINextMOHO.py:45 | 315 | 7 |
| 210 | 43 | NFI46Z | erdincyasar/freqtrade_kanaxe | stash/NFI46Z.py:43 | 291 | 7 |
| 211 | 43 | NFI46OffsetHOA1 | erdincyasar/freqtrade_kanaxe | stash/NFI46OffsetHOA1.py:43 | 279 | 6 |
| 212 | 43 | NFI47 | erdincyasar/freqtrade_kanaxe | stash/NFI47.py:44 | 272 | 6 |
| 213 | 43 | NFI47V2 | keithorange/HUGE_FreqTrade_Strategy_Collection | NFI47V2.py:44 | 272 | 6 |
| 214 | 43 | NFI46 | keithorange/HUGE_FreqTrade_Strategy_Collection | NFI46.py:43 | 263 | 6 |
| 215 | 43 | BigZ04NextHO | erdincyasar/freqtrade_kanaxe | stash/BigZ04NextHO.py:56 | 215 | 8 |
| 216 | 43 | BigZ0307HO | keithorange/HUGE_FreqTrade_Strategy_Collection | BigZ0307HO.py:55 | 212 | 7 |
| 217 | 43 | BigZ0407HO | keithorange/HUGE_FreqTrade_Strategy_Collection | BigZ0407HO.py:55 | 212 | 7 |
| 218 | 43 | BigZ07Next | keithorange/HUGE_FreqTrade_Strategy_Collection | BigZ07Next.py:45 | 199 | 8 |
| 219 | 43 | V87XH | erdincyasar/freqtrade_kanaxe | stash/V87XH.py:57 | 185 | 8 |
| 220 | 43 | BeastBotXBLR6 | ASGDLO/freqtrade_stuff_strategies | BeastBotXBLR6.py:89 | 112 | 10 |
| 221 | 43 | BBMod1 | keithorange/HUGE_FreqTrade_Strategy_Collection | BBMod1.py:128 | 77 | 16 |
| 222 | 43 | BinClucMadSMADevelop | Lord1Egypt/atum | strategy-library/python/freqtrade/MMR-19_freqtrade-strategies/BinClucMadSMADevelop.py:23 | 82 | 6 |
| 223 | 43 | CoreStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | CoreStrategy.py:23 | 82 | 6 |
| 224 | 43 | BinClucMadSMADevelop | keithorange/HUGE_FreqTrade_Strategy_Collection | BinClucMadSMADevelop.py:23 | 82 | 6 |
| 225 | 43 | BB_RPB_TSL | jaredrsommer/freqtradestrategies | BB_RPB_TSL.py:103 | 71 | 15 |
| 226 | 43 | true_lambo | keithorange/HUGE_FreqTrade_Strategy_Collection | true_lambo.py:66 | 72 | 11 |
| 227 | 43 | BcmbigzDevelop | keithorange/HUGE_FreqTrade_Strategy_Collection | BcmbigzDevelop.py:23 | 76 | 7 |
| 228 | 43 | BinClucMadDevelop | keithorange/HUGE_FreqTrade_Strategy_Collection | BinClucMadDevelop.py:29 | 76 | 6 |
| 229 | 43 | MoniGoManiHyperStrategyNew | LuaySakr/TradingBot_Freqtrade | user_data/strategies/maninew.py:21 | 74 | 7 |
| 230 | 43 | MoniGoManiHyperStrategy | LuaySakr/TradingBot_Freqtrade | user_data/strategies/many.py:17 | 70 | 7 |
| 231 | 43 | MoniGoManiBTCHyperStrategy | LuaySakr/TradingBot_Freqtrade | user_data/strategies/manybtc.py:17 | 70 | 7 |
| 232 | 43 | MoniGoManiHyperStrategyTest | LuaySakr/TradingBot_Freqtrade | user_data/strategies/manytest.py:14 | 70 | 7 |
| 233 | 43 | BB_RPB_TSL_BIV1 | ASGDLO/freqtrade_stuff_strategies | BB_RPB_TSL_BI-v4_EWO2-v3.py:92 | 62 | 15 |
| 234 | 43 | BB_RPB_TSL_BI | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_BI.py:92 | 62 | 15 |
| 235 | 43 | BB_RPB_TSL_2 | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_2.py:92 | 61 | 15 |
| 236 | 43 | BinClucMadV1 | keithorange/HUGE_FreqTrade_Strategy_Collection | BinClucMadV1.py:32 | 69 | 6 |
| 237 | 43 | BB_RPB_TSLmeneguzzo | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSLmeneguzzo.py:104 | 58 | 15 |
| 238 | 43 | BigPete | keithorange/HUGE_FreqTrade_Strategy_Collection | BigPete.py:66 | 45 | 6 |
| 239 | 43 | MultiMA_TSL3b | genhack/ft_my | 3b.py:36 | 41 | 8 |
| 240 | 43 | BB_RPB_TSL_RNG_VWAP | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_RNG_VWAP.py:69 | 36 | 9 |
| 241 | 43 | BB_RPB_TSL_RNG | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_RNG.py:42 | 36 | 8 |
| 242 | 43 | BB_RPB_TSL_RNG_TBS | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_RNG_TBS.py:43 | 36 | 8 |
| 243 | 43 | BB_RPB_TSL_RNG_TBS_GOLD | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_RNG_TBS_GOLD.py:43 | 36 | 8 |
| 244 | 43 | BB_RPB_TSL_c7c477d_20211030 | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_c7c477d_20211030.py:63 | 34 | 10 |
| 245 | 43 | NASOSRv6_private_Reinuvader_20211121 | keithorange/HUGE_FreqTrade_Strategy_Collection | NASOSRv6_private_Reinuvader_20211121.py:66 | 31 | 10 |
| 246 | 43 | CombinedBinHAndClucV8XHO | keithorange/HUGE_FreqTrade_Strategy_Collection | CombinedBinHAndClucV8XHO.py:55 | 34 | 6 |
| 247 | 43 | CombinedBinHAndClucV8 | ASGDLO/freqtrade_stuff_strategies | CombinedBinHAndClucV8.py:55 | 33 | 6 |
| 248 | 43 | MultiMA_TSL3_Mod | keithorange/HUGE_FreqTrade_Strategy_Collection | MultiMA_TSL3_Mod.py:34 | 24 | 7 |
| 249 | 43 | MultiMA_TSL | docugs/freqtrade_strat | user_data/strategies/MultiMA_TSL.py:25 | 26 | 2 |
| 250 | 43 | SMA_BBRSI | keithorange/HUGE_FreqTrade_Strategy_Collection | SMA_BBRSI.py:81 | 19 | 7 |
| 251 | 43 | EI3v2_tag_cofi_green | keithorange/HUGE_FreqTrade_Strategy_Collection | EI3v2_tag_cofi_green.py:33 | 17 | 6 |
| 252 | 43 | ElliotV2 | Chae0220/txt_file | ElliotV2.py:260 | 7 | 14 |
| 253 | 43 | ElliotV5 | skeep83/CryptoScript | strategies/ElliotV5.py:207 | 7 | 14 |
| 254 | 43 | Supertrend | ShahAnuj2610/my-freqtrade | user_data/strategies/Supertrend.py:26 | 17 | 2 |
| 255 | 43 | NEWTEST15m | ASGDLO/freqtrade_stuff_strategies | FrayNew-HyperOpt (1).py:19 | 10 | 8 |
| 256 | 43 | Seb | keithorange/HUGE_FreqTrade_Strategy_Collection | Seb.py:14 | 8 | 8 |
| 257 | 43 | DCBBBounce | keithorange/HUGE_FreqTrade_Strategy_Collection | DCBBBounce.py:16 | 7 | 8 |
| 258 | 43 | CombinedBinHAndClucHyperV0 | docugs/freqtrade_strat | user_data/strategies/CombinedBinHAndClucHyperV0.py:15 | 12 | 2 |
| 259 | 43 | Supertrend | enricogolfieri/yuccatrader | user_data/strategies/Supertrend.py:25 | 12 | 2 |
| 260 | 43 | flawless_lambo | jaredrsommer/freqtradestrategies | flawless_lambo.py:16 | 8 | 6 |
| 261 | 43 | lambotest | jaredrsommer/freqtradestrategies | lambo_testing.py:16 | 8 | 6 |
| 262 | 43 | PRICEFOLLOWINGX | keithorange/HUGE_FreqTrade_Strategy_Collection | PRICEFOLLOWINGX.py:19 | 7 | 7 |
| 263 | 43 | SMAOffsetProtectOptV0 | nmenescardi/some_freqtrade_stuff | strategies/09_SMAOffsetProtectOptV0.py:72 | 11 | 2 |
| 264 | 43 | Trend_Strength_Directional | TreborNamor/freqtrade_strategies | strategies/Trend_Strength_Directional.py:22 | 10 | 2 |
| 265 | 43 | SMAOPv1_TTF | docugs/freqtrade_strat | user_data/strategies/SMAOPv1_TTF.py:41 | 10 | 2 |
| 266 | 43 | NWEv6 | anakein/beastbotXB | working/NWEv6.py:94 | 9 | 2 |
| 267 | 43 | SMAOG | docugs/freqtrade_strat | user_data/strategies/SMAOG.py:16 | 9 | 2 |
| 268 | 43 | SMAIP3v2 | docugs/freqtrade_strat | user_data/strategies/SMAIP3v2.py:22 | 8 | 2 |
| 269 | 43 | ElliotV4Changed | docugs/freqtrade_strat | user_data/strategies/ElliotV4Changed.py:44 | 7 | 2 |
| 270 | 43 | SMAOffsetProtectOptV1HO1 | jorgerance/freqtrade_strategies | SMAOffsetProtectOptV1HO1.py:41 | 7 | 2 |
| 271 | 43 | BbandRsi | enricogolfieri/yuccatrader | user_data/strategies/BbandRsi.py:12 | 7 | 2 |
| 272 | 43 | LuxOSC | jilv220/freqtrade-stuff | LuxOSC.py:113 | 5 | 3 |
| 273 | 43 | RSIDivTirail | jilv220/freqtrade-stuff | RSIDivergence.py:43 | 6 | 2 |
| 274 | 43 | RSIDivTirail | ShahAnuj2610/my-freqtrade | user_data/strategies/RSIDivergence.py:43 | 6 | 2 |
| 275 | 43 | Diamond | serhankilicarslan/freqtrade-bot | user_data/strategies/Diamond.py:54 | 8 | 0 |
| 276 | 43 | MacdCciStrategy | enricogolfieri/yuccatrader | user_data/strategies/MacdCciStrategy.py:13 | 6 | 2 |
| 277 | 43 | Gumbo1 | jilv220/freqtrade-stuff | gumbo1.py:27 | 4 | 3 |
| 278 | 43 | Obelisk_Ichimoku_ZEMA_v1 | ShahAnuj2610/my-freqtrade | user_data/strategies/Obelisk_Ichimoku_ZEMA_v1.py:35 | 4 | 3 |
| 279 | 43 | smart_money_strategy | clutch70/freqtrade_public | strats/smart_money_strategy.py:21 | 4 | 3 |
| 280 | 43 | MyStrategyNew | ntsd/freqtrade-configs | legacy/usdt/MyStrategyNew/MyStrategyNew.py:27 | 4 | 1 |
| 281 | 43 | MultiMa | serhankilicarslan/freqtrade-bot | user_data/strategies/MultiMa.py:18 | 4 | 1 |
| 282 | 43 | BinHV27 | serhankilicarslan/freqtrade-bot | user_data/strategies/berlinguyinca/BinHV27.py:19 | 0 | 4 |
| 283 | 42 | NostalgiaForInfinityV5MultiOffsetAndHO | Chae0220/txt_file | NostalgiaForInfinityV5MultiOffsetAndHO.py:48 | 195 | 5 |
| 284 | 42 | NFI5MOHO_WIP_1 | keithorange/HUGE_FreqTrade_Strategy_Collection | NFI5MOHO_WIP_1.py:48 | 195 | 5 |
| 285 | 42 | NFI5MOHO | keithorange/HUGE_FreqTrade_Strategy_Collection | NFI5MOHO.py:48 | 195 | 5 |
| 286 | 42 | MarketChyperHyperTestStrategy | LuaySakr/TradingBot_Freqtrade | user_data/strategies/marketciphertest.py:18 | 33 | 5 |
| 287 | 42 | MarketChyperHyperStrategy | LuaySakr/TradingBot_Freqtrade | user_data/strategies/marketcypher.py:18 | 33 | 5 |
| 288 | 42 | MarketChyperHyperStrategy | keithorange/HUGE_FreqTrade_Strategy_Collection | MarketChyperHyperStrategy.py:18 | 33 | 5 |
| 289 | 42 | FrayStratBTC | ASGDLO/freqtrade_stuff_strategies | FRAYSTRAT-BTCUSDT-1H.py:19 | 5 | 8 |
| 290 | 42 | ElliotV7 | keithorange/HUGE_FreqTrade_Strategy_Collection | ElliotV7.py:47 | 8 | 5 |
| 291 | 42 | PRICEFOLLOWING2 | keithorange/HUGE_FreqTrade_Strategy_Collection | PRICEFOLLOWING2.py:19 | 6 | 5 |
| 292 | 42 | Uptrend | jilv220/freqtrade-stuff | Uptrend.py:19 | 5 | 2 |
| 293 | 42 | Uptrend | ShahAnuj2610/my-freqtrade | user_data/strategies/Uptrend.py:19 | 5 | 2 |
| 294 | 42 | MostOfAll | cyberjunky/freqtrade-strategies | user_data/strategies/MostOfAll.py:56 | 5 | 2 |
| 295 | 42 | AdxSmas | enricogolfieri/yuccatrader | user_data/strategies/AdxSmas.py:12 | 5 | 2 |
| 296 | 42 | BBRSIoriginal | sittipol123/freqtrade_act_zone | strategies/BBRSIoriginal.py:11 | 0 | 2 |
| 297 | 42 | BBRSINaiveStrategy | sittipol123/freqtrade_act_zone | strategies/bbrsi_naive_strategy.py:15 | 0 | 2 |
| 298 | 42 | QuickBuyStrategy | sittipol123/freqtrade_act_zone | strategies/QuickBuyStrategy.py:15 | 0 | 2 |
| 299 | 42 | BBRSI | sittipol123/freqtrade_act_zone | strategies/bbrsi.py:11 | 0 | 2 |
| 300 | 42 | BBRSIOptimizedStrategy | sittipol123/freqtrade_act_zone | strategies/BBRSIOptimizedStrategy.py:16 | 0 | 2 |

## 七、C 档：有无法解析 import（共 269 条，前 200）

| # | 分 | 类名 | 仓库 | 文件:行 | 缺的模块 |
| ---: | ---: | --- | --- | --- | --- |
| 1 | 64 | Cenderawasih_2 | stash86/MultiMA_TSL | user_data/strategies/Cenderawasih/Cenderawasih_2.py:93 | finta |
| 2 | 63 | NostalgiaForInfinityX7 | wangc-joker/nfi-alpha-strategy | generated/parity_tmp/backtest-result-2026-04-25_09-45-21/backtest-result-2026-04-25_09-45-21_NostalgiaForInfinityX7.py:68 | rapidjson |
| 3 | 58 | MacheteV8bRallimod | nvmh0103/trading-bot | user_data/strategies/machete_v8.py:26 | cachetools, finta |
| 4 | 58 | CryptoFrog | froggleston/cryptofrog-strategies | CryptoFrog.py:20 | cachetools, finta, skopt |
| 5 | 58 | NostalgiaForInfinityX | justinbomber/freq_stgy | user_data/strategies/NostalgiaForInfinityX.py:116 | rapidjson |
| 6 | 58 | AlphaRegimeStrategy | wangc-joker/nfi-alpha-strategy | strategies/AlphaRegimeStrategy.py:21 | alpha_modules |
| 7 | 56 | Alvinchen_15m131_FreqAI | paskaa/freqtrade_freqai | user_data/strategies/Alvinchen_15m131_FreqAI.py:78 | free_onchain_data, free_sentiment_api, orderbook_analyzer |
| 8 | 54 | NostalgiaForInfinityX | IvanLetteri/AITA---Strategies | nfix/NostalgiaForInfinityX.py:112 | rapidjson |
| 9 | 54 | NostalgiaForInfinityNext | modidhaval112/freqtrade-bot-dry-run | ft_userdata/user_data/strategies/NostalgiaForInfinityNext.py:82 | rapidjson |
| 10 | 54 | NostalgiaForInfinityX | modidhaval112/freqtrade-bot-dry-run | ft_userdata/user_data/strategies/NostalgiaForInfinityX.py:104 | rapidjson |
| 11 | 54 | SmoothScalp | vrhom90/FTstrategy | smoothscalp.py:28 | hyperopt |
| 12 | 52 | NostalgiaForInfinityNext | liquidmind313/freqtrade_set | NFi-731-BUSD/NostalgiaForInfinityNext.py:73 | rapidjson |
| 13 | 52 | BB_RPB_TSL_SMA_Tranz | liquidmind313/freqtrade-algos | BB_RPB_TSL_SMA_Tranz_TB.py:433 | finta, rapidjson, skopt |
| 14 | 52 | BB_RPB_TSL_SMA_Tranz_TB_MOD | liquidmind313/freqtrade-algos | BB_RPB_TSL_SMA_Tranz.py:354 | rapidjson |
| 15 | 52 | ClucHAnix_BB_RPB_MOD | liquidmind313/freqtrade_set | BB_RPB_TSL/ClucHAnix_BB_RPB_MOD2.py:28 | skopt |
| 16 | 51 | ToTheMoon | TheoBrigitte/freqtrade | strategies/moon/ToTheMoon.py:8 | ephem |
| 17 | 49 | MacheteV8b | coin-trade/strat_DavF27 | MacheteV8b.py:41 | cachetools, finta, skopt |
| 18 | 49 | OsirisGenesisStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisGenesisStrategy.py:137 | user_data |
| 19 | 49 | FreqAIHybridStrategy | vaskosmihaylov/freqtrade-strategy-lab | FreqAIHybridStrategy.py/FreqAIHybridStrategy.py:46 | monitoring |
| 20 | 48 | Alvinchen_v34_20 | paskaa/freqtrade_freqai | user_data/strategies/Alvinchen_v34_20.py:73 | free_onchain_data, free_sentiment_api, orderbook_analyzer |
| 21 | 48 | ClucHAnix | liquidmind313/freqtrade_set | Clucha E01VE/ClucHAnix.py:21 | skopt |
| 22 | 48 | IStrategy | superduong/ALIN | freqtrade/strategy/interface.py:33 | arrow |
| 23 | 48 | IStrategy | fangkuai455645/freq_aws | freqtrade/strategy/interface.py:50 | pydantic |
| 24 | 48 | IStrategy | marcellinamichie291/trading_bot_server1 | freqtrade/strategy/interface.py:33 | arrow |
| 25 | 48 | IStrategy | superduong/duongbot003 | freqtrade/strategy/interface.py:33 | arrow |
| 26 | 47 | DefaultHyperOpt | derek-walter/GCT | freqtrade/optimize/default_hyperopt.py:14 | skopt |
| 27 | 46 | Strategy003 | DerSalvador/nateemma-strategies | archived/Strategy003.py:17 | user_data |
| 28 | 46 | NFIRefactorStrategy | wangc-joker/nfi-alpha-strategy | strategies/NFIRefactorStrategy.py:34 | NostalgiaForInfinityX7, nfi_refactor |
| 29 | 45 | Nostalgia | docugs/freqtrade_strat | Nostalgia.py:21 | rapidjson |
| 30 | 45 | CryptoFrogNFIHO1A | jorgerance/freqtrade_strategies | CryptoFrogNFIHO1A.py:21 | cachetools, finta, skopt |
| 31 | 45 | CryptoFrogNFI | jorgerance/freqtrade_strategies | CryptoFrogNFI.py:21 | cachetools, finta, skopt |
| 32 | 45 | CryptoFrogOffset | jorgerance/freqtrade_strategies | CryptoFrogOffset.py:21 | cachetools, finta, skopt |
| 33 | 45 | NostalgiaForInfinityNext_ChangeToTower_V5_2 | phuchust/freqtrade_strategy | NostalgiaForInfinityNext_ChangeToTower_V5_2.py:73 | rapidjson |
| 34 | 45 | NFI46Frog | jorgerance/freqtrade_strategies | NFI46Frog.py:48 | cachetools, finta, skopt |
| 35 | 45 | NFI46FrogZ | jorgerance/freqtrade_strategies | NFI46FrogZ.py:48 | cachetools, finta, skopt |
| 36 | 45 | NFI4Frog | jorgerance/freqtrade_strategies | NFI4Frog.py:48 | cachetools, finta, skopt |
| 37 | 45 | ClucHAnix_BB_RPB_MOD2_ROI | phuchust/freqtrade_strategy | ClucHAnix_BB_RPB_5M_MOD2_DYNAMIC_TB.py:35 | skopt |
| 38 | 45 | ClucHAnix_BB_RPB_MOD | phuchust/freqtrade_strategy | ClucHAnix_BB_RPB_MOD.py:28 | skopt |
| 39 | 45 | ClucHAnix_BB_RPB_MOD_CTT | phuchust/freqtrade_strategy | ClucHAnix_BB_RPB_MOD_CTT.py:35 | skopt |
| 40 | 45 | ClucHAnix_BB_RPB_MOD | ShahAnuj2610/my-freqtrade | user_data/strategies/ClucHAnix_BB_RPB.py:31 | skopt |
| 41 | 45 | ClucHAnix_BB_RPB | jilv220/freqtrade-stuff | ClucHAnix_BB_RPB.py:30 | py3cw, skopt |
| 42 | 45 | ClucHAnix_BB_RPB_HO2 | jilv220/freqtrade-stuff | ClucHAnix_BB_RPB_HO2.py:30 | py3cw, skopt |
| 43 | 45 | MacheteV8b | docugs/freqtrade_strat | user_data/strategies/MacheteV8b.py:28 | cachetools, finta, skopt |
| 44 | 45 | BB_RPB_3c | jilv220/freqtrade-stuff | BB_RPB_3c.py:56 | user_data |
| 45 | 45 | MacheteV8bRallimod2 | jilv220/freqtrade-stuff | MacheteV8bRallimod2.py:28 | cachetools, finta, skopt |
| 46 | 45 | MacheteV8bRallimod2 | ShahAnuj2610/my-freqtrade | user_data/strategies/MacheteV8bRallimod2.py:30 | cachetools, finta, skopt |
| 47 | 45 | CryptoFrogHO2 | jorgerance/freqtrade_strategies | CryptoFrogHO2.py:20 | cachetools, finta, skopt |
| 48 | 45 | CryptoFrogHO2A | jorgerance/freqtrade_strategies | CryptoFrogHO2A.py:20 | cachetools, finta, skopt |
| 49 | 45 | CryptoFrogHO3A1 | jorgerance/freqtrade_strategies | CryptoFrogHO3A1.py:20 | cachetools, finta, skopt |
| 50 | 45 | AresAIStrategy | cyberjunky/ares-trading-system | ares/strategies/AresAIStrategy.py:20 | ares |
| 51 | 45 | LightGBMStrategy | djienne/ML_Trading_Strategy_Crypto_BTC_LightGBM_Jansen | freqtrade_live/user_data/strategies/LightGBMStrategy.py:31 | src |
| 52 | 44 | ARIMA_MTF_CS | HANSAFUNC/freqtrade_strategies | strategies/ARIMA_MTF_CS.py:39 | pmdarima |
| 53 | 44 | OsirisStrategy | lythanh24/OSIRIS_TRADE | user_data/strategies/OsirisStrategy.py:72 | ai_brain |
| 54 | 42 | Solipsis5 | ChaseRun/trading-bot | user_data/strategies/Solipsis_v5.py:41 | arrow, custom_indicators |
| 55 | 42 | NostalgiaForInfinityX | DaxxTrias/NFI_FQ | user_data/strategies/NostalgiaForInfinityX.py:116 | rapidjson |
| 56 | 41 | ClucHAnix | jilv220/freqtrade-stuff | ClucHAnix.py:21 | skopt |
| 57 | 41 | ClucHAnix_5M_E0V1E | phuchust/freqtrade_strategy | ClucHAnix_5M_E0V1E_DYNAMIC_TB.py:29 | skopt |
| 58 | 41 | ClucHAnix | ShahAnuj2610/my-freqtrade | user_data/strategies/ClucHAnix2.py:24 | skopt |
| 59 | 41 | AIAgentTradingStrategy | cyberjunky/AI-Agent-Trading-System | strategies/AIAgentTradingStrategy_MultiTimeframe.py:39 | ai_agent, dotenv |
| 60 | 41 | ChanStructStrategy | beatyman/freqtradeX | user_data/strategies/ChanStructStrategy.py:118 | Common |
| 61 | 41 | _PureStrategyBase | toolazytoname/Sentinel | strategies/base.py:45 | strategies |
| 62 | 41 | IStrategy | ericchegncn/CK_Quant | freqtrade/strategy/interface.py:52 | pydantic |
| 63 | 40 | NostalgiaForInfinityX7 | Michalo303/TradeBot1 | user_data/strategies/NostalgiaForInfinityX7.py:68 | rapidjson |
| 64 | 40 | NostalgiaForInfinityX7 | wangc-joker/frq_ai | user_data/strategies/NostalgiaForInfinityX7.py:68 | rapidjson |
| 65 | 39 | AlexBattleTankKillerV40H | jaredrsommer/freqtradestrategies | AlexBattleTankKillerV4H.py:44 | hurst |
| 66 | 39 | MKR | jaredrsommer/freqtradestrategies | MKR (3).py:12 | tslearn |
| 67 | 39 | SurfMultiModel_v1_27 | gleim/cqf | E3-submission/E3-GLEIM-SUBMISSION/v1.27/strategy/SurfMultiModel_v1_27.py:70 | mutantdefi_utils |
| 68 | 39 | AstroQAV4 | jaredrsommer/freqtradestrategies | AstroQAV4.py:23 | ephem |
| 69 | 39 | QuatreMousquetaires | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/4Mousquetaires/user_data/strategies/QuatreMousquetaires.py:388 | tvDatafeed |
| 70 | 39 | InstitutionalDollarStrategy | ccaadaro/RL_Trading | InstitutionalDollarStrategy.py:1093 | pyarrow, utils, zmq |
| 71 | 38 | TSPredict | jaredrsommer/freqtradestrategies | TSPredict.py:85 | finta, utils |
| 72 | 38 | NFIX_BB_RPB | jilv220/BB_RPB_TSL | NFIX_BB_RPB.py:105 | rapidjson |
| 73 | 38 | NostalgiaForInfinityX | liquidmind313/freqtrade-algos | NFIXMod1.3_TraNz.py:106 | rapidjson |
| 74 | 38 | NFIX_BB_RPB | liquidmind313/freqtrade_set | BB_RPB_TSL/NFIX_BB_RPB.py:105 | rapidjson |
| 75 | 38 | NostalgiaForInfinityNext | DaxxTrias/NFI_FQ | user_data/strategies/Legacy/NostalgiaForInfinityNext.py:104 | rapidjson |
| 76 | 38 | NostalgiaForInfinityX | Thirdman333/ft_userdata | user_data/strategies/NostalgiaForInfinityX.py:109 | rapidjson |
| 77 | 38 | NostalgiaForInfinityNextGen | DaxxTrias/NFI_FQ | user_data/strategies/Legacy/NostalgiaForInfinityNextGen.py:102 | rapidjson |
| 78 | 38 | BTCGateMonitor | baxr6/BTCGate | user_data/strategies/BTCGateMonitor.py:76 | btcgate |
| 79 | 37 | NostalgiaForInfinityX4 | cyberjunky/freqtrade_strategy | strategies/NostalgiaForInfinityX4.py:67 | rapidjson |
| 80 | 37 | IStrategy | prynix/freqbot | freqtrade/strategy/interface.py:49 | arrow |
| 81 | 36 | tsp0chicken | jaredrsommer/freqtradestrategies | tsp0chickenV2.py:77 | finta, tqdm, utils |
| 82 | 35 | NFI731_BUSD | ASGDLO/freqtrade_stuff_strategies | NFI731_BUSD.py:73 | rapidjson |
| 83 | 35 | NFI731_BUSD | keithorange/HUGE_FreqTrade_Strategy_Collection | NFI731_BUSD.py:73 | rapidjson |
| 84 | 35 | NostalgiaForInfinityNext | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityNext.py:73 | rapidjson |
| 85 | 35 | NostalgiaForInfinityNext_ChangeToTower_V2 | Chae0220/txt_file | NostalgiaForInfinityNext_ChangeToTower_V2.py:135 | rapidjson |
| 86 | 35 | NFINextMultiOffsetAndHO2 | keithorange/HUGE_FreqTrade_Strategy_Collection | NFINextMultiOffsetAndHO2.py:67 | rapidjson |
| 87 | 35 | NFINextMultiOffsetAndHO | Chae0220/txt_file | NFINextMultiOffsetAndHO.py:66 | rapidjson |
| 88 | 35 | NostalgiaForInfinityV8_9_1 | Chae0220/txt_file | NostalgiaForInfinityV8_9_1.py:66 | rapidjson |
| 89 | 35 | Nostalgia | keithorange/HUGE_FreqTrade_Strategy_Collection | Nostalgia.py:21 | rapidjson |
| 90 | 35 | NostalgiaForInfinityNext | erdincyasar/freqtrade_kanaxe | nostaljiaforinfinitynext.py:65 | rapidjson |
| 91 | 35 | BB_RPB_TSL_SMA_Tranz | ASGDLO/freqtrade_stuff_strategies | BB_RPB_TSL_SMA_Tranz_1_5_2_MAIN (9).py:433 | finta, rapidjson, skopt |
| 92 | 35 | BB_RPB_TSL_SMA_Tranz | freqtreder/githiv | BB_RPB_TSL_SMA_Tranz_1_5_2_MAIN.py:433 | finta, rapidjson, skopt |
| 93 | 35 | BB_RPB_TSL_SMA_Tranz | jaredrsommer/freqtradestrategies | BB_RPB_TSL_SMA_Tranz_1.py:434 | finta, rapidjson, skopt |
| 94 | 35 | BB_RPB_TSL_SMA_Tranz | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_SMA_Tranz.py:433 | finta, rapidjson, skopt |
| 95 | 35 | NostalgiaForInfinityNext_ChangeToTower_V5_3 | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityNext_ChangeToTower_V5_3.py:73 | rapidjson |
| 96 | 35 | BB_RPB_TSL_SMA_Tranz_TB_MOD | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_SMA_Tranz_TB_MOD.py:354 | rapidjson |
| 97 | 35 | BB_RPB_TSL_SMA_Tranz_TB_1_1_1 | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_SMA_Tranz_TB_1_1_1.py:117 | rapidjson |
| 98 | 35 | BB_RPB_TSL_Tranz | keithorange/HUGE_FreqTrade_Strategy_Collection | BB_RPB_TSL_Tranz.py:116 | rapidjson |
| 99 | 35 | ClucHAnix_BB_RPB_MOD | ASGDLO/freqtrade_stuff_strategies | TrailingBuyStratClucBBRPBMODE.py:34 | skopt |
| 100 | 35 | ClucHAnix_BB_RPB_MOD_trailing_buy | ASGDLO/freqtrade_stuff_strategies | ClucHAnix_BB_RPB_MOD_trailing_buy.py:30 | skopt |
| 101 | 35 | ClucHAnix_BB_RPB_MOD_CTT | keithorange/HUGE_FreqTrade_Strategy_Collection | ClucHAnix_BB_RPB_MOD_CTT.py:32 | skopt |
| 102 | 35 | ClucHAnix_BB_RPB_MOD_E0V1E_ROI | keithorange/HUGE_FreqTrade_Strategy_Collection | ClucHAnix_BB_RPB_MOD_E0V1E_ROI.py:35 | skopt |
| 103 | 35 | ClucHAnix5m | keithorange/HUGE_FreqTrade_Strategy_Collection | ClucHAnix5m.py:34 | skopt |
| 104 | 35 | NostalgiaForInfinityXw | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityXw.py:198 | rapidjson |
| 105 | 35 | MacheteV8bRallimod | ASGDLO/freqtrade_stuff_strategies | MacheteV8bRallimod.py:28 | cachetools, finta, skopt |
| 106 | 35 | BB_RPB_3c | ASGDLO/freqtrade_stuff_strategies | BB_RPB_3c.py:56 | user_data |
| 107 | 35 | CryptoFrog | genhack/ft_my | ce.py:29 | cachetools, finta, skopt |
| 108 | 35 | ichiV1_Marius | keithorange/HUGE_FreqTrade_Strategy_Collection | ichiV1_Marius.py:88 | rapidjson, skopt |
| 109 | 35 | BatsContest | raphant/cnn_gaf | user_data/strategies/BATS_contest.py:28 | diskcache, lazyft |
| 110 | 35 | Dyna_opti | keithorange/HUGE_FreqTrade_Strategy_Collection | Dyna_opti.py:241 | arrow |
| 111 | 35 | CryptoFrog | erdincyasar/freqtrade_kanaxe | cfrog.py:20 | cachetools, finta, skopt |
| 112 | 35 | CryptoFrogHO2 | erdincyasar/freqtrade_kanaxe | stash/CryptoFrogHO2.py:20 | cachetools, finta, skopt |
| 113 | 35 | CryptoFrogHO3A5 | erdincyasar/freqtrade_kanaxe | stash/CryptoFrogHO3A5.py:20 | cachetools, finta, skopt |
| 114 | 35 | CryptoFrogZ | erdincyasar/freqtrade_kanaxe | stash/CryptoFrogZ.py:20 | cachetools, finta, skopt |
| 115 | 35 | NostalgiaForInfinityX | ShahAnuj2610/my-freqtrade-nfi-nextgen | user_data/strategies/NostalgiaForInfinityX.py:119 | rapidjson |
| 116 | 35 | DUOAI_Strategy | mfzhang/20250613_DUO-AI-TradingBot | strategies/DUOAI_Strategy.py:35 | core |
| 117 | 35 | HARMONIC | djienne/HARMONIC_Freqtrade | user_data/strategies/HARMONIC.py:53 | user_data |
| 118 | 34 | LongShortRangeTradingMachetesV1 | ASGDLO/freqtrade_stuff_strategies | LongShortRangeTradingMachetesV1-1.py:24 | cachetools |
| 119 | 34 | NowoIchimoku1hV2 | keithorange/HUGE_FreqTrade_Strategy_Collection | NowoIchimoku1hV2.py:62 | finta |
| 120 | 34 | NowoIchimoku5mV2 | keithorange/HUGE_FreqTrade_Strategy_Collection | NowoIchimoku5mV2.py:120 | finta |
| 121 | 34 | TM3MultiClass | vaskosmihaylov/freqtrade-strategy-lab | TM3MultiClass/TM3MultiClass.py:88 | lib, sdnotify |
| 122 | 34 | IStrategy | nishu88/freqtrade | freqtrade/strategy/interface.py:62 | arrow |
| 123 | 34 | IStrategy | derek-walter/GCT | freqtrade/strategy/interface.py:54 | arrow |
| 124 | 33 | NostalgiaForInfinityX7 | teguh11/botbot2 | user_data/strategies/NostalgiaForInfinityX7.py:69 | rapidjson |
| 125 | 33 | LLMFunctionStrategy | 6Kmfi6HP/ft-userdata-llm-share | user_data/strategies/LLMFunctionStrategy.py:47 | llm_modules |
| 126 | 32 | Solipsis5 | shocker1185/user_data | strategies/Solipsis_v5.py:41 | arrow |
| 127 | 32 | Solipsis5 | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/Solipsis5.py:44 | arrow, custom_indicators |
| 128 | 32 | Solipsis5 | aidinstinct/kthulutrade | user_data/strategies/Solipsis_v5.py:40 | arrow |
| 129 | 32 | Astro | jaredrsommer/freqtradestrategies | Astro.py:19 | ephem |
| 130 | 32 | Dyna_opti | ASGDLO/freqtrade_stuff_strategies | Dyna_opti.py:38 | arrow |
| 131 | 32 | ClucHAnix5m | ASGDLO/freqtrade_stuff_strategies | TrailingBuy_ClucHAnix_5m_E0V1E_by_TraNz.py:30 | skopt |
| 132 | 32 | ClucDCA | twinslabnet/stra | clucdca.py:20 | user_data |
| 133 | 32 | CME | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/CME/user_data/strategies/CME.py:41 | tvDatafeed, yfinance |
| 134 | 32 | BBRSIOPT | sittipol123/freqtrade_act_zone | hyperopts/bbrsi_opt.py:16 | skopt |
| 135 | 31 | NostalgiaForInfinityNext | phuchust/freqtrade_strategy | NostalgiaForInfinityNext_772SLMod.py:82 | rapidjson |
| 136 | 31 | NostalgiaForInfinityNextV7155 | ShahAnuj2610/my-freqtrade | user_data/strategies/nfiv7155.py:105 | rapidjson |
| 137 | 31 | NfiNextModded | ShahAnuj2610/my-freqtrade | user_data/strategies/NfiNextModded.py:105 | rapidjson |
| 138 | 31 | NostalgiaForInfinityNext | ShahAnuj2610/my-freqtrade-nfi-nextgen | user_data/strategies/NostalgiaForInfinityNext.py:105 | rapidjson |
| 139 | 31 | NostalgiaForInfinityNext | Mandark-droid/EverGetChandelierExit | legacy/NostalgiaForInfinityNext.py:107 | rapidjson |
| 140 | 31 | NostalgiaForInfinityX | JuanParker1/thetest.gq | NFI/NostalgiaForInfinityX.py:113 | rapidjson |
| 141 | 31 | NostalgiaForInfinityX | clutch70/freqtrade_public | strats/NostalgiaForInfinityX.py:113 | rapidjson |
| 142 | 31 | NostalgiaForInfinityX | jadirc/Freqtrade-NFI-Updater | user_data/strategies/NostalgiaForInfinityX.py:109 | rapidjson |
| 143 | 31 | NostalgiaForInfinity1207 | richardjozsa/ft_strategies | strategies/nost1207.py:106 | rapidjson |
| 144 | 31 | NostalgiaForInfinityNextGen | Mandark-droid/EverGetChandelierExit | legacy/NostalgiaForInfinityNextGen.py:106 | rapidjson |
| 145 | 31 | ClucHAnix | ASGDLO/freqtrade_stuff_strategies | ClucHAnix2.py:21 | skopt |
| 146 | 31 | FreqGymNormalized | raphant/cnn_gaf | user_data/strategies/FreqGym_normalized.py:34 | stable_baselines3 |
| 147 | 31 | FreqGym | raphant/cnn_gaf | user_data/strategies/FreqGym.py:14 | stable_baselines3 |
| 148 | 31 | FreqGymRScaler | raphant/cnn_gaf | user_data/strategies/FreqGym_rscaler.py:14 | stable_baselines3 |
| 149 | 31 | FreqGym_normalized | prmts23/deep-reinforcement-learning | user_data/strategies/FreqGym_normalized.py:13 | stable_baselines3 |
| 150 | 30 | PredictionStrategy | ch99q/freqtrade_dataset | user_data/strategies/strategy.py:29 | catboost |
| 151 | 30 | TwoCandleTheory | jaredrsommer/freqtradestrategies | TwoCandleTheory.py:18 | pykalman |
| 152 | 29 | GymStrategy | ritehgaire/Freqtrade--Strategies | GymStrategy.py:11 | stable_baselines3 |
| 153 | 28 | MiniLambo | keithorange/HUGE_FreqTrade_Strategy_Collection | MiniLambo.py:33 | skopt |
| 154 | 28 | NostalgiaForInfinityX | obseries/freqtrade-strategy-reinforcedquickie | NostalgiaForInfinityX.py:109 | rapidjson |
| 155 | 28 | BBRSIStochHyperStrategy | Skytraders/freqtrade-strategies | BBRSIStochHyperStrategy.py:16 | mergedeep, skopt |
| 156 | 28 | MultiModalStrategy | skeep83/autonomous-trading-system | src/core/multimodal_strategy.py:9 | redis |
| 157 | 27 | LightGBMStrategy | twdobson/trader | LightGBMStrategy.py:26 | user_data |
| 158 | 26 | HMMv3 | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/HMM_updated/user_data/strategies/HMMv3.py:109 | yfinance |
| 159 | 25 | KMM | jaredrsommer/freqtradestrategies | KMM.py:22 | openai |
| 160 | 25 | NostalgiaForInfinityX | Lord1Egypt/atum | strategy-library/python/freqtrade/Tsapu_T41-ML-brocolli/NostalgiaForInfinityX.py:114 | rapidjson |
| 161 | 25 | NFIX | Lord1Egypt/atum | strategy-library/python/freqtrade/kristenmo20_freqtrade-strategies/NFIX.py:114 | rapidjson |
| 162 | 25 | FreqTrade_Obelisk_Ichimoku_ZEMA_v1 | abhi1010/backtrader-strategies-compendium | strategies/Obelisk_Ichimoku_ZEMA_v1.py:159 | backtrader, utils |
| 163 | 25 | LeahAI | Lord1Egypt/atum | strategy-library/python/freqtrade/Bederf_leah-freqtrade-strategies/LeahAI.py:97 | binance_research_backtest_loader |
| 164 | 24 | NostalgiaForInfinityXw | ASGDLO/freqtrade_stuff_strategies | NostalgiaForInfinityXw (2).py:107 | rapidjson |
| 165 | 24 | BBRSIHyperStrategy | Skytraders/freqtrade-strategies | BBRSIHyperStrategy.py:16 | mergedeep, skopt |
| 166 | 24 | CombinedBinHAndClucHyperStrategy | Skytraders/freqtrade-strategies | CombinedBinHAndClucHyperStrategy.py:16 | mergedeep, skopt |
| 167 | 24 | CombinedBinHAndClucV5Hyperoptable | keithorange/HUGE_FreqTrade_Strategy_Collection | CombinedBinHAndClucV5Hyperoptable.py:39 | skopt |
| 168 | 24 | ichiv1 | wisarmy/exbot | exbot-py/strategies/ichiv1.py:15 | strategies |
| 169 | 24 | SagesFreqGym | raphant/cnn_gaf | user_data/strategies/my_gym.py:31 | stable_baselines3 |
| 170 | 24 | COPY_HL | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Experiences/COPY_HL/user_data/strategies/COPY_HL.py:537 | hyperliquid |
| 171 | 24 | donchian | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/Donchian/user_data/strategies/donchian.py:99 | yfinance |
| 172 | 22 | Lainx39 | xlciela/lain | lain39.py:18 | utils |
| 173 | 21 | NFIX_BB_RPB | marcosrioj/cryptosignal | user_data/strategies/NFIX_BB_RPB.py:105 | rapidjson |
| 174 | 21 | NostalgiaForInfinityNext | ASGDLO/freqtrade_stuff_strategies | NostalgiaForInfinityNext.py:105 | rapidjson |
| 175 | 21 | NFIX_BB_RPB | ASGDLO/freqtrade_stuff_strategies | NFIX_BB_RPB.py:105 | rapidjson |
| 176 | 21 | NostalgiaForInfinityV7_7_2 | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityV7_7_2.py:82 | rapidjson |
| 177 | 21 | NFIX_BB_RPB_c7c477d_20211030 | keithorange/HUGE_FreqTrade_Strategy_Collection | NFIX_BB_RPB_c7c477d_20211030.py:105 | rapidjson |
| 178 | 21 | NostalgiaForInfinityNext_maximizer | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityNext_maximizer.py:77 | rapidjson |
| 179 | 21 | NostalgiaForInfinityNext | marcosrioj/cryptosignal | user_data/strategies/NostalgiaForInfinityNext.py:107 | rapidjson |
| 180 | 21 | NostalgiaForInfinityNext | twinslabnet/stra | NostalgiaForInfinityNext.py:106 | rapidjson |
| 181 | 21 | NostalgiaForInfinityX | twinslabnet/stra | NostalgiaForInfinityX.py:105 | rapidjson |
| 182 | 21 | NostalgiaForInfinityX | ASGDLO/freqtrade_stuff_strategies | NostalgiaForInfinityX.py:104 | rapidjson |
| 183 | 21 | NostalgiaForInfinityNextGen_TSL | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityNextGen_TSL.py:105 | rapidjson |
| 184 | 21 | NostalgiaForInfinityNextGen | keithorange/HUGE_FreqTrade_Strategy_Collection | NostalgiaForInfinityNextGen.py:105 | rapidjson |
| 185 | 21 | NostalgiaForInfinityNextGen | marcosrioj/cryptosignal | user_data/strategies/NostalgiaForInfinityNextGen.py:106 | rapidjson |
| 186 | 21 | NostalgiaForInfinityNextGen | twinslabnet/stra | NostalgiaForInfinityNextGen.py:105 | rapidjson |
| 187 | 21 | SolipsisCon | ASGDLO/freqtrade_stuff_strategies | Solipsis-Con.py:78 | arrow, cachetools |
| 188 | 21 | ConductorStrategy | raphant/freqtrade-strategies | user_data/strategies/conductor/conductor.py:50 | rapidjson |
| 189 | 21 | ReinforcedQuickieHyperStrategy | Skytraders/freqtrade-strategies | ReinforcedQuickieHyperStrategy.py:17 | mergedeep, skopt |
| 190 | 21 | ChronosRLStrategy | adrmarabuco/projeto-deeplearning-2024.2 | lab/user_data/strategies/ChronosRLStrategy.py:25 | chronos |
| 191 | 21 | MyStrategy | ipqhjjybj/trade_strategy | tumbler/template/freqtrade_strategy.py:43 | tumbler |
| 192 | 21 | BtcRankFreqaiStrategy | stophobia/crypto-quant-lab | user_data/strategies/BtcRankFreqaiStrategy.py:43 | user_data |
| 193 | 20 | QuickieHyperStrategy | Skytraders/freqtrade-strategies | QuickieHyperStrategy.py:17 | skopt |
| 194 | 19 | BBandRsiHyperopt | michael-fourie/freqtrade_bot | BbAndRsi_USDT/BBandRsiHyperopt.py:20 | skopt |
| 195 | 19 | CombinedBinHAndClucOpt | michael-fourie/freqtrade_bot | CombinedBinHAndCluc_BTC/CombinedBinHAndClucOpt.py:30 | skopt |
| 196 | 19 | BBRSIOPT | fukit0/trade-bot-freqtrade | user_data/hyperopts/bbrsi_opt.py:16 | skopt |
| 197 | 18 | SuperHV27 | keithorange/HUGE_FreqTrade_Strategy_Collection | SuperHV27.py:18 | arrow, cachetools |
| 198 | 18 | MlCatboost | fridary/ethereum-ai-trading-bot | strategies/MlCatboost.py:31 | attributedict, strategies |
| 199 | 18 | DELTA_NEUTRAL | djienne/YOUTUBE_STRATEGIES_FREQTRADE | Strategies/DELTA_NEUTRAL/user_data/strategies/DELTA_NEUTRAL.py:268 | hyperliquid |
| 200 | 18 | VOLUME_FARMER | djienne/VOLUME_FARMER_HL | user_data/strategies/VOLUME_FARMER.py:125 | eth_account, hyperliquid |

## 八、怎么用这份清单

1. 先看第四、五节的 A 档，挑有回测记录且有参数的（分数 70 以上）。
2. 用 fetch_ready.sh 把仓拉到本地，只取那一行的文件。
3. 在自己的数据、自己的口径（固定仓位 + CLOSEONLY 回测）下重跑，不要相信别人 README 里的收益数字。
4. 把结果当成对照和零件来源，不是直接部署的候选。

## 九、局限

- 扫描时每仓最多取 80 条策略；对 9 个触顶的仓已完整重扫（最多一个从 80 补到 479），其余仓仍可能漏文件。
- 只扫了三层 fork 关系内的仓；star 关系不可得（GitHub 已隐藏）。
- 私有仓、已删除仓拿不到。
- 有 backtest-result 文件只说明文件存在，不代表结果可信。
- 评分只看结构，不代表策略有效。

