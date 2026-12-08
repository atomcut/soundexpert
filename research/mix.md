# Research notes — MIX & TOOLS lane

Evidence behind `references/method/06-level.md`, `07-review.md`,
`references/mix/*`, `references/adapters/ffmpeg.md`, `scripts/se.py` and
`evals/`. Checked December 2026. Where a number comes only from secondary
sources it is marked **(secondary)**.

## Contract change requests

1. **Add `youtube-shorts`, `facebook`, `apple-music`, `podcast`, `web`,
   `netflix`, `streaming`, `broadcast-atsc`, `game-handheld`, `game-mobile`,
   `ui` as documented platform ids** — the schema description lists only
   examples (`youtube, tiktok, broadcast-ebu, cinema, game-console`); no
   schema change needed, but the craft lane's brief example uses
   `social-feed`, which is not an id. Suggest 01-brief uses `tiktok` /
   `instagram` / `youtube-shorts`.
2. **`buses[].duck.depth_db` sign**: the schema does not say. `se.py` treats
   the magnitude as attenuation (−10 and 10 both mean "dip 10 dB") and
   `validate` warns on positive values. Proposal: add
   `"maximum": 0` and description "negative dB, e.g. -10".
3. **`duck.under` semantics**: proposal to document in the schema: "this bus
   dips while any bus listed here has a sounding cue".
4. **`sync_point_s` vs `trim.in_s`**: proposal to state in the schema that
   `sync_point_s` is measured in the *untrimmed* file (se.py assumes this),
   and that `pitch_semitones` is varispeed (changes duration; sync point
   scales by 1/ratio).
5. **Optional `cue.loop`** (bool) would make looping explicit instead of
   inferring it from `duration_s` > file length. Low priority.
6. **Optional `project.loudness.measured`** block (`integrated_lufs`,
   `true_peak_dbtp`, `lra_lu`, `measured_at`) so Review can record the
   numbers in the sheet; today they go into `notes`. Low priority.

