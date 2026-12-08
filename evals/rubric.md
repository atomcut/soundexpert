# Blind A/B rating rubric

Raters watch `A.mp4` and `B.mp4` for one case (order randomised per rater),
first on headphones, then on a phone speaker. They do not know which is
which and never see the brief's internal notes — only the one-paragraph
brief from the case's `brief` field.

## Per clip (A and B separately), 1–5

| Criterion | 1 | 3 | 5 |
|-----------|---|---|---|
| **Sync** — sounds land on what you see | clearly early/late, drifting | mostly on, one or two soft | every hit feels caused by the picture |
| **Fit** — sounds match the brief's world and style | wrong genre, stock-y, random | plausible but generic | could ship in that genre today |
| **Hierarchy** — the important moment stands out | everything same size, or hero buried | hero present but not special | the hero lands; support and texture step down |
| **Clarity** — nothing fights; you can hear each event | muddy, masked, cluttered | some crowding | clean; every sound has its place |
| **Restraint** — no unnecessary sounds; silence used | wall-to-wall, fatiguing | a few extras | nothing to remove; silence earns its place |
| **Polish** — no clicks, cut-off tails, level jumps, distortion | audible errors | minor rough edges | broadcast clean |
| **Phone** — still works on a phone speaker | key sounds disappear | thinner but readable | reads fully |

## Per pair

1. **Preference**: A / B / no preference. Strength: slight · clear · strong.
2. **One sentence**: what made the difference?
3. **Would you publish it?** A yes/no, B yes/no.

## Aggregation

- Per case: preference share for "with" (ties split), with a two-sided
  binomial test against 50 % across all raters × cases; mean of each
  criterion per condition, and the paired difference.
- Report n (raters × cases × runs), ties, and the objective `table` next to
  the ratings. A skill "wins" a case only if preference > 50 % **and** no
  objective metric regresses (e.g. louder but out of spec does not count).
- Keep raw sheets (`evals/out/<case>/ratings/*.json`, one per rater):

```json
{"rater": "r03", "case": "cartoon-bounce", "device": "headphones",
 "A": {"sync": 4, "fit": 3, "hierarchy": 4, "clarity": 4, "restraint": 3, "polish": 5, "phone": 4, "publish": true},
 "B": {"sync": 2, "fit": 3, "hierarchy": 2, "clarity": 3, "restraint": 2, "polish": 3, "phone": 2, "publish": false},
 "preference": "A", "strength": "clear", "why": "A's last bounce is huge, B's are all the same"}
```

## Rater instructions (read aloud / paste)

"You'll see the same short video twice with two different sound designs.
Watch each once on headphones, then once on this phone's speaker. Rate each
on the sheet, then say which you prefer and why in one sentence. There is no
right answer; we want your honest reaction as a viewer."
