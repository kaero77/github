# Deadlock counter-buy

Run: open `index.html`. After editing data or src: `python build.py`.
Tools: `pip install anthropic requests opencv-python mss numpy keyboard`

## Stack and architecture
MVP: static HTML/JS plus Python tools. Next: Tauri + React + Tailwind with Python as a sidecar (FastAPI).

```mermaid
flowchart LR
  G[Game window] -- screen pixels only --> S[scan.py]
  M[Manual picker] --> E[engine.js]
  S -. scan.json, not wired yet .-> E
  P[Patch notes] --> U[patch.py + Claude] -- approved diff --> D[(data/*.json)]
  A[deadlock-api] --> Y[sync.py] --> D
  D --> E --> UI[Coverage and picks]
```

## Schema
- heroes.json: `{schema_version, data_version, heroes:[{id,name,role,threats:{heal:0..1,...}}]}`
- items.json: `items:[{id,name,cost,category,scope:"team"|"self",buyers:[role],counter_tags,threat_tags,why,verified}]`
- counters.json: `{threats:{id:label}, weights:{enemy_item,fed,saturation}}`
- patch_metadata.json: `{data_version,game_build,source_url,applied_at,history:[[change]],notes}`

## Scoring
- severity = min(1, sum(hero rating x 1.5 if fed + 0.35 x enemy item tag) / 3.5)
- open = product of (1 - effect) over owned counters. Team debuffs count from anyone; self defences only for their owner.
- score = sum of severity x effect x open (x 0.5 if nobody on your team suits it, x 0.8 for 6,400 items)
- Largest single part: >= 0.40 Critical, >= 0.15 Situational, else Luxury
- Team items go to you if your role fits, otherwise the first ally who fits.

## Limits
Seed data: 23 heroes, 24 items, hand-rated, costs unverified. No shield-specific counters beyond Silencer.
No hero detection, scoreboard row assignment or icon templates yet.
No memory reading or injection. This lowers risk but is not a Valve guarantee.
