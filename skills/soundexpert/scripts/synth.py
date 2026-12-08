"""Physically-modelled procedural sounds for `se.py synth`. Python 3 standard library only.

Every recipe is an exciter driving a resonator, so the numbers in a brief map
to the numbers in the sound:

  contact pulse (Hertz contact time) -> modal body (material loss factor, shape ratios)
  friction / turbulence noise        -> filters whose cutoff follows speed
  rpm, teeth, blades                 -> mesh and blade-pass frequencies
  drop height, restitution           -> bounce times  t_k = 2 v_k / g,  v_k+1 = e v_k
  speed, distance                    -> Doppler  f' = f c / (c + v_r),  level ~ 1/r
  wind speed, wire diameter          -> Aeolian tone  f = St u / d  (St ~ 0.2)

Models and constants: references/families/README.md ("The physics kernel").
"""
import math
import random
import struct
import wave

SR = 48000
C_AIR = 343.0
G = 9.81
TAU = 2 * math.pi

# Loss factor eta (as held or mounted, not free-free), Hertz contact time at
# nominal speed, fundamental of a ~5 cm part (size 1), default shape.
# Modal decay: amplitude ~ exp(-pi f eta t)  ->  T60 = 2.2 / (f eta).
MATERIALS = {
    "steel":     dict(eta=0.002,  tau_ms=0.08, f0=2400, shape="bar"),
    "iron":      dict(eta=0.004,  tau_ms=0.15, f0=700,  shape="plate"),
    "aluminium": dict(eta=0.003,  tau_ms=0.08, f0=2000, shape="plate"),
    "brass":     dict(eta=0.0008, tau_ms=0.06, f0=4200, shape="bar"),
    "glass":     dict(eta=0.0015, tau_ms=0.05, f0=1800, shape="shell"),
    "ceramic":   dict(eta=0.002,  tau_ms=0.06, f0=2200, shape="shell"),
    "wood":      dict(eta=0.012,  tau_ms=0.5,  f0=700,  shape="plate"),
    "plastic":   dict(eta=0.03,   tau_ms=0.25, f0=1500, shape="plate"),
    "rubber":    dict(eta=0.15,   tau_ms=3.0,  f0=300,  shape="plate"),
    "concrete":  dict(eta=0.05,   tau_ms=0.3,  f0=500,  shape="plate"),
}


def ratios(shape, n=8):
    """Mode frequency ratios from textbook solutions."""
    if shape == "bar":  # free-free Euler-Bernoulli beam: (beta_k / beta_1)^2
        betas = [4.7300, 7.8532, 10.9956, 14.1372, 17.2788, 20.4204, 23.5619, 26.7035]
        return [(b / betas[0]) ** 2 for b in betas[:n]]
    if shape == "plate":  # simply supported rectangular plate, aspect 1:1.37
        fs = sorted({(m * m + (k / 1.37) ** 2) for m in range(1, 5) for k in range(1, 5)})
        return [f / fs[0] for f in fs[:n]]
    if shape == "shell":  # thin ring / bell / glass bending modes (Rayleigh)
        fs = [k * (k * k - 1) / math.sqrt(k * k + 1) for k in range(2, 2 + n)]
        return [f / fs[0] for f in fs]
    if shape == "membrane":  # circular membrane, Bessel zeros j_mn / j_01
        z = [2.405, 3.832, 5.136, 5.520, 6.380, 7.016, 7.588, 8.417]
        return [v / z[0] for v in z[:n]]
    return [float(k) for k in range(1, n + 1)]  # string / tube: harmonic


def ns(s):
    return max(1, int(round(s * SR)))


def zeros(seconds):
    return [0.0] * ns(seconds)


def add(dst, src, at_s=0.0, gain=1.0):
    i0 = int(round(at_s * SR))
    n = len(dst)
    for k, v in enumerate(src):
        i = i0 + k
        if i >= n:
            break
        if i >= 0:
            dst[i] += v * gain
    return dst


def white(rng, n):
    r = rng.random
    return [r() * 2 - 1 for _ in range(n)]


def pink(rng, n):
    """Paul Kellet's economy pink filter on white noise (-3 dB/oct, +-0.5 dB)."""
    b0 = b1 = b2 = 0.0
    out = [0.0] * n
    r = rng.random
    for i in range(n):
        w = r() * 2 - 1
        b0 = 0.99765 * b0 + w * 0.0990460
        b1 = 0.96300 * b1 + w * 0.2965164
        b2 = 0.57000 * b2 + w * 1.0526913
        out[i] = (b0 + b1 + b2 + w * 0.1848) * 0.2
    return out


def svf(x, f, q=0.707, mode="lp", block=16):
    """Zavalishin TPT state-variable filter; stable under modulation.
    f: Hz, or a list (one value per sample) for a moving cutoff."""
    out = [0.0] * len(x)
    k = 1.0 / q
    moving = isinstance(f, list)

    def coef(fc):
        fc = min(max(fc, 10.0), SR * 0.45)
        g = math.tan(math.pi * fc / SR)
        a1 = 1.0 / (1.0 + g * (g + k))
        return a1, g * a1, g * g * a1

    a1, a2, a3 = coef(f[0] if moving else f)
    ic1 = ic2 = 0.0
    lp, bp = mode == "lp", mode == "bp"
    for i, v in enumerate(x):
        if moving and i % block == 0:
            a1, a2, a3 = coef(f[i])
        v3 = v - ic2
        v1 = a1 * ic1 + a2 * v3
        v2 = ic2 + a2 * ic1 + a3 * v3
        ic1 = 2 * v1 - ic1
        ic2 = 2 * v2 - ic2
        out[i] = v2 if lp else (k * v1 if bp else v - k * v1 - v2)
    return out


class Body:
    """A modal resonator: the object that rings when something excites it."""

    def __init__(self, material="steel", size=1.0, damp=1.0, rng=None, modes=7, shape=None):
        m = MATERIALS[material]
        self.material = material
        self.eta = m["eta"] * damp
        self.tau = m["tau_ms"] / 1000.0
        f0 = m["f0"] / max(size, 1e-3)  # geometric scaling: f ~ 1/L
        self.modes = []
        for i, r in enumerate(ratios(shape or m["shape"], modes)):
            tol = rng.uniform(-0.012, 0.012) if rng else 0.0  # manufacturing tolerance
            f = f0 * r * (1 + tol)
            if f > 0.45 * SR:
                break
            a = (rng.uniform(0.45, 1.0) if rng else 1.0) / math.sqrt(1 + i)  # strike position
            self.modes.append((f, a))

    def t60(self):
        return 2.2 / (self.modes[0][0] * self.eta) if self.modes else 0.0

    def ring(self, exc):
        out = [0.0] * len(exc)
        for f, a in self.modes:
            w = TAU * f / SR
            r = math.exp(-math.pi * f * self.eta / SR)
            c, r2, g = 2 * r * math.cos(w), r * r, a * math.sin(w)
            y1 = y2 = 0.0
            for i, v in enumerate(exc):
                y = g * v + c * y1 - r2 * y2
                y2, y1 = y1, y
                out[i] += y
        return out


