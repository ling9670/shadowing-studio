#!/usr/bin/env python3
"""Build Shadowing Studio from its template + accumulating homework.

Reads:  app/shadowing-studio.template.html   (canonical source; has /*__HOMEWORK__*/ [] placeholder)
        deck/homework.json                   (append-only list: {id,text,topic,series,added})
Writes: app/shadowing-studio-body.html       (body-only embed variant)
        app/shadowing-studio.html            (standalone — open this in a browser)

Re-run after every change to homework.json. Idempotent: only ever reads the template,
never a generated file, so repeated runs give identical output.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL  = ROOT / "app" / "shadowing-studio.template.html"
HW   = ROOT / "deck" / "homework.json"
BODY = ROOT / "app" / "shadowing-studio-body.html"
FULL = ROOT / "app" / "shadowing-studio.html"

PLACEHOLDER = "/*__HOMEWORK__*/ []"
HEAD = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>Shadowing Studio</title>\n</head>\n<body>\n')
FOOT = "\n</body>\n</html>\n"

def main():
    tpl = TPL.read_text(encoding="utf-8")
    if PLACEHOLDER not in tpl:
        sys.exit(f"ERROR: placeholder '{PLACEHOLDER}' not found in {TPL}")
    hw = json.loads(HW.read_text(encoding="utf-8")) if HW.exists() else []

    # normalise + keep only fields the app needs; assign a stable id if missing
    items, seen = [], set()
    for i, h in enumerate(hw):
        text = (h.get("text") or "").strip()
        if not text:
            continue
        key = text.lower()
        if key in seen:          # guard against accidental duplicates
            continue
        seen.add(key)
        items.append({
            "id": h.get("id") or f"hw{i+1}",
            "text": text,
            "topic": h.get("topic") or "homework",
            "series": h.get("series") or h.get("topic") or "Homework",
            "added": h.get("added") or "",
        })

    arr = "[" + ",".join(json.dumps(it, ensure_ascii=False) for it in items) + "]"
    body = tpl.replace(PLACEHOLDER, "/*__HOMEWORK__*/ " + arr)

    BODY.write_text(body, encoding="utf-8")
    FULL.write_text(HEAD + body + FOOT, encoding="utf-8")
    print(f"built: {len(items)} homework line(s) -> {BODY.name} + {FULL.name}")

if __name__ == "__main__":
    main()
