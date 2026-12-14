#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""RESULTS.md from the rows run by run-all.sh: one line per row, its source, the tier that answered, the coordinates,
the accuracy, the place shown and pass or fail against the row's known place.

Usage: results.py ROWS.tsv RESULTS_DIR
"""
import json
import math
import re
import sys
from pathlib import Path


def distance_m(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371008.8 * 2 * math.asin(math.sqrt(a))


def fmt_m(m):
    return "%.0f m" % m if m < 10000 else "%.1f km" % (m / 1000)


def read_jsonl(path):
    out = []
    if path.exists():
        for line in path.read_text(errors="replace").splitlines():
            line = line.strip()
            if line.startswith("PROBE "):
                line = line[6:]
            elif "PROBE {" in line:
                line = line[line.index("PROBE {") + 6:]
            if line.startswith("{"):
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def geoclue_row(rid, row, d):
    watch = [r for r in read_jsonl(d / "watch.jsonl") if r.get("kind") == "location"]
    probe = read_jsonl(d / "qml-probe.txt")
    errors = [r for r in read_jsonl(d / "watch.jsonl") if r.get("kind") == "error"]
    if probe:
        positions = [r for r in probe if r.get("kind") == "position"]
        src = next((r for r in probe if r.get("kind") == "source"), {})
        named = next((r.get("plugin") for r in probe if r.get("plugin")), "")
        plugin = named or ("(no name given)" if src.get("requested") == "default" else src.get("requested", "?"))
        if positions:
            last = positions[-1]
            pts = [(r["latitude"], r["longitude"], r.get("horizontalAccuracy"), r.get("horizontalAccuracyValid"),
                    r["since_start_s"]) for r in positions]
            acc = last.get("horizontalAccuracy")
            acc_text = ("%g" % acc if isinstance(acc, (int, float)) else str(acc)) + \
                ("" if last.get("horizontalAccuracyValid") else " (not valid)")
            return dict(source="Qt plugin %s, %d position%s" % (plugin, len(positions), "" if len(positions) == 1 else "s"),
                        tier="-", points=pts, accuracy=acc_text, shown="-",
                        first="%.1f s" % positions[0]["since_start_s"], count=len(positions))
        errs = sorted({str(r.get("sourceError")) for r in probe if r.get("kind") == "error"})
        return dict(source="Qt plugin " + plugin + (" valid" if src.get("valid") else " not valid"), tier="-",
                    points=[], accuracy="-", shown="-", first="none" + (" (sourceError %s)" % ",".join(errs) if errs else ""),
                    count=0)
    if not watch:
        why = errors[0]["message"] if errors else "no LocationUpdated"
        return dict(source="-", tier="-", points=[], accuracy="-", shown="-", first="none (%s)" % why, count=0)
    pts = [(r["latitude"], r["longitude"], r.get("accuracy_m"), r.get("description"), r["since_start_s"]) for r in watch]
    descs = []
    for r in watch:
        if r.get("description") not in descs:
            descs.append(r.get("description"))
    accs = []
    for r in watch:
        a = "%g" % r.get("accuracy_m", -1)
        if a not in accs:
            accs.append(a)
    return dict(source=", then ".join(descs), tier="-", points=pts, accuracy=", ".join(accs), shown="-",
                first="%.1f s" % watch[0]["since_start_s"], count=len(watch))


TIER = re.compile(r"^qml: \[Advanced Weather Widget - Location\] \(\+(\d+) ms\) Tier (\d) \(([^)]*)\): position acquired", re.M)
ACC = re.compile(r"HorizontalAccuracy=([0-9.e+-]+)")


def widget_row(rid, row, d):
    probe = d / "login" / "probe"
    trace = []
    tp = probe / "config-trace.tsv"
    if tp.exists():
        for line in tp.read_text().splitlines()[1:]:
            parts = line.split("\t")
            if len(parts) >= 4:
                try:
                    trace.append((float(parts[0]), float(parts[1] or 0), float(parts[2] or 0), parts[3]))
                except ValueError:
                    pass
    log = (probe / "widget-location-log.txt").read_text(errors="replace") if (probe / "widget-location-log.txt").exists() else ""
    tiers = [(int(m.group(1)), m.group(2), m.group(3)) for m in TIER.finditer(log)]
    accs = []
    for m in ACC.finditer(log):
        if m.group(1) not in accs:
            accs.append(m.group(1))
    failed = "All 3 tiers failed" in log
    standin = read_jsonl(d / "sys" / "standin-requests.jsonl")
    hosts = {}
    for r in standin:
        hosts[r["host"]] = hosts.get(r["host"], 0) + 1
    seen = []
    for t, la, lo, name in trace:
        if la or lo:
            if not seen or (round(seen[-1][1], 4), round(seen[-1][2], 4), seen[-1][3]) != (round(la, 4), round(lo, 4), name):
                seen.append((t, la, lo, name))
    tier_names = []
    for _, n, label in tiers:
        tag = "%s (%s)" % (n, label)
        if tag not in tier_names:
            tier_names.append(tag)
    texts = (probe / "texts.txt").read_text(errors="replace") if (probe / "texts.txt").exists() else ""
    return dict(no_location="No location set" in texts,
                source=", ".join("%s %d" % kv for kv in sorted(hosts.items())) or "-",
                tier=", then ".join(tier_names) or ("none: all tiers failed" if failed else "none"),
                points=[(la, lo, None, name, t) for t, la, lo, name in seen],
                accuracy=", ".join(accs) or "-", shown=" → ".join(repr(s[3]) for s in seen) or "-",
                first=("%.1f s (widget +%.1f s)" % (seen[0][0], tiers[0][0] / 1000.0)) if seen and tiers else
                ("%.1f s" % seen[0][0] if seen else "none"),
                count=len(tiers))


def verdict(row, res):
    expect = row["expect"]
    if expect == "none":
        return "pass" if not res["points"] else "fail: a position was given"
    tl, to = float(row["lat"]), float(row["lon"])
    tol = float(row["tol"])
    if not res["points"]:
        return "fail: no position"
    if expect == "never-other":
        far = [p for p in res["points"] if distance_m(p[0], p[1], tl, to) > 1000]
        if far:
            return "fail: gave %.4f, %.4f, %s from the known place" % (far[0][0], far[0][1], fmt_m(distance_m(far[0][0], far[0][1], tl, to)))
        return "pass"
    last = res["points"][-1]
    dm = distance_m(last[0], last[1], tl, to)
    if res.get("no_location"):
        return "fail: shows \"No location set\" with the position saved (%s from the known place)" % fmt_m(dm)
    return ("pass" if dm <= tol else "fail") + " (%s from the known place)" % fmt_m(dm)


def main():
    rows_path, results = Path(sys.argv[1]), Path(sys.argv[2])
    lines = ["# Results", "",
             "One line per row of rows.tsv. Coordinates are the last position the row saw (a widget row: the widget's "
             "saved latitude and longitude); a row with several lists them in order. Accuracy is what GeoClue or Qt "
             "Positioning reported, in metres. Times count from the start of the client (GeoClue rows) or from the "
             "moment the Plasma shell answered (widget rows; \"widget +N s\" is the widget's own clock from its start)."
             " Every location service was answered by a stand-in on the test machine that knows only public test places (Paris, Versailles, Canberra, London): the place names come from its stand-in for Nominatim, and no row shows where the machine is.",
             "", "| Row | What | Source | Tier | Latitude, longitude | Accuracy (m) | Place shown | First position | Result |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for line in rows_path.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        rid, kind, widget, lat, lon, tol, expect, what, _vars = line.split("\t")
        row = dict(lat=lat, lon=lon, tol=tol, expect=expect)
        targets = [(rid, results / rid)] if kind == "geoclue" else \
            [("%s-%s" % (rid, w), results / ("%s-%s" % (rid, w))) for w in (("author", "fork") if widget == "both" else (widget,))]
        for name, d in targets:
            if not d.exists():
                lines.append("| %s | %s | | | | | | | not run |" % (name, what))
                continue
            res = geoclue_row(name, row, d) if kind == "geoclue" else widget_row(name, row, d)
            pts = []
            for p in res["points"]:
                if not pts or (round(pts[-1][0], 5), round(pts[-1][1], 5)) != (round(p[0], 5), round(p[1], 5)):
                    pts.append(p)
            if len(pts) > 6:
                pts = pts[:2] + [None] + pts[-2:]
            coords = "; ".join("…" if p is None else "%.5f, %.5f" % (p[0], p[1]) for p in pts) or "-"
            lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                name, what, res["source"], res["tier"], coords, res["accuracy"], res["shown"], res["first"], verdict(row, res)))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