def contact(exc, t_s, vel=1.0, tau_s=1e-4, rng=None, grit=0.0):
    """Unit-area Hann force pulse. Hertz: contact time ~ v^-1/5, so harder = brighter."""
    tau = tau_s * max(vel, 1e-3) ** -0.2
    L = max(2, int(tau * SR))
    i0 = int(round(t_s * SR))
    s = 2.0 / L
    for k in range(L):
        i = i0 + k
        if 0 <= i < len(exc):
            w = 0.5 - 0.5 * math.cos(TAU * (k + 0.5) / L)
            n = (rng.random() * 2 - 1) * grit if rng else 0.0
            exc[i] += vel * s * w * (1 + n)


def friction(exc, t0, dur, vel, rng, level=0.04, rough_hz=0.0):
    """Sliding contact: noise whose bandwidth and level follow speed vel(u), u in 0..1.
    rough_hz > 0 adds surface bumps (machining marks, teeth) at rough_hz * speed."""
    n = ns(dur)
    i0 = int(round(t0 * SR))
    y = 0.0
    ph = 0.0
    for k in range(n):
        u = k / n
        v = max(0.0, vel(u))
        fc = 300 + 7000 * v
        a = 1 - math.exp(-TAU * fc / SR)
        y += a * ((rng.random() * 2 - 1) - y)
        s = y * level * v
        if rough_hz:
            ph += rough_hz * v / SR
            if ph >= 1.0:
                ph -= 1.0
                s += level * 1.2 * v * (0.6 + 0.4 * rng.random())
        i = i0 + k
        if 0 <= i < len(exc):
            exc[i] += s


def bounces(h, e, rng, tumble=0.0, max_n=14):
    """Drop from h metres with restitution e: [(t_rel, v_rel)]. Tumble jitters e per hit."""
    v0 = v = math.sqrt(2 * G * max(h, 1e-3))
    t, out = 0.0, [(0.0, 1.0)]
    while len(out) < max_n:
        ee = min(0.95, max(0.05, e * (1 + tumble * (rng.random() * 2 - 1))))
        v *= ee
        dt = 2 * v / G
        if v < 0.04 * v0 or dt < 0.004:
            break
        t += dt
        out.append((t, v / v0))
    return out


def env_smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def mixl(*pairs):
    n = max(len(s) for s, _ in pairs)
    out = [0.0] * n
    for s, g in pairs:
        for i, v in enumerate(s):
            out[i] += v * g
    return out


def sine_burst(f0, f1, dur, decay, amp=1.0):
    """Sine gliding f0->f1 (exponential) with exp(-t*decay) envelope."""
    n = ns(dur)
    out = [0.0] * n
    ph = 0.0
    for i in range(n):
        u = i / n
        f = f0 * (f1 / f0) ** u
        ph += TAU * f / SR
        out[i] = amp * math.sin(ph) * math.exp(-i / SR * decay)
    return out


# --------------------------------------------------------------- mechanisms

def r_impact(rng, p):
    body = Body(p["material"], p["size"], p["damp"], rng)
    surf = Body(p["surface"], 4.0, 1.0, rng, modes=5) if p["surface"] != "none" else None
    hits = bounces(p["height"], p["restitution"], rng, p["tumble"]) if p["restitution"] > 0 else [(0.0, 1.0)]
    tau = max(body.tau, surf.tau if surf else 0.0)  # softer partner dominates contact time
    t0 = 0.005
    dur = t0 + hits[-1][0] + min(body.t60(), 2.5) + 0.05
    eb, es = zeros(dur), zeros(dur)
    for t, v in hits:
        contact(eb, t0 + t, v, tau, rng, 0.2)
        contact(es, t0 + t, v * 0.6, tau, rng, 0.2)
    sig = body.ring(eb)
    if surf:
        sig = mixl((sig, 1.0), (surf.ring(es), 0.5))
    return sig, sig, t0, {"hits": [round(t0 + t, 4) for t, _ in hits]}


def r_shell(rng, p):
    t0 = 0.005
    hits_all, sig = [], [0.0]
    for c in range(int(p["count"])):
        off = 0.0 if c == 0 else rng.uniform(0.03, 0.14) * c
        q = dict(material="brass", size=p["size"] * rng.uniform(0.97, 1.03), damp=1.0, surface=p["surface"],
                 height=p["height"] * rng.uniform(0.85, 1.1), restitution=p["restitution"], tumble=p["tumble"])
        s, _, _, m = r_impact(rng, q)
        if len(s) + ns(off) > len(sig):
            sig = sig + [0.0] * (len(s) + ns(off) - len(sig))
        add(sig, s, off, rng.uniform(0.7, 1.0) if c else 1.0)
        hits_all += [round(h + off, 4) for h in m["hits"]]
    return sig, sig, t0, {"hits": sorted(hits_all)}


def r_latch(rng, p):
    part = Body(p["material"], p["size"], p["damp"], rng)
    housing = Body(p["material"], p["size"] * 2.2, p["damp"] * 1.5, rng, modes=5)
    t0, tr = 0.01, p["travel_ms"] / 1000.0
    seat = t0 + tr
    dur = seat + min(part.t60(), 1.2) + 0.05
    ep, eh = zeros(dur), zeros(dur)
    friction(ep, t0, tr, lambda u: math.sin(math.pi * min(u, 0.999)) ** 0.5, rng, 0.012)
    contact(ep, t0 + tr * 0.62, 0.35, part.tau, rng)       # pawl rides over the detent
    contact(ep, seat, 1.0, part.tau, rng, 0.1)              # seat: the lock
    contact(eh, seat, 0.8, housing.tau, rng)
    contact(ep, seat + 0.006, 0.18, part.tau, rng)          # settle micro-bounce
    sig = mixl((part.ring(ep), 1.0), (housing.ring(eh), 0.7))
    return sig, sig, seat, {"detent": round(t0 + tr * 0.62, 4), "seat": round(seat, 4)}


