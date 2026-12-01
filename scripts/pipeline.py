"""
兩階段日更（v1.8.0）

第一階段「素材筆記」：新聞先由程式（topics.py）依關鍵詞分到細項，再把細項併成六個「筆記組」，
各交給一個 AI 挑重點、寫成固定格式的短筆記（依額度與能力分配）：
    大盤宏觀財報政策 → Gemini；AI 與半導體 → Groq；太空與下一代通訊 → Cloudflare（英文短筆記）
    資訊安全與數據中心基礎設施 → Gemini
    電力與電網 → Gemini；油氣 → Cloudflare（英文短筆記）；電信 → Groq
    某組 AI 失敗，改由另一家補做（Groq 組補 Gemini，Gemini 組補 Groq）。
第二階段「統稿」：把筆記交給提供商鏈寫成節目主體（不含開場／結尾；不設字數目標）。
build_daily 回傳 dict：body、groups、notes_text、notes_compact、groups_notes（保底稿）、notes_all（統計用）、writer。
環境變數 TWO_STAGE=0 可關閉。
"""
import logging, os, re, time

import analyzer as A
import topics as T
from prompts_en import NOTE_RULES, SYSTEM_COMPOSE

__version__ = "1.10.4"
log = logging.getLogger(__name__)

# feed＝每組最多送給 AI 幾則素材（依來源輪流取，關注公司優先）；pick＝AI 挑出幾則筆記
# D4b：改用 D3 的電信分類（tclass）分成五組，順序固定
GROUPS = [
    {"key": "networks", "name": "Network operations, radio access and core (RAN, 5G/6G, outages, deployments)",
     "classes": ["N1", "N2"], "short": "Networks and operators", "provider": "gemini",
     "pick": 5, "feed": 14, "max_out": 2200, "lang": "en"},
    {"key": "transport", "name": "Fiber, optical transport and satellite connectivity",
     "classes": ["N3", "N4"], "short": "Fiber, optical and satellite", "provider": "groq",
     "pick": 4, "feed": 12, "max_out": 1800, "lang": "en"},
    {"key": "spectrum", "name": "Spectrum, licensing and telecom regulation",
     "classes": ["N5"], "short": "Spectrum and regulation", "provider": "gemini",
     "pick": 3, "feed": 10, "max_out": 1400, "lang": "en"},
    {"key": "test", "name": "Test, measurement and network assurance",
     "classes": ["N6"], "short": "Test and measurement", "provider": "groq",
     "pick": 3, "feed": 10, "max_out": 1400, "lang": "en"},
    {"key": "companies", "name": "Telecom companies, earnings, deals and market news",
     "classes": ["F1"], "short": "Companies and markets", "provider": "gemini",
     "pick": 4, "feed": 12, "max_out": 1800, "lang": "en"},
]
MIN_GROUPS = 3
_GAP = {"groq": 20}            # 同一家連續呼叫之間至少間隔幾秒（Groq 免費層每分鐘 token 有限）
_last_call: dict[str, float] = {}

_GEN = {"stock", "stocks", "shares", "market", "markets", "says", "said", "amid", "after", "with", "from", "that", "this",
        "will", "over", "into", "more", "than", "about", "report", "reports", "today", "week", "first", "price", "prices",
        "rise", "rises", "fall", "falls", "drops", "gains", "could", "their", "ceo", "the", "and", "for", "its", "has", "are", "was", "new", "how", "why", "not", "what", "have", "been", "year", "wall", "street"}


