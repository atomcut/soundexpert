#!/usr/bin/env python3
"""SoundExpert with-vs-without benchmark runner. Standard library + ffmpeg.

  run.py make [CASE...]                 generate each case's picture.mp4 into evals/out/<case>/
  run.py detect [CASE...]               detector recall of `se.py hits` against ground truth
  run.py score CASE --mix MIX.wav [--cues CUES.json] [--credits FILE] [--label with]
  run.py blind CASE --a WITHOUT.mp4 --b WITH.mp4    randomised A/B pair for raters + key.json
  run.py reel CASE --a WITHOUT.mp4 --b WITH.mp4 -o reel.mp4   "without, then with" comparison video
  run.py table                          summarise every out/<case>/<label>/score.json as markdown

Objective metrics are computed from the delivered audio, so they work for
runs that never wrote a cue sheet (the "without" condition). See README.md.
"""
import argparse
import glob
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "skills", "soundexpert", "scripts"))
import se  # noqa: E402

CASES = os.path.join(HERE, "cases")
OUT = os.path.join(HERE, "out")
HIT_KINDS = {"impact", "mechanism", "cut", "appear", "disappear", "text", "ui", "beat", "rhythm", "transform", "move"}


def load_case(cid):
    p = cid if cid.endswith(".json") else os.path.join(CASES, cid + ".json")
    with open(p) as f:
        return json.load(f)


def all_cases(ids):
    if ids:
        return [load_case(c) for c in ids]
    return [load_case(p) for p in sorted(glob.glob(os.path.join(CASES, "*.json")))]


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y"] + args, check=True)


def cmd_make(a):
    for c in all_cases(a.cases):
        d = os.path.join(OUT, c["id"])
        os.makedirs(d, exist_ok=True)
        pic = os.path.join(d, "picture.mp4")
        pc = c["picture"]
        ffmpeg(pc["ffmpeg"] + ["-t", str(pc["duration_s"]), "-r", str(pc["fps"]), "-c:v", "libx264",
                               "-pix_fmt", "yuv420p", "-an", pic])
        with open(os.path.join(d, "BRIEF.md"), "w") as f:
            f.write("# %s\n\n%s\n\nStyle hint: %s · Platform: %s\n" % (c["title"], c["prompt"], c["style"], c["platform"]))
        print(json.dumps({"case": c["id"], "picture": pic}))
    return 0


def match(truth_ts, found_ts, fps, lead_frames=2, lag_frames=1):
    """Greedy one-to-one match; sound may lead picture by up to lead_frames, lag by lag_frames."""
    used, pairs = set(), []
    for t in truth_ts:
        best = None
        for i, f in enumerate(found_ts):
            if i in used:
                continue
            d = f - t
            if -lead_frames / fps - 1e-6 <= d <= lag_frames / fps + 1e-6 and (best is None or abs(d) < abs(found_ts[best] - t)):
                best = i
        if best is not None:
            used.add(best)
            pairs.append((t, found_ts[best]))
    return pairs


def cmd_detect(a):
    rows = []
    for c in all_cases(a.cases):
        pic = os.path.join(OUT, c["id"], "picture.mp4")
        if not os.path.exists(pic):
            print("run `run.py make` first", file=sys.stderr)
            return 2
        res = se.detect_hits(pic)
        truth = [m["t"] for m in c["truth"] if m["kind"] in HIT_KINDS]
        found = [m["t"] for m in res["moments"]]
        pairs = match(truth, found, c["picture"]["fps"], lead_frames=1, lag_frames=1)
        rows.append({"case": c["id"], "truth": len(truth), "candidates": len(found), "matched": len(pairs),
                     "recall": round(len(pairs) / len(truth), 2) if truth else None,
                     "precision": round(len(pairs) / len(found), 2) if found else None})
    print(json.dumps(rows, indent=2))
    return 0


def rms_db(x, sr, t0, t1):
    seg = x[max(0, int(t0 * sr)):int(t1 * sr)]
    if not seg:
        return -120.0
    return 20 * math.log10(math.sqrt(sum(v * v for v in seg) / len(seg)) / 32768.0 + 1e-9)