def r_ratchet(rng, p):
    pawl = Body(p["material"], 0.5, 4.0, rng)
    housing = Body(p["housing"], 2.0, 2.0, rng, modes=5)
    t, times = 0.01, []
    while t < p["duration"]:
        times.append(t)
        rate = max(1.0, p["rate_hz"] + p["accel"] * t)
        t += (1.0 / rate) * (1 + p["jitter"] * (rng.random() * 2 - 1))
    dur = p["duration"] + 0.25
    ep, eh = zeros(dur), zeros(dur)
    for i, tc in enumerate(times):
        nxt = times[i + 1] if i + 1 < len(times) else tc + 0.05
        friction(ep, tc + 0.002, (nxt - tc) * 0.6, lambda u: u, rng, 0.006)  # pawl rides up the tooth
        v = 0.7 * (1 + 0.12 * (rng.random() * 2 - 1))
        contact(ep, tc, v, pawl.tau, rng, 0.15)
        contact(eh, tc, v * 0.5, housing.tau, rng)
    sig = mixl((pawl.ring(ep), 1.0), (housing.ring(eh), 0.8))
    return sig, sig, times[0], {"clicks": [round(x, 4) for x in times]}


def r_rack(rng, p):
    slide = Body("steel", p["size"], p["damp"], rng)
    frame = Body("steel", p["size"] * 2.4, p["damp"] * 1.6, rng, modes=6)
    t0 = 0.01
    back, gap, fwd = p["back_ms"] / 1e3, p["gap_ms"] / 1e3, p["fwd_ms"] / 1e3
    rear = t0 + back
    home = rear + gap + fwd
    dur = home + min(frame.t60(), 1.0) + 0.1
    es, ef = zeros(dur), zeros(dur)
    contact(es, t0, 0.35, slide.tau, rng)                                   # unlock
    friction(es, t0, back, lambda u: math.sin(math.pi * min(u, .98)) ** .7, rng, 0.025, rough_hz=900)
    contact(es, rear, 0.6, slide.tau, rng, 0.15)                            # rear stop
    contact(ef, rear, 0.3, frame.tau, rng)
    friction(es, rear + gap, fwd, lambda u: 0.3 + u, rng, 0.03, rough_hz=900)  # spring drives it home
    contact(es, home, 1.4, slide.tau, rng, 0.2)                             # slam into battery
    contact(ef, home, 1.0, frame.tau, rng, 0.1)
    contact(es, home + 0.005, 0.25, slide.tau, rng)
    thump = sine_burst(140 / p["size"], 90 / p["size"], 0.12, 40, 0.5)
    sig = mixl((slide.ring(es), 1.0), (frame.ring(ef), 0.8))
    add(sig, thump, home)
    return sig, sig, home, {"unlock": t0, "rear": round(rear, 4), "home": round(home, 4)}


def r_pump(rng, p):
    steel = Body("steel", 1.6, 3.0, rng)
    fore = Body("wood", 2.2, 1.2, rng, modes=5)
    t0 = 0.01
    back, gap, fwd = p["back_ms"] / 1e3, p["gap_ms"] / 1e3, p["fwd_ms"] / 1e3
    rear = t0 + back
    front = rear + gap + fwd
    dur = front + 0.6
    es, ew = zeros(dur), zeros(dur)
    for s0, ln, end, v in ((t0, back, rear, 0.8), (rear + gap, fwd, front, 1.2)):
        friction(es, s0, ln, lambda u: math.sin(math.pi * min(u, .98)) ** .5, rng, 0.02, rough_hz=600)
        friction(ew, s0, ln, lambda u: 0.6, rng, 0.012)
        contact(es, end, v, steel.tau, rng, 0.2)
        contact(ew, end, v * 0.6, fore.tau, rng)
    sig = mixl((steel.ring(es), 1.0), (fore.ring(ew), 0.9))
    return sig, sig, front, {"rear": round(rear, 4), "front": round(front, 4)}


def r_mag(rng, p):
    mag = Body("plastic", 2.0, 1.0, rng, modes=6)
    well = Body("steel", 1.3, 2.5, rng)
    catch = Body("steel", 0.45, 4.0, rng)
    t0 = 0.01
    if p["action"] == "eject":
        fall = math.sqrt(2 * p["height"] / G)
        release = t0 + 0.012
        land = release + 0.06 + fall
        hits = bounces(p["height"], 0.3, rng, 0.3, 5)
        dur = land + hits[-1][0] + 0.5
        em, ew, ec = zeros(dur), zeros(dur), zeros(dur)
        contact(ec, t0, 0.6, catch.tau, rng)                                 # button press
        contact(ec, release, 0.5, catch.tau, rng)                            # catch lets go
        friction(em, release, 0.06, lambda u: u, rng, 0.04)                  # slides out
        for t, v in hits:
            contact(em, land + t, v, MATERIALS["concrete"]["tau_ms"] / 1e3, rng, 0.2)
        sig = mixl((mag.ring(em), 1.0), (well.ring(ew), 0.6), (catch.ring(ec), 0.8))
        return sig, sig, t0, {"button": t0, "release": round(release, 4), "land": round(land, 4)}
    sl = p["slide_ms"] / 1e3
    seat = t0 + sl
    dur = seat + 0.6
    em, ew, ec = zeros(dur), zeros(dur), zeros(dur)
    friction(em, t0, sl, lambda u: 0.4 + 0.6 * u, rng, 0.012, rough_hz=400)
    friction(ew, t0, sl, lambda u: 0.4 + 0.6 * u, rng, 0.006)
    contact(em, seat, 1.0, mag.tau, rng, 0.1)
    contact(ew, seat, 0.9, well.tau, rng, 0.1)
    contact(ec, seat + 0.004, 0.9, catch.tau, rng)                           # catch snaps in
    sig = mixl((mag.ring(em), 1.0), (well.ring(ew), 0.8), (catch.ring(ec), 0.9))
    return sig, sig, seat, {"seat": round(seat, 4), "catch": round(seat + 0.004, 4)}


# --------------------------------------------------------------- machines