7. **Export verification** is `se.py loudness FILE --reference MIX` (keeps
   ARCHITECTURE's five commands). Proposal: name it in ARCHITECTURE's tool
   table, or add a sixth `verify` command.

## Loudness measurement

- **ITU-R BS.1770-5 (11/2023)** — K-weighting, 400 ms blocks, absolute gate
  −70 LUFS, relative gate −10 LU; true peak via ≥ 4× oversampling. -5 added
  advanced-sound-system weightings; stereo behaviour unchanged since -4.
  https://www.itu.int/rec/R-REC-BS.1770
- **EBU Tech 3341** (meter: M 400 ms, S 3 s, I) and test signals: a 1 kHz
  sine at −23 dBFS in both stereo channels reads −23.0 LUFS — used as the
  calibration test in `tests/test_se.py` (ffmpeg ebur128 reads −23.0).
- **EBU Tech 3342** LRA: distribution of short-term values, 10th–95th
  percentile, relative gate −20 LU. Meaningless for < ~10 s (ffmpeg returns
  20 LU for a 3 s steady tone — verified; se.py warns).
- ffmpeg `ebur128` implements BS.1770 (true peak with `peak=true`); its
  integrated values match reference meters within 0.1 LU on EBU test files.

## Platform targets (loudness-targets.md)

| Platform | Number | Evidence |
|----------|--------|----------|
| web (default) | −17 LUFS, ≤ −1.5 dBTP, LRA checked | owner's tested default on real web films (AtomCut); sits inside AES TD1008's −16…−20 distribution range |
| YouTube | ≈ −14 LUFS, turns down only | YouTube "stable volume"/normalisation help; productionadvice.co.uk/youtube-loudness (measured "content loudness" stat) |
| Spotify | −14 LUFS (ITU 1770), −1 dBTP; −2 dBTP if master louder than −14; "loud" user setting −11, "quiet" −19 | https://support.spotify.com/artists/article/loudness-normalization/ |
| Apple Music | −16 LUFS Sound Check **(secondary)** | Premier Guitar / mastering literature; Apple Digital Masters doc |
| Apple Podcasts | −16 LUFS ±1, −1 dBTP | Apple Podcasts audio requirements |
| AES TD1008 (2021) | distribution loudness −16…−20 for streaming/podcast; −18 typical for speech **(secondary in parts)** | productionadvice.co.uk/td1008; AES TD1008 PDF |
| TikTok / Instagram / Facebook | no published target; adaptive loudness; −14 LUFS / −1 dBTP is cross-platform practice | forasoft.com "LUFS targets per platform 2026"; opus.pro survey. Some guides claim −10…−12: not adopted (no evidence platforms reward it) |
| EBU R 128 | −23 LUFS ±0.5 (±1 live), −1 dBTP; R 128 s1 (ads/short-form): max short-term −18 LUFS | EBU R 128 v5 (2023) |
| ATSC A/85:2013 | −24 LKFS ±2, −2 dBTP, dialog-anchored | ATSC A/85; CALM Act |
| Netflix | −27 LKFS ±2 dialog-gated (BS.1770-1 + Dolby dialog intelligence), −2 dBTP; limiters on beds −2.3 recommended; 2.0 downmix C −3 dB. A QC page still mentions ±3 LU / −1 dBTP for v1.4 (superseded) | backlothelp.netflix.com Sound Mix Specifications v1.5; "Loudness and True Peaks — how to measure"; NUGEN refers to a v1.6 — check live page before a real delivery |
| Cinema | no LUFS spec; calibrated 85 dB SPL C per screen channel (−20 dBFS pink); trailers limited by TASA Leq(m) 85, ads 82 | SMPTE RP 200, Dolby; Leq(m) per Dolby Model 737 |
| Games console | −24 LUFS ±2, −1 dBTP over ≥ 30 min play | Sony ASWG-R001 (via Audiokinetic "Mastering a Game with Wwise pt.1"); IASIG/GANG IESD Mix Ref Levels v03.02 |
| Games handheld/mobile | Sony portable −18 ±2 **(secondary)**; GANG mobile −16 | voxbooster 2026 compilation; GANG IESD |
| UI sounds | no standard; product practice: quieter than media, matched set | Apple HIG, Material Design sound guidance (relative only). Our numbers (max M ≈ −20 LUFS, −3 dBTP) are a practice proposal |

Search links used: opus.pro/blog/best-loudness-normalizers;
forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026;
productionadvice.co.uk/youtube-loudness/; productionadvice.co.uk/how-loud/;
backlothelp.netflix.com/hc/en-us/articles/360001794307;
backlothelp.netflix.com/hc/en-us/articles/360050414014;
audiokinetic.com/en/mastering-a-game-with-wwise-part1;
audiogang.org/wp-content/uploads/2015/04/IESD-Mix-Ref-Levels-v03.02.pdf;
designingsound.org/2013/02/different-loudness-ranges-for-console-and-mobile-games;
support.spotify.com/artists/article/loudness-normalization/;
productionadvice.co.uk/td1008/; podnews.net/article/lufs-lkfs-for-podcasters.

## Relative levels (06-level §4)

No standard specifies "impact vs ambience in LU". The table is a synthesis
of: ATSC A/85 and EBU Tech 3343 dialogue-anchor practice (programme
loudness ≈ dialogue loudness), Netflix dialog-gated practice (M&E free
around a fixed dialogue level), game reference levels (GANG IESD: dialogue
as anchor, category offsets), and practitioner texts (Viers *The Sound
Effects Bible*; Holman *Sound for Film and Television*; Sonnenschein *Sound
Design*). Treat as starting points; Review adjusts by ear/measurement.

## Ducking

- Depth −8…−12 dB music under VO: broadcast practice and the default range
  of editor auto-duck features (Premiere "Ducking" auto-match, Resolve
  Fairlight ducker defaults ~ −10…−15 dB) **(secondary)**.
- Release < 250 ms pumps: standard compressor-release guidance (Katz).
- Timeline ducking with look-ahead is possible because the cue sheet knows
  the future; se.py verified: −10.0 dB measured dip with exact span
  (`tests/test_se.py::test_mix_sync_duck_loudness_mux`).

## Masking / EQ

Zwicker & Fastl *Psychoacoustics* (critical bands, upward spread);
ANSI S3.5-1997 SII band-importance (1–4 kHz dominant for speech);
ISO 226:2023 equal-loudness contours; phone speaker usable band ≈ 200 Hz–
8 kHz (typical smartphone measurements).

## True-peak and codecs

Lossy codecs create inter-sample overs of ~0.5–1 dB (AES TD1004/TD1008);
hence −1 dBTP minimum for lossy delivery, −2 for low bitrates.

## se.py design decisions and verification

- **Standard library only**; analysis by decoding through ffmpeg pipes
  (s16le audio, 64×36 gray video).
- **hits** (v2): tiny RGB frames (64×36; colour matters — two shots in the
  trailer case share luma and were missed in a grey-only v1). Features per
  frame pair: mean abs colour difference + 24-bin RGB histogram difference
  (cuts vs local median baseline; flash-frame check: frame i+1 returns to
  i−1), fraction of visibly changed pixels (motion energy; catches small
  objects), sign coherence of the change (~1 for fades/pops, ~0 for motion),
  centroid of a compact changed blob (direction reversal at speed = bounce).
  ≥ 3 coherent frames = fade (one `transform` moment, motion suppressed);
  one coherent frame = pop on/off (`appear`/`disappear`; `cut` if ≥ 40 % of
  the frame). Motion floor adapts to the clip's 20th-percentile noise (v1
  used median+MAD and went blind when an object moved most of the clip).
  Apex peaks are capped at confidence 0.6 (constant-velocity plateaus alias
  into false apexes); `--min-confidence 0.65` keeps structural events.
  Results: synthetic eval set (evals/run.py detect, ±1 frame) recall 31/33
  hittable moments, 1.0 on 6/8 cases; misses: a start-from-rest after a
  hold, a tiny bird entering from the frame edge. Real 29 s 3D/kinetic-text
  clip: 32 structural candidates at ≥ 0.65 (cuts at 12.53/20.07/24.43 s and
  a transform at 16.93 s spot-checked as real). v1 without blob compactness
  produced 128 candidates on the same clip.