def score(c, mix, cues=None, credits=None):
    fps = c["picture"]["fps"]
    dur = c["picture"]["duration_s"]
    tgt = se.resolve_target(c["platform"])
    loud = se.measure_loudness(mix)
    ons = se.detect_onsets(mix, max_onsets=200, min_gap_s=0.04)["onsets"]
    strong = [o for o in ons if o["strength"] >= 0.05]
    onset_ts = sorted(o["t"] for o in strong)
    hits = [m for m in c["truth"] if m["kind"] in HIT_KINDS and m["weight"] <= 2]
    x = se.decode_mono(mix, 22050)
    pairs = match([m["t"] for m in hits], onset_ts, fps)
    errs_ms = [(f - t) * 1000 for t, f in pairs]
    mean_db = rms_db(x, 22050, 0, dur)
    # silence moments: at least 12 dB under the mix average for 0.4 s
    sil = [m for m in c["truth"] if m["kind"] == "silence"]
    sil_ok = [rms_db(x, 22050, m["t"] + 0.05, m["t"] + 0.45) <= mean_db - 12 for m in sil]
    # hero prominence: hero peak level vs median of other matched hits (dB)
    hero_t = [m["t"] for m in c["truth"] if m["weight"] == 1]
    def level_at(t):  # 100 ms RMS after the nearest matched onset (robust to limiting)
        near = [f for tt, f in pairs if abs(tt - t) < 1e-6]
        return rms_db(x, 22050, near[0], near[0] + 0.1) if near else None
    others = sorted(p for p in (level_at(m["t"]) for m in hits if m["weight"] == 2) if p is not None)
    heroes = [p for p in (level_at(t) for t in hero_t) if p is not None]
    prominence = round(min(heroes) - others[len(others) // 2], 1) if heroes and others else None
    matched_ts = {f for _, f in pairs}
    unmatched = [t for t in onset_ts if t not in matched_ts and
                 all(abs(t - m["t"]) > 3 / fps for m in c["truth"])]
    res = {
        "case": c["id"], "platform": c["platform"], "mix": mix,
        "hit_recall": round(len(pairs) / len(hits), 2) if hits else None,
        "sync_error_ms": {"median_abs": round(sorted(abs(e) for e in errs_ms)[len(errs_ms) // 2], 1) if errs_ms else None,
                          "mean_signed": round(sum(errs_ms) / len(errs_ms), 1) if errs_ms else None,
                          "matched": len(pairs), "of": len(hits)},
        "loudness": {"integrated_lufs": loud["integrated_lufs"], "true_peak_dbtp": loud["true_peak_dbtp"],
                     "lra_lu": loud["lra_lu"], "target_lufs": tgt["integrated_lufs"] or tgt.get("render_lufs"),
                     "ceiling_dbtp": tgt["true_peak_dbtp"]},
        "loudness_error_lu": round(abs(loud["integrated_lufs"] - (tgt["integrated_lufs"] or tgt.get("render_lufs"))), 2)
        if loud["integrated_lufs"] is not None else None,
        "true_peak_over_db": round(max(0.0, (loud["true_peak_dbtp"] or -99) - tgt["true_peak_dbtp"]), 2),
        "hero_prominence_db": prominence,
        "silence_respected": (sum(sil_ok) / len(sil_ok)) if sil else None,
        "stray_onsets_per_10s": round(10 * len(unmatched) / dur, 1),
        "onsets_per_10s": round(10 * len(onset_ts) / dur, 1),
    }
    if cues:
        sheet = se.load_sheet(cues)
        live = [q for q in sheet.get("cues", []) if q.get("status") != "rejected" and q.get("file")]
        lic = [q for q in live if (q.get("license") or {}).get("source") and (q.get("license") or {}).get("terms")]
        errors, _ = se.validate_sheet(sheet, os.path.dirname(os.path.abspath(cues)))
        res["cue_density_per_10s"] = round(10 * len(live) / dur, 1)
        res["density_in_band"] = c["density_per_10s"][0] <= res["cue_density_per_10s"] <= c["density_per_10s"][1]
        res["licence_completeness"] = round(len(lic) / len(live), 2) if live else None
        res["cue_sheet_valid"] = not errors
    else:
        res["cue_density_per_10s"] = None
        res["density_in_band"] = c["density_per_10s"][0] <= res["onsets_per_10s"] <= c["density_per_10s"][1]
        res["licence_completeness"] = None
        res["cue_sheet_valid"] = None
    if credits and os.path.exists(credits):
        res["credits_file"] = credits
    return res


def cmd_score(a):
    c = load_case(a.case)
    res = score(c, a.mix, a.cues, a.credits)
    res["label"] = a.label
    if a.label:
        d = os.path.join(OUT, c["id"], a.label)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "score.json"), "w") as f:
            json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))
    return 0


