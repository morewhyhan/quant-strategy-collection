# 量化策略全集 / Quant Strategy Collection

从 GitHub 上公开的 freqtrade 策略仓里收集到的 **1665** 个策略实现，每个策略一个目录，代码未改一行。

## 数据从哪来

起点是 freqtrade/freqtrade 与 freqtrade/freqtrade-strategies 的 fork 关系图（三层），扫描 318,913 个非 fork 仓库；
用 AST 判定 IStrategy 子类 + populate_indicators + 入场/出场函数，再按文件 sha 去重（同一策略被多个仓搬运只留一份）。
完整方法见 quant-research 仓库的 research/github-quant-graph-official/strategies.md。

## 目录结构

    strategies/<ClassName>/
        <strategy>.py      # 原始文件，未改一行
        meta.json          # 来源 repo / commit / 原路径 / sha256 / 评分 / 参数数
        *.py, *.json       # 同目录下的辅助模块（保持相对 import 可用）
    index.csv              # 一行一个策略，脚本可读
    tools/build_collection.py  # 生成脚本

目录名 = 策略类名；类名重复时追加 __<作者>。

## 为什么这样放（看过几个大合集之后的结论）

| 仓库 | 布局 | 规模 | 评价 |
| --- | --- | ---: | --- |
| davidzr/freqtrade-strategies | strategies/<Name>/<Name>.py | 466 | 一策略一目录，能放附属文件；本仓采用 |
| keithorange/HUGE_FreqTrade_Strategy_Collection | 根目录平铺 .py | 478 | 文件名冲突、放不了附属文件 |
| stash86/freqtrade-strategies | user_data/strategies/ | 66 | 只适合单仓，不适合上千来源 |
| 14790897/my-strategies | 按主题分组 | 8 | 分组靠人工，量大了分不动 |

本仓取 davidzr 的一策略一目录，另加它没有的两样：meta.json（来源 + commit + sha256）与 index.csv（脚本可读），
这样既能保持原始文件不动、保住同目录辅助模块，又能反查每个文件的确切出处。

## 质量分档（只看结构和依赖，不代表能赚钱）

| 档 | 含义 | 数量 |
| --- | --- | ---: |
| A | 非旧 API、依赖全部可解析 | 634 |
| B | 旧 API（populate_buy_trend / populate_sell_trend），改名即可跑 | 784 |
| C | 有无法解析的 import（缺 talib / pandas_ta / 私有模块） | 247 |

## 怎么用

    # 单个策略
    cp -r strategies/<Name> ~/ft_userdata/user_data/strategies/
    # 全量加载测试（会报告哪些 import 失败）
    freqtrade list-strategies --strategy-path strategies

## 来源分布（策略数最多的 10 个仓）

| 仓库 | 策略数 |
| --- | ---: |
| [keithorange/HUGE_FreqTrade_Strategy_Collection](https://github.com/keithorange/HUGE_FreqTrade_Strategy_Collection) | 278 |
| [jaredrsommer/freqtradestrategies](https://github.com/jaredrsommer/freqtradestrategies) | 76 |
| [erdincyasar/freqtrade_kanaxe](https://github.com/erdincyasar/freqtrade_kanaxe) | 71 |
| [Lord1Egypt/atum](https://github.com/Lord1Egypt/atum) | 63 |
| [ASGDLO/freqtrade_stuff_strategies](https://github.com/ASGDLO/freqtrade_stuff_strategies) | 61 |
| [IvanLetteri/AITA---Strategies](https://github.com/IvanLetteri/AITA---Strategies) | 56 |
| [ShahAnuj2610/my-freqtrade](https://github.com/ShahAnuj2610/my-freqtrade) | 36 |
| [lythanh24/OSIRIS_TRADE](https://github.com/lythanh24/OSIRIS_TRADE) | 34 |
| [serhankilicarslan/freqtrade-bot](https://github.com/serhankilicarslan/freqtrade-bot) | 34 |
| [docugs/freqtrade_strat](https://github.com/docugs/freqtrade_strat) | 32 |

## 版权

每个文件版权归原作者，许可证见来源仓库（meta.json 里有 URL 与 commit）。本仓库只做汇总与索引，未修改任何策略代码，详见 NOTICE.md。

## 生成状态

- 收录 1665 个策略；因源仓抓取失败未收录 148 个。
- 每个策略的来源 commit 见 index.csv。

## 这份合集怎么来的

- docs/INVENTORY.md —— 27.6 万个公开非 fork 仓里扫出的 1,813 个唯一策略实现（298 个仓），每个都带仓库、文件路径、参数数、指标数、缺哪些依赖。命令行用法见文末。
- tools/pipeline.py —— 扫描 + AST 判定的原始脚本（文件名发现、源码抽取、分类、参数与指标统计）。
- tools/build_md.py —— 从扫描结果生成 docs/INVENTORY.md。
- tools/entries.json —— 1,813 条记录，一行一个策略实现。
- tools/build_collection.py —— 从 entries.json + 各仓的浅克隆生成本仓的 strategies/ 目录。