def r_motor(rng, p):
    """Shaft at rpm(t): slot whine slots*rpm/60, gear mesh teeth*rpm/60 with shaft-rate
    sidebands and tooth rattle, magnetostriction hum at 2x mains."""
    dur = p["duration"]
    n = ns(dur)
    up, down = max(p["spin_up"], 1e-3), max(p["spin_down"], 1e-3)
    nz = white(rng, n)
    rat = svf(nz, 2600, 1.2, "bp")
    out = [0.0] * n
    ph = 0.0
    hum_f = 2 * p["mains"]
    for i in range(n):
        t = i / SR
        e = env_smooth(t / up) * (1 - env_smooth((t - (dur - down)) / down)) if p["spin_down"] > 0 else env_smooth(t / up)
        ph += TAU * p["rpm"] * e / 60 / SR
        s = 0.0
        if p["slots"]:
            s += e * e * 0.35 * (math.sin(p["slots"] * ph) + 0.4 * math.sin(2 * p["slots"] * ph))
        if p["teeth"]:
            mesh = p["teeth"] * ph
            s += e * e * 0.4 * (math.sin(mesh) + 0.45 * math.sin(2 * mesh) + 0.2 * math.sin(3 * mesh)) * (1 + 0.3 * math.sin(ph))
            s += e * p["rattle"] * 2.5 * rat[i] * (0.5 + 0.5 * math.cos(mesh)) ** 8
        if p["mains"]:
            s += 0.12 * min(1.0, t / 0.02) * (math.sin(TAU * hum_f * t) + 0.35 * math.sin(TAU * 2 * hum_f * t))
        out[i] = s
    return out, out, 0.0, {}


def r_hiss(rng, p):
    """Pneumatic release: solenoid click, then a jet whose level and centre fall as the
    reservoir empties (exponential blow-down, centre ~ sqrt(pressure))."""
    t0 = 0.005
    dur = t0 + p["duration"] + 0.05
    n = ns(dur)
    valve = Body("steel", 0.7, 3.0, rng)
    ev = zeros(dur)
    contact(ev, t0, 0.8, valve.tau, rng)
    taud = p["duration"] / 3.0
    pr = [0.0 if i / SR < t0 else math.exp(-(i / SR - t0) / taud) * min(1.0, (i / SR - t0) / 0.003) for i in range(n)]
    nz = white(rng, n)
    hp = svf(nz, 900, 0.7, "hp")
    bp = svf(nz, [p["pitch"] * math.sqrt(max(v, 1e-4)) for v in pr], 0.9, "bp")
    jet = [(0.6 * hp[i] + 0.8 * bp[i]) * pr[i] for i in range(n)]
    sig = mixl((jet, 0.5), (valve.ring(ev), 0.6))
    return sig, sig, t0, {}


def r_press(rng, p):
    """Stamping / hydraulic press at spm strokes per minute: descent whine + hiss,
    die impact (iron frame, steel sheet ring, sub thump), release hiss."""
    period = 60.0 / p["spm"]
    first = 0.55
    loop_len = period * p["cycles"]
    dur = loop_len + 1.5
    frame = Body("iron", p["size"] * 2.5, 1.5, rng, modes=7)
    sheet = Body("steel", p["size"] * 3.0, 0.6, rng, modes=8, shape="plate")
    ef, es = zeros(dur), zeros(dur)
    out = zeros(dur)
    impacts = []
    for c in range(int(p["cycles"])):
        ti = first + c * period
        impacts.append(round(ti, 4))
        v = 1.0 + 0.06 * (rng.random() * 2 - 1)
        contact(ef, ti, v, frame.tau, rng, 0.3)
        contact(es, ti, v, sheet.tau, rng, 0.3)
        add(out, sine_burst(58 / p["size"], 34 / p["size"], 0.45, 9, 0.9), ti)
        dn = 0.4
        whine = sine_burst(170, 260, dn, 0, 0.06)
        hs = svf(white(rng, ns(dn)), 3500, 0.8, "bp")
        add(out, [whine[i] + 0.12 * hs[i] * (i / len(hs)) for i in range(len(hs))], ti - dn)
        rl = svf(white(rng, ns(0.35)), 4500, 0.7, "bp")
        add(out, [v_ * 0.25 * math.exp(-i / SR * 9) for i, v_ in enumerate(rl)], ti + 0.22)
    out = mixl((out, 1.0), (frame.ring(ef), 0.9), (sheet.ring(es), 0.5))
    return out, out, first, {"impacts": impacts, "period_s": round(period, 4), "loop_s": round(loop_len, 4)}


def r_conveyor(rng, p):
    """Belt at speed m/s over rollers spaced pitch m: splice clacks at speed/pitch Hz,
    belt rumble, drive hum, Poisson item thunks."""
    dur = p["duration"]
    roller = Body("steel", 1.5, 3.0, rng, modes=6)
    item = Body("wood", 2.0, 3.0, rng, modes=5)
    er, ei = zeros(dur + 0.5), zeros(dur + 0.5)
    rate = p["speed"] / p["pitch"]
    t = rng.uniform(0, 1 / rate)
    while t < dur:
        contact(er, t, 0.5 * (1 + 0.3 * (rng.random() * 2 - 1)), roller.tau, rng, 0.2)
        t += (1 / rate) * (1 + 0.04 * (rng.random() * 2 - 1))
    t = 0.0
    while p["items"] > 0:
        t += rng.expovariate(p["items"])
        if t >= dur:
            break
        contact(ei, t, rng.uniform(0.5, 1.0), item.tau, rng, 0.3)
    n = len(er)
    rum = svf(pink(rng, n), 220, 0.7, "lp")
    out = mixl((roller.ring(er), 0.8), (item.ring(ei), 0.9), (rum, 1.2))
    hz = 2 * p["mains"]
    for i in range(n):
        out[i] += 0.05 * math.sin(TAU * hz * i / SR)
    return out, out, 0.0, {"clack_hz": round(rate, 3)}


def r_hum(rng, p):
    """Transformer magnetostriction: 2x mains and harmonics; buzz = saturated, rectified edge."""
    n = ns(p["duration"])
    f = 2 * p["mains"]
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        s = sum(math.sin(TAU * k * f * t) / k ** 1.5 for k in range(1, 7))
        out[i] = s
    if p["buzz"] > 0:
        bz = [math.tanh(8 * math.sin(TAU * f * i / SR)) for i in range(n)]
        bz = svf(bz, 1200, 0.7, "hp")
        out = mixl((out, 1.0), (bz, p["buzz"]))
    return out, out, 0.0, {}


# --------------------------------------------------------------- air

