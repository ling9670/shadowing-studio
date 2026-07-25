#!/usr/bin/env python3
"""Build Shadowing Studio from its template + accumulating homework.

Reads:  app/shadowing-studio.template.html   (canonical source; has /*__HOMEWORK__*/ [] placeholder)
        deck/homework.json                   (append-only list: {id,text,topic,series,added})
Writes: app/shadowing-studio-body.html       (body-only embed variant)
        app/shadowing-studio.html            (standalone — open this in a browser)

Re-run after every change to homework.json. Idempotent: only ever builds from the template,
never from a generated file, so repeated runs give identical output.

Refuses to build on anything the app would swallow silently: the app merges homework by `id`
(mergeBase), so a missing, duplicated, reused or edited id means a line never reaches a deck
that already exists — or lands in it twice.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL  = ROOT / "app" / "shadowing-studio.template.html"
HW   = ROOT / "deck" / "homework.json"
BODY = ROOT / "app" / "shadowing-studio-body.html"
FULL = ROOT / "app" / "shadowing-studio.html"

MARK = "/*__HOMEWORK__*/"
PLACEHOLDER = MARK + " []"
HEAD = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>Shadowing Studio</title>\n</head>\n<body>\n')
FOOT = "\n</body>\n</html>\n"

def shipped():
    """id -> text as of the last build, read back out of the generated app."""
    if not FULL.exists():
        return {}
    src = FULL.read_text(encoding="utf-8")
    at = src.find(MARK)
    if at < 0:
        return {}
    arr, _ = json.JSONDecoder().raw_decode(src[at + len(MARK):].lstrip())
    return {h["id"]: h["text"] for h in arr}

def main():
    tpl = TPL.read_text(encoding="utf-8")
    if PLACEHOLDER not in tpl:
        sys.exit(f"ERROR: placeholder '{PLACEHOLDER}' not found in {TPL}")
    hw = json.loads(HW.read_text(encoding="utf-8")) if HW.exists() else []

    # normalise + keep only fields the app needs; ids are permanent merge keys, never invented here
    items, by_text, ids, warn = [], {}, {}, []
    for i, h in enumerate(hw):
        where = f"entry #{i+1}"
        hid  = (h.get("id") or "").strip()
        text = (h.get("text") or "").strip()
        if not text:
            sys.exit(f"ERROR: {where} has no text.")
        if not hid:
            sys.exit(f"ERROR: {where} ({text!r}) has no id. The app merges by id — "
                     f"give it a permanent one, format hwYYYYMMDD-NN.")
        if hid in ids:
            sys.exit(f"ERROR: {where} reuses id {hid!r} (already used by {ids[hid]!r}). "
                     f"Ids must be unique; bump the counter.")
        ids[hid] = text
        key = text.lower()
        if key in by_text:
            warn.append(f"{where} {text!r} is a duplicate of {by_text[key]} — skipped, delete it from homework.json")
            continue
        by_text[key] = hid
        items.append({
            "id": hid,
            "text": text,
            "topic": h.get("topic") or "homework",
            "series": h.get("series") or h.get("topic") or "Homework",
            "added": h.get("added") or "",
        })

    for hid, was in shipped().items():          # already in people's decks — can no longer be changed
        if hid not in ids:
            warn.append(f"id {hid} ({was!r}) was in the last build and is now gone — existing decks keep it")
        elif ids[hid] != was:
            warn.append(f"id {hid} text changed ({was!r} -> {ids[hid]!r}) — existing decks keep the old "
                        f"wording; ship the new wording under a NEW id instead")

    arr = "[" + ",".join(json.dumps(it, ensure_ascii=False) for it in items) + "]"
    body = tpl.replace(PLACEHOLDER, "/*__HOMEWORK__*/ " + arr)

    for w in warn:
        print(f"WARN: {w}")
    BODY.write_text(body, encoding="utf-8")
    FULL.write_text(HEAD + body + FOOT, encoding="utf-8")
    print(f"built: {len(items)} homework line(s) -> {BODY.name} + {FULL.name}")

if __name__ == "__main__":
    main()
