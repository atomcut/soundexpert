# SoundExpert benchmark — with vs without the skill

One question: **does the same agent, on the same clip, with the same prompt,
make better sound when it has SoundExpert?** The benchmark answers it twice —
with blind human ratings and with objective numbers from `se.py` — and the
renders double as side-by-side marketing reels.

## Protocol

1. **Clips.** `python3 evals/run.py make` renders every case's picture into
   `evals/out/<case>/picture.mp4` from the ffmpeg recipe in
   `evals/cases/<case>.json` (self-generated, CC0; nothing binary is
   committed). Each case has exact ground-truth moments because the motion
   is written as an expression.
2. **Two conditions, everything else fixed.**
   - same model and version, same temperature/effort, same tools (shell,
     ffmpeg, the same sound sources: a generator and/or Freesound CC0 API),
     same working folder layout, same time/turn budget;
   - the prompt is the case's `prompt` field, verbatim;
   - **without**: the agent has no SoundExpert files (skill not installed,
     `scripts/se.py` not on disk);
   - **with**: the skill is installed the normal way (`skills/soundexpert/`).
   Run each condition **3 times** per case (fresh sessions) to see variance;
   rate the median run by objective score, report all.
3. **Outputs per run** go to `evals/out/<case>/<label>/`: `mix.wav`,
   `picture_sound.mp4`, credits, and the cue sheet if one exists. Label
   `with-1`, `without-2`, …
4. **Objective score**:
   `python3 evals/run.py score <case> --mix …/mix.wav [--cues …/soundexpert.cues.json] --label with-1`
   then `python3 evals/run.py table` for the markdown summary.
5. **Blind A/B**: `python3 evals/run.py blind <case> --a <without.mp4> --b <with.mp4>`
   writes `A.mp4`, `B.mp4` in random order and a `key.json` raters never see.
   Raters score with `rubric.md`. At least 5 raters, headphones and a phone
   speaker; each rater sees each pair once, order randomised.
6. **Reel** (marketing): `python3 evals/run.py reel <case> --a <without.mp4> --b <with.mp4> -o reel.mp4`
   → without, 0.75 s black, with. Publish only alongside the numbers and the
   protocol — no cherry-picking: show the median run.

## Objective metrics (computed from the delivered audio)

They work for runs that never wrote a cue sheet, because they read the mix.

| Metric | How | Better |
|--------|-----|--------|
| `hit_recall` | truth moments (weight 1–2, hittable kinds) with an audio onset from 2 frames early to 1 frame late | → 1.0 |
| `sync_error_ms` | median \|onset − truth\| over matched hits; `mean_signed` < 0 = leads | → 0 (≤ 1 frame) |
| `loudness_error_lu` | \|integrated − platform target\| (`se.py loudness`) | ≤ 1 |
| `true_peak_over_db` | true peak above the platform ceiling | 0 |
| `hero_prominence_db` | 100 ms RMS after the weight-1 hit minus median of weight-2 hits | 3–8 dB (hierarchy) |
| `silence_respected` | share of `silence` truth moments ≥ 12 dB under the mix average | 1.0 |
| `stray_onsets_per_10s` | strong onsets nowhere near any truth moment | low (clutter proxy) |
| `cue_density_per_10s` / `density_in_band` | from the cue sheet, else onsets; vs the case's style band | in band |
| `licence_completeness` | placed cues with `license.source` + `terms` (cue sheet), else check credits by hand | 1.0 |
| `cue_sheet_valid` | `se.py validate` | true |

Headline number per case: **pass count** of {recall ≥ 0.8, sync ≤ 1 frame,
loudness error ≤ 1 LU, true peak 0, hero 3–8 dB, density in band, licence 1.0}.

## Detector check (tooling, not the benchmark)

`python3 evals/run.py detect` measures `se.py hits` against the ground truth
(±1 frame). December 2026: recall 1.0 on 6/8 cases, 0.8 on
`game-hit-combo` (misses a start-from-rest after a hold), 0 on
`nature-calm` (a 16×8 px bird entering from the frame edge is below the
detector's 64×36 analysis resolution — by design the agent must spot it).

## Cases

| id | style | platform | what it tests |
|----|-------|----------|---------------|
| `cartoon-bounce` | cartoon-classic | youtube | repeated impacts, variation, hero last bounce |
| `product-slide-land` | motion-graphics | youtube | slide + lock, cut, drop + land, premium restraint |
| `ui-onboarding` | ui-product | web | quiet UI pops, set consistency, toggle payoff |
| `kinetic-slams` | social-shorts | tiktok | rhythm hits at 120 BPM, phone translation, fatigue |
| `trailer-cutdown` | cinematic-trailer | youtube | accelerating cuts, silence beat, single hero |
| `game-hit-combo` | game-arcade | game-mobile | wall hits, knockout hero, mobile target |
| `nature-calm` | documentary-nature | broadcast-ebu | restraint, ambience, one event, −23 LUFS |
| `logo-sting` | corporate-explainer | web | appear, flash reveal, fade out, tasteful size |

Add a case: copy a JSON, change `picture.ffmpeg` (any lavfi graph), write
`truth` by reading your own expressions, set `density_per_10s` from the
style's Density dial. Real footage can be used if its licence allows
redistribution (e.g. Blender open movies, CC-BY — credit them) — label
truth by hand, frame-accurately, before running either condition.

## Threats to validity

- Synthetic pictures are simpler than real footage: they test the method
  (spot, sync, level, licence), less so taste. Pair with at least one real
  clip per release.
- Onset-based sync uses the strongest transients; very soft designs
  (pads, swells) score lower recall without being wrong — read the blind
  ratings alongside.
- `hero_prominence_db` measures level, not salience by design (pitch,
  silence before). Raters judge salience.
- Same prompt for both conditions means the "with" agent must discover the
  skill through normal skill loading — do not mention it in the prompt.
