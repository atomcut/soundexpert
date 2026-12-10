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

## Liquids

- **Minnaert resonance.** f = (1/2πr)·√(3γp₀/ρ); for air in water at
  1 atm (γ = 1.4, p₀ = 101 325 Pa, ρ = 1000 kg/m³) f·r ≈ 3.26–3.28 m·Hz
  (Minnaert 1933; Leighton, *The Acoustic Bubble* 1994). f ∝ √p₀ with depth.
- **Damping and chirp.** van den Doel, "Physically-based models for liquid
  sounds" (ACM TAP 2005): decay d = 0.13 f + 0.0072 f^1.5 s⁻¹ (viscous,
  thermal, radiation), rising pitch f(t) = f₀(1 + ξ d t), ξ ≈ 0.1. Used by
  `synth.bubble`.
- **Drop entrainment.** Regular entrainment occurs in a narrow band of
  drop diameter and impact speed (Pumphrey & Elmore 1990, J. Fluid Mech.;
  Prosperetti & Oguz 1993, Annu. Rev. Fluid Mech.).
- **Filling vessels.** Listeners track the rising air-column resonance and
  can judge time-to-full (Cabe & Pittenger 2000, J. Exp. Psych. HPP).
  Quarter-wave column f = c/(4 L_air) plus ≈ 0.6 a end correction.
- **Sloshing.** Linear first mode of a rectangular tank:
  ω² = (πg/L) tanh(πh/L) (Ibrahim, *Liquid Sloshing Dynamics* 2005).
- **Rain.** Terminal velocities by drop size: Gunn & Kinzer 1949,
  J. Meteorol.
- **Kettles.** Sub-cooled boiling noise from collapsing vapour bubbles
  peaks before the boil (Aljishi & Tatarkiewicz 1991, Am. J. Phys.).

## Fire

- **Puffing.** Buoyant diffusion flames puff at f ≈ 1.5 D^−1/2 Hz over
  ~0.03–50 m pool diameters (Cetegen & Ahmed 1993, Combust. Flame; similar
  fits by Hamins et al. 1992). `synth.r_fire` modulates roar and crackle
  density at this rate; tested to ±0.4 Hz.
- **Combustion noise.** Broadband, low-frequency, from unsteady heat
  release (Strahle 1978, Prog. Energy Combust. Sci.).
- **Crackle.** Burst sizes in crackling systems follow power laws (Sethna,
  Dahmen & Myers 2001, Nature); the synth draws Pareto(α = 1.5) amplitudes
  and thins a Poisson process by the puffing envelope.
- Procedural fire layers (roar, crackle, hiss): Farnell, *Designing
  Sound* 2010.

## Electricity

- **Hum.** Magnetostriction at 2× mains and harmonics (IEC 60076-10,
  transformer sound levels).
- **Arc buzz.** A discharge radiates sound ∝ d(power)/dt (the plasma or
  "singing arc" loudspeaker; Bastien 1987, J. Phys. D). An AC arc
  re-ignites each current zero → fundamental 2× mains; `synth.r_arc`
  differentiates √|sin| conductance and is tested at 120 Hz for 60 Hz mains.
- **Breakdown.** ≈ 3 MV/m in air at 1 atm (Paschen curve, mm gaps).
- **Thunder.** Few 1969 (J. Geophys. Res.): spectrum and channel-length
  rumble; Rakov & Uman, *Lightning* 2003.
- **Welding.** Short-circuit (dip) transfer 20–200 shorts/s: AWS *Welding
  Handbook*.
- **Dispersion chirp.** Bending-wave phase speed ∝ √f in thin plates and
  wires (Cremer, Heckl, Petersson, *Structure-Borne Sound*).

## Vehicles

- **Firing frequency.** 4-stroke: n_cyl × rpm/120; 2-stroke: n_cyl ×
  rpm/60; half engine orders from cylinder-to-cylinder variation (Heywood,
  *Internal Combustion Engine Fundamentals* 1988). Tested: 4 cyl at
  3000 rpm → 100 Hz period; imbalance adds 75 Hz half-order content
  absent from an even engine.
