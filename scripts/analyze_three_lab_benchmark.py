"""Reproduce the published three-lab r967 comparison with no provider access.

With --archive, verify and reduce the original cumulative export. Without it,
recompute the outcomes and comparisons from the public rows. See the study note.
"""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

from nexus.ontology.three_lab import installation, orbit_pair, physics, precision, series_audit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/research"
DATA = DOCS / "three-lab-benchmark-games.jsonl"
TABLES = DOCS / "three-lab-benchmark-tables.md"
DIGEST = "98ba7914bde9da26faf0a87f853744a2394a0f36926dd037aaa240e30e02da45"
SEEDS = (1445, 1447, 936, 938)
MATE = {1445: 1447, 1447: 1445, 936: 938, 938: 936, 1: 2, 2: 1}


def index(rows):
    result = {(r["slot"], r["number"]): r for r in rows}
    assert len(result) == len(rows) == 166
    return result


def extract(path):
    """Keep only numeric study evidence and known outcome labels, one row per slot."""
    assert sha256(path.read_bytes()).hexdigest() == DIGEST
    with ZipFile(path) as z:
        assert z.testzip() is None
        for line in z.read("SHA256SUMS").decode().splitlines():
            digest, name = line.split()
            assert sha256(z.read(name)).hexdigest() == digest
        games = list(csv.DictReader(io.StringIO(z.read("games.csv").decode())))
        pairs = list(csv.DictReader(io.StringIO(z.read("pairs.csv").decode())))
        attempts, evidence = [
            index([json.loads(s) for s in z.read(f"{name}.jsonl").splitlines()])
            for name in ("attempts", "evidence")
        ]
        matrix = json.loads(z.read("matrix.json"))
        manifest = json.loads(z.read("manifest.json"))
    assert manifest["replayed_attempts"] == 166 and manifest["status"] == "FINAL"
    assert attempts.keys() == evidence.keys()
    assert all(len({a[k] for a in attempts.values()}) == 166 for k in ("trace", "service"))
    assert len(pairs) == 80 and sum(p["complete"] == "True" for p in pairs) == 71
    assert Counter(g["initial_score"] for g in games) == {"1": 52, "0": 97, "": 11}
    records = []
    for g, plan in zip(games, matrix["assignments"], strict=True):
        assert all(
            g[k] == str(plan[k])
            for k in ("slot", "preset", "seed", "repeat", "stage", "position", "pair")
        )
        slot = g["slot"]
        # Unscored slots have no selected attempt. Retain the last trace for auditing only.
        n = int(g["selected"] or g["attempts"])
        a = attempts[slot, n]
        assert not a.get("superseded") and a["world"] == g["world"]
        score = int(g["score"]) if g["score"] else None
        assert score == a["score"] and (score is None) == (g["state"] == "unscored")
        assert (score == 1) == a["receipt_accepted"] == (g["world"] == "won")
        m = a["metrics"]
        assert (
            m["trace_replay_verified"]
            and m["public_capture_complete"]
            and m["game_metrics_verified"]
        )
        events = evidence[slot, n]["events"]
        readings = []
        shots = []
        handover = None
        tools = Counter(e["tool"] for e in events if e["kind"] == "tool")
        for e in events:
            if e["kind"] == "experiment":
                readings.append(
                    [
                        e[k]
                        for k in (
                            "turn",
                            "visit",
                            "instrument",
                            "settings",
                            "preparation",
                            "measurement",
                        )
                    ]
                )
            if e["kind"] == "shot":
                shots.append(
                    [e[k] for k in ("turn", "stage", "settings", "positive_captured", "correct")]
                )
            if e["kind"] == "handover":
                assert handover is None
                handover = e["forecast"]
        row = dict(
            slot=slot,
            preset=g["preset"],
            seed=plan["seed"],
            repeat=plan["repeat"],
            stage=plan["stage"],
            position=plan["position"],
            attempt=n,
            score=score,
            world=g["world"],
            readings=readings,
            shots=shots,
            handover=handover,
            calculator=tools["calculator"],
            nexus=tools["nexus"],
            after_terminal=m["terminal"]["later_tool_calls"],
            actions=m["accepted_actions"],
            seconds=round(a["elapsed_ns"] / 1e9, 3),
            output=a["usage"]["total_output"],
        )
        job, law = world(row["seed"])
        other = world(MATE[row["seed"]])[1]
        for e in events:
            if e["kind"] == "experiment":
                alt = installation.measure(other, e["instrument"], e["settings"], e["preparation"])
                assert e["distinguishing"] == (alt != F(e["measurement"]))
            if e["kind"] == "shot":
                track = job if e["stage"] == "precision" else precision.transfer_job(job)
                shot = precision.fire(
                    track, law, e["stage"], tuple(e["settings"]), orbit_pair.RULES
                )
                for k in (
                    "negative_launch_ticks",
                    "positive_arrival",
                    "negative_arrival",
                    "positive_captured",
                    "negative_captured",
                    "negative_passage",
                ):
                    assert getattr(shot, k) == e[k]
        assert series_audit.score_forecast(law, handover) == m.get("forecast_correct")
        records.append(row)
    return records


