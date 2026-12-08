# Research notes: sound families and the synth engine (craft lane)

Evidence behind `skills/soundexpert/references/families/` and
`skills/soundexpert/scripts/synth.py`. Skill files carry the short version.

## Exciter–resonator (source–filter) modelling

- **Modal synthesis.** An object's response to a strike is a sum of
  exponentially damped sinusoids, one per vibration mode (Adrien 1991;
  van den Doel & Pai 1998). `synth.Body` implements each mode as a two-pole
  resonator: r = e^(−π f η / fs), so amplitude decays as e^(−π f η t) and
  T60 = ln(1000)/(π f η) ≈ 2.2/(f η).
- **Loss factors** (internal damping, η = 1/Q): metals 10⁻⁴–10⁻³ free,
  glass ~10⁻³, wood ~10⁻², plastics 10⁻²–10⁻¹, rubber ≥ 10⁻¹ (Cremer, Heckl,
  Petersson, *Structure-Borne Sound*; Rossing, *The Science of Sound*).
  The table in `synth.MATERIALS` uses "as held/mounted" values, 2–10× the
  free values, because objects on screen are touched, clamped or resting.
- **Material perception from decay.** Listeners judge material mainly from
  the decay rate relative to frequency (Wildes & Richards 1988; Klatzky,
  Pai & Krotkov 2000). Hence "material is decay, not pitch".
- **Size from pitch.** For geometrically similar objects f ∝ 1/L; listeners
  estimate size from pitch reliably (Grassi 2005, dropped balls).
- **Mode ratios.** Free–free Euler–Bernoulli beam: β = 4.730, 7.853, 10.996…
  → (β/β₁)² = 1, 2.756, 5.404, 8.933. Thin ring bending modes (Rayleigh):
  n(n²−1)/√(n²+1), n = 2, 3, 4… → 1, 2.83, 5.42, 8.77 (close to bells and
  glasses). Simply supported rectangular plate: f ∝ (m/a)² + (n/b)².
  Circular membrane: Bessel zeros j₀₁ = 2.405, j₁₁ = 3.832…
- **Contact.** Hertz contact duration τ ∝ (m²/(E*² R v))^(1/5): weakly
  speed-dependent (v^−1/5), longer for softer pairs (Johnson, *Contact
  Mechanics* 1985). A half-sine/Hann force pulse of length τ has a spectrum
  flat to ≈ 1/τ: the transient's brightness encodes hardness. The softer
  partner dominates the effective modulus E*.
- **Friction** as speed-dependent band-limited noise plus periodic bumps at
  speed/spacing follows the "scraping and rolling" models of van den Doel,
  Kry & Pai, "FoleyAutomatic" (SIGGRAPH 2001).

## Mechanisms and satisfaction

- No single paper defines "satisfying"; the design rules combine:
  causality and audio-visual binding tolerance (craft/sync.md sources),
  predictability and closure (Gestalt; Huron, *Sweet Anticipation* 2006,
  ITPRA: anticipation then a confirmed outcome is rewarding), and product
  sound quality research on "solid/premium" closure sounds (car doors:
  low-frequency body, short decay, no rattles — e.g. Parizet et al. 2008).
- Engaging click before the seat ("click-CLACK") is the standard premium
  latch design in product sound engineering: two-stage closure with a
  damped final stop.

## Firearms handling

- Fall time t = √(2h/g); bounce gaps 2v/g; restitution of brass on concrete
  measured ~0.4–0.6 in casing-ejection studies (forensic ejection-pattern
  literature). Cyclic rates 600–900 rounds/min are typical manufacturer
  specifications for automatic rifles.
- Shot anatomy (mechanical, muzzle blast, N-wave, reflections) follows
  standard acoustic ballistics (Maher, *Acoustical characterization of
  gunshots*, IEEE SAFE 2007) and common game/film practice.

## Machines

- Rotating machinery: gear-mesh frequency = teeth × shaft rate with
  sidebands at ± shaft rate from eccentricity; blade-pass = blades × shaft
  rate; slot harmonics in electric motors; magnetostriction at 2× mains
  (standard vibration diagnostics; ISO 10816/20816 practice).
- Mains: 50 Hz or 60 Hz by country (IEC 60038 / national grids).
- Procedural machines, motors, fans, wind: Farnell, *Designing Sound*
  (MIT Press 2010), chapters on machines and nature.

## Air

- Aeolian tones: f = St·u/d, St ≈ 0.2 for cylinders over 300 < Re < 2·10⁵
  (Strouhal 1878; Blevins, *Flow-Induced Vibration*).
- Aerodynamic sound of compact bodies is dipole: intensity ∝ u⁶ (Curle 1955,
  extending Lighthill 1952).
- Doppler for a moving source, stationary listener: f′ = f·c/(c + v_r).
- Air absorption: ISO 9613-1.
- Gusts: wind speed fluctuation modelled as a first-order (Ornstein–
  Uhlenbeck) process with integral time scales of seconds (wind
  engineering practice, e.g. Kaimal spectra); Beaufort scale (WMO).

## UI and desktop

- Default double-click intervals ~500 ms max (OS settings). Typing rate
  conversion: 1 WPM = 5 characters/min.
- Sound semantics (rising = positive, falling = negative; one timbre
  family): Material Design sound guidelines; Polaris; Gaver's auditory
  icons (1986, 1989).
- Gesture sound following controller velocity: interactive audio practice
  (parameter mapping; Hunt & Wanderley 2002 on mapping).

## Validation done for 0.2.0

- `se.py synth` tests: every recipe peaks at −1 dBFS; the sync contact is
  the loudest event of each mechanism; gear mesh measured at teeth × rps;
  bounce gaps follow restitution exactly; loops are sample-exact; travel
  friction ≥ 10 dB under the seat.
- Eval case `gun-reload` designed only from `families/` + `synth`:
  hit_recall 1.0, both contacts within one frame (leading), loudness error
  0.1 LU, licence completeness 1.0.
