import ast, hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/ghs"
OUT = os.path.join(BASE, "data", "classified.jsonl")
LOG = os.path.join(BASE, "data", "pipeline.log")
TOK = open(os.path.expanduser("~/.gh_token")).read().strip()
def api_json(path, tries=4):
    import urllib.request, urllib.error
    for i in range(tries):
        try:
            req = urllib.request.Request("https://api.github.com" + path,
                headers={"Authorization": "token " + TOK, "User-Agent": "dsh-pipeline"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                time.sleep(60 * (i + 1)); continue
            if e.code == 404:
                return None
        except Exception:
            time.sleep(5)
    return None

def raw_get(fn, br, path, tries=2):
    import urllib.request
    for i in range(tries):
        try:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (fn, br, path)
            req = urllib.request.Request(url, headers={"User-Agent": "dsh-pipeline"})
            return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(3)
    return None

def tar_fetch(fn, dest):
    """Download repo tarball via codeload and extract .py files only."""
    import urllib.request, tarfile, io
    url = "https://codeload.github.com/%s/tar.gz/HEAD" % fn
    for i in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dsh-pipeline"})
            data = urllib.request.urlopen(req, timeout=90).read()
            break
        except Exception:
            data = None
            time.sleep(3)
    if not data:
        return None
    names, py = [], []
    try:
        tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    except Exception:
        return None
    os.makedirs(dest, exist_ok=True)
    count = 0
    for m in tf.getmembers():
        if not m.isfile():
            continue
        rel = m.name.split("/", 1)[-1] if "/" in m.name else m.name
        names.append(rel)
        if not rel.lower().endswith(".py") or m.size > 3000000:
            continue
        if count >= 60:
            continue
        try:
            fh = tf.extractfile(m)
            if fh is None:
                continue
            out = os.path.join(dest, rel)
            if not os.path.abspath(out).startswith(os.path.abspath(dest)):
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as w:
                w.write(fh.read())
            count += 1
        except Exception:
            pass
    return names

STDLIB = set(sys.stdlib_module_names)
KNOWN = set("freqtrade ccxt pandas numpy talib ta technical qtpylib scipy sklearn matplotlib plotly requests aiohttp jsonschema sqlalchemy ft_pandas_ta pandas_ta tensorflow torch xgboost lightgbm statsmodels seaborn telegram fastapi flask django yaml dateutil pytz joblib numba pywt hmmlearn cvxpy arch openpyxl pytest requests_cache".split())
OHLCV = {"df","dataframe","data","ohlcv","candles","prices","series","close","high","low","open","volume","candle","bars","source","price","ds","mkt","market"}
SAMPLE = {"samplestrategy","teststrategy","dummystrategy","exampletrendstrategy","examplestrategy"}
IND = re.compile(r"(rsi|ema|sma|wma|hma|dema|tema|macd|atr|cci|mfi|obv|adx|stoch|boll|bb_|supertrend|cti|roc|willr|keltner|donchian|vwap|ichimoku|psar|aroon|ultosc|tsi|ppo|cmf|eom|fisher|kama|trix|uo_|chaikin)", re.I)

def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def sh(args, timeout=240):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

def imports_of(t):
    out = set()
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            for a in n.names: out.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom):
            if n.level: continue
            if n.module: out.add(n.module.split(".")[0])
    return out

def factor_score(t):
    funcs = [n for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if len(funcs) < 5: return 0
    good = 0
    for f in funcs:
        args = [a.arg.lower() for a in f.args.args]
        takes = any(a in OHLCV or a.startswith("df") or a in ("o","h","l","c","v") for a in args)
        ret = any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(f))
        if takes and ret: good += 1
    if good < 5: return 0
    if imports_of(t) & {"ccxt", "freqtrade"}: return 0
    return good

def is_fixture(rel, cls):
    low = rel.lower()
    if any(s in low for s in ("/test/","/tests/","test_data","/examples/","/example/","/docs/","/doc/")): return True
    return cls.lower() in SAMPLE

def analyse(src, rel, local, seen_shas, out):
    try: t = ast.parse(src)
    except SyntaxError:
        out["syntax"] += 1; return
    except Exception:
        return
    sha = hashlib.sha1(re.sub(r"\s+", " ", src).encode("utf-8", "ignore")).hexdigest()[:16]
    if sha in seen_shas: return
    seen_shas.add(sha)
    nparam = sum(1 for n in ast.walk(t) if isinstance(n, ast.Call) and (getattr(n.func, "id", "") or getattr(n.func, "attr", "")).endswith("Parameter"))
    un = sorted(m for m in imports_of(t) if m not in STDLIB and m not in KNOWN and m not in local)
    inds = sorted({m.group(1).lower() for n in ast.walk(t) if isinstance(n, ast.Call) for m in [IND.search(getattr(n.func, "attr", "") or getattr(n.func, "id", "") or "")] if m})
    for n in t.body:
        if not isinstance(n, ast.ClassDef): continue
        bases = [getattr(b, "id", None) or getattr(b, "attr", None) or "?" for b in n.bases]
        meths = {m.name for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        base = any(b in ("IStrategy","Strategy","IStrategyBase") for b in bases)
        hi = "populate_indicators" in meths
        he = ("populate_entry_trend" in meths) or ("populate_buy_trend" in meths)
        hx = ("populate_exit_trend" in meths) or ("custom_exit" in meths) or ("populate_sell_trend" in meths)
        if not (base or (he and hi)): continue
        row = {"file": rel, "cls": n.name, "line": n.lineno, "params": nparam,
               "inds": inds[:12], "nind": len(inds), "unres": un[:5],
               "sl": ("stoploss" in src) or ("custom_stoploss" in meths),
               "roi": "minimal_roi" in src,
               "legacy": ("populate_buy_trend" in meths) and ("populate_entry_trend" not in meths),
               "sha": sha}
        if is_fixture(rel, n.name):
            out["samples"].append(row); continue
        if he and hi and hx:
            row["frag"] = []
            out["strats"].append(row)
        else:
            row["frag"] = [x for x, ok in (("ind", hi), ("entry", he), ("exit", hx)) if not ok]
            out["frags"].append(row)
    if not out["strats"] and not out["frags"]:
        f = factor_score(t)
        if f: out["facts"].append({"file": rel, "nfunc": f})

def one(rec):
    fn, stars, layer, size = rec
    d = os.path.join(WORK, hashlib.md5(fn.encode()).hexdigest()[:12])
    res = {"_key": fn, "stars": stars, "layer": layer, "size": size, "npy": 0,
           "strats": [], "frags": [], "samples": [], "facts": [], "bt": [], "params_json": 0,
           "readme": "", "err": "", "ts": int(time.time())}
    try:
        big_repo = size > 40 * 1024
        if big_repo:
            meta = api_json("/repos/" + fn) or {}
            br = meta.get("default_branch") or "main"
            tree = api_json("/repos/%s/git/trees/%s?recursive=1" % (fn, br)) or {}
            nodes = [n for n in tree.get("tree", []) if n.get("path", "").endswith(".py")]
            res["files"] = len(tree.get("tree", []))
            res["npy"] = len(nodes)
            res["big"] = True
            res["bt"] = [n["path"] for n in tree.get("tree", []) if re.search(r"backtest-result.*\.(json|zip|html)$", n["path"])][:8]
            res["readme"] = next((n["path"] for n in tree.get("tree", []) if re.match(r"(README|readme)(\.md|\\.rst|\\.txt)?$", n["path"])), "")
            if not nodes:
                return res
            nodes.sort(key=lambda n: (0 if re.search(r"strateg|signal|bot|trade|factor|alpha", n["path"], re.I) else 1, n.get("size", 0)))
            pick = [n for n in nodes if n.get("size", 0) < 1000000][:25]
            local = {os.path.basename(n["path"])[:-3] for n in nodes}
            seen = set()
            out = {"strats": [], "frags": [], "samples": [], "facts": [], "syntax": 0}
            for n in pick:
                src = raw_get(fn, br, n["path"])
                if not src: continue
                analyse(src, n["path"], local, seen, out)
            res["strats"] = out["strats"][:80]; res["frags"] = out["frags"][:80]
            res["samples"] = out["samples"][:20]; res["facts"] = out["facts"][:20]
            res["syntax"] = out["syntax"]
            res["nstrat"] = len(out["strats"]); res["nfrag"] = len(out["frags"]); res["nfact"] = len(out["facts"])
            if res["readme"]:
                rr = raw_get(fn, br, res["readme"]) or ""
                res["readme_len"] = len(rr[:4000])
                res["readme_range"] = bool(re.search(r"20\d\d-\d\d(-\d\d)?", rr))
                res["readme_data"] = bool(re.search(r"(binance|okx|bybit|data source|数据来源)", rr, re.I))
            return res
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(WORK, exist_ok=True)
        t0 = time.time()
        url = "https://x-access-token:%s@github.com/%s.git" % (TOK, fn)
        r = sh(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", url, d], timeout=45)
        if r.returncode != 0:
            shutil.rmtree(d, ignore_errors=True)
            names = tar_fetch(fn, d)
            if names is not None:
                res["via"] = "tar"
                res["files"] = len(names)
                res["bt"] = [n for n in names if re.search(r"backtest-result.*\.(json|zip|html)$", n)][:8]
                res["params_json"] = sum(1 for n in names if n.lower().endswith(".json") and "config" not in n.lower())
                res["readme"] = next((n for n in names if re.match(r"(?i)readme(\.md|\.rst|\.txt)?$", n.split("/")[-1])), "")
                pys = [n for n in names if n.lower().endswith(".py")]
                res["npy"] = len(pys)
                if pys:
                    local = {os.path.basename(p)[:-3] for p in pys}
                    seen = set()
                    out = {"strats": [], "frags": [], "samples": [], "facts": [], "syntax": 0}
                    for rel in pys[:60]:
                        fp = os.path.join(d, rel)
                        try:
                            src = open(fp, encoding="utf-8", errors="ignore").read()
                        except Exception:
                            continue
                        analyse(src, rel, local, seen, out)
                    res["strats"] = out["strats"][:80]; res["frags"] = out["frags"][:80]
                    res["samples"] = out["samples"][:20]; res["facts"] = out["facts"][:20]
                    res["syntax"] = out["syntax"]
                    res["nstrat"] = len(out["strats"]); res["nfrag"] = len(out["frags"]); res["nfact"] = len(out["facts"])
                if res["readme"]:
                    try:
                        rr = open(os.path.join(d, res["readme"]), encoding="utf-8", errors="ignore").read()[:4000]
                        res["readme_len"] = len(rr)
                        res["readme_range"] = bool(re.search(r"20\d\d-\d\d(-\d\d)?", rr))
                        res["readme_data"] = bool(re.search(r"(binance|okx|bybit|data source|数据来源)", rr, re.I))
                    except Exception:
                        pass
                shutil.rmtree(d, ignore_errors=True)
                return res
            r = sh(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", url, d], timeout=45)
        if r.returncode != 0:
            res["err"] = ("clone: " + (r.stderr or "").strip().splitlines()[-1][:120]) if r.stderr else "clone failed"
            return res
        ls = sh(["git", "-C", d, "ls-tree", "-r", "--name-only", "HEAD"], timeout=180)
        names = ls.stdout.splitlines() if ls.returncode == 0 else []
        res["files"] = len(names)
        res["bt"] = [n for n in names if re.search(r"backtest-result.*\.(json|zip|pkl|html)$", n)][:8]
        res["params_json"] = sum(1 for n in names if re.search(r"\.json$", n) and re.search(r"(strateg|param|cfg|config)", n, re.I))
        res["readme"] = next((n for n in names if re.match(r"(README|readme)(\.md|\.rst|\.txt)?$", n)), "")
        py = [n for n in names if n.endswith(".py")]
        res["npy"] = len(py)
        if not py:
            return res
        sh(["git", "-C", d, "sparse-checkout", "set", "--no-cone", "*.py"], timeout=120)
        sh(["git", "-C", d, "checkout", "-q"], timeout=300)
        local = {os.path.basename(p)[:-3] for p in py}
        seen = set()
        out = {"strats": [], "frags": [], "samples": [], "facts": [], "syntax": 0}
        for rel in py:
            p = os.path.join(d, rel)
            if not os.path.exists(p): continue
            try: src = open(p, encoding="utf-8", errors="ignore").read()
            except Exception: continue
            analyse(src, rel, local, seen, out)
        res["strats"] = out["strats"][:80]
        res["frags"] = out["frags"][:80]
        res["samples"] = out["samples"][:20]
        res["facts"] = out["facts"][:20]
        res["syntax"] = out["syntax"]
        res["nstrat"] = len(out["strats"]); res["nfrag"] = len(out["frags"]); res["nfact"] = len(out["facts"])
        res["ms"] = int((time.time() - t0) * 1000)
        if res["readme"]:
            rr = sh(["git", "-C", d, "show", "HEAD:%s" % res["readme"]], timeout=60)
            if rr.returncode == 0:
                txt = rr.stdout[:4000]
                res["readme_len"] = len(txt)
                res["readme_range"] = bool(re.search(r"20\d\d-\d\d(-\d\d)?", txt))
                res["readme_data"] = bool(re.search(r"(binance|okx|bybit|kucoin|data\.binance|data source|数据集|数据来源)", txt, re.I))
        return res
    except subprocess.TimeoutExpired:
        res["err"] = "timeout"
        return res
    except Exception as e:
        res["err"] = type(e).__name__ + ":" + str(e)[:80]
        return res
    finally:
        shutil.rmtree(d, ignore_errors=True)

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    recs = []
    with open(os.path.join(BASE, "data", "all_repos.txt"), encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 4: continue
            recs.append((p[0], int(p[1]), int(p[2]), int(p[3])))
    if limit: recs = recs[:limit]
    done = set()
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            for line in f:
                try: done.add(json.loads(line)["_key"])
                except Exception: pass
    todo = [r for r in recs if r[0] not in done]
    prio_path = os.path.join(BASE, "data", "priority.txt")
    if os.path.exists(prio_path):
        order = {}
        with open(prio_path, encoding="utf-8") as pf:
            for i, line in enumerate(pf):
                order[line.strip()] = i
        todo.sort(key=lambda r: (0 if r[0] in order else 1, r[3]))
    log("total %d done %d todo %d" % (len(recs), len(done), len(todo)))
    t0 = time.time(); n = 0; npy = 0; nstrat = 0; nerr = 0
    with open(OUT, "a", encoding="utf-8") as f, ThreadPoolExecutor(max_workers=80) as ex:
        futs = [ex.submit(one, r) for r in todo]
        for fut in as_completed(futs):
            res = fut.result()
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
            f.flush()
            n += 1
            if res.get("npy"): npy += 1
            nstrat += len(res.get("strats") or [])
            if res.get("err"): nerr += 1
            if n % 200 == 0:
                el = time.time() - t0
                rate = n / el
                eta = (len(todo) - n) / rate / 3600
                log("done %d/%d py=%d strat=%d err=%d rate=%.1f/s eta=%.1fh" % (n, len(todo), npy, nstrat, nerr, rate, eta))
    log("FINISHED %d repos, %d with py, %d strategies, %d err, %.1f min" % (n, npy, nstrat, nerr, (time.time()-t0)/60))

if __name__ == "__main__":
    main()
