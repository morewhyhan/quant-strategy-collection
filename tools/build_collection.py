#!/usr/bin/env python3
"""Build the collection from cloned source repos + classified metadata.

Reads  ../github-quant-graph-official/data/final_entries.json  (one row per unique strategy)
       ~/gh-strategies/<owner>__<repo>/<path>                 (shallow clones, ext4)
Writes strategies/<Name>/<file>.py + meta.json, index.csv, README.md
"""
import ast, collections, csv, hashlib, json, os, re, shutil, subprocess

SRC = os.path.expanduser("~/gh-strategies")
META = "/mnt/c/Users/why/Desktop/ft_userdata/quant-research/research/github-quant-graph-official/data/final_entries.json"
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRAT = os.path.join(OUT, "strategies")
KEEP_EXT = {".py", ".json"}
MAX_SIBLING = 300 * 1024


def safe(name):
    s = re.sub(r"[^A-Za-z0-9_.\-]", "_", name)
    return s[:80] or "unnamed"


def repo_commit(d):
    try:
        return subprocess.check_output(["git", "-C", d, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return ""


def write_readme(rows, missing):
    by_grade = collections.Counter(r[2] for r in rows)
    by_repo = collections.Counter(r[6] for r in rows)
    top = by_repo.most_common(10)
    L = []
    L.append("# 量化策略全集 / Quant Strategy Collection")
    L.append("")
    L.append("从 GitHub 上公开的 freqtrade 策略仓里收集到的 **%d** 个策略实现，每个策略一个目录，代码未改一行。" % len(rows))
    L.append("")
    L.append("## 数据从哪来")
    L.append("")
    L.append("起点是 freqtrade/freqtrade 与 freqtrade/freqtrade-strategies 的 fork 关系图（三层），扫描 318,913 个非 fork 仓库；")
    L.append("用 AST 判定 IStrategy 子类 + populate_indicators + 入场/出场函数，再按文件 sha 去重（同一策略被多个仓搬运只留一份）。")
    L.append("完整方法见 quant-research 仓库的 research/github-quant-graph-official/strategies.md。")
    L.append("")
    L.append("## 目录结构")
    L.append("")
    L.append("    strategies/<ClassName>/")
    L.append("        <strategy>.py      # 原始文件，未改一行")
    L.append("        meta.json          # 来源 repo / commit / 原路径 / sha256 / 评分 / 参数数")
    L.append("        *.py, *.json       # 同目录下的辅助模块（保持相对 import 可用）")
    L.append("    index.csv              # 一行一个策略，脚本可读")
    L.append("    tools/build_collection.py  # 生成脚本")
    L.append("")
    L.append("目录名 = 策略类名；类名重复时追加 __<作者>。")
    L.append("")
    L.append("## 为什么这样放（看过几个大合集之后的结论）")
    L.append("")
    L.append("| 仓库 | 布局 | 规模 | 评价 |")
    L.append("| --- | --- | ---: | --- |")
    L.append("| davidzr/freqtrade-strategies | strategies/<Name>/<Name>.py | 466 | 一策略一目录，能放附属文件；本仓采用 |")
    L.append("| keithorange/HUGE_FreqTrade_Strategy_Collection | 根目录平铺 .py | 478 | 文件名冲突、放不了附属文件 |")
    L.append("| stash86/freqtrade-strategies | user_data/strategies/ | 66 | 只适合单仓，不适合上千来源 |")
    L.append("| 14790897/my-strategies | 按主题分组 | 8 | 分组靠人工，量大了分不动 |")
    L.append("")
    L.append("本仓取 davidzr 的一策略一目录，另加它没有的两样：meta.json（来源 + commit + sha256）与 index.csv（脚本可读），")
    L.append("这样既能保持原始文件不动、保住同目录辅助模块，又能反查每个文件的确切出处。")
    L.append("")
    L.append("## 质量分档（只看结构和依赖，不代表能赚钱）")
    L.append("")
    L.append("| 档 | 含义 | 数量 |")
    L.append("| --- | --- | ---: |")
    L.append("| A | 非旧 API、依赖全部可解析 | %d |" % by_grade.get("A", 0))
    L.append("| B | 旧 API（populate_buy_trend / populate_sell_trend），改名即可跑 | %d |" % by_grade.get("B", 0))
    L.append("| C | 有无法解析的 import（缺 talib / pandas_ta / 私有模块） | %d |" % by_grade.get("C", 0))
    L.append("")
    L.append("## 怎么用")
    L.append("")
    L.append("    # 单个策略")
    L.append("    cp -r strategies/<Name> ~/ft_userdata/user_data/strategies/")
    L.append("    # 全量加载测试（会报告哪些 import 失败）")
    L.append("    freqtrade list-strategies --strategy-path strategies")
    L.append("")
    L.append("## 来源分布（策略数最多的 10 个仓）")
    L.append("")
    L.append("| 仓库 | 策略数 |")
    L.append("| --- | ---: |")
    for fn, n in top:
        L.append("| [%s](https://github.com/%s) | %d |" % (fn, fn, n))
    L.append("")
    L.append("## 版权")
    L.append("")
    L.append("每个文件版权归原作者，许可证见来源仓库（meta.json 里有 URL 与 commit）。本仓库只做汇总与索引，未修改任何策略代码，详见 NOTICE.md。")
    L.append("")
    L.append("## 生成状态")
    L.append("")
    L.append("- 收录 %d 个策略；因源仓抓取失败未收录 %d 个。" % (len(rows), missing))
    L.append("- 每个策略的来源 commit 见 index.csv。")
    open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    entries = json.load(open(META))
    os.makedirs(STRAT, exist_ok=True)
    commits, rows, missing, used = {}, [], 0, set()
    for e in entries:
        fn = e["repo"]
        srcdir = os.path.join(SRC, fn.replace("/", "__"))
        src = os.path.join(srcdir, e["file"])
        if not os.path.isfile(src):
            missing += 1
            continue
        if fn not in commits:
            commits[fn] = repo_commit(srcdir)
        base = safe(e["cls"])
        name = base
        if name in used:
            name = base + "__" + safe(fn.split("/")[0])
        i = 2
        while name in used:
            name = base + "__" + safe(fn.split("/")[0]) + "_" + str(i)
            i += 1
        used.add(name)
        dst = os.path.join(STRAT, name)
        os.makedirs(dst, exist_ok=True)
        shutil.copy2(src, os.path.join(dst, os.path.basename(e["file"])))
        sibs = []
        try:
            tree = ast.parse(open(src, encoding="utf-8", errors="ignore").read())
            wanted = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for al in node.names:
                        wanted.add(al.name.split(".")[0])
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    wanted.add(node.module.split(".")[0])
                elif isinstance(node, ast.ImportFrom) and node.level:
                    for al in node.names:
                        wanted.add(al.name)
        except Exception:
            wanted = set()
        wanted.discard("")
        for mod in sorted(wanted):
            sib = os.path.join(os.path.dirname(src), mod + ".py")
            if os.path.isfile(sib) and os.path.getsize(sib) <= MAX_SIBLING:
                shutil.copy2(sib, os.path.join(dst, mod + ".py"))
                sibs.append(mod + ".py")
        stem = os.path.splitext(os.path.basename(e["file"]))[0]
        for extra in (stem + ".json", e["cls"] + ".json"):
            sib = os.path.join(os.path.dirname(src), extra)
            if os.path.isfile(sib) and os.path.getsize(sib) <= MAX_SIBLING:
                shutil.copy2(sib, os.path.join(dst, extra))
                sibs.append(extra)
        meta = {"name": e["cls"], "file": os.path.basename(e["file"]),
                "repo": fn, "url": "https://github.com/%s" % fn,
                "commit": commits[fn], "path": e["file"],
                "sha256": hashlib.sha256(open(src, "rb").read()).hexdigest(),
                "score": e.get("score"), "grade": e.get("grade"),
                "params": e.get("params"), "indicators": e.get("nind"),
                "legacy_api": bool(e.get("legacy")), "missing_imports": e.get("unres") or [],
                "copies_in_other_repos": e.get("variants", 0), "siblings": sibs}
        json.dump(meta, open(os.path.join(dst, "meta.json"), "w"), ensure_ascii=False, indent=1)
        rows.append([name, e["cls"], e.get("grade"), e.get("score"), e.get("params"), e.get("nind"), fn, e["file"], commits[fn][:12]])
    with open(os.path.join(OUT, "index.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dir", "class", "grade", "score", "params", "indicators", "repo", "path", "commit"])
        w.writerows(rows)
    write_readme(rows, missing)
    print("written", len(rows), "missing", missing, "repos", len(commits))


if __name__ == "__main__":
    main()