- **onsets**: energy envelope (256-sample window, 128 hop at 22.05 kHz),
  rise over 2 hops ≥ 6 dB above a local median; refined to the first sample
  reaching 25 % of the local peak. Verified ±2 ms on synthetic hits; also
  reports the loudest 50 ms window (`peak_s`) for whooshes/risers.
- **validate**: generic interpreter for the schema subset used (type,
  enum, const, required, properties, additionalProperties, items, pattern,
  minimum/maximum/exclusiveMinimum, oneOf), reading the schema file at run
  time so it never drifts; bool ≠ integer. Plus invariants.
- **mix**: deterministic graph (see adapters/ffmpeg.md). Loudness by static
  gain + 4× oversampled `alimiter` (level=0, latency=1) only when needed,
  iterating until integrated within 0.3 LU and TP ≤ ceiling. Chosen over
  `loudnorm` because loudnorm falls back to dynamic compression when the
  static gain would exceed TP — an unannounced change of the sound.
  Verified: sync of rendered transients 0–2 ms, ducking depth exact,
  integrated −14.2 for a −14 target with TP −1.3.
- **Sparse-mix finding (evals)**: four cartoon hits with no bed, normalised to
  −14 LUFS, needed ~7 dB of limiting — the hero lost its size. Integrated
  loudness is gated on the sounding parts, so sparse content must be pushed
  hard to hit a programme target. `se.py mix` now warns when the limiter takes
  > 3 dB; 06-level tells the agent to add a bed/texture or accept a quieter
  master. Platforms that only turn down (YouTube) do not penalise a quieter
  sparse master.
- **Owner checks from real projects (2026-12-08, via the orchestrator)**:
  (1) generated one-shots arrive at random levels → `se.py mix` peak-normalises
  one-shots to −1 dBFS before `gain_db` (beds are not: peak is a poor
  loudness proxy for sustained sounds); (2) exports have silently shipped
  different audio → `se.py loudness FILE --reference MIX` verifies an export
  (offset by envelope cross-correlation, waveform corr ≥ 0.9 on the loudest
  3 s, every 2 s window ≥ 0.8, ΔI ≤ 0.5 LU, TP, duration) and `mix --mux`
  runs it automatically; tests prove a correct AAC mux verifies (offset
  < 1 ms), a render missing music+dx fails, and a 100 ms late copy fails;
  (3) tested default for web films −17 LUFS, ≤ −1.5 dBTP, LRA checked →
  `web` platform (the default) updated from −16/−1.
- Contract change request 7: verification lives under `loudness --reference`
  to keep ARCHITECTURE's five commands; consider listing it in ARCHITECTURE's
  table, or promoting it to a sixth `verify` command.
- Tests: 19 unittest cases, all media generated by lavfi; run time ≈ 4 s.