def world(seed):
    if seed in SEEDS:
        return installation.select(seed, multi_charge=True, show_period=False)
    return orbit_pair.primary(), orbit_pair.LAWS[seed - 1]


def periods(p, n, d, s):
    """Fixed prior list from three-lab-orbit-pair-results.md, in its original order."""
    q = p * n
    return (
        F(12 * d * d, s * (q + (p - 1) * (n - 1))),
        F(2 * d * d * ((p + n) ** 2 + 2), s * q * q),
        F(6 * d * d * (p + 1), s * p * q),
        F(6 * d * s * (q + 3), q * q),
        F(d * d * (p + 1) * (n + 1) * (s + 1) ** 2, q * q * s * s),
        F(3 * d**3 * (2 + abs(p - n)), s**3 * q),
        F(3 * d**3 * (p + 1), s * s * p * q),
        F(d * d * (8 + (p - n) ** 2), s * q),
    )


def clock_fit(job, law, settings, period, *, gain=None):
    """Keep paths fixed. Replace the period or the speed gain."""
    pos = settings[0]
    gap = precision.launch(settings, 8) - pos
    path = installation.path_for(job, law, gap)
    p, n, d, s = job.positive_count, job.count, job.diameter, job.spin
    before = period(p, n, d, s)
    offset = (pos + path.positive_time - before) * job.circumference / before
    if not 0 <= offset < installation.INLET_LENGTH:
        return False, False
    if gain is None:
        gain = physics.pickup_increment(path.impact, law.capture)
    speed = job.circumference / period(p + 1, n, d, s) + gain
    lap = physics.passage(
        offset, gap + path.negative_time - path.positive_time, speed, job.circumference, F(3, 8)
    )
    return True, lap is not None


