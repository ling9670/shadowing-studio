# Shadowing Studio — a personal English-learning package

Two halves of one loop: a **shadowing app** that trains your mouth and ear, and a
**coaching agent** that trains your thinking and expression. What the coach produces becomes
what you shadow — and it accumulates over time.

## What's in here

| Path | What it is |
|------|-----------|
| `app/shadowing-studio.html` | **Shadowing Studio** — the practice app. One self-contained HTML file (no dependencies, no build server). Open it in Chrome. |
| `app/shadowing-studio.template.html` | Canonical source for the app (has a `/*__HOMEWORK__*/` injection point). |
| `skill/SKILL.md` | **`learning-skill-1`** — the English-expression coaching agent (see below). |
| `deck/homework.json` | Accumulating coached practice lines (append-only). |
| `tools/build.py` | Build step: `template + homework.json → app/shadowing-studio.html + app/shadowing-studio-body.html`. |

## The learning method

**1. Shadowing (mouth + ear).** Listen to a native voice read a line (slow / loop / word-by-word
highlight), record yourself, play both back to compare, and rate how close you were 1–5. Weak and
least-practised lines resurface first. No machine pronunciation score — the practice is
listen → record → compare → self-rate.

**2. Learning Skill 1 (thinking + expression).** A 7-step coach that improves *how you communicate*,
not just grammar — and keeps your own voice:

1. Your Version — your wording, lightly cleaned
2. Natural Version — how a native speaker would actually say it
3. Thinking Map — the communication structure underneath
4. Vocabulary Upgrade — natural word swaps
5. Native Speaker Habits — *why* natives phrase it that way
6. Communication Feedback — clarity, confidence, listener experience
7. Reusable Chunks — patterns you can reuse

Core principles: clear communication beats perfect English · one idea, one path, two details ·
describe the idea if you forget a word · organise first, then choose words · build English
thinking, don't translate.

## The flow (the loop)

```
your topic + rough English
      │  coaching agent (learning-skill-1)
      ▼
7-step coaching  →  curate the keeper lines
      │             → append to deck/homework.json (as a named "series")
      │             → tools/build.py rebuilds the app
      ▼
Shadowing Studio deck gains a new "series" folder — you shadow it,
rate it, and it stays forever. Next session piles on more.
```

The Deck is organised into folders: each coaching batch is a **series**, the starter lines fold by
**category**, and your own additions live in **My lines**. Progress (streak, reps today, totals,
"needs work") updates live and persists in the browser's local storage.

## Run it

- **Just practise:** open `app/shadowing-studio.html` in Chrome (double-click, or "Open With → Chrome").
- **Full mic recording:** serve it and open over localhost —
  `python3 -m http.server 8752 --directory app` then visit `http://localhost:8752/shadowing-studio.html`.
  (Recording needs a secure origin; a hosted sandbox may block the mic.)

## Add homework by hand

Edit `deck/homework.json` (append objects `{"id","text","topic","series","added"}`), then run
`python3 tools/build.py` and refresh.
