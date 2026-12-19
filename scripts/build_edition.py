"""Claude が書いた下書き(/tmp/draft.json)から号を組み立てる(ITトレンド版)。
計算で決まること(点数の合計・重要度・必読の選定・日付・id・index の更新・古い号の削除)はここで行う。
Claude が判断するのは、記事の選択・要約・分野・「仕事への影響」の点数・同じ話題を報じた他媒体(also)・SEとしての視点・全体像・キーワードだけ。

使い方: python3 scripts/build_edition.py /tmp/draft.json
  必読に選ばれた記事に se または detail がないときは、その記事を表示して終了コード2で止まる → 書き足して再実行。
  (detail.read が "none" のものは止めない)
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
DATA = Path(__file__).resolve().parent.parent / "data"
INTERESTS = {"ai", "cloud", "biz"}       # 読者の関心分野
KEEP = 60                                 # 残す号の数
MUST_MIN, MUST_MAX, PER_FIELD, MAX_TECH = 3, 5, 2, 1


def load(p, d):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return d


def score_of(it, recent_kw):
    impact = max(0, min(40, int(it.get("impact", 0))))
    n_also = len(it.get("also", []))
    multi = 25 if n_also >= 2 else 12 if n_also == 1 else 0
    h = int(it.get("hatena") or (it.get("buzz") or {}).get("hatena") or 0)
    buzz = 20 if h >= 300 else 12 if h >= 100 else 6 if h >= 50 else 0
    if not buzz and it.get("kind") == "tech" and it.get("source") in ("Qiita", "Zenn"):
        buzz = 6  # 人気記事・トレンドのフィードに載っていること自体を反響とみなす
    ongoing = 10 if {k.lower() for k in it.get("keywords", [])} & recent_kw else 0
    interest = 5 if set(it.get("fields", [])) & INTERESTS else 0
    parts = {"impact": impact, "multi": multi, "buzz": buzz, "ongoing": ongoing, "interest": interest}
    return sum(parts.values()), parts


def level(s):
    return 5 if s >= 80 else 4 if s >= 60 else 3 if s >= 40 else 2 if s >= 20 else 1


def main():
    draft = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    now = datetime.now(JST)
    today = now.strftime("%Y-%m-%d")
    idx = load(DATA / "index.json", {"editions": []})
    eds = [e for e in idx.get("editions", []) if e.get("id") != today]
    recent = [load(DATA / "editions" / f"{e['id']}.json", {}) for e in eds[:3]]
    recent_kw = {(k.get("k") if isinstance(k, dict) else str(k)).lower() for ed in recent for k in ed.get("keywords", [])}
    since = recent[0].get("created_at", "") if recent else ""

    path = DATA / "editions" / f"{today}.json"
    old = load(path, {})  # 同じ日に2回動いたときは、前の記事も残す
    items, seen = [], set()
    for it in draft.get("items", []) + old.get("items", []):  # 同じ記事は下書きの方を優先
        if it.get("url") in seen:
            continue
        seen.add(it["url"])
        items.append(it)

    if not items:
        print("記事が0件なので号は作りません(status.py に --note を付けて記録してください)")
        return
    out_items = []
    for n, it in enumerate(items, 1):
        sc, parts = score_of(it, recent_kw)
        o = {k: it[k] for k in ("title", "url", "kind", "date", "fields", "summary", "point", "se", "terms", "keywords", "also", "impact", "detail") if k in it}
        base = it.get("source_base") or it["source"]
        o["source"] = base + (f"({'・'.join(it['also'])}も報道)" if it.get("also") else "")
        if it.get("also"):
            o["source_base"] = base
        o["date"] = str(it.get("date", today))[:10]
        o["score"], o["importance"], o["parts"] = sc, level(sc), parts
        h = it.get("hatena") or (it.get("buzz") or {}).get("hatena")
        if h:
            o["buzz"] = {"hatena": int(h)}
        out_items.append(o)
    out_items.sort(key=lambda x: -x["score"])
    for n, o in enumerate(out_items, 1):
        o["id"] = f"a{n}"

    # 必読:点数順。1つの分野から最大2本、技術記事は最大1本、3〜5本
    must, fcount, tech = [], {}, 0
    for o in out_items:
        if len(must) >= MUST_MAX or (len(must) >= MUST_MIN and o["score"] < 40):
            break
        if any(fcount.get(f, 0) >= (1 if f == "sec" else PER_FIELD) for f in o.get("fields", [])):
            continue
        if o.get("kind") == "tech" and tech >= MAX_TECH:
            continue
        must.append(o)
        tech += o.get("kind") == "tech"
        for f in o.get("fields", []):
            fcount[f] = fcount.get(f, 0) + 1
    if len(out_items) >= MUST_MIN and len(must) < MUST_MIN:  # 条件で足りなければ点数順に補う
        for o in out_items:
            if o not in must and len(must) < MUST_MIN:
                must.append(o)
    lacking = [o for o in must if not o.get("se")]
    if lacking:
        print("必読に選ばれた次の記事に se(SEとしての視点)がありません。下書きに書き足して再実行してください:", file=sys.stderr)
        for o in lacking:
            print(f"  - {o['title']}  {o['url']}", file=sys.stderr)
        sys.exit(2)
    nodetail = [o for o in must if not isinstance(o.get("detail"), dict)]
    if nodetail:
        print("必読に選ばれた次の記事に detail(詳しい解説)がありません。fetch_article.py で本文を読んで下書きに書き足し、再実行してください:", file=sys.stderr)
        for o in nodetail:
            print(f"  - {o['title']}  {o['url']}", file=sys.stderr)
        sys.exit(2)
    reasons = lambda p: [k for k in ("impact", "multi", "buzz", "ongoing", "interest") if (p[k] >= 20 if k == "impact" else p[k] > 0)] or ["impact"]

    ed = {
        "date": today, "created_at": now.strftime("%Y-%m-%dT%H:%M"),
        "period": f"{since[5:10].replace('-', '/')}〜{today[5:].replace('-', '/')}" if since else today,
        "brief": draft.get("brief") or old.get("brief", []),
        "must": [{"id": o["id"], "reasons": reasons(o["parts"]), "se": o["se"]} for o in must],
        "items": out_items,
        "keywords": draft.get("keywords") or old.get("keywords", []),
        "sources": draft.get("sources") or old.get("sources", []),
    }
    if draft.get("weekly") or old.get("weekly"):
        ed["weekly"] = draft.get("weekly") or old.get("weekly")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ed, ensure_ascii=False, indent=1), encoding="utf-8")

    eds.insert(0, {"id": today, "date": today, "count": len(out_items)})
    for e in eds[KEEP:]:
        (DATA / "editions" / f"{e['id']}.json").unlink(missing_ok=True)
    idx = {"updated": ed["created_at"], "editions": eds[:KEEP]}
    (DATA / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{today}号:{len(out_items)}件(ニュース {sum(o.get('kind') == 'news' for o in out_items)}・技術 {sum(o.get('kind') == 'tech' for o in out_items)})")
    for o in must:
        print(f"  必読 {o['score']}点 {o['title']}")


if __name__ == "__main__":
    main()
