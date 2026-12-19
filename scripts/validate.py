"""data/ の中身がアプリの読める形になっているかを確かめる。問題があれば終了コード1。

使い方: python3 scripts/validate.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data"
FIELDS = {"ai", "cloud", "dev", "sec", "biz", "career"}
REASONS = {"multi", "buzz", "impact", "ongoing", "interest"}
# detail(詳しい解説)の必須チェックは、この仕組みを入れた後に作られた号だけ(created_at と文字列で比べる)
DETAIL_SINCE = "2026-12-19T13:10"
errors = []


def err(msg):
    errors.append(msg)


def load(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        err(f"{p}: JSONとして読めません ({e})")
        return None


idx = load(ROOT / "index.json") or {}
eds = idx.get("editions", [])
for e in eds:
    eid = e.get("id")
    p = ROOT / "editions" / f"{eid}.json"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(eid)):
        err(f"index.json: id の形が不正 {eid}")
    if not p.exists():
        err(f"index.json にある {eid} のファイルがありません")
        continue
    if p.stat().st_size > 400_000:
        err(f"{p.name}: 大きすぎます({p.stat().st_size} bytes)")
    ed = load(p) or {}
    for k in ("date", "created_at", "brief", "must", "sources", "items", "keywords"):
        if k not in ed:
            err(f"{p.name}: {k} がありません")
    item_ids = set()
    for i, it in enumerate(ed.get("items", [])):
        item_ids.add(it.get("id"))
        for k in ("id", "title", "url", "source", "kind", "date", "fields", "importance", "score", "summary"):
            if k not in it:
                err(f"{p.name} items[{i}]: {k} がありません")
        if not str(it.get("url", "")).startswith("https://"):
            err(f"{p.name} items[{i}]: url は https:// で始まる必要があります")
        if not set(it.get("fields", [])) <= FIELDS or not it.get("fields"):
            err(f"{p.name} items[{i}]: fields が不正 {it.get('fields')}")
        if it.get("kind") not in ("news", "tech"):
            err(f"{p.name} items[{i}]: kind は news か tech")
        if it.get("importance") not in (1, 2, 3, 4, 5):
            err(f"{p.name} items[{i}]: importance は1〜5の整数")
        d = it.get("detail")
        if d is not None:
            if not isinstance(d, dict) or d.get("read") not in ("full", "partial", "none"):
                err(f"{p.name} items[{i}]: detail.read は full / partial / none のどれか")
            elif d["read"] != "none":
                for k in ("points", "body"):
                    v = d.get(k)
                    if not isinstance(v, list) or not 1 <= len(v) <= 3 or not all(isinstance(x, str) and x.strip() for x in v):
                        err(f"{p.name} items[{i}]: detail.{k} は1〜3個の空でない文字列")
    if len(item_ids) != len(ed.get("items", [])):
        err(f"{p.name}: items の id が重複しています")
    must = ed.get("must", [])
    by_id = {it.get("id"): it for it in ed.get("items", [])}
    check_detail = str(ed.get("created_at", "")) >= DETAIL_SINCE
    if not 3 <= len(must) <= 5:
        err(f"{p.name}: must は3〜5本 (今 {len(must)} 本)")
    for m in must:
        if m.get("id") not in item_ids:
            err(f"{p.name}: must の id {m.get('id')} が items にありません")
        if not m.get("reasons") or not set(m.get("reasons")) <= REASONS:
            err(f"{p.name}: must {m.get('id')} の reasons が不正 {m.get('reasons')}")
        if not m.get("se"):
            err(f"{p.name}: must {m.get('id')} に se(SEとしての視点)がありません")
        if check_detail and m.get("id") in by_id and not isinstance(by_id[m.get("id")].get("detail"), dict):
            err(f"{p.name}: must {m.get('id')} に detail(詳しい解説)がありません")

terms = load(ROOT / "terms.json") or []
ids, names = set(), set()
for i, t in enumerate(terms):
    for k in ("id", "term", "cat", "one", "role", "how", "work"):
        if not t.get(k):
            err(f"terms.json [{i}]: {k} がありません ({t.get('term')})")
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", str(t.get("id", ""))):
        err(f"terms.json [{i}]: id は英小文字・数字・ハイフン ({t.get('id')})")
    if t.get("id") in ids:
        err(f"terms.json: id が重複 {t.get('id')}")
    if str(t.get("term", "")).lower() in names:
        err(f"terms.json: 用語名が重複 {t.get('term')}")
    if t.get("cat") not in FIELDS:
        err(f"terms.json [{i}]: cat が不正 {t.get('cat')}")
    ids.add(t.get("id"))
    names.add(str(t.get("term", "")).lower())

# data/ のすべての JSON(号・用語・状態)の文字列に、スクリプトにつながる文字列が入っていないか
BAD = re.compile(r"<script|javascript:|<iframe|onerror=|onload=", re.I)


def strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from strings(k)
            yield from strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from strings(x)


for p in sorted(ROOT.rglob("*.json")):
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        err(f"{p}: JSONとして読めません ({e})")
        continue
    for s in strings(obj):
        if BAD.search(s):
            err(f"{p.relative_to(ROOT)}: 危険な文字列が含まれています: {s[:80]!r}")
            break

if errors:
    print("NG:\n" + "\n".join(errors[:50]))
    sys.exit(1)
print(f"OK: 号 {len(eds)} 件、用語 {len(terms)} 語")