def cmd_blind(a):
    c = load_case(a.case)
    d = os.path.join(OUT, c["id"], "blind")
    os.makedirs(d, exist_ok=True)
    flip = random.Random(a.seed).random() < 0.5
    pair = {"A": a.b if flip else a.a, "B": a.a if flip else a.b}
    for k, src in pair.items():
        ffmpeg(["-i", src, "-c", "copy", os.path.join(d, "%s_%s.mp4" % (c["id"], k))])
    with open(os.path.join(d, "key.json"), "w") as f:
        json.dump({"A": "with" if flip else "without", "B": "without" if flip else "with", "seed": a.seed}, f)
    print(json.dumps({"dir": d, "files": sorted(os.listdir(d)), "key": "key.json (do not show raters)"}))
    return 0


def cmd_reel(a):
    """without (A) → 0.75 s black → with (B), same size; for comparison videos."""
    info = se.probe(a.b)
    w, h = info["video"]["width"], info["video"]["height"]
    fps = info["video"]["fps"] or 30
    norm = "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,fps=%s,format=yuv420p,setsar=1" % (w, h, w, h, fps)
    graph = ("[0:v]%s[v0];[1:v]%s[v1];color=c=black:s=%dx%d:r=%s:d=0.75,format=yuv420p,setsar=1[vb];"
             "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
             "anullsrc=r=48000:cl=stereo,atrim=duration=0.75[ab];"
             "[v0][a0][vb][ab][v1][a1]concat=n=3:v=1:a=1[v][a]") % (norm, norm, w, h, fps)
    ffmpeg(["-i", a.a, "-i", a.b, "-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
            "-crf", "18", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", a.output])
    print(json.dumps({"reel": a.output, "order": ["without", "black 0.75 s", "with"]}))
    return 0


def cmd_table(a):
    rows = []
    for p in sorted(glob.glob(os.path.join(OUT, "*", "*", "score.json"))):
        with open(p) as f:
            rows.append(json.load(f))
    cols = ["case", "label", "hit_recall", "sync", "loud_err", "tp_over", "hero_db", "density_ok", "licence"]
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))
    for r in rows:
        print("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["case"], r.get("label"), r["hit_recall"], r["sync_error_ms"]["median_abs"], r["loudness_error_lu"],
            r["true_peak_over_db"], r["hero_prominence_db"], r["density_in_band"], r["licence_completeness"]))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make"); m.add_argument("cases", nargs="*"); m.set_defaults(f=cmd_make)
    d = sub.add_parser("detect"); d.add_argument("cases", nargs="*"); d.set_defaults(f=cmd_detect)
    s = sub.add_parser("score"); s.add_argument("case"); s.add_argument("--mix", required=True)
    s.add_argument("--cues"); s.add_argument("--credits"); s.add_argument("--label", help="e.g. with / without")
    s.set_defaults(f=cmd_score)
    b = sub.add_parser("blind"); b.add_argument("case"); b.add_argument("--a", required=True, help="without")
    b.add_argument("--b", required=True, help="with"); b.add_argument("--seed", type=int, default=None)
    b.set_defaults(f=cmd_blind)
    r = sub.add_parser("reel"); r.add_argument("case"); r.add_argument("--a", required=True, help="without")
    r.add_argument("--b", required=True, help="with"); r.add_argument("-o", "--output", required=True)
    r.set_defaults(f=cmd_reel)
    t = sub.add_parser("table"); t.set_defaults(f=cmd_table)
    a = p.parse_args()
    sys.exit(a.f(a))


if __name__ == "__main__":
    main()
