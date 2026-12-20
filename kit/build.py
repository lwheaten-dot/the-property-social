#!/usr/bin/env python3
"""Rebuild The Property Social index.html from kit/template.html.

Usage:
    python3 kit/build.py [event-file.json ...]

Each event file is a JSON array of event records (see kit/agent_brief.md).
With no arguments it uses research/events.json if present, else keeps the
events already embedded in index.html. Picks, tip, openings and optional
codes come from kit/meta.json. Duplicates are merged on title+date+venue,
past events are dropped, and the result is written to index.html.
"""
import base64
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
DATA_RE = re.compile(r"/\*__DATA__\*/(.*?)/\*__END_DATA__\*/", re.S)


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def dedupe(events):
    seen = {}
    for e in events:
        if not isinstance(e, dict) or not e.get("title") or not e.get("date"):
            continue
        # Include start time so same-day matinee and evening shows both stay.
        m = re.search(r"(\d{1,2}):(\d{2})\s*(AM|PM)", e.get("time") or "", re.I)
        start = f"{int(m.group(1))}:{m.group(2)}{m.group(3).upper()}" if m else ""
        key = (
            re.sub(r"[^a-z0-9]+", " ", e["title"].lower()).strip(),
            e["date"],
            re.sub(r"[^a-z0-9]+", " ", (e.get("venue") or "").lower()).strip(),
            start,
        )
        old = seen.get(key)
        if old is None or len(json.dumps(e)) > len(json.dumps(old)):
            seen[key] = e
    return sorted(seen.values(), key=lambda e: (e["date"], e.get("time") or "", e["title"]))


def main():
    template = (KIT / "template.html").read_text(encoding="utf-8")
    meta = load_json(KIT / "meta.json", {})

    files = [Path(p) for p in sys.argv[1:]]
    if not files and (ROOT / "research" / "events.json").exists():
        files = [ROOT / "research" / "events.json"]

    events = []
    for f in files:
        data = load_json(f, [])
        if isinstance(data, dict):
            data = data.get("events", [])
        events.extend(data)

    if not events and (ROOT / "index.html").exists():
        m = DATA_RE.search((ROOT / "index.html").read_text(encoding="utf-8"))
        if m:
            events = json.loads(m.group(1)).get("events", [])

    today = date.today().isoformat()
    events = [e for e in dedupe(events) if (e.get("end_date") or e["date"]) >= today]

    ids = {e.get("id") for e in events}
    picks = [p for p in meta.get("picks", []) if p.get("id") in ids]

    data = {
        "events": events,
        "picks": picks,
        "tip": meta.get("tip", ""),
        "openings": meta.get("openings", []),
        "updated": meta.get("updated") or today,
        "codes": meta.get("codes", {}),
    }
    html = DATA_RE.sub(
        "/*__DATA__*/" + json.dumps(data, ensure_ascii=False) + "/*__END_DATA__*/",
        template,
        count=1,
    )
    photo = ROOT / "latoya.jpg"
    if photo.exists():
        b64 = base64.b64encode(photo.read_bytes()).decode()
        html = html.replace('src="latoya.jpg"', f'src="data:image/jpeg;base64,{b64}"')
    (ROOT / "index.html").write_text(html, encoding="utf-8")

    by_city = {}
    for e in events:
        by_city[e.get("city", "?")] = by_city.get(e.get("city", "?"), 0) + 1
    print(f"Wrote index.html: {len(events)} events, {len(picks)} picks")
    for city, n in sorted(by_city.items()):
        print(f"  {city}: {n}")


if __name__ == "__main__":
    main()
