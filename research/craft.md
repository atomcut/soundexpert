# Craft lane — research notes and evidence

Owner: craft lane. Covers `references/method/01,02,03,05`, `references/craft/*`,
`references/styles/*`.

## Contract change requests

1. **`sync_point_s` vs `trim.in_s` (schema description).** State that
   `sync_point_s` is measured in the *untrimmed* source file, so trimming the
   head never moves sync: file start = `moment.t + offset_ms/1000 −
   sync_point_s`; playback begins at file start + `trim.in_s`. Without this,
   adapters may double-subtract. (`05-build.md` §6 assumes this reading.)
2. **`anchor.offset_ms` sign (schema description).** Add "negative = sound
   earlier than the moment". Every sync rule in `craft/sync.md` uses it.
3. **`treatment` values.** Keep it a free string, but have `se.py validate`
   *warn* when it is not one of the catalogue ids in `method/03-treat.md`:
   `literal, hyperreal, sweetened, cartoon, mickey-mouse, musical, rhythmic,
   abstract, metaphor, anticipation, prelap, perspective, subjective,
   offscreen, contrapuntal, minimal, silence`.
4. **Platform ids used by styles** (for mix lane's `loudness-targets.md`):
   `youtube, tiktok, instagram, youtube-shorts, broadcast-ebu, cinema,
   game-console` (+ "mobile game"). Styles quote approximate targets and
   defer to that file; please define these ids or tell craft to rename.
5. **Optional moment field `bpm`/`key` on `project`** (nice to have). Musical
   and rhythmic treatments need tempo and key; today they live in `notes`.

Cross-lane references these files make (please keep the paths):
`adapters/ffmpeg.md` (a command to export stills of `t ± 6` frames),
`sources/organising.md` (library naming), `mix/loudness-targets.md`,
`adapters/fmod.md`, `adapters/wwise.md`, `adapters/unity.md`,
`adapters/unreal.md`, `adapters/godot.md`.

## Owner field lessons (from the owner's real films, relayed by orchestrator)

Highest-weight evidence: direct client reaction. Folded in as rules:
1. Blip on every keyframe/label + constant synth bed = "AI sloppy" →
   named anti-pattern in 02-spot §6 and 03-treat §1b; density follows story
   weight. Style files motion-graphics, corporate-explainer, ui-product updated.
2. Music in cues conformed to the cut, stopping where the story holds its
   breath, downbeats on real beats → 01-brief §2, 05-build §8b.
3. Small designed set at exact measured times (real clicks/keys, impacts
   from motion) → 02-spot §6, 05-build §9, motion-graphics move 3.
4. No risers/whooshes/pads unless the style requires; no fake hype or
   cliché startup music; "a little energy, tied to the theme, easy to
   listen to" → 03-treat §1b.
5. Offer two directions, recommend one → 01-brief §4, 03-treat §4.

## Strongest new idea

**Design the chain error into sync.** Perception research says audio
*lag* is tolerated more than lead (Dixon & Spitz; ITU-R BT.1359), which
naively argues for placing sounds late. Broadcast and film practice do the
opposite: transients land on the frame or ≤ 1 frame early, because delivery
chains add unknown delay (video processing, Bluetooth, cinema distance) and
the safe region is the lag side. The rule "lead ≤ 1 f, never lag > ½ f" is
the bridge between the two bodies of evidence — and it is expressed in ms
(`offset_ms`) so it survives frame-rate changes.

Runner-up: **contrast sets size** — the pre-hit drop (6–15 f, ≥ 15–20 dB)
makes a hero bigger at the same peak level (trailer practice, Jerden; ear
adaptation, Moore). Cheaper and safer than more level.

## Sources and what each contributed

### Theory
- M. Chion, *Audio-Vision: Sound on Screen* (Columbia UP, 1994). Synchresis,
  added value, causal/semantic/reduced listening, acousmêtre, empathetic vs
  anempathetic, rendering. → `craft/theory.md`, treatments `metaphor`,
  `offscreen`, `contrapuntal`.
- W. Murch, "Dense Clarity – Clear Density" (Transom, 2005); summary at
  https://designingsound.org/2009/10/15/walter-murch-special-womb-tone-and-dense-clarityclear-density/
  Law of two-and-a-half, encoded↔embodied spectrum. → layer caps,
  `theory.md`. Note: the "encoded/embodied" terms are from this essay; a web
  search did not surface them in summaries, but they are in the full text.
- R. Thom, "Designing a Movie for Sound" (*Iris* 27, 1999):
  https://filmsound.org/articles/designing_for_sound.htm → frames that
  invite sound, point of view, story-first design.
- D. Sonnenschein, *Sound Design: The Expressive Power of Music, Voice and
  Sound Effects in Cinema* (MWP, 2001) → archetypal associations
  (pitch/size, roughness/danger), rhythm and entrainment.

### Sync
- N.F. Dixon & L. Spitz, "The detection of auditory visual desynchrony",
  *Perception* 9 (1980): hammer ~75 ms lead / ~188 ms lag; speech ~131/258.
- ITU-R BT.1359-1 (1998): https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf
  detectability +45/−125 ms, acceptability +90/−185 ms. (Some secondary
  sources misquote the lag threshold; the curves in the annex are the
  authority.)
- EBU R37 (2007): +40 / −60 ms end-to-end broadcast tolerance.
- ATSC IS-191 (2003): +15 / −45 ms. Summary:
  https://en.wikipedia.org/wiki/Audio-to-video_synchronization
- V. van Wassenhove, K. Grant, D. Poeppel, *Neuropsychologia* 45 (2007):
  ~200 ms asymmetric integration window for AV speech.
  https://scholar.usuhs.edu/en/publications/temporal-window-of-integration-in-auditory-visual-speech-percepti/
- Film-editor ½-frame detection: patent literature summary,
  https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7471337

### Perception
- ISO 226:2003 equal-loudness contours.
- B.C.J. Moore, *An Introduction to the Psychology of Hearing* (6th ed.):
  masking, temporal integration (~100–200 ms), adaptation.
- Forward/backward masking spans: https://ccrma.stanford.edu/~malcolm/correlograms/text/23%20Backward%20And%20Forward%20Masking.html ;
  https://arxiv.org/pdf/1611.00966 (forward up to ~200 ms, backward ~20 ms).
- R. Litovsky et al., "The precedence effect", *JASA* 106 (1999).
- A. Bregman, *Auditory Scene Analysis* (MIT, 1990): streaming.
- Sekuler, Sekuler & Lau, "Sound alters visual motion perception",
  *Nature* 385 (1997) — bounce illusion.
- Shams, Kamitani & Shimojo, "What you see is what you hear", *Nature* 408
  (2000) — sound-induced flash illusion. https://www.doi.org/10.1038/35048669
- M. Zampini & C. Spence, "The role of auditory cues in modulating the
  perceived crispness and staleness of potato chips", *J. Sensory Studies*
  19 (2004) → asmr-hyperreal, product-commercial.

### Masters (techniques)
- Ben Burtt: lightsaber (projector hum + TV tube buzz, mic swept past a
  speaker), blaster (struck antenna guy wire).
  https://splice.com/blog/iconic-star-wars-sounds-demystified/ ;
  https://sites.tufts.edu/starwarssound/?p=11
- Gary Rydstrom: T-rex = baby elephant (high) + tiger/alligator (low).
  https://www.npr.org/2013/04/13/177153801/jurassic-bark-how-sound-design-changed-our-imaginations
- Skip Lievsay / Coens, *No Country for Old Men*: near-absent score
  (widely reported in interviews; not verified by search in this session).
- Ren Klyce: characterisation of restraint is interpretive (practice note,
  not a quoted method).
- Treg Brown: incongruity principle; exposure/bar sheets for sync.
  https://en.wikipedia.org/wiki/Treg_Brown ;
  https://designingsound.org/2009/12/treg-brown-and-the-sound-of-looney-tunes/ ;
  https://99percentinvisible.org/episode/classic-cartoon-sound-effects/transcript/
- Overwatch, Lawlor & Neumann, "The Elusive Goal: Play by Sound", GDC 2016:
  https://gdcvault.com/play/1023010/Overwatch-The-Elusive-Goal-Play ;
  https://www.audiokinetic.com/en/blog/overwatch-game-audio-using-wwise-1 ;
  https://www.pcgamer.com/how-overwatch-uses-sound-to-pinpoint-threats-you-cant-see
  Five pillars, importance system, enemy footsteps louder, Mercy pitch.
- Martin Stig Andersen (Limbo/Inside): electroacoustic, reduced listening.
- Rob Bridgett, *Game Audio Mixing* (2021): state/snapshot mixing.
- Trailer: Bryan Jerden interview,
  https://designingsound.org/2012/07/19/exclusive-interview-bryan-jerden-on-trailer-sound-design/ ;
  https://www.ableton.com/en/blog/learn-how-to-make-high-impact-sounds-for-movies-and-trailers/ ;
  https://www.krotosaudio.com/trailer-sound-design-tips-tricks/ ;
  https://en.wikipedia.org/wiki/BRAAAM
- Game variation practice: https://asoundeffect.com/game-audio-immersion/
  (5×5×5 = 125 layered combinations; risk of patterns).

### UI
- Material Design sound: https://m2.material.io/design/sound/applying-sound-to-ui.html ,
  https://m2.material.io/design/sound/sound-choreography.html (hero vs
  primary/secondary sounds; silence as default).