def r_whoosh(rng, p):
    """Aeroacoustic pass-by or swing. Broadband turbulence brightens with speed; an Aeolian
    tone at St*v/D; Doppler on both; level ~ 1/r (pass) or ~ v^3 (swing, dipole)."""
    dur = p["duration"]
    n = ns(dur)
    t0 = dur * p["peak"]
    v, d, D = p["speed"], p["distance"], p["diameter"]
    fc_b, fc_t, amp, pan = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
    w = dur * 0.18
    for i in range(n):
        t = i / SR
        if p["mode"] == "swing":
            vt = v * math.exp(-((t - t0) / w) ** 2)
            vr = 0.0
            a = (vt / v) ** 3
            pn = max(-1.0, min(1.0, (t - t0) / (2.5 * w))) * p["width"]
        else:
            vt = v
            x = v * (t - t0)
            r = math.hypot(x, d)
            vr = v * x / r
            a = d / r
            pn = (x / r) * p["width"]
        dop = C_AIR / (C_AIR + vr)
        fc_b[i] = min(16000.0, (500 + 110 * vt) * dop)
        fc_t[i] = max(60.0, 0.2 * max(vt, 0.5) / D * dop)
        amp[i] = a
        pan[i] = pn
    src = pink(rng, n)
    broad = svf(svf(src, fc_b, 0.6, "lp"), 120, 0.7, "hp")
    tone = svf(white(rng, n), fc_t, 0.8 + 14 * p["tone"], "bp")
    L, R = [0.0] * n, [0.0] * n
    tb, tt = 1.0 - 0.6 * p["tone"], 1.2 * p["tone"]
    for i in range(n):
        s = amp[i] * (tb * broad[i] + tt * tone[i])
        th = (pan[i] + 1) * math.pi / 4
        L[i], R[i] = s * math.cos(th), s * math.sin(th)
    return L, R, t0, {"peak": round(t0, 4)}


def ou(rng, n_blocks, tau_blocks, sigma):
    """Ornstein-Uhlenbeck process: mean-reverting random walk (gusts)."""
    x, out = 0.0, []
    a = math.exp(-1.0 / max(tau_blocks, 1e-6))
    s = sigma * math.sqrt(1 - a * a)
    for _ in range(n_blocks):
        x = a * x + s * rng.gauss(0, 1)
        out.append(x)
    return out


def upsample(blocks, block, n):
    out = [0.0] * n
    for i in range(n):
        j = i / block
        k = int(j)
        f = j - k
        a = blocks[min(k, len(blocks) - 1)]
        b = blocks[min(k + 1, len(blocks) - 1)]
        out[i] = a + (b - a) * f
    return out


def r_wind(rng, p):
    """Wind is silent until it meets something. Speed u(t) = mean*(1 + gust*OU(tau 2.5 s)).
    Bed: broadband, level ~ u^2, brighter with u. Whistle: Aeolian tones of two wires
    f = 0.2 u / d. Foliage: high rustle with fast flutter, level ~ u^1.5."""
    dur = p["duration"]
    n = ns(dur)
    blk = 64
    nb = n // blk + 2
    g = ou(rng, nb, 2.5 * SR / blk, p["gust"])
    u = upsample([max(0.3, p["speed"] * (1 + x)) for x in g], blk, n)
    fl = upsample([math.exp(x) for x in ou(rng, nb, 0.08 * SR / blk, 0.5)], blk, n)
    um = p["speed"]
    inner = p["interior"] > 0.5
    bed = svf(pink(rng, n), [(90 if inner else 160) + (25 if inner else 45) * x for x in u], 0.7, "lp")
    wn = white(rng, n)
    d1, d2 = p["wire_mm"] / 1000.0, p["wire_mm"] / 1000.0 * 1.63
    q = 40 if inner else 22
    w1 = svf(wn, [0.2 * x / d1 for x in u], q, "bp")
    w2 = svf(wn, [0.2 * x / d2 for x in u], q, "bp")
    lv = svf(white(rng, n), 2500, 0.6, "hp")
    L, R = [0.0] * n, [0.0] * n
    for i in range(n):
        r = u[i] / um
        s = bed[i] * 2.2 * r * r
        thr = max(0.0, r - 0.6)
        s += p["whistle"] * 6.0 * thr ** 3 * (w1[i] + 0.6 * w2[i])
        lf = p["leaves"] * 0.25 * r ** 1.5 * fl[i] * lv[i]
        L[i] = s + lf
        R[i] = s * 0.97 + lf * 0.6
    # decorrelate foliage: it surrounds you
    R = [R[i] + 0.4 * p["leaves"] * 0.25 * (u[i] / um) ** 1.5 * fl[i] * lv[i - 331] for i in range(n)]
    return L, R, 0.0, {}


# --------------------------------------------------------------- interface

def r_click(rng, p):
    """Mouse / trackpad-button microswitch: press then release (softer, slightly higher)."""
    sw = Body("steel", 0.3, 8.0, rng)
    shell = Body("plastic", p["size"], 1.0, rng, modes=6)
    t0 = 0.004
    rel = t0 + p["release_ms"] / 1e3
    dur = rel + 0.08
    es, eh = zeros(dur), zeros(dur)
    contact(es, t0, 1.0, 5e-5, rng)
    contact(eh, t0, 0.8, shell.tau, rng)
    if p["release_ms"] > 0:
        contact(es, rel, 0.5, 4e-5, rng)
        contact(eh, rel, 0.3, shell.tau, rng)
    sig = mixl((sw.ring(es), p["bright"]), (shell.ring(eh), 1.0))
    return sig, sig, t0, {"press": t0, "release": round(rel, 4)}


def r_key(rng, p):
    """Keyboard key: (clicky jacket) -> bottom-out on plate/case -> top-out on release."""
    cap = Body("plastic", 0.8 * (1.6 if p["key"] in ("space", "enter") else 1.0), 1.0, rng)
    case = Body("plastic", 2.6, 1.4, rng, modes=5)
    t0 = 0.006
    top = t0 + p["release_ms"] / 1e3
    dur = top + 0.08
    ec, ek = zeros(dur), zeros(dur)
    ex = zeros(dur)
    if p["switch"] == "clicky":
        jack = Body("steel", 0.35, 6.0, rng)
        contact(ex, t0 - 0.003, 1.2, 4e-5, rng)
    if p["switch"] == "tactile":
        contact(ec, t0 - 0.004, 0.2, cap.tau, rng)
    contact(ec, t0, 1.0, cap.tau, rng, 0.1)
    contact(ek, t0, 0.9, case.tau, rng)
    contact(ec, top, 0.35, cap.tau, rng)
    if p["key"] == "space":
        stab = Body("steel", 0.6, 3.0, rng)
        es = zeros(dur)
        for dt in (0.0015, 0.004, 0.0075):
            contact(es, t0 + dt, rng.uniform(0.1, 0.25), stab.tau, rng)
        stab_sig = stab.ring(es)
    sig = mixl((cap.ring(ec), 1.0), (case.ring(ek), 0.9))
    if p["switch"] == "clicky":
        sig = mixl((sig, 1.0), (jack.ring(ex), 0.8))
    if p["key"] == "space":
        sig = mixl((sig, 1.0), (stab_sig, 0.5))
    return sig, sig, t0, {"bottom": t0, "top": round(top, 4)}


