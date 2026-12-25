#!/usr/bin/env python3
"""Check a Fusion NC program for the known accuracy traps of the SPF9000. Reads only, never writes a program.

  python tools/nc_pruefen.py part.ngc [--z 3] [--nullpunkt 300 400 100]
  python tools/nc_pruefen.py --selbsttest

Reports per operation: G64 tolerance, chord error of the G1 chains (= Fusion tolerance), block length, ideal time,
cutting speed and feed per tooth, spindle speeds that excite the axes, travel range. The tolerances are set per
operation in Fusion, the post writes them as G64 P/Q (docs/fusion-cam.md).
Background and numbers: docs/antriebe/genauigkeit.md 2.11 and 2.12. Not a safety function: a clean report does
not replace the simulation in Fusion and the travel check by LinuxCNC.
"""
import argparse
import configparser
import math
import os
import re

import numpy as np

INI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "linuxcnc", "config", "spf9000.ini")
# kind of operation by its name in Fusion, first match wins: limits for G64 P and Q [mm], tolerance to set in Fusion
KINDS = [(re.compile(k), *v) for k, *v in (
    (r"VORSCHLICHT", "Vorschlichten", 0.005, 0.005, "0,005"),
    (r"SCHLICHT|FINISH", "Schlichten", 0.005, 0.002, "0,002"),
    (r"SCHRUPP|ROUGH|ADAPTIV", "Schruppen", 0.05, 0.01, "0,01"),
    (r"KONTUR|CONTOUR|TASCHE|POCKET", "Kontur/Tasche", 0.005, 0.005, "0,002 (Schlichten) oder 0,005 (Vorschlichten)"),
    (r"", "Art unklar", 0.05, 0.01, "0,01"))]
MODES = {"X": (61.0, 66.0), "Y": (87.0, 95.0)}         # ringing modes [Hz], docs/antriebe/genauigkeit.md 2.2/2.9
S_MAX = 18000
INI_MARK = " (Startwert der INI, keine Zeile im Programm)"
WORD = re.compile(r"([A-Z])\s*(#\d+|[-+]?\d*\.?\d+)")


def kind(name):
    return next(k[1:] for k in KINDS if k[0].search(name.upper()))


def is_operation(lines, i):
    """comment-only line directly before code; not the tool list of the header"""
    m = re.fullmatch(r"\s*\((.*)\)\s*", lines[i])
    if not m or re.match(r"T\d+\s", m.group(1)):
        return None
    nxt = next((x for x in lines[i + 1:] if x.strip()), "")
    code = re.sub(r"\(.*?\)", "", nxt).strip()
    return m.group(1) if code and code != "%" and "G90" not in code else None


def startup_g64():
    """G64 of the INI: active until the program sets its own"""
    c = configparser.ConfigParser(strict=False, inline_comment_prefixes=("#",), interpolation=None)
    c.read(INI)
    m = re.search(r"G64\s*(?:P\s*([\d.]+))?\s*(?:Q\s*([\d.]+))?", c["RS274NGC"]["RS274NGC_STARTUP_CODE"])
    return "G64" + "".join(" %s%s" % x for x in zip("PQ", m.groups()) if x[1]) + INI_MARK if m else "kein G64" + INI_MARK


def parse(lines):
    """-> list of operations with their moves (motion, start, end, length, feed)"""
    ops, pos, var, motion, feed, rpm, tool, ready, diam = [], [None] * 4, {}, 0, 0.0, 0.0, 0, 0, {}
    g64, absolute = startup_g64(), True
    for t, d in re.findall(r"\(T(\d+)\s+D=([\d.]+)", "\n".join(lines)):
        diam[int(t)] = float(d)

    def new(name):
        ops.append(dict(name=name, moves=[], b360=False, s=set(), g64=g64, tool=tool, d=None))
    for i, raw in enumerate(lines):
        name = is_operation(lines, i)
        if name:
            new(name)
        text = re.sub(r"\(.*?\)|;.*", "", raw).upper()
        var.update(re.findall(r"#(\d+)\s*=\s*([-+\d.]+)", text))
        if re.search(r"#\d+\s*=", text):
            continue
        ws = [(a, float(var.get(b[1:], "nan")) if b[0] == "#" else float(b)) for a, b in WORD.findall(text)]
        if not ws:
            continue
        if not ops:
            new("(Programmanfang)")
        op, w = ops[-1], dict(ws)
        g = [x for a, x in ws if a == "G"]
        if 90 in g or 91 in g:
            absolute = 90 in g
        if 64 in g or 61 in g:
            g64 = " ".join(re.sub(r"^\s*N\d+\s*", "", text).split())
            op["g64"] = g64
        ready = int(w.get("T", ready))      # T only selects, the tool is in the spindle after M6
        if ("M", 6) in ws:
            tool = ready
        op["tool"], op["d"] = tool, diam.get(tool)
        if "S" in w:
            rpm = w["S"]
        feed = w.get("F", feed)
        motion = next((int(x) for x in g if x in (0, 1, 2, 3)), motion)
        if not {"X", "Y", "Z", "B"} & set(w) and not (motion > 1 and {"I", "J", "K"} & set(w)):
            continue
        if any(x in (4, 10, 28, 30, 53, 92) for x in g):
            continue
        end = [w[c] if c in w and (absolute or pos[k] is None) else (pos[k] + w[c] if c in w else pos[k])
               for k, c in enumerate("XYZB")]
        if absolute and abs(w.get("B", 0)) >= 360:
            op["b360"] = True
        if None not in pos[:3]:
            length = math.dist(pos[:3], end[:3])
            if motion > 1 and "I" in w or motion > 1 and "J" in w:
                i_, j_ = w.get("I", 0), w.get("J", 0)
                r = math.hypot(i_, j_)
                a = math.atan2(-j_, -i_)
                b = math.atan2(end[1] - pos[1] - j_, end[0] - pos[0] - i_)
                turn = ((b - a) if motion == 3 else (a - b)) % (2 * math.pi)
                length = math.hypot(r * (turn if turn > 1e-9 else 2 * math.pi), end[2] - pos[2])
            if motion:
                op["s"].add(rpm)
            op["moves"].append((motion, pos[:3], end[:3], length, feed))
        pos = end
    return ops


