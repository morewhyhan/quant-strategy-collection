"""Build strategies.md + fetch_ready.sh from classified.jsonl (+topup)."""
import json, os, collections

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_MD = os.path.join(BASE, "strategies.md")
OUT_SH = os.path.join(BASE, "fetch_ready.sh")

def load(path):
    if not os.path.exists(path):
        return {}
    d = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("_key"):
                d[r["_key"]] = r
    return d

SAMP_PATH = None

def main():
    rows = load(os.path.join(BASE, "data", "classified.jsonl"))
    top = load(os.path.join(BASE, "data", "topup.jsonl"))
    merged = dict(rows)
    for k, v in top.items():
        if v.get("strats"):
            merged[k] = v
    entries = []
    for r in merged.values():
        st = r.get("strats") or []
        if not st:
            continue
        for s in st:
            e = dict(s)
            e["repo"] = r["_key"]
            e["stars"] = r.get("stars") or 0
            e["bt"] = bool(r.get("bt"))
            e["params_json"] = r.get("params_json") or 0
            e["readme_range"] = bool(r.get("readme_range"))
            e["readme_data"] = bool(r.get("readme_data"))
            import re as _r2
            if _r2.search(r"(^|/)(tests?|test_data|examples?|docs?)/", e["file"], _r2.I) or _r2.search(r"(sampl|dummy)", e["cls"], _r2.I) or _r2.search(r"(^|_)test(v|_|$)", e["cls"], _r2.I):
                continue
            entries.append(e)
    best = {}
    for e in entries:
        k = e["sha"]
        cur = best.get(k)
        if cur is None or (e["stars"], -len(e["file"])) > (cur["stars"], -len(cur["file"])):
            best[k] = e
    uniq = list(best.values())
    # collapse near-duplicates inside the same repo (V1/V1_1/... variants)
    import re as _re
    fam = {}
    for e in uniq:
        base = _re.sub(r"[_\-]?v?\d+(_\d+)*$", "", e["cls"].lower())
        key = (e["repo"], base)
        cur = fam.get(key)
        if cur is None:
            e["variants"] = 1
            fam[key] = e
        else:
            cur["variants"] = cur.get("variants", 1) + 1
    uniq = list(fam.values())
    for e in uniq:
        npar = min(e.get("params") or 0, 6)
        nind = min(e.get("nind") or 0, 6)
        rep = 0
        if e["bt"]: rep += 15
        if e["params_json"] > 0: rep += 10
        if e["readme_range"]: rep += 8
        if e["readme_data"]: rep += 4
        if not e["unres"]: rep += 8
        rep += min(npar, 5) * 1.6
        rep += min(nind, 5) * 1.4
        cla = 0
        cla += nind * 1.0
        cla += npar * 1.0
        if e.get("sl"): cla += 2
        if e.get("roi"): cla += 2
        if not e.get("legacy"): cla += 4
        res = 0
        if e["bt"]: res += 8
        if e["readme_range"]: res += 5
        if e["readme_data"]: res += 3
        res += min(nind, 4) * 1.0
        e["score"] = int(round(rep + cla + res))
        e["rep"], e["cla"], e["res"] = int(round(rep)), int(round(cla)), int(round(res))
        e["grade"] = "C" if e["unres"] else ("B" if e.get("legacy") else "A")
    uniq.sort(key=lambda e: (-e["score"], -((e.get("params") or 0) + (e.get("nind") or 0)), -e["stars"], e["repo"]))
    g = collections.Counter(e["grade"] for e in uniq)
    print("entries", len(entries), "unique", len(uniq), dict(g))
    L = []
    w = L.append
    w("# 从 GitHub 量化仓里抽出的策略清单")
    w("")
    w("生成时间：2026-12-06。数据来自对 318,913 个非 fork 仓库的扫描（起点：freqtrade/freqtrade 与 freqtrade/freqtrade-strategies 的 fork 关系图，三层）。")
    w("")
    w("## 一、总量")
    w("")
    w("| 项 | 数量 |")
    w("| --- | ---: |")
    w("| 扫描仓库 | 318,913 |")
    w("| 含策略的仓库 | %d |" % len({e["repo"] for e in uniq}))
    w("| 策略条目 | %d |" % len(entries))
    w("| 去重后唯一实现 | **%d** |" % len(uniq))
    w("| A 档（无旧 API、依赖可解析） | %d |" % g["A"])
    w("| B 档（旧 API，改名即可） | %d |" % g["B"])
    w("| C 档（有无法解析 import） | %d |" % g["C"])
    w("")
    w("## 二、口径说明（先读这一段）")
    w("")
    w("- **策略**：含 IStrategy 子类，且同时有 populate_indicators 与入场函数（populate_entry_trend 或旧版 populate_buy_trend）。三个都有才算，缺一个记为片段，不进主表。")
    w("- **去重**：按文件正文的 sha 指纹，同一条策略被搬进多个仓时只保留 star 最高的那一份。")
    w("- **A/B/C 档**：A = 没有无法解析的 import 且不是旧 API；B = 只有旧 API 问题（把 populate_buy_trend / populate_sell_trend 改成 populate_entry_trend / populate_exit_trend，逻辑不动即可跑）；C = 有无法解析 import，要先补依赖。")
    w("- **注意**：A 档只代表结构上能加载，不代表已经在你的数据上验证过。要确认赚钱必须自己回测。")
    w("")
    w("## 三、评分口径（总分 100）")
    w("")
    w("| 维度 | 分项 | 满分 |")
    w("| --- | --- | ---: |")
    w("| 可复现 60 | 有 backtest-result 15 / 参数 JSON 10 / README 区间 8 / README 数据来源 4 / 依赖全可解析 8 / 本条参数数 (<=5, x1.6) / 本条指标数 (<=5, x1.4) | 60 |")
    w("| 清晰 20 | 指标数 (<=6) + 参数数 (<=6) + 有止损 2 + 有 ROI 2 + 非旧 API 4 | 20 |")
    w("| 结果 20 | 有回测文件 8 / README 区间 5 / README 数据来源 3 / 指标数 (<=4) | 20 |")
    w("")
    w("## 四、主表（按总分排序，前 300 条）")
    w("")
    w("| # | 分 | 可复现 | 清晰 | 结果 | 档 | 类名 | 仓库 | 文件:行 | 参数 | 指标 | 缺什么 |")
    w("| ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | ---: | ---: | --- |")
    def missing(e):
        m = []
        if not e["bt"]: m.append("无回测记录")
        if e["grade"] == "B": m.append("旧API")
        if e["grade"] == "C": m.append("缺依赖")
        if not (e.get("params") or 0): m.append("参数写死")
        if not (e.get("nind") or 0): m.append("无指标")
        if not e["readme_range"]: m.append("README无区间")
        return "、".join(m)
    picked = []
    seen_repo = collections.Counter()
    for e in uniq:
        if seen_repo[e["repo"]] >= 6:
            continue
        seen_repo[e["repo"]] += 1
        picked.append(e)
        if len(picked) >= 300:
            break
    for i, e in enumerate(picked, 1):
        w("| %d | %d | %d | %d | %d | %s | %s | %s | %s:%d | %d | %d | %s |" % (
            i, e["score"], e["rep"], e["cla"], e["res"], e["grade"], e["cls"], e["repo"],
            e["file"], e.get("line", 0), e.get("params", 0), e.get("nind", 0), missing(e)))
    w("")
    w("## 五、其余 A 档（能直接加载，分数较低）")
    w("")
    w("| # | 分 | 类名 | 仓库 | 文件:行 | 参数 | 指标 |")
    w("| ---: | ---: | --- | --- | --- | ---: | ---: |")
    for i, e in enumerate([x for x in uniq if x["grade"] == "A"][300:], 301):
        w("| %d | %d | %s | %s | %s:%d | %d | %d |" % (i, e["score"], e["cls"], e["repo"], e["file"], e.get("line", 0), e.get("params", 0), e.get("nind", 0)))
    w("")
    w("## 六、B 档：旧 API，改名即可（共 %d 条，前 300）" % g["B"])
    w("")
    w("| # | 分 | 类名 | 仓库 | 文件:行 | 参数 | 指标 |")
    w("| ---: | ---: | --- | --- | --- | ---: | ---: |")
    for i, e in enumerate([x for x in uniq if x["grade"] == "B"][:300], 1):
        w("| %d | %d | %s | %s | %s:%d | %d | %d |" % (i, e["score"], e["cls"], e["repo"], e["file"], e.get("line", 0), e.get("params", 0), e.get("nind", 0)))
    w("")
    w("## 七、C 档：有无法解析 import（共 %d 条，前 200）" % g["C"])
    w("")
    w("| # | 分 | 类名 | 仓库 | 文件:行 | 缺的模块 |")
    w("| ---: | ---: | --- | --- | --- | --- |")
    for i, e in enumerate([x for x in uniq if x["grade"] == "C"][:200], 1):
        w("| %d | %d | %s | %s | %s:%d | %s |" % (i, e["score"], e["cls"], e["repo"], e["file"], e.get("line", 0), ", ".join(e["unres"][:4])))
    w("")
    w("## 八、怎么用这份清单")
    w("")
    w("1. 先看第四、五节的 A 档，挑有回测记录且有参数的（分数 70 以上）。")
    w("2. 用 fetch_ready.sh 把仓拉到本地，只取那一行的文件。")
    w("3. 在自己的数据、自己的口径（固定仓位 + CLOSEONLY 回测）下重跑，不要相信别人 README 里的收益数字。")
    w("4. 把结果当成对照和零件来源，不是直接部署的候选。")
    w("")
    w("## 九、局限")
    w("")
    w("- 扫描时每仓最多取 80 条策略；对 9 个触顶的仓已完整重扫（最多一个从 80 补到 479），其余仓仍可能漏文件。")
    w("- 只扫了三层 fork 关系内的仓；star 关系不可得（GitHub 已隐藏）。")
    w("- 私有仓、已删除仓拿不到。")
    w("- 有 backtest-result 文件只说明文件存在，不代表结果可信。")
    w("- 评分只看结构，不代表策略有效。")
    w("")
    open(OUT_MD, "w", encoding="utf-8").write("\n".join(L) + "\n")
    import json as _json
    _dump = []
    for e in uniq:
        _dump.append({k: e.get(k) for k in ("cls","repo","file","sha","score","rep","cla","res","grade","params","nind","legacy","unres","variants","stars","layer")})
    open(os.path.join(BASE, "data", "final_entries.json"), "w", encoding="utf-8").write(_json.dumps(_dump, ensure_ascii=False))
    repos = sorted({e["repo"] for e in uniq})
    by_repo = {}
    for e in uniq:
        by_repo.setdefault(e["repo"], []).append(e)
    sh = ["#!/bin/bash", "# clone every repo in strategies.md (shallow) and copy the listed strategy files", "set -u",
          'DEST="$1"', 'if [ -z "$DEST" ]; then DEST=./strategies_src; fi', 'mkdir -p "$DEST"', 'cd "$DEST" || exit 1',
          'PICKED="$DEST/_picked"; mkdir -p "$PICKED"']
    for fn in repos:
        d = fn.replace("/", "__")
        sh.append('[ -d "%s" ] || git clone --depth 1 "https://github.com/%s.git" "%s" || echo "FAILED %s"' % (d, fn, d, fn))
        for e in by_repo[fn]:
            sh.append('cp "%s/%s" "$PICKED/%s__%s" 2>/dev/null || true' % (d, e["file"], d, e["file"].replace("/", "__")))
    sh.append('echo "picked files: $PICKED"')
    open(OUT_SH, "w", encoding="utf-8").write("\n".join(sh) + "\n")
    print("repos in list:", len(repos))

if __name__ == "__main__":
    main()