def tuned_tick(f, decay_ms, amp=1.0, dur=None):
    """Two-partial 'marimba-glass' tick: f and 2.756 f (bar mode 2), fast decay."""
    dur = dur or decay_ms / 1e3 * 7
    n = ns(dur)
    k = 1000.0 / decay_ms
    return [amp * (math.sin(TAU * f * i / SR) + 0.25 * math.sin(TAU * f * 2.756 * i / SR) * math.exp(-i / SR * k * 2))
            * math.exp(-i / SR * k) * min(1.0, i / 24.0) for i in range(n)]


def r_tick(rng, p):
    sig = zeros(p["decay_ms"] / 1e3 * 7 + 0.01)
    add(sig, tuned_tick(p["freq"], p["decay_ms"]), 0.002)
    e = zeros(0.01)
    contact(e, 0.002, 1.0, 6e-5, rng)
    add(sig, svf(e, 4000, 0.7, "hp"), 0, p["click"] * 3)
    return sig, sig, 0.002, {}


def r_toggle(rng, p):
    """Two tuned ticks a fifth apart, up for on, down for off; sync on the second (the state lands)."""
    f, up = p["freq"], p["state"] != "off"
    a, b = (f, f * 1.5) if up else (f * 1.5, f)
    gap = p["gap_ms"] / 1e3
    sig = zeros(gap + 0.2)
    add(sig, tuned_tick(a, 22, 0.6), 0.002)
    add(sig, tuned_tick(b, 30, 1.0), 0.002 + gap)
    knob = Body("plastic", 1.2, 1.5, rng, modes=5)
    e = zeros(gap + 0.2)
    contact(e, 0.002 + gap, 0.6, knob.tau, rng)
    sig = mixl((sig, 1.0), (knob.ring(e), 0.5))
    return sig, sig, 0.002 + gap, {"start": 0.002, "land": round(0.002 + gap, 4)}


def grains(rng, n, rate_fn, grain_ms, amp_fn, freq_fn=None):
    """Poisson grain cloud: rate, amplitude and (optional) pitch follow the gesture."""
    out = [0.0] * n
    gl = max(8, int(grain_ms / 1e3 * SR))
    i = 0
    while i < n:
        u = i / n
        rate = max(rate_fn(u), 0.5)
        i += max(1, int(rng.expovariate(rate) * SR))
        if i >= n:
            break
        u = i / n
        a = amp_fn(u)
        f = freq_fn(u) if freq_fn else None
        for k in range(gl):
            j = i + k
            if j >= n:
                break
            w = 0.5 - 0.5 * math.cos(TAU * k / gl)
            s = math.sin(TAU * f * k / SR) if f else (rng.random() * 2 - 1)
            out[j] += a * w * s
    return out


def r_drag(rng, p):
    """Pick up -> drag texture (grain density ~ cursor speed) -> drop. Sync on the drop."""
    t0, D = 0.01, p["duration"]
    drop = t0 + D
    dur = drop + 0.25
    n = ns(dur)
    sig = [0.0] * n
    add(sig, sine_burst(1000, 1350, 0.05, 60, 0.5), t0)  # lift: small rising tick
    speed = lambda u: math.sin(math.pi * min(max(u, 0), 1)) ** 1.5
    tex = grains(rng, ns(D), lambda u: 20 + p["density"] * speed(u), 3.0, lambda u: 0.12 * speed(u))
    tex = svf(tex, p["bright"], 0.8, "bp")
    add(sig, tex, t0, p["texture"])
    body = Body("plastic", 2.4, 1.2, rng, modes=5)
    e = zeros(dur)
    contact(e, drop, 0.9, body.tau, rng)
    sig = mixl((sig, 1.0), (body.ring(e), 0.7))
    add(sig, sine_burst(190, 150, 0.08, 45, 0.5), drop)
    return sig, sig, drop, {"pickup": t0, "drop": round(drop, 4)}


def r_resize(rng, p):
    """Continuous resize: tonal grains whose pitch tracks size (up = grow), optional detent
    ticks, settle tick on release. Sync on the release."""
    t0, D = 0.01, p["duration"]
    end = t0 + D
    n = ns(end + 0.2)
    sig = [0.0] * n
    grow = p["direction"] != "shrink"
    lo, hi = (600.0, 1400.0) if grow else (1400.0, 600.0)
    speed = lambda u: math.sin(math.pi * min(max(u, 0), 1)) ** 1.2
    tex = grains(rng, ns(D), lambda u: 15 + p["density"] * speed(u), 6.0,
                 lambda u: 0.07 * speed(u), lambda u: lo * (hi / lo) ** u)
    add(sig, tex, t0, p["texture"])
    marks = {"start": t0, "release": round(end, 4)}
    if p["detents"] > 0:
        ds = [t0 + D * (k + 1) / (p["detents"] + 1) for k in range(int(p["detents"]))]
        for k, td in enumerate(ds):
            add(sig, tuned_tick(lo * (hi / lo) ** ((k + 1) / (p["detents"] + 1)), 10, 0.35), td)
        marks["detents"] = [round(x, 4) for x in ds]
    add(sig, tuned_tick(hi, 25, 0.6), end)
    return sig, sig, end, marks


def r_snap(rng, p):
    """Magnetic snap-to: a 25 ms rising pull into a small click."""
    t = 0.03
    sig = zeros(0.2)
    add(sig, sine_burst(500, 1700, 0.028, 0, 0.08), 0.002)
    b1, b2 = Body("plastic", 0.9, 1.0, rng, modes=5), Body("steel", 0.4, 6.0, rng)
    e1, e2 = zeros(0.2), zeros(0.2)
    contact(e1, t, 0.8, b1.tau, rng)
    contact(e2, t, 0.6, 5e-5, rng)
    sig = mixl((sig, 1.0), (b1.ring(e1), 0.8), (b2.ring(e2), 0.5))
    return sig, sig, t, {}