def _sig(s: str) -> set[str]:
    """判斷『同一事件』用的有意義字詞（去掉所有格、常見泛用字）。"""
    s = re.sub(r"[’']s\b", "", s)
    ws = {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", s)}
    return {w[:-1] if len(w) > 4 and w.endswith("s") else w for w in ws} - _GEN


def _cap_events(rows: list, text_of, cap: int = 2) -> list:
    """同一事件（標題至少共有 2 個有意義字詞）最多保留 cap 則，依原順序。"""
    kept: list = []
    sigs: list[set[str]] = []
    for r in rows:
        sg = _sig(text_of(r))
        if sum(1 for k in sigs if len(sg & k) >= 2) >= cap:
            continue
        kept.append(r)
        sigs.append(sg)
    return kept


_JUNK = re.compile(r"stock (?:price|quote)|stock (?:out|under)performs|how much you would have made|"
                   r"(?:lowers|raises|cuts|boosts) .{0,40}target|\bprice target\b|key facts:", re.I)


def _cls(item: dict) -> str:
    """D4b：電信分類（N1–N6／F1／X）；標成 X 但有公司代碼的，歸到公司組（F1）。"""
    c = item.get("tclass") or "X"
    return "F1" if (c == "X" and item.get("tickers")) else c


def _is_junk(item: dict) -> bool:
    """股價行情、目標價調整、『Key facts』這類沒有內容的標題，不送給 AI。"""
    return bool(_JUNK.search(item.get("title") or ""))


def _group_block(items: list[dict], g: dict) -> tuple[str, int, list[dict]]:
    pool = [it for it in items if _cls(it) in g["classes"] and not _is_junk(it)]
    pool = _cap_events(sorted(pool, key=lambda x: not x.get("watch")), lambda it: it.get("title", ""))
    by_src: dict[str, list] = {}
    for it in sorted(pool, key=lambda x: not x.get("watch")):       # 關注公司優先
        by_src.setdefault(it.get("source", ""), []).append(it)
    chosen: list[dict] = []
    # 先保證每個分類至少有 2 則（例如測試新聞量很大時，不會把頻譜擠掉），不同來源優先
    for c in g["classes"]:
        seen_src: set[str] = set()
        for it in sorted([x for x in pool if _cls(x) == c], key=lambda x: not x.get("watch")):
            if len([k for k in chosen if _cls(k) == c]) >= 2:
                break
            if it["source"] not in seen_src and it not in chosen:
                chosen.append(it)
                seen_src.add(it["source"])
    for k in list(by_src):
        by_src[k] = [x for x in by_src[k] if x not in chosen]
    i = 0
    while len(chosen) < g["feed"] and any(len(v) > i for v in by_src.values()):   # 依來源輪流取，避免被單一來源佔滿
        for v in by_src.values():
            if len(v) > i and len(chosen) < g["feed"]:
                chosen.append(v[i])
        i += 1
    lines, cur = [], None
    for it in sorted(chosen, key=lambda x: x.get("source", "")):
        if it["source"] != cur:
            cur = it["source"]
            lines.append(f"\n【{cur}】")
        t, sm = A.ai_view(it)
        line = f"- [{T.T_NAMES.get(_cls(it), '')}] {t}"
        if it.get("tickers"):
            line += f" (tickers: {', '.join(it['tickers'])})"
        lines.append(line)
        if sm:
            lines.append(f"  {sm[:A.SUMMARY_CHARS]}")
    return "\n".join(lines), len(chosen), chosen


def _tok(s: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9\.\-]{2,}|\d[\d,\.]*", s)}


def _fix_source(row: dict, used: list[dict], default_class: str) -> dict:
    """AI 常把公司名填進來源欄；用事實與標題的字詞重疊，對回真正的來源媒體與分類。"""
    ft, best, bs = _tok(row["fact"]), None, 0
    for it in used:
        sc = len(ft & _tok(it["title"] + " " + (it.get("summary") or "")[:200]))
        if sc > bs:
            best, bs = it, sc
    names = {it["source"] for it in used}
    ok = row["source"] in names or any(row["source"].startswith(n) or n.startswith(row["source"]) for n in names)
    if not ok:
        row["source"] = best["source"] if best and bs else ""
    if best and bs:
        row["bucket"] = best.get("bucket") or "X"
        row["tclass"] = _cls(best)
        row["tickers"] = list(best.get("tickers") or [])
    else:
        row["bucket"] = "X"
        row["tclass"] = default_class
        row["tickers"] = []
    return row


def _parse_notes(text: str, pick: int, used: list[dict] | None = None, default_class: str = "N1") -> list[dict]:
    rows = []
    for line in text.splitlines():
        line = re.sub(r"^[\s\-\*•\d\.\)、]+", "", line.strip())
        parts = [p.strip() for p in re.split(r"[｜|]", line)]
        if len(parts) < 5 or len(parts[1]) < 8:
            continue
        m = re.search(r"[1-5]", parts[-1])
        none = lambda x: x.strip(" 。.").lower() in ("無", "无", "none", "n/a", "")
        if parts[3] and parts[1][:25] in parts[3]:      # 「影響」只是把事實再抄一次 → 視為沒有
            parts[3] = "無"
        if len(parts[1]) < 20 and not re.search(r"[A-Za-z0-9]", parts[1]):
            continue            # 只有幾個中文字、沒有任何名稱或數字（例如把主題標籤當成事實）→ 沒有依據，拒收
        row = {"source": parts[0][:40], "fact": parts[1],
               "background": "無" if none(parts[2]) else parts[2],
               "impact": "無" if none(parts[3]) else parts[3],
               "score": int(m.group()) if m else 3, "bucket": "X",
               "tclass": default_class, "tickers": []}
        rows.append(_fix_source(row, used or [], default_class))
    rows.sort(key=lambda r: -r["score"])
    rows = _cap_events(rows, lambda r: r["fact"])          # v1.10.1：同一事件最多 2 則筆記
    return rows[:pick]


def _call(provider: str, prompt: str, max_out: int) -> str:
    name, fn, env_key = A._REGISTRY[provider]
    if provider == "cloudflare":
        if not (os.environ.get("CLOUDFLARE_API_TOKEN") and os.environ.get("CLOUDFLARE_ACCOUNT_ID")):
            raise ValueError("Cloudflare 未設定")
    elif not os.environ.get(env_key):
        raise ValueError(f"{env_key} 未設定")
    gap = _GAP.get(provider, 0)
    wait = gap - (time.time() - _last_call.get(provider, 0))
    if wait > 0:
        log.info(f"   等 {wait:.0f} 秒再呼叫 {provider}（避免超過每分鐘額度）")
        time.sleep(wait)
    try:
        return fn(prompt, max_out)
    finally:
        _last_call[provider] = time.time()


def _notes_for_group(items: list[dict], g: dict, trace: list) -> tuple[list[dict], str, str]:
    """回傳 (筆記, 實際提供商, 模型名)。"""
    block, n, used = _group_block(items, g)
    if n == 0:
        log.warning(f"   [{g['name']}] 沒有素材，略過")
        trace.append({"group": g["name"], "provider": "-", "status": "無素材", "notes": []})
        return [], "", ""
    rules = NOTE_RULES.format(name=g["name"], pick=g["pick"])
    prompt = f"{rules}\n\nItems ({n} total):\n{block}"
    order = [g["provider"], "gemini" if g["provider"] != "gemini" else "groq"]
    want = min(max(2, g["pick"] // 2), max(1, n))       # 素材本來就少時，不為了湊數去請下一家
    best: list[dict] = []
    best_prov = best_model = ""
    for prov in order:
        t0 = time.time()
        try:
            log.info(f"   [{g['name']}] 交給 {prov}（素材 {n} 則，提示詞約 {len(prompt)} 字，輸出上限 {g['max_out']}）")
            text = _call(prov, prompt, g["max_out"])
            notes = _parse_notes(text, g["pick"], used, g["classes"][0])
            if not notes:
                raise RuntimeError("解析不到任何筆記")
            model = A.LAST_MODEL.get(prov, "")
            log.info(f"   ✓ [{g['name']}] {prov} 產出 {len(notes)} 則筆記（{time.time() - t0:.0f}s）")
            trace.append({"group": g["name"], "provider": prov, "model": model, "status": "成功",
                          "seconds": round(time.time() - t0), "notes": notes})
            if len(notes) > len(best):
                best, best_prov, best_model = notes, prov, model
            if len(best) >= want:
                return best, best_prov, best_model
            log.warning(f"   [{g['name']}] 只有 {len(best)} 則（想要至少 {want}），請下一家補做")
        except Exception as ex:
            log.warning(f"   ✗ [{g['name']}] {prov} 失敗：{str(ex)[:200]}")
            trace.append({"group": g["name"], "provider": prov, "status": f"失敗：{str(ex)[:120]}", "notes": []})
    return best, best_prov, best_model


IMPACT_MIN_SCORE = int(os.environ.get("IMPACT_MIN_SCORE", "") or 4)


def _shown(x: str) -> str:
    """內部「無」在英文筆記裡顯示成 none。"""
    return "none" if (x or "").strip(" 。.").lower() in ("無", "无", "none", "") else x


def _notes_text(groups_notes: list[tuple[str, list[dict]]], compact: bool = False) -> str:
    out = []
    for name, notes in groups_notes:
        out.append(f"\n【{name}】")
        for i, r in enumerate(notes, 1):
            src = f"[{r['source']}] " if r.get("source") else ""
            tk = r.get("tickers") or []
            if compact:      # 審稿用：去掉重要度與欄位前綴，省 token
                bits = [r["fact"]] + [x for x in (r["background"], r["impact"]) if x and x != "無"]
                line = f"N{r.get('id', i)}. {src}" + "; ".join(bits)
                if tk:
                    line += f"; tickers: {', '.join(tk)}"
                out.append(line)
                continue
            imp = r["impact"] if (r.get("score", 0) >= IMPACT_MIN_SCORE) else "無"   # v1.10.3：只有高重要度才講影響
            line = (f"N{r.get('id', i)}. {src}Fact: {r['fact']} | Background: {_shown(r['background'])} | "
                    f"Possible impact: {_shown(imp)} | Importance: {r['score']}")
            if tk:
                line += f" | Tickers: {', '.join(tk)}"
            out.append(line)
    return "\n".join(out)


def build_daily(items: list[dict], date: str, trace: list | None = None) -> dict:
    """回傳 dict：body, groups(署名用), notes_text, groups_notes(保底稿用), writer"""
    trace = trace if trace is not None else []
    got: list[tuple[str, list[dict]]] = []
    info: list[dict] = []
    safe_src: list[tuple[str, list[dict], str]] = []
    kept_sigs: list[set[str]] = []                # v1.10.4：跨主題去重（同一事件已在前面的主題講過，後面的主題就不再收）
    for g in GROUPS:
        notes, prov, model = _notes_for_group(items, g, trace)
        fresh = []
        for r in notes:
            sg = _sig(r["fact"])
            if any(len(sg & k) >= 3 for k in kept_sigs):
                log.info(f"   跨主題重複，略過（{g['short']}）：{r['fact'][:60]}")
                continue
            fresh.append(r)
        notes = fresh
        for r in notes:
            kept_sigs.append(_sig(r["fact"]))
        if notes:
            got.append((g["short"], notes))
            info.append({"name": g["short"], "provider": prov, "model": model, "planned": g["provider"]})
            safe_src.append((g["short"], notes, g["lang"]))
    if len(got) < MIN_GROUPS:
        raise RuntimeError(f"只有 {len(got)} 組筆記（至少需要 {MIN_GROUPS}），退回一次寫完的流程")

    nid = 0
    for gname, ns in got:                   # 全域編號 N1…Nk，統稿時用來標記、成稿後用來統計
        for r in ns:
            nid += 1
            r["id"] = nid
            r["group"] = gname
    ntext = _notes_text(got)
    prompt = SYSTEM_COMPOSE + "\n\nToday's editor notes (importance 5 is highest):\n" + ntext
    log.info(f"   統稿：{sum(len(n) for _, n in got)} 則筆記，提示詞約 {len(prompt)} 字")
    trace.append({"group": "統稿", "provider": "chain", "status": "進行中", "notes": [], "notes_text": ntext})
    try:
        body = A._run_chain(prompt)
        w = A.LAST_WINNER["provider"]
        trace[-1]["status"] = f"完成（{len(body)} 字，{w}）"
        writer = {"provider": w, "model": A.LAST_MODEL.get(w, "")}
    except Exception as ex:             # 統稿全部失敗：筆記仍保留，交給 episode 用保底稿
        log.warning(f"   統稿失敗：{str(ex)[:200]}")
        trace[-1]["status"] = "統稿失敗"
        body, writer = "", None
    return {"body": body, "groups": info, "notes_text": ntext, "notes_compact": _notes_text(got, compact=True),
            "groups_notes": safe_src, "fed_items": [it for g in GROUPS for it in _group_block(items, g)[2]], "notes_all": [r for _, ns in got for r in ns], "writer": writer}
