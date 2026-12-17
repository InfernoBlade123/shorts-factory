# Agent templates

Only formats that the episode schema does not already cover. Episodes themselves are always
`schema/episode.schema.json` (example: `tests/fixtures/ep900-demo-spark.json`); no agent invents another
script or storyboard format: the director turns beats into shots, and `--board` is the storyboard.

## Trend report (`docs/research/<YYYY-MM-DD>-trends.md`, written by trend-scout)
```markdown
# Trends — <date>
Budget: <N> vidIQ credits, used <M>. Tools: <vidIQ calls / web searches>. Since last report: <what changed>

## Opportunities (ranked)
| # | Premise seed | Score | Demand E/J | Momentum E/J | Room E/J | Fit | Story | Original | Series | Safe |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | "In this world, ..." | 78 | 12E | 11E | 10J | 14J | 13J | 8J | 7J | 5 |

For each: why it can work · evidence (title — channel — published — views — URL — seen on) ·
competition / saturation · how we differ · risks · 3 example episode seeds.

## Rejected
<idea> — <reason>

## Formats, hooks and patterns seen
<bullets with links>

## Limits
<what could not be measured>
```

## Story review (returned by story-critic; not saved)
```
<id> · PASS/REVISE/FAIL · ~<s> s · hook <n>/10 · <reason>
  beat <N> (~<t> s): <problem> → <fix>
```

## QA report (returned by video-inspector; not saved)
```
<id> · PASS/REVISE/FAIL
Measured: <MB>, <s> s, 1080x1920@30, h264/aac, <LUFS> LUFS, <dBTP> dBTP, black: none, freeze: none
1. <shot id> (~<t> s): <problem> → <fix in the episode>
```

## Packaging snippet (returned by packaging-expert; applied by the main session)
```json
{"title": "In This World, ... 🔥", "posts": {"youtube_title": "...", "description": "..."},
 "hashtags": ["#Shorts", "#Animation", "#Story"]}
```
plus: 5 title options · cover frame (beat N) · pinned comment · TikTok / Instagram notes.

## Performance log (`docs/performance-log.md`, appended by analytics-analyst)
```markdown
## <YYYY-MM-DD> review — <n> videos, <date range>
| id | platform | age (d) | views | engaged | avg % viewed | avg s | likes | comments | shares | subs |
|---|---|---|---|---|---|---|---|---|---|---|
Worked: ... · Didn't: ... · Keep: ... · Change: ... · Test next: ... · Confidence: ...
```