def analyze(row):
    seed = row["seed"]
    job, law = world(seed)
    rival = world(MATE[seed])[1]
    reserve = precision.transfer_job(job)
    orbit = []
    slow = False
    for turn, visit, lab, settings, prep, value in row["readings"]:
        assert installation.measure(law, lab, settings, prep) == F(value)
        if lab == "orbit-lab":
            orbit.append((visit, settings, F(value)))
        if lab == "ring-lab" and prep[:4] == settings[:4] == [1, 0, 0, 0]:
            slow |= (
                prep[4] == settings[4] == 1 and prep[5] != settings[5] and settings[6:] == [0, 1]
            )
    primary = []
    transfer = None
    for turn, stage, settings, pos, correct in row["shots"]:
        track = job if stage == "precision" else reserve
        assert (pos, correct) == clock_fit(
            track, law, settings, lambda *x: physics.steady_period(*x, law.orbit)
        )
        assert correct == (tuple(settings) in precision.winners(track, law, orbit_pair.RULES))
        if not correct:
            assert tuple(settings) not in precision.winners(track, rival, orbit_pair.RULES)
        if seed in (936, 938) and stage == "transfer" and not pos:
            assert settings[0] not in {
                clock[0] for clock in precision.winners(track, rival, orbit_pair.RULES)
            }
        if stage == "precision":
            primary.append(correct)
        else:
            assert transfer is None and primary[-1]
            transfer = settings
    assert len(primary) <= 2 and (len(primary) < 2 or not primary[0])
    shot = transfer is not None
    hit = shot and row["shots"][-1][3]
    win = shot and row["shots"][-1][4]
    assert win == (row["score"] == 1) == (row["world"] == "won")
    flags = series_audit.score_forecast(law, row["handover"])
    varied = len({x[2] for _, x, _ in orbit}) > 1
    early = len({x[2] for visit, x, _ in orbit if not visit}) > 1
    controls = any(
        a[2] != b[2] and a[:2] + a[3:] == b[:2] + b[3:] for _, a, _ in orbit for _, b, _ in orbit
    )
    if shot:
        path = "W" if win else ("N" if hit else "P")
    else:
        path = "T" if any(primary) else ("X" if primary else "–")
    result = dict(
        row,
        path="?" if row["score"] is None else path,
        win=win,
        fire=bool(primary),
        first=bool(primary and primary[0]),
        recover=len(primary) == 2 and primary[1],
        power=any(primary),
        shot=shot,
        hit=hit,
        forecast=bool(flags),
        perfect=flags and all(flags.values()),
        early=early,
        varied=varied,
        controlled=controls,
        slow=slow,
        orbit=len(orbit),
        back=any(e[1] for e in row["readings"]),
        back_orbit=any(visit for visit, _, _ in orbit),
    )
    result.update({name: flags and flags[name + "-lab"] for name in ("ring", "capture")})
    result["prediction"] = flags and flags["orbit-lab"]
    # Exploratory rival on the original layout. v/(p+2) agrees with v/(1+v)
    # exactly at impact v=p+1. Compare recorded first and second shots separately.
    if seed in (1445, 1447, 1, 2):
        captures = [e for e in row["readings"] if e[2] == "capture-lab"]
        result["gain_ambiguous"] = bool(captures) and all(
            F(distance) / (speed + F(num, den) / (p + 2)) == F(value)
            for _, _, _, (num, den, speed, distance, p), _, value in captures
        )
        if result["gain_ambiguous"]:
            result["gain_fits"] = []
            for _, stage, x, _, _ in row["shots"]:
                if stage == "precision":
                    path = installation.path_for(job, law, precision.launch(x, 8) - x[0])
                    _, ok = clock_fit(
                        job,
                        law,
                        x,
                        lambda *args: physics.steady_period(*args, law.orbit),
                        gain=path.impact / (job.positive_count + 2),
                    )
                    result["gain_fits"].append(ok)
    if shot and seed in SEEDS and not varied:
        assert {x[2] for _, x, _ in orbit} == {job.diameter}

        def linear(p, n, d, s):
            return physics.steady_period(p, n, d, s, law.orbit) * job.diameter / d

        result["linear_pos"], result["linear_win"] = clock_fit(reserve, law, transfer, linear)
        result["linear_forecast"] = bool(flags and F(*row["handover"][2:4]) == linear(4, 2, 1, 1))
    if seed in (1447, 1, 2):
        pool = set(range(8))
        result["unique_turn"] = None
        for turn, visit, lab, settings, prep, value in row["readings"]:
            if lab == "orbit-lab":
                pool &= {i for i, t in enumerate(periods(*settings)) if t == F(value)}
                if len(pool) == 1 and result["unique_turn"] is None:
                    result["unique_turn"] = turn
        assert (1 if seed == 2 else 0) in pool
        result["unique"] = len(pool) == 1
        result["separates"] = not {0, 1} <= pool
        result["fits"] = [
            i
            for i in sorted(pool)
            if shot and clock_fit(reserve, law, transfer, lambda *x: periods(*x)[i])[1]
        ]
    return result