def r_scroll(rng, p):
    """Wheel detents with momentum: interval grows as exp(t/tau) until it stops."""
    times, t = [], 0.003
    k = 0
    while k < p["notches"]:
        times.append(t)
        rate = p["rate_hz"] * math.exp(-t / max(p["momentum_s"], 1e-3))
        if rate < 2:
            break
        t += 1.0 / rate
        k += 1
    dur = times[-1] + 0.08
    sig = zeros(dur)
    wheel = Body("plastic", 0.6, 2.0, rng, modes=5)
    e = zeros(dur)
    for i, tc in enumerate(times):
        v = (0.6 + 0.4 * (i % 2)) * (1 + 0.1 * (rng.random() * 2 - 1))
        contact(e, tc, v, 8e-5, rng)
    sig = wheel.ring(e)
    return sig, sig, times[0], {"notches": [round(x, 4) for x in times]}


# --------------------------------------------------------------- registry

P = lambda default, doc: (default, doc)  # noqa: E731

RECIPES = {
    "impact": (r_impact, "Modal impact of a material, optionally dropped and bouncing.", "METLImpt / WOODImpt / GLASImpt", dict(
        material=P("steel", "|".join(MATERIALS)), size=P(1.0, "part size, 1 = ~5 cm; f ~ 1/size"),
        damp=P(1.0, "x loss factor (hand, mounting)"), surface=P("concrete", "material it lands on, or none"),
        height=P(0.5, "drop height m (bounce timing)"), restitution=P(0.0, "0 = single hit; 0.3-0.6 bounces"),
        tumble=P(0.2, "irregularity of bounces 0..1"))),
    "shell": (r_shell, "Brass casings dropping and bouncing on a surface.", "BLLTShel", dict(
        count=P(1, "number of casings"), size=P(0.6, "casing size"), surface=P("concrete", "floor material"),
        height=P(1.2, "drop height m"), restitution=P(0.5, "bounce coefficient"), tumble=P(0.35, "irregularity"))),
    "latch": (r_latch, "Latch / lock / catch engaging: travel, detent, seat, settle.", "MECHLtch / MECHLock", dict(
        material=P("steel", "part material"), size=P(0.8, "part size"), damp=P(2.5, "x loss factor"),
        travel_ms=P(45.0, "travel before seat"))),
    "ratchet": (r_ratchet, "Ratchet / zip tie / winding: pawl clicks over teeth.", "MECHRtch", dict(
        rate_hz=P(18.0, "clicks per second"), duration=P(1.0, "s"), accel=P(0.0, "rate change Hz/s"),
        jitter=P(0.03, "timing spread: 0.01 machined, 0.1 by hand"), material=P("steel", "pawl"),
        housing=P("plastic", "housing material"))),
    "rack": (r_rack, "Pistol slide / rifle bolt rack: unlock, pull to rear, release, slam home.", "GUNMech / GUNHndl", dict(
        back_ms=P(110.0, "pull to rear"), gap_ms=P(140.0, "hold at rear"), fwd_ms=P(28.0, "spring-driven return"),
        size=P(1.4, "1.2 pistol, 2.0 rifle bolt"), damp=P(3.0, "hand damping"))),
    "pump": (r_pump, "Pump-action: back stroke + forward stroke (chk-chk).", "GUNMech / GUNShotg", dict(
        back_ms=P(85.0, "back stroke"), gap_ms=P(50.0, "turnaround"), fwd_ms=P(75.0, "forward stroke"))),
    "mag": (r_mag, "Magazine insert (slide, seat, catch) or eject (button, drop, bounce).", "GUNHndl", dict(
        action=P("insert", "insert|eject"), slide_ms=P(140.0, "insert travel"), height=P(1.0, "eject drop height m"))),
    "motor": (r_motor, "Electric motor / gearbox / spindle: slot whine, gear mesh, rattle, mains hum. Loopable.", "MOTRElec / MECHGear / MACHInd", dict(
        rpm=P(1800.0, "shaft rpm"), duration=P(3.0, "s"), spin_up=P(0.6, "s"), spin_down=P(0.6, "s; 0 = keeps running (loop)"),
        slots=P(12, "rotor slots (whine = slots*rpm/60)"), teeth=P(0, "gear teeth (mesh = teeth*rpm/60), 0 = none"),
        rattle=P(0.3, "tooth-impact rattle 0..1"), mains=P(50, "50|60 Hz hum at 2x, 0 = none"))),
    "hiss": (r_hiss, "Pneumatic / air-brake / valve release: click + blow-down jet.", "AIRHiss / TOOLPneu", dict(
        duration=P(0.6, "s"), pitch=P(5000.0, "jet centre at full pressure Hz"))),
    "press": (r_press, "Stamping / hydraulic press cycles: descent, die hit, release. Loopable.", "MACHInd", dict(
        spm=P(30.0, "strokes per minute"), cycles=P(2, "strokes"), size=P(1.0, "tonnage scale; bigger = lower"))),
    "conveyor": (r_conveyor, "Belt conveyor: roller clacks, rumble, drive hum, items. Loopable.", "MACHInd / AMBInd", dict(
        speed=P(0.6, "belt m/s"), pitch=P(0.12, "roller spacing m"), duration=P(6.0, "s"),
        items=P(0.8, "item thunks per s, 0 = none"), mains=P(50, "50|60"))),
    "hum": (r_hum, "Electrical / transformer hum (2x mains + harmonics) with buzz. Loopable.", "ELECBuzz", dict(
        mains=P(50, "50|60"), buzz=P(0.2, "rectified buzz 0..1"), duration=P(4.0, "s"))),
    "whoosh": (r_whoosh, "Aeroacoustic whoosh: pass-by with Doppler, or a swing (sword, arm, object).", "WHSH / SWSH", dict(
        mode=P("pass", "pass|swing"), speed=P(25.0, "m/s (arm 10, sword 30, car 30, jet 150)"),
        distance=P(0.6, "closest distance m (pass)"), diameter=P(0.02, "object thickness m (Aeolian tone)"),
        tone=P(0.2, "0 airy .. 1 whistling"), duration=P(0.9, "s"), peak=P(0.55, "where the peak sits 0..1"),
        width=P(0.8, "stereo travel 0..1"))),
    "wind": (r_wind, "Wind: gusting bed, wire whistle, foliage. Loopable.", "WIND / WINDGust / WINDInt", dict(
        speed=P(8.0, "mean m/s (breeze 4, strong 12, gale 20)"), gust=P(0.35, "gust strength 0..1"),
        whistle=P(0.3, "wire/gap whistle 0..1"), wire_mm=P(4.0, "wire diameter mm (tone)"),
        leaves=P(0.3, "foliage rustle 0..1"), interior=P(0, "1 = heard from inside"), duration=P(8.0, "s"))),
    "click": (r_click, "Mouse / button microswitch click: press + release.", "UIClick / CMPTMisc", dict(
        release_ms=P(85.0, "press->release, 0 = press only"), size=P(0.6, "shell size"), bright=P(1.0, "switch level"))),
    "key": (r_key, "Keyboard key: switch type, bottom-out, top-out.", "CMPTKey", dict(
        switch=P("linear", "linear|tactile|clicky"), key=P("alpha", "alpha|space|enter"), release_ms=P(95.0, "hold"))),
    "tick": (r_tick, "Tuned UI tick (marimba-glass family).", "UIClick", dict(
        freq=P(1800.0, "Hz"), decay_ms=P(25.0, "decay constant"), click=P(0.3, "transient amount"))),
    "toggle": (r_toggle, "Toggle switch: two ticks a fifth apart, up = on, down = off.", "UIClick / MECHSwtch", dict(
        state=P("on", "on|off"), freq=P(1200.0, "Hz"), gap_ms=P(45.0, "between ticks"))),
    "drag": (r_drag, "Drag and drop: pick-up, surface texture following speed, drop.", "UIMvmt", dict(
        duration=P(0.8, "pick-up to drop s"), density=P(220.0, "grains/s at full speed"),
        bright=P(2500.0, "texture centre Hz"), texture=P(1.0, "texture level 0..2"))),
    "resize": (r_resize, "Resize / scale: pitch follows size, optional detents, settle.", "UIMvmt", dict(
        duration=P(0.7, "s"), direction=P("grow", "grow|shrink"), detents=P(0, "snap points"),
        density=P(120.0, "grains/s"), texture=P(1.0, "texture level"))),
    "snap": (r_snap, "Snap-to / magnetic dock: rising pull into a click.", "UIClick", dict()),
    "scroll": (r_scroll, "Scroll-wheel detents with momentum.", "UIMvmt / CMPTMisc", dict(
        notches=P(12, "max notches"), rate_hz=P(25.0, "initial notches/s"), momentum_s=P(0.5, "slow-down time constant"))),
}