- Shopify Polaris sounds: https://polaris-react.shopify.com/design/sounds
  (short ≤ 250 ms, long ≤ 1 s).

## Disagreements and the rule chosen

| Topic | Positions | Rule in the skill |
|-------|-----------|-------------------|
| Lead vs lag | Perception: lag tolerated more. Practice: lead slightly. | Transients 0 to −1 f; never lag > ½ f (sync.md §3). |
| Realism | Documentary honesty vs Hollywood rendering | Style's realism dial; documentary sweetening ≤ 3 dB. |
| Density | Trailer wall-of-sound vs Murch/Lievsay subtraction | Style density dial; every style keeps a pre-peak drop. |
| Mickey-mousing | Classic animation staple vs "cheap" in modern film | Only cartoon-classic, kids, playful mograph, or parody. |
| Pitch randomisation | Common variation vs degrades timbre (forum, patent) | ±1–3 st max; prefer round-robin files; musical → scale steps. |
| Repeats | Vary always (realism) vs identical signature (comedy, UI semantics) | Vary realistic sounds; keep semantic/gag sounds identical, vary only gain ±1 dB. |
| Digital silence | Fine in mograph vs "sounds like a dropout" in film | Film/doc keep room tone; mograph/social may go to zero (not in first 1 s of feeds). |

## Unverified / to strengthen later
- Exact EBU R37 text (numbers widely cited; primary not fetched here).
- Phone-speaker low-frequency limits are typical figures; measure per
  device if critical.
- "Most feed views start muted": widely reported by platforms and agencies;
  no single primary figure chosen, so the skill says "assume muted-first".