- **Exhaust.** Quarter-wave pipe modes with hot-gas sound speed
  c = 20.05 √T (T ≈ 620 K → ≈ 500 m/s) (Munjal, *Acoustics of Ducts and
  Mufflers* 2014).
- **Tyre–road noise.** Dominates above ≈ 40–50 km/h for cars; spectrum
  peak 700–1300 Hz; tread impact at v/pitch (Sandberg & Ejsmont, *Tyre/Road
  Noise Reference Book* 2002).
- **AVAS.** UNECE R138 (≤ 20 km/h), US FMVSS 141 (≤ 30 km/h).
- **Rotors.** Blade-pass and blade–vortex-interaction slap (Leishman,
  *Principles of Helicopter Aerodynamics* 2006).

## Footsteps and cloth

- **Cadence.** ≈ 100 steps/min marks moderate walking; typical adult
  100–120 (Tudor-Locke et al. 2019, Br. J. Sports Med.); running 150–180
  (Heiderscheit et al. 2011, Med. Sci. Sports Exerc.).
- **Phases.** Loading response (heel strike → foot flat) ≈ 0–10 % of the
  gait cycle (Perry & Burnfield, *Gait Analysis* 2010) → 60–110 ms at
  walking cadence; the synth default is 70 ms.
- **Variability.** Stride-interval CV 2–3 % in healthy adults (Hausdorff
  et al. 1995, J. Appl. Physiol.).
- **Force.** Vertical ground reaction ≈ 1.1–1.3 BW walking, 2–3 BW running
  (Cavanagh & Lafortune 1980, J. Biomech.).
- **Perception.** Listeners recover walker gender, shoe and surface from
  footsteps (Li, Logan & Pastore 1991, JASA).
- **Granular surfaces.** Stochastic particle models (Cook 1997, PhISM).
- **Friction and creak.** Stick-slip mechanics (Akay 2002, JASA).

## Creatures and vocals

- **Source-filter.** Fant 1960. Glottal pulse: Rosenberg 1971 (JASA);
  formant cascade: Klatt 1980 (JASA). `synth.r_voice` uses both.
- **Formants and size.** Uniform tube F_n = (2n−1)c/(4L); formant
  dispersion predicts body size (Fitch 1997, JASA; Reby & McComb 2003,
  Anim. Behav.); humans hear size from vocal-tract length (Smith, Patterson
  et al. 2005, JASA). Vowel targets: Peterson & Barney 1952.
- **f0 ranges.** Titze, *Principles of Voice Production* 1994.
- **Nonlinear phenomena.** Fitch, Neubauer & Herzel 2002 (Anim. Behav.);
  scream roughness 30–150 Hz (Arnal et al. 2015, Curr. Biol.).
- **Motivation-structural rules.** Morton 1977 (Am. Nat.).
- **Infrasound.** Elephant rumbles by flow-induced fold vibration (Herbst
  et al. 2012, Science). Cricket chirp rate vs temperature: Dolbear 1897.

## Validation done for 0.2.0

- `se.py synth` tests: every recipe peaks at −1 dBFS; the sync contact is
  the loudest event of each mechanism; gear mesh measured at teeth × rps;
  bounce gaps follow restitution exactly; loops are sample-exact; travel
  friction ≥ 10 dB under the seat.
- Eval case `gun-reload` designed only from `families/` + `synth`:
  hit_recall 1.0, both contacts within one frame (leading), loudness error
  0.1 LU, licence completeness 1.0.

## Validation added with the liquids … creatures families

- `se.py synth` tests: bubble rings at 3.26/r (±2 %) and decays at van den
  Doel's d (±0.03 ratio); pour column energy moves from c/(4L·0.9) early to
  the high column late; fire envelope peaks at 1.5/√D; AC arc period =
  1/(2 × mains); engine period = 120/(n_cyl × rpm) and imbalance adds
  half-order lines; footsteps keep 60/cadence with heel ≥ 1.5× forefoot and
  hard soles brighter than soft; nylon brighter than wool; voice period
  1/f0, F1 ≥ 10 dB over the F1–F2 valley at 17.5 cm and at 35 cm.