LOOPABLE = {"motor", "conveyor", "hum", "wind", "press"}


# --------------------------------------------------------------- render

def coerce(defaults, given):
    out = {k: v for k, (v, _) in defaults.items()}
    for k, v in given.items():
        if k not in defaults:
            raise ValueError("unknown parameter %r (have: %s)" % (k, ", ".join(defaults) or "none"))
        d = defaults[k][0]
        if isinstance(d, bool):
            out[k] = str(v).lower() in ("1", "true", "yes")
        elif isinstance(d, int):
            out[k] = int(float(v))
        elif isinstance(d, float):
            out[k] = float(v)
        else:
            out[k] = str(v)
    return out


def jittered(params, defaults, rng, amount):
    out = dict(params)
    for k, v in params.items():
        if isinstance(v, float) and amount > 0 and k not in ("duration", "peak"):
            out[k] = v * (1 + amount * (rng.random() * 2 - 1))
    return out


def loop_fold(L, R, loop_len_s, xf_s=0.5):
    """Make a seamless loop: crossfade what runs past loop_len into its head (equal power)."""
    n = ns(loop_len_s)
    xf = min(ns(xf_s), n // 4)
    outs = []
    for ch in (L, R):
        ch = ch + [0.0] * max(0, n + xf - len(ch))
        y = ch[:n]
        for i in range(xf):
            a = math.sin(0.5 * math.pi * i / xf)
            y[i] = ch[i] * a + ch[n + i] * math.cos(0.5 * math.pi * i / xf)
        outs.append(y)
    return outs[0], outs[1]


def finish(L, R, loop=False, peak_db=-1.0):
    """DC block, trim trailing silence (one-shots), anti-click fade, peak-normalise."""
    def dcb(x):
        y, xp, yp = [0.0] * len(x), 0.0, 0.0
        for i, v in enumerate(x):
            yp = v - xp + 0.9995 * yp
            xp = v
            y[i] = yp
        return y
    L, R = dcb(L), dcb(R)
    pk = max(max(abs(v) for v in L), max(abs(v) for v in R), 1e-12)
    if not loop:
        thr = pk * 10 ** (-70 / 20)
        end = len(L)
        while end > 1 and abs(L[end - 1]) < thr and abs(R[end - 1]) < thr:
            end -= 1
        end = min(len(L), end + ns(0.01))
        L, R = L[:end], R[:end]
        f = min(ns(0.01), len(L))
        for i in range(f):  # linear fade over the last 10 ms
            L[-1 - i] *= i / f
            R[-1 - i] *= i / f
    gain = 10 ** (peak_db / 20) / pk
    return [v * gain for v in L], [v * gain for v in R]


def write_wav(path, L, R):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        buf = bytearray()
        pack = struct.pack
        for a, b in zip(L, R):
            for v in (a, b):
                i = int(max(-1.0, min(1.0, v)) * 8388607)
                buf += pack("<i", i)[:3]
        w.writeframes(bytes(buf))


def render(name, params, seed=1, loop=False):
    """Render one recipe -> (L, R, info). Raises ValueError on bad input."""
    if name not in RECIPES:
        raise ValueError("unknown recipe %r (try: %s)" % (name, ", ".join(sorted(RECIPES))))
    fn, _, _, defaults = RECIPES[name]
    rng = random.Random(seed)
    L, R, sync, marks = fn(rng, params)
    if loop:
        if name not in LOOPABLE:
            raise ValueError("recipe %r is a one-shot; --loop works for %s" % (name, ", ".join(sorted(LOOPABLE))))
        ln = marks.get("loop_s") or params.get("duration") or len(L) / SR
        L, R = loop_fold(L, R, ln)
    L, R = finish(L, R, loop=loop)
    return L, R, {"sync_point_s": round(sync, 4), "marks": marks, "duration_s": round(len(L) / SR, 4)}


def describe():
    return {k: {"does": d, "ucs": u, "loop": k in LOOPABLE,
                "params": {pk: {"default": pv[0], "doc": pv[1]} for pk, pv in ps.items()}}
            for k, (_, d, u, ps) in sorted(RECIPES.items())}