def chord_error(moves):
    """90 % value [mm] of the sagitta between neighbouring G1 blocks of a smooth chain (turn below 20 deg)

    Only bends that continue in the next or previous corner count (a curve made of chords). A single bend is a
    real one, e.g. the end of a ramp in Z.
    """
    out, last = [], None      # last = (bend vector, sagitta, already counted) of the previous corner
    for a, b in zip(moves, moves[1:]):
        bend = None
        if a[0] == b[0] == 1 and min(a[3], b[3]) >= 1e-3:
            u, v = np.subtract(a[2], a[1]) / a[3], np.subtract(b[2], b[1]) / b[3]
            th = math.acos(max(-1.0, min(1.0, float(u @ v))))
            if 1e-3 < th < math.radians(20):
                bend = [np.cross(u, v) / math.sin(th), min(a[3], b[3]) * th / 8, False]
                if last and float(last[0] @ bend[0]) > 0.7:
                    out += [bend[1]] if last[2] else [last[1], bend[1]]
                    bend[2] = True
        last = bend
    return float(np.percentile(out, 90)) if len(out) >= 20 else None


def limits():
    c = configparser.ConfigParser(strict=False, inline_comment_prefixes=("#",), interpolation=None)
    c.read(INI)
    return [(float(c["AXIS_" + a]["MIN_LIMIT"]), float(c["AXIS_" + a]["MAX_LIMIT"])) for a in "XYZ"]


