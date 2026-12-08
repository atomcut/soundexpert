"""Tests for se.py. Fixture media is generated with ffmpeg lavfi; nothing binary is committed.

Run:  python3 -m unittest discover -s skills/soundexpert/scripts/tests -v
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
sys.path.insert(0, SCRIPTS)
import se  # noqa: E402

SE = os.path.join(SCRIPTS, "se.py")
HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + list(args), check=True)


def cli(*args):
    p = subprocess.run([sys.executable, SE] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = p.stdout.decode()
    return p.returncode, (json.loads(out) if out.strip().startswith("{") else out), p.stderr.decode()


def rms_db(x, sr, a, b):
    seg = x[int(a * sr):int(b * sr)]
    return 20 * math.log10(math.sqrt(sum(v * v for v in seg) / len(seg)) / 32768.0 + 1e-12)


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg/ffprobe not on PATH")
class Media(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="se_test_")
        j = lambda n: os.path.join(cls.d, n)  # noqa: E731
        cls.j = staticmethod(j)
        # impact: silence, then a decaying 180 Hz hit at 0.300 s
        ff("-f", "lavfi", "-i", "aevalsrc='if(gte(t,0.3),0.8*exp(-(t-0.3)*30)*sin(2*PI*180*(t-0.3)),0)':s=48000:d=1",
           j("imp.wav"))
        # two hits: weak at 0.2, strong at 0.7
        ff("-f", "lavfi", "-i", "aevalsrc='if(between(t,0.2,0.5),0.2*exp(-(t-0.2)*40)*sin(2*PI*300*(t-0.2)),0)"
           "+if(gte(t,0.7),0.9*exp(-(t-0.7)*40)*sin(2*PI*150*(t-0.7)),0)':s=44100:d=1.2", j("two.wav"))
        # EBU Tech 3341 case: 1 kHz sine at -23 dBFS peak in both channels reads -23.0 LUFS
        a = "0.0707946*sin(2*PI*1000*t)"
        ff("-f", "lavfi", "-i", "aevalsrc='%s|%s':s=48000:d=12" % (a, a), j("cal.wav"))
        ff("-f", "lavfi", "-i", "anoisesrc=d=2:c=pink:a=0.2:r=44100", "-ac", "1", j("amb.wav"))
        ff("-f", "lavfi", "-i", "sine=f=440:d=6:sample_rate=44100", "-ac", "2", j("music.wav"))
        ff("-f", "lavfi", "-i", "sine=f=300:d=1.0:sample_rate=48000", j("dx.wav"))
        # video: red box rests, moves 0.5-1.5 s, stops at 1.5 s; hard cut to navy at 2.5 s
        ff("-f", "lavfi", "-i", "color=c=gray:s=320x180:r=30:d=2.5", "-f", "lavfi", "-i", "color=c=red:s=40x40:r=30:d=2.5",
           "-filter_complex", "[0][1]overlay=x='if(lt(t,0.5),20,if(lt(t,1.5),20+(t-0.5)*240,260))':y=70",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", j("a.mp4"))
        ff("-f", "lavfi", "-i", "color=c=navy:s=320x180:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", j("b.mp4"))
        with open(j("list.txt"), "w") as f:
            f.write("file a.mp4\nfile b.mp4\n")
        ff("-f", "concat", "-safe", "0", "-i", j("list.txt"), "-c", "copy", j("clip.mp4"))
        # bouncing box: contacts every 0.8 s
        ff("-f", "lavfi", "-i", "color=c=white:s=320x240:r=30:d=4", "-f", "lavfi", "-i", "color=c=black:s=30x30:r=30:d=4",
           "-filter_complex", "[0][1]overlay=x=140:y='200-abs(sin(t*PI/0.8))*150'",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", j("bounce.mp4"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def sheet(self, **over):
        lic = {"source": "test", "terms": "generated"}
        s = {"version": 1,
             "project": {"title": "t", "picture": "clip.mp4", "fps": 30, "duration_s": 4.5, "platform": "youtube"},
             "moments": [{"id": "m1", "t": 1.5, "kind": "impact", "weight": 1},
                         {"id": "m2", "t": 2.5, "kind": "cut", "weight": 2}],
             "cues": [
                 {"id": "c1", "role": "impact", "anchor": {"moment": "m1"}, "file": "imp.wav",
                  "sync_point_s": 0.3, "status": "placed", "license": lic},
                 {"id": "c2", "role": "impact", "anchor": {"moment": "m2", "offset_ms": -20}, "file": "imp.wav",
                  "sync_point_s": 0.3, "pitch_semitones": -12, "gain_db": -3, "pan": -0.5, "status": "placed",
                  "license": lic},
                 {"id": "c3", "role": "ambience", "anchor": {"t": 0}, "file": "amb.wav", "duration_s": 4.5,
                  "fade_in_ms": 200, "fade_out_ms": 500, "status": "placed", "license": lic},
                 {"id": "c4", "role": "music", "anchor": {"t": 0}, "file": "music.wav", "duration_s": 4.5,
                  "gain_db": -6, "status": "placed", "license": lic},
                 {"id": "c5", "role": "dialogue", "anchor": {"t": 2.0}, "file": "dx.wav", "status": "placed",
                  "license": lic}],
             "buses": [{"id": "music", "duck": {"under": ["dx"], "depth_db": -10, "attack_ms": 100,
                                                "release_ms": 300}}]}
        s.update(over)
        return s

    def write(self, sheet, name="cues.json"):
        p = self.j(name)
        with open(p, "w") as f:
            json.dump(sheet, f)
        return p

    # ---- loudness
    def test_loudness_calibration(self):
        m = se.measure_loudness(self.j("cal.wav"))
        self.assertAlmostEqual(m["integrated_lufs"], -23.0, delta=0.3)
        self.assertAlmostEqual(m["true_peak_dbtp"], -23.0, delta=0.3)

    def test_loudness_cli_platform_check(self):
        code, res, _ = cli("loudness", self.j("cal.wav"), "--platform", "broadcast-ebu")
        self.assertEqual(code, 0)
        self.assertTrue(res["checks"]["integrated"]["pass"])
        code, res, _ = cli("loudness", self.j("cal.wav"), "--platform", "youtube")
        self.assertEqual(code, 1)
        self.assertAlmostEqual(res["checks"]["integrated"]["delta_lu"], -9.0, delta=0.3)

    def test_list_platforms(self):
        code, res, _ = cli("loudness", "--list-platforms")
        self.assertEqual(code, 0)
        for pid in ("youtube", "tiktok", "broadcast-ebu", "cinema", "game-console", "netflix"):
            self.assertIn(pid, res)
        self.assertEqual((res["web"]["integrated_lufs"], res["web"]["true_peak_dbtp"]), (-17, -1.5))

    # ---- onsets
    def test_onset_single(self):
        r = se.detect_onsets(self.j("imp.wav"))
        self.assertAlmostEqual(r["onsets"][0]["t"], 0.3, delta=0.002)

    def test_onsets_strongest_first(self):
        r = se.detect_onsets(self.j("two.wav"))
        ts = [o["t"] for o in r["onsets"]]
        self.assertAlmostEqual(ts[0], 0.7, delta=0.003)
        self.assertTrue(any(abs(t - 0.2) < 0.003 for t in ts))
        self.assertAlmostEqual(r["suggested_sync_point_s"]["first_transient"], 0.2, delta=0.003)

    # ---- hits
    def test_hits_cut_stop_start(self):
        r = se.detect_hits(self.j("clip.mp4"))
        frame = 1 / 30.0
        kinds = {m["kind"]: m["t"] for m in r["moments"]}
        self.assertIn("cut", kinds)
        self.assertAlmostEqual(kinds["cut"], 2.5, delta=frame + 1e-6)
        self.assertTrue(any(m["kind"] == "impact" and abs(m["t"] - 1.5) <= frame + 1e-6 for m in r["moments"]))
        self.assertTrue(any(m["kind"] == "move" and abs(m["t"] - 0.5) <= 1.5 * frame for m in r["moments"]))
        self.assertLessEqual(len(r["moments"]), 5, "no false positives on a static hold")
        for m in r["moments"]:
            self.assertEqual(m["found_by"], "detector")
            self.assertIn(m["weight"], (2, 3))

    def test_hits_bounce(self):
        r = se.detect_hits(self.j("bounce.mp4"))
        contacts = [m["t"] for m in r["moments"] if m["kind"] == "impact"]
        for expect in (0.8, 1.6, 2.4, 3.2):
            self.assertTrue(any(abs(t - expect) <= 1 / 30.0 + 1e-6 for t in contacts), (expect, contacts))

    # ---- validate
    def test_validate_ok(self):
        errors, warnings = se.validate_sheet(self.sheet(), self.d)
        self.assertEqual(errors, [])

    def test_validate_schema_errors(self):
        s = self.sheet()
        s["moments"][0]["weight"] = True          # bool is not 1
        s["moments"][1]["kind"] = "explosion"     # not in enum
        s["cues"][0]["colour"] = "red"            # unknown property
        s["cues"][1]["anchor"] = {"moment": "m1", "t": 1}  # oneOf: both forms
        s["cues"][2]["pan"] = 2                   # > maximum
        s["version"] = 2
        msgs = " | ".join(e["msg"] for e in se.validate_sheet(s, self.d)[0])
        for needle in ("True not one of", "'explosion' not one of", "unknown property 'colour'",
                       "exactly one form", "> maximum", "must be 1"):
            self.assertIn(needle, msgs)

    def test_validate_invariants(self):
        s = self.sheet()
        s["cues"][0]["anchor"] = {"moment": "m9"}
        del s["cues"][1]["license"]
        s["cues"][2]["anchor"] = {"t": 9.0}
        s["cues"][3]["file"] = None
        s["cues"].append(dict(s["cues"][4]))
        s["buses"] = []
        errors, warnings = se.validate_sheet(s, self.d)
        msgs = " | ".join(e["msg"] for e in errors)
        self.assertIn("unknown moment 'm9'", msgs)
        self.assertIn("requires license.source", msgs)
        self.assertIn("outside 0..4.500", msgs)
        self.assertIn("requires a file", msgs)
        self.assertIn("duplicate cue id", msgs)
        self.assertIn("music does not duck", " ".join(w["msg"] for w in warnings))

    def test_validate_cli_exit_codes(self):
        self.assertEqual(cli("validate", self.write(self.sheet()))[0], 0)
        bad = self.sheet()
        bad["cues"][0]["status"] = "done"
        code, res, errtxt = cli("validate", self.write(bad, "bad.json"))
        self.assertEqual(code, 1)
        self.assertFalse(res["valid"])
        self.assertIn("status", errtxt)

    # ---- mix
    def test_mix_sync_duck_loudness_mux(self):
        p = self.write(self.sheet())
        code, res, errtxt = cli("mix", p, "-o", self.j("out/mix.wav"), "--stems", self.j("out/stems"),
                                "--video", self.j("clip.mp4"), "--mux", self.j("out/clip.mp4"))
        self.assertEqual(code, 0, errtxt)
        # loudness and true peak in spec
        self.assertAlmostEqual(res["loudness"]["integrated_lufs"], -14.0, delta=0.5)
        self.assertLessEqual(res["loudness"]["true_peak_dbtp"], -1.0)
        # sync: transient lands on the frame; -12 st halves the file speed (sync at 0.6 s into it)
        pl = {x["id"]: x for x in res["placements"]}
        self.assertAlmostEqual(pl["c1"]["start_s"], 1.2, delta=1e-3)
        self.assertAlmostEqual(pl["c2"]["start_s"], 2.48 - 0.6, delta=1e-3)
        ts = [o["t"] for o in se.detect_onsets(self.j("out/stems/sfx.wav"))["onsets"]]
        self.assertTrue(any(abs(t - 1.5) < 0.002 for t in ts), ts)
        self.assertTrue(any(abs(t - 2.48) < 0.003 for t in ts), ts)
        # ducking: music bus 10 dB down while dialogue plays
        x = se.decode_mono(self.j("out/stems/music.wav"), 48000)
        self.assertAlmostEqual(rms_db(x, 48000, 0.5, 1.5) - rms_db(x, 48000, 2.2, 2.8), 10.0, delta=0.3)
        self.assertAlmostEqual(rms_db(x, 48000, 0.5, 1.5), rms_db(x, 48000, 3.6, 4.2), delta=0.3)
        # mux has picture and sound of the project length
        info = se.probe(self.j("out/clip.mp4"))
        self.assertIsNotNone(info["video"])
        self.assertIsNotNone(info["audio"])
        self.assertAlmostEqual(info["duration_s"], 4.5, delta=0.05)

    def test_mix_peak_normalises_one_shots(self):
        ff("-i", self.j("imp.wav"), "-af", "volume=-20dB", self.j("imp_quiet.wav"))
        s = self.sheet()
        s["cues"] = [
            {"id": "c1", "role": "impact", "anchor": {"t": 1.0}, "file": "imp.wav", "sync_point_s": 0.3,
             "gain_db": -6, "status": "sourced"},
            {"id": "c2", "role": "impact", "anchor": {"t": 3.0}, "file": "imp_quiet.wav", "sync_point_s": 0.3,
             "gain_db": -6, "status": "sourced"}]
        s["buses"] = []
        code, res, errtxt = cli("mix", self.write(s, "pk.json"), "-o", self.j("out/pk.wav"), "--no-normalize")
        self.assertIn(code, (0, 1), errtxt)
        x = se.decode_mono(self.j("out/pk.wav"), 48000)
        a = max(abs(v) for v in x[int(0.9 * 48000):int(1.5 * 48000)])
        b = max(abs(v) for v in x[int(2.9 * 48000):int(3.5 * 48000)])
        self.assertAlmostEqual(20 * math.log10(a / b), 0.0, delta=0.2)
        # -1 dBFS peak, then gain_db -6 -> about -7 dBFS
        self.assertAlmostEqual(20 * math.log10(a / 32768.0), -7.0, delta=0.3)
        norms = {p["id"]: p["peak_norm_db"] for p in res["placements"]}
        self.assertAlmostEqual(norms["c2"] - norms["c1"], 20.0, delta=0.2)
        code, res, _ = cli("mix", self.write(s, "pk.json"), "-o", self.j("out/pk2.wav"), "--no-normalize",
                           "--no-peak-normalize")
        self.assertEqual({p["peak_norm_db"] for p in res["placements"]}, {0.0})

    def test_verify_export(self):
        p = self.write(self.sheet(), "v.json")
        code, res, errtxt = cli("mix", p, "-o", self.j("out/v.wav"), "--stems", self.j("out/vstems"),
                                "--video", self.j("clip.mp4"), "--mux", self.j("out/v.mp4"))
        self.assertEqual(code, 0, errtxt)
        self.assertTrue(res["export_check"]["verified"], res["export_check"])
        # the right export verifies
        code, v, _ = cli("loudness", self.j("out/v.mp4"), "--reference", self.j("out/v.wav"))
        self.assertEqual(code, 0, v)
        self.assertLessEqual(abs(v["checks"]["offset"]["ms"]), 1.0)
        # an export missing the music and dialogue (a stale or wrong render) fails
        ff("-i", self.j("out/vstems/sfx.wav"), "-i", self.j("out/vstems/amb.wav"),
           "-filter_complex", "amix=inputs=2:normalize=0", self.j("out/wrong.wav"))
        code, v, _ = cli("loudness", self.j("out/wrong.wav"), "--reference", self.j("out/v.wav"))
        self.assertEqual(code, 1)
        self.assertFalse(v["verified"])
        # the right audio shipped 100 ms late fails on offset
        ff("-i", self.j("out/v.wav"), "-af", "adelay=100:all=1", "-t", "4.5", self.j("out/late.wav"))
        code, v, _ = cli("loudness", self.j("out/late.wav"), "--reference", self.j("out/v.wav"))
        self.assertEqual(code, 1)
        self.assertAlmostEqual(v["checks"]["offset"]["ms"], 100.0, delta=1.0)
        self.assertFalse(v["checks"]["offset"]["pass"])

    def test_mix_head_cut_and_skips(self):
        s = self.sheet()
        s["cues"] = [
            {"id": "c1", "role": "whoosh", "anchor": {"t": 0.1}, "file": "imp.wav", "sync_point_s": 0.3,
             "status": "sourced"},
            {"id": "c2", "role": "impact", "anchor": {"t": 1.0}, "file": None, "status": "planned"},
            {"id": "c3", "role": "impact", "anchor": {"t": 1.0}, "file": "imp.wav", "status": "rejected"}]
        s["buses"] = []
        code, res, errtxt = cli("mix", self.write(s, "head.json"), "-o", self.j("out/head.wav"), "--no-normalize")
        self.assertIn(code, (0, 1), errtxt)
        self.assertEqual(res["cues_rendered"], 1)
        self.assertEqual(res["placements"][0]["start_s"], 0.0)
        self.assertEqual({x["id"] for x in res["skipped"]}, {"c2", "c3"})
        self.assertEqual(res["gain_applied_db"], 0.0)
        ts = [o["t"] for o in se.detect_onsets(self.j("out/head.wav"))["onsets"]]
        self.assertAlmostEqual(ts[0], 0.1, delta=0.002)

    def test_mix_rejects_invalid_sheet(self):
        s = self.sheet()
        s["cues"][0]["anchor"] = {"moment": "nope"}
        code, _, errtxt = cli("mix", self.write(s, "inv.json"), "-o", self.j("out/x.wav"))
        self.assertEqual(code, 2)
        self.assertIn("invalid", errtxt)


class NoMedia(unittest.TestCase):
    def test_help_for_every_command(self):
        for c in ("hits", "onsets", "loudness", "validate", "mix"):
            p = subprocess.run([sys.executable, SE, c, "--help"], stdout=subprocess.PIPE)
            self.assertEqual(p.returncode, 0)
            self.assertIn(b"example", p.stdout)

    def test_duck_expr_merges_close_spans(self):
        expr, merged = se.duck_expr([(1.0, 2.0), (2.1, 3.0), (6.0, 7.0)], -10, 0.1, 0.3)
        self.assertEqual(merged, [[1.0, 3.0], [6.0, 7.0]])
        self.assertIn("0.683772", expr)

    def test_platform_targets_resolve(self):
        t = se.resolve_target(project={"platform": "tiktok", "loudness": {"true_peak_dbtp": -2}})
        self.assertEqual((t["integrated_lufs"], t["true_peak_dbtp"]), (-14, -2))
        self.assertEqual(se.resolve_target("cinema")["render_lufs"], -27)
        with self.assertRaises(se.SEError):
            se.resolve_target("myspace")


if __name__ == "__main__":
    unittest.main()


class Synth(unittest.TestCase):
    """se.py synth: pure Python, no ffmpeg. Checks the physics, not just that files appear."""

    @classmethod
    def setUpClass(cls):
        import synth
        cls.s = synth
        cls.tmp = tempfile.mkdtemp(prefix="se_synth_")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def peak_near(self, x, t, win=0.004):
        i, w = int(t * 48000), int(win * 48000)
        return max(abs(v) for v in x[max(0, i - 48):i + w])

    def test_every_recipe_renders_at_minus_one_dbfs(self):
        for name in self.s.RECIPES:
            defaults = self.s.RECIPES[name][3]
            L, R, info = self.s.render(name, self.s.coerce(defaults, {}), seed=3)
            pk = max(max(abs(v) for v in L), max(abs(v) for v in R))
            self.assertAlmostEqual(20 * math.log10(pk), -1.0, places=2, msg=name)
            self.assertTrue(0 <= info["sync_point_s"] < info["duration_s"], name)

    def test_sync_point_is_the_loudest_contact(self):
        for name in ("rack", "latch", "mag", "drag", "toggle", "click", "key", "pump"):
            d = self.s.RECIPES[name][3]
            L, _, info = self.s.render(name, self.s.coerce(d, {}), seed=1)
            sync = self.peak_near(L, info["sync_point_s"])
            self.assertGreater(sync, 0.85, "%s: sync event is not the hero" % name)

    def test_travel_sits_under_the_seat(self):
        """families/mechanisms.md: travel friction peaks >= 10 dB under the seat."""
        cases = {"rack": lambda i: (0.02, i["marks"]["rear"] - 0.005),
                 "mag": lambda i: (0.03, i["sync_point_s"] - 0.01),
                 "latch": lambda i: (0.012, i["marks"]["detent"] - 0.002),
                 "pump": lambda i: (0.02, i["marks"]["rear"] - 0.005)}
        for name, span in cases.items():
            L, _, info = self.s.render(name, self.s.coerce(self.s.RECIPES[name][3], {}), seed=1)
            a, b = span(info)
            travel = max(abs(v) for v in L[int(a * 48000):int(b * 48000)])
            seat = self.peak_near(L, info["sync_point_s"])
            self.assertLess(20 * math.log10(travel / seat), -10, name)

    def test_gear_mesh_frequency_is_teeth_times_rps(self):
        d = self.s.RECIPES["motor"][3]
        p = self.s.coerce(d, {"rpm": "1500", "teeth": "40", "slots": "0", "mains": "0",
                              "rattle": "0", "spin_up": "0.01", "spin_down": "0", "duration": "1"})
        L, _, _ = self.s.render("motor", p, seed=1)
        x = L[4800:4800 + 4800]  # 100 ms: 1000 Hz -> 100 cycles -> ~200 zero crossings

        zc = sum(1 for a, b in zip(x, x[1:]) if a <= 0 < b)
        self.assertAlmostEqual(zc / 0.1, 1000, delta=60)

    def test_bounces_follow_restitution(self):
        rng = __import__("random").Random(1)
        hits = self.s.bounces(1.0, 0.5, rng, tumble=0.0)
        dt = [b[0] - a[0] for a, b in zip(hits, hits[1:])]
        self.assertAlmostEqual(dt[0], 2 * 0.5 * math.sqrt(2 * 9.81) / 9.81, places=3)
        for a, b in zip(dt, dt[1:]):
            self.assertAlmostEqual(b / a, 0.5, places=3)

    def test_deterministic_and_loop_exact(self):
        d = self.s.RECIPES["hum"][3]
        p = self.s.coerce(d, {"duration": "2"})
        a = self.s.render("hum", p, seed=7)[0]
        b = self.s.render("hum", p, seed=7)[0]
        self.assertEqual(a, b)
        L, _, info = self.s.render("wind", self.s.coerce(self.s.RECIPES["wind"][3], {"duration": "3"}), loop=True)
        self.assertEqual(len(L), 3 * 48000)
        with self.assertRaises(ValueError):
            self.s.render("click", self.s.coerce(self.s.RECIPES["click"][3], {}), loop=True)

    def test_cli_variations_and_cue_ready_json(self):
        out_wav = os.path.join(self.tmp, "r.wav")
        code, res, _ = cli("synth", "ratchet", "-o", out_wav, "-p", "duration=0.4", "--variations", "3")
        self.assertEqual(code, 0)
        self.assertEqual(len(res["files"]), 3)
        self.assertTrue(all(os.path.exists(f["path"]) for f in res["files"]))
        g = res["files"][1]["generate"]
        self.assertEqual(g["tool"], "procedural")
        self.assertIn("--seed 2", g["prompt"])
        code, _, errtxt = cli("synth", "ratchet", "-o", out_wav, "-p", "nope=1")
        self.assertEqual(code, 2)
        self.assertIn("unknown parameter", errtxt)