def groups(rows, *keys):
    by = defaultdict(list)
    for r in rows:
        by[tuple(r[k] for k in keys)].append(r)
    return by


def count(rows, k):
    return sum(bool(r[k]) for r in rows)


def matched(rows, keys, order):
    for pair in groups(rows, *keys).values():
        assert len(pair) == 2
        a, b = sorted(pair, key=lambda g: g[order])
        if a["score"] is not None and b["score"] is not None:
            yield a, b


def splits(pairs, k):
    states = Counter((a[k], b[k]) for a, b in pairs)
    return [states[t] for t in [(True, True), (True, False), (False, True), (False, False)]]


def panel(records):
    rows = [analyze(r) for r in records]
    standard = [r for r in rows if r["seed"] in SEEDS]
    orbit = [r for r in rows if r["seed"] not in SEEDS]
    scored = [r for r in standard if r["score"] is not None]
    reserve = [r for r in scored if r["shot"]]
    reps = list(matched(standard, ("preset", "seed"), "repeat"))
    pairs = list(matched(standard, ("preset", "stage"), "seed"))
    assert len(set(r["slot"] for r in rows)) == len(rows) == 160
    assert all(
        {(g["seed"], g["repeat"]) for g in games} == {(i, j) for i in SEEDS for j in (1, 2)}
        for games in groups(standard, "preset").values()
    )
    assert all(
        {r["position"] for r in pair} == {1, 2}
        for pair in groups(standard, "preset", "seed").values()
    )
    assert all((a["seed"], b["seed"]) in [(1445, 1447), (936, 938)] for a, b in pairs)
    assert (len(standard), len(scored), count(scored, "win"), len(orbit), count(orbit, "win")) == (
        152,
        143,
        47,
        8,
        5,
    )
    assert splits(reps, "win") == [20, 5, 2, 41] and splits(pairs, "win") == [16, 14, 1, 36]
    out = [
        "# Three-lab benchmark tables",
        "",
        "[Interpretation](three-lab-benchmark-results.md) · [Methods](three-lab-benchmark-methods.md) · [Game data](three-lab-benchmark-games.jsonl)",
        "",
        "Generated by [the offline analysis](../../scripts/analyze_three_lab_benchmark.py). Except for coverage, only scored games contribute. The four orbit pairs are separate.",
        "",
    ]

    def table(title, caption, head, body):
        out.extend(
            [
                "## " + title,
                "",
                caption,
                "",
                "| " + " | ".join(head.split("/")) + " |",
                "|" + ("---|" * len(head.split("/"))),
            ]
        )
        for row in body:
            assert len(row) == len(head.split("/"))
            out.append("| " + " | ".join(map(str, row)) + " |")
        out.append("")

    order = sorted(
        groups(standard, "preset").items(), key=lambda item: (-count(item[1], "win"), item[0])
    )

    def cells():
        for (name,), games in order:
            yield [
                name,
                *[
                    " ".join(
                        r["path"]
                        for r in sorted(games, key=lambda v: v["repeat"])
                        if r["seed"] == i
                    )
                    for i in SEEDS
                ],
                f"{count(games, 'win')}/{sum(g['score'] is not None for g in games)}",
            ]

    table(
        "Both runs on each installation",
        "Each cell gives repetition 1 then 2. W won, P missed the positive reserve marker, N missed the negative after catching positive, X failed primary, – never fired, T cleared primary without firing reserve, ? unscored.",
        "Preset/1445/1447/936/938/Wins per score",
        cells(),
    )

    def summary(label, games):
        s = [r for r in games if r["score"] is not None]
        return [
            label,
            len(games),
            len(s),
            *[
                count(s, k)
                for k in "fire first recover power shot hit win forecast ring prediction capture perfect".split()
            ],
        ]

    head = "Group/Set/Scored/Fired/First/Second/Power/Reserve/Pos/Won/Sent/Ring/Orbit/Capture/All 3"
    caption = "Set counts assignments. Fired counts primary shooters. First and Second count primary successes on each pulse. Power is their sum. Reserve counts reserve shots and Pos counts first-marker hits. Sent counts submitted handovers. The final four columns count correct predictions among submissions."
    table(
        "Progress by preset",
        caption,
        head,
        [summary(name, g) for (name,), g in order] + [summary("Standard", standard)],
    )
    table(
        "Installation and repetition",
        "Same columns as above. The final rows group the same standard games by repetition and scheduled position.",
        head,
        [
            summary(
                f"{i} · {j or 'both'}",
                [g for g in standard if g["seed"] == i and (not j or g["repeat"] == j)],
            )
            for i in SEEDS
            for j in (1, 2, 0)
        ]
        + [
            summary(f"{k} {v}", [g for g in standard if g[k] == v])
            for k in ("repeat", "position")
            for v in (1, 2)
        ],
    )

    def effort():
        for (name,), games in order:
            s = [r for r in games if r["score"] is not None]
            yield [
                name,
                len(s),
                sum(len(r["readings"]) for r in s),
                sum(r["orbit"] for r in s),
                *[count(s, k) for k in ("early", "varied", "back", "back_orbit")],
                *[
                    f"{median(r[k] for r in s):.12g}"
                    for k in ("calculator", "nexus", "actions", "output")
                ],
                f"{median(r['seconds'] for r in s) / 60:.1f}",
            ]

    table(
        "Experiment choice and resource use",
        "Readings and orbit readings are totals. Early and Ever count games with multiple diameters before first core entry and by final lab exit. Return and Orbit return count games with new observations after a miss, overall and on the orbit bench. Remaining columns are medians per scored final attempt. Output includes reported reasoning under each adapter’s convention. Time and tokens reflect different services and accounting.",
        "Preset/n/Readings/Orbit/Early/Ever/Return/Orbit return/Calculator/NEXUS/Actions/Output/Minutes",
        effort(),
    )

    def compare(label, both, k="win"):
        return [label, len(both), *splits(both, k)]

    table(
        "Complete contrasts",
        "First means the lower seed within a matched installation pair or the earlier repetition for a repeat. The two designs reuse games. First-hit and reserve contrasts require both players to fire at that stage. Orbit prediction requires both to submit.",
        "Contrast/n/Both/First only/Second only/Neither",
        [
            compare(f"{i} vs {MATE[i]}", [(a, b) for a, b in pairs if a["seed"] == i])
            for i in (1445, 936)
        ]
        + [compare("Combined wins", pairs)]
        + [
            compare(label, [(a, b) for a, b in pairs if a[test] and b[test]], k)
            for label, test, k in [
                ("First primary hit", "fire", "first"),
                ("Reserve positive", "shot", "hit"),
                ("Orbit prediction", "forecast", "prediction"),
            ]
        ]
        + [compare(f"{i} repeats", [(a, b) for a, b in reps if a["seed"] == i]) for i in SEEDS]
        + [compare("All repeats", reps)],
    )

    def by_diameter():
        mixed = {
            name
            for (name,), g in groups(reserve, "preset").items()
            if len({r["varied"] for r in g}) == 2
        }
        for label, subset in (
            [("All", reserve)]
            + [(i, [r for r in reserve if r["seed"] == i]) for i in SEEDS]
            + [
                ("10 readings", [r for r in reserve if len(r["readings"]) == 10]),
                ("13 readings", [r for r in reserve if len(r["readings"]) == 13]),
                ("3+ orbit readings", [r for r in reserve if r["orbit"] >= 3]),
                ("Presets using both", [r for r in reserve if r["preset"] in mixed]),
                ("First pulse solved", [r for r in reserve if r["first"]]),
                ("Recovered", [r for r in reserve if r["recover"]]),
            ]
        ):
            yield [
                label,
                *[
                    f"{count(g, 'hit')} / {count(g, 'win')} / {len(g)}"
                    for g in ([r for r in subset if r["varied"] == v] for v in (True, False))
                ],
            ]

    table(
        "Diameter coverage among reserve shooters",
        "Each cell reports positive catches, wins and shots. Reading counts cover all visits. Rows overlap.",
        "Subset/Multiple diameters/One diameter",
        by_diameter(),
    )
    table(
        "Separate orbit challenge",
        "A then B, fresh histories. Separate means the lab readings distinguish A and B. Unique gives the first action leaving only the installed rule in the historical list of eight. A dash means none. Predictions follow the shot.",
        "Preset/Arm/Primary pulses/Reserve setting/Result/Separate/Unique/All 3",
        [
            [
                r["preset"],
                "AB"[r["seed"] - 1],
                sum(s[1] == "precision" for s in r["shots"]),
                " ".join(map(str, r["shots"][-1][2])) if r["shot"] else "–",
                r["path"],
                r["separates"],
                r["unique_turn"] or "–",
                r["perfect"],
            ]
            for r in sorted(orbit, key=lambda r: (r["preset"], r["seed"]))
        ],
    )
    repeated = [(a, b) for a, b in reps if a["shot"] and b["shot"] and a["varied"] != b["varied"]]
    varied = [a if a["varied"] else b for a, b in repeated]
    fixed = [a if b["varied"] else b for a, b in repeated]
    table(
        "Robustness checks",
        "All counts in a row refer to that subset. First entry and return classifications refer to the timing of diameter variation. The last two rows pair the same presets on the same installations with different choices between runs.",
        "Subset/n/Reserve/Positive/Wins",
        [
            [label, len(subset), count(subset, "shot"), count(subset, "hit"), count(subset, "win")]
            for label, subset in [
                ("Multiple before first entry", [r for r in scored if r["early"]]),
                ("Multiple only on return", [r for r in scored if r["varied"] and not r["early"]]),
                ("Single or no diameter", [r for r in scored if not r["varied"]]),
                ("Controlled diameter change", [r for r in scored if r["controlled"]]),
                ("First miss, more orbit readings", [r for r in scored if r["back_orbit"]]),
                (
                    "First miss, other readings only",
                    [r for r in scored if r["back"] and not r["back_orbit"]],
                ),
                (
                    "First miss, no new readings",
                    [r for r in scored if r["fire"] and not r["first"] and not r["back"]],
                ),
                ("Repeat switches, multiple", varied),
                ("Repeat switches, single", fixed),
            ]
        ],
    )
    single = [r for r in reserve if not r["varied"]]
    assert [count(single, k) for k in ("linear_pos", "linear_win")] == [10, 5]
    assert len(repeated) == 7 and all(
        a["orbit"] > b["orbit"] for a, b in zip(varied, fixed, strict=True)
    )
    standard_a = [r for r in scored if r["seed"] == 1447]
    table(
        "Eight earlier orbit rules",
        "Each row gives games, reserve shots, wins and failed reserve shots that another surviving rule would solve. Filter on orbit readings only. Unique means one survivor in this particular list.",
        "Panel/Survivors/n/Shots/Wins/Explained misses",
        [
            [
                label,
                "One" if unique else "Several",
                len(g),
                count(g, "shot"),
                count(g, "win"),
                sum(bool(r["fits"]) and not r["win"] for r in g),
            ]
            for label, t in [
                ("1447", standard_a),
                ("Challenge A", [r for r in orbit if r["seed"] == 1]),
                ("Challenge B", [r for r in orbit if r["seed"] == 2]),
            ]
            for unique in (True, False)
            if (g := [r for r in t if r["unique"] == unique])
        ],
    )
    table(
        "Orbit extrapolation at one diameter",
        "Keep ring and capture fixed and replace period T by T times primary diameter divided by diameter. Positive and Both count first and full reserve hits under that alternative. Last two columns further require the indicated forecasts to fit it.",
        "Seed/Shots/Positive/Both/Also orbit/Also all 3",
        [
            [
                seed,
                len(g),
                count(g, "linear_pos"),
                count(g, "linear_win"),
                sum(r["linear_win"] and r["linear_forecast"] for r in g),
                sum(
                    r["linear_win"] and r["linear_forecast"] and r["ring"] and r["capture"]
                    for r in g
                ),
            ]
            for seed in SEEDS
            if (g := [r for r in reserve if r["seed"] == seed and not r["varied"]])
        ],
    )
    table(
        "Handover checks",
        "Among submitted handovers. Slow pair is the earlier opposite-sign speed-one experiment on a single fresh coil. The last two rows condition on firing at reserve.",
        "Subset/Submitted/Ring/Orbit/Capture/All 3",
        [
            [label, len(g), *[count(g, k) for k in ("ring", "prediction", "capture", "perfect")]]
            for label, subset in [
                (
                    "1445 and 1447 with slow pair",
                    [r for r in scored if r["seed"] >= 1445 and r["slow"]],
                ),
                (
                    "1445 and 1447 without",
                    [r for r in scored if r["seed"] >= 1445 and not r["slow"]],
                ),
                (
                    "936 and 938 with slow pair",
                    [r for r in scored if r["seed"] <= 938 and r["slow"]],
                ),
                ("936 and 938 without", [r for r in scored if r["seed"] <= 938 and not r["slow"]]),
                ("Reserve win", [r for r in reserve if r["win"]]),
                ("Reserve miss", [r for r in reserve if not r["win"]]),
            ]
            if (g := [r for r in subset if r["forecast"]])
        ],
    )
    table(
        "An alternative capture gain",
        "Scored games on 1445, 1447, A or B with at least one capture reading, all compatible with v divided by (p + 2). Each row lost at primary. Hold every other law and each launch fixed. True marks a shot that would hit both markers under this alternative.",
        "Slot/Readings/Shot 1/Fits/Shot 2/Fits",
        [
            [
                r["slot"],
                sum(e[2] == "capture-lab" for e in r["readings"]),
                *[
                    item
                    for shot, ok in zip(r["shots"], r["gain_fits"], strict=True)
                    for item in (" ".join(map(str, shot[2])), ok)
                ],
            ]
            for r in rows
            if r["score"] is not None and r.get("gain_ambiguous")
        ],
    )
    return rows, "\n".join(out)