def report(ops, teeth, offset):
    warn = 0

    def bad(text):
        nonlocal warn
        warn += 1
        print("  ! " + text)
    for op in ops:
        m = [x for x in op["moves"] if x[0]]
        if not m:
            continue
        what, lim_p, lim_q, tol = kind(op["name"])
        length, t = sum(x[3] for x in m), sum(x[3] / x[4] * 60 for x in m if x[4] > 0)
        print("\n%s  [%s]" % (op["name"], what))
        print("  T%d%s, %d Sätze, Satzlänge Mitte %.2f mm, %.1f m, ideal %d:%02d min, %s" % (
            op["tool"], " D%g" % op["d"] if op["d"] else "", len(m), np.median([x[3] for x in m]), length / 1e3,
            int(t // 60), int(t % 60), op["g64"]))
        p, q = (re.search(k + r"\s*([\d.]+)", op["g64"]) for k in "PQ")
        if op["g64"].startswith("G64"):
            if not p:
                bad("G64 ohne P: Ecken werden beliebig weit abgekürzt")
            elif float(p.group(1)) > lim_p or float((q or p).group(1)) > lim_q:
                bad("%s ist gröber als für %s üblich, in Fusion Toleranz %s mm einstellen, Glättung aus" % (
                    op["g64"], what, tol))
        elif "G61" in op["g64"] and len(m) > 500:
            bad("G61 hält an jedem Satzende an (%d Sätze)" % len(m))
        c = chord_error(m)
        if c is not None:
            print("  Sehnenfehler der kurzen Geraden: %.1f µm (entspricht etwa der Toleranz in Fusion)" % (c * 1e3))
            if what == "Schlichten" and c > 0.003:
                bad("fürs Schlichten zu grob, in Fusion Toleranz %s mm einstellen" % tol)
        for s in sorted(x for x in op["s"] if x > 0):
            f = max((x[4] for x in m), default=0)
            txt = "  S%d" % s
            if op["d"]:
                txt += ", vc %.0f m/min" % (math.pi * op["d"] * s / 1e3)
            if teeth:
                txt += ", fz bis %.3f mm (F%.0f, %d Schneiden)" % (f / s / teeth, f, teeth)
            print(txt)
            if s > S_MAX:
                bad("Drehzahl über %d 1/min" % S_MAX)
            for ax, (lo, hi) in MODES.items():
                for source, k in [("Spindeldrehung", 1)] + ([("Zahneingriff", teeth)] if teeth else []):
                    if lo <= s / 60 * k <= hi:
                        bad("%s trifft mit %.0f Hz die Schwingung der %s-Achse (%d–%d 1/min meiden)" % (
                            source, s / 60 * k, ax, lo * 60 / k, hi * 60 / k))
        if any(x[4] <= 0 or math.isnan(x[4]) for x in m):
            bad("Schnittsatz ohne Vorschub (bei G93 normal)")
        if op["b360"]:
            bad("B ab 360° in G90: LinuxCNC lehnt das bei WRAPPED_ROTARY ab, G91 oder Werte unter 360° ausgeben")
    pts = np.array([e for op in ops for x in op["moves"] for e in (x[1], x[2])], float)
    if len(pts):
        lo, hi = pts.min(0), pts.max(0)
        print("\nBereich im Programm: " + "  ".join("%s %.1f … %.1f" % (a, lo[k], hi[k]) for k, a in enumerate("XYZ")))
        if offset:
            for k, (mn, mx) in enumerate(limits()):
                if lo[k] + offset[k] < mn or hi[k] + offset[k] > mx:
                    bad("%s verlässt den Verfahrbereich: %.1f … %.1f, erlaubt %.1f … %.1f" % (
                        "XYZ"[k], lo[k] + offset[k], hi[k] + offset[k], mn, mx))
    print("\n%s" % ("Keine Auffälligkeiten." if not warn else "%d Auffälligkeiten." % warn))
    return warn


def selftest():
    def arc(n, z):      # quarter circle R20 as n chords
        return ["G1 X%.4f Y%.4f Z%.4f" % (20 * math.cos(a), 20 * math.sin(a), z) for a in np.linspace(0, math.pi / 2, n)]
    prog = ["(T2 D=8. CR=0. - ZMIN=0. - F)", "(T5 D=4. CR=0. - ZMIN=0. - F)",
            "(2D-KONTUR1)", "T5 M6", "T2", "S6500 M3", "G64 P0.01 Q0.01", "G0 X0 Y0 Z0"]
    for k in range(30):      # ramps: single bends in Z only, no chord error
        prog += ["G1 X%d Z0.5 F500" % (20 * k + 10), "G1 X%d Z0" % (20 * k + 20)]
    prog += ["(2D-TASCHE1 SCHLICHTEN)", "T2 M6", "G64 P0.002 Q0.002", "G0 X20 Y0 Z0", "F500"] + arc(60, 0)
    ops = parse(prog)
    assert [(o["name"], o["tool"], o["d"]) for o in ops] == [("2D-KONTUR1", 5, 4.0), ("2D-TASCHE1 SCHLICHTEN", 2, 8.0)]
    cut = [[m for m in o["moves"] if m[0]] for o in ops]
    assert chord_error(cut[0]) is None
    exact = 20 * (1 - math.cos(math.pi / 4 / 59))
    assert abs(chord_error(cut[1]) / exact - 1) < 0.05
    assert report(ops, 0, None) == 1      # only the contour with P0.01
    names = {"2D-KONTUR2 6": "Kontur/Tasche", "KONTUR SCHRUPPEN": "Schruppen", "2D ADAPTIVE1": "Schruppen",
             "Kontur vorschlichten": "Vorschlichten", "BOHRUNG SCHLICHTEN": "Schlichten", "BOHRFRSEN1": "Art unklar"}
    assert {n: kind(n)[0] for n in names} == names
    bare = parse(["(2D-KONTUR1)", "G0 X0 Y0 Z0", "G1 X10 F500"])      # no G64: the coarser value of the INI counts
    assert "Startwert" in bare[0]["g64"] and report(bare, 0, None) == 1
    print("Selbsttest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--z", type=int, default=0, help="number of teeth")
    ap.add_argument("--nullpunkt", type=float, nargs=3, metavar=("X", "Y", "Z"),
                    help="G54 in machine coordinates (Z including tool length) for the travel check")
    ap.add_argument("--selbsttest", action="store_true", help="check the tool itself")
    a = ap.parse_args()
    if a.selbsttest:
        return selftest()
    if not a.file:
        ap.error("NC-Programm fehlt")
    with open(a.file, encoding="latin-1") as f:
        report(parse(f.read().split("\n")), a.z, a.nullpunkt)


if __name__ == "__main__":
    main()