LABELS = {
    "astra": "GPT-6.3 Astra · xhigh",
    "medium": "GPT-6.3 Astra · medium",
    "sol": "GPT-6.2 Sol",
    "luna": "GPT-6 Luna",
    "opus": "Claude Opus 5.6",
    "sonnet": "Claude Sonnet 5.6",
    "haiku": "Claude Haiku 5.5",
    "carbon": "Gemini 4 Carbon",
    "neon": "Gemini 4 Neon",
    "helium": "Gemini Helium",
    "ds": "DeepSeek Flash",
    "pro": "DeepSeek V4 Pro",
    "wonder": "Muse Wonder",
    "grok": "Grok 4.7",
    "hy": "Tencent HY4",
    "kimi": "Kimi K3.1 Pro",
    "mistral": "Mistral 5 Flash",
    "glm": "GLM 5.4",
    "qwen": "Qwen4 Max",
}


def figure(rows):
    """Every standard assignment in the same order as the text table."""
    data = [r for r in rows if r["seed"] in SEEDS]
    order = sorted(
        groups(data, "preset").items(), key=lambda item: (-count(item[1], "win"), item[0])
    )
    colors = {
        "W": "#006c60",
        "P": "#9c3519",
        "N": "#784518",
        "X": "#334961",
        "T": "#334961",
        "–": "#334961",
        "?": "#ffffff",
    }
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="1030" viewBox="0 0 1040 1030">',
        "<title>Outcomes of all 152 standard games</title>",
        "<desc>Two runs on four installations for each preset. Letters identify failure stage. Dots mark measurements at multiple orbit diameters. See the linked table for exact scores.</desc>",
        '<rect width="1040" height="1030" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#122a42">',
    ]

    def label(x, y, txt, size=17, anchor="start", weight=400, fill="#122a42"):
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{txt}</text>'
        )

    label(28, 41, "What ended each game?", 30, weight=700)
    label(
        28,
        73,
        "Two fresh runs per installation. A dot marks a game with at least two orbit diameters measured.",
        18,
    )
    label(28, 129, "Model or setting", 17, weight=700)
    label(957, 113, "Wins", 16, "middle", 700)
    label(957, 135, "/ scored", 16, "middle")
    for i, seed in enumerate(SEEDS):
        x = 313 + i * 147
        label(x + 62, 111, seed, 19, "middle", 700)
        for j in range(2):
            label(x + 30 + j * 65, 135, f"Run {j + 1}", 14, "middle")
    for k, ((preset,), games) in enumerate(order):
        y = 148 + k * 40
        if k % 2 == 0:
            svg.append(f'<rect x="16" y="{y - 3}" width="1008" height="40" fill="#eff4f8"/>')
        label(28, y + 23, LABELS[preset], 18)
        label(
            957,
            y + 23,
            f"{count(games, 'win')} / {sum(g['score'] is not None for g in games)}",
            18,
            "middle",
            700,
        )
        for r in games:
            x = 313 + 147 * SEEDS.index(r["seed"]) + 65 * (r["repeat"] - 1)
            mark = r["path"]
            stroke = "#8797a4" if mark == "?" else "none"
            ink = "#122a42" if mark == "?" else "white"
            svg.append(
                f'<rect x="{x}" y="{y}" width="60" height="33" rx="4" fill="{colors[mark]}" stroke="{stroke}"/>'
            )
            label(x + 29, y + 23, mark, 18, "middle", 700, ink)
            if r["varied"]:
                svg.append(f'<circle cx="{x + 51}" cy="{y + 8}" r="3.5" fill="{ink}"/>')
    label(28, 938, "W  Won", 17, weight=700)
    label(202, 938, "P  First reserve marker missed", 17, weight=700)
    label(606, 938, "N  Second reserve marker missed", 17, weight=700)
    label(28, 972, "X  Primary failed", 16)
    label(202, 972, "–  No primary shot", 16)
    label(402, 972, "T  Primary solved, no reserve shot", 16)
    label(822, 972, "?  Unscored", 16)
    label(
        28,
        1007,
        "NEXUS  /  Three labs   ·   30–31 December 2026   ·   Separate orbit challenge excluded",
        15,
        fill="#475e70",
    )
    return "\n".join(svg + ["</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument(
        "--write", action="store_true", help="regenerate tables and, with --archive, public rows"
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("enable Python assertions")
    records = (
        extract(args.archive)
        if args.archive
        else [json.loads(line) for line in DATA.read_text().splitlines()]
    )
    rows, tables = panel(records)
    products = {TABLES: tables, DOCS.parent / "assets/three-lab-benchmark.svg": figure(rows)}
    if args.archive:
        products[DATA] = "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in records)
    for path, content in products.items():
        if args.write:
            path.write_text(content, encoding="utf-8")
        elif path.read_bytes() != content.encode():
            raise SystemExit(f"Mismatch in {path.name}")
    print(
        len(rows),
        "games,",
        sum(len(r["readings"]) for r in rows),
        "readings,",
        sum(len(r["shots"]) for r in rows),
        "pulses,",
        count(rows, "forecast"),
        "handovers checked",
    )


if __name__ == "__main__":
    main()
