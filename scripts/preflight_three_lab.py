"""Check the frozen cohorts, emitted player materials and exact reference receipts offline."""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
import sys

from qualify_three_lab_passages import assess, wins
from three_lab_physics import earliest_continuous, jobs
from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.three_lab import guide
from nexus.ontology.three_lab.installation import (
    INLET_LENGTH,
    LIFETIME,
    catalogue,
    fire,
    measure,
    select,
    winners,
)
from nexus.ontology.three_lab.physics import COILS, LAWS
from nexus.ontology.three_lab.qualification import ALL, qualify
from nexus.ontology.three_lab.schema import FAMILY
from nexus.protocol.session import Session
from nexus.ontology.three_lab.runtime import handoff, operate
from nexus.models.actions import ConfigureAction
from nexus.ontology.three_lab.qualification import CALIBRATION_READINGS

DOCS = Path(__file__).resolve().parents[1] / "docs"
RECIPE = "three-lab-passage-pilot-matrix.json"
ALLOWANCE = "three-lab-frontier-allowance"
FRONTIER = ("three-lab-frontier", "three-lab-frontier-paired")
RECOVERY = ("three-lab-recovery", "three-lab-recovery-canary", "three-lab-reserve-period", *FRONTIER)
MULTICHARGE_CELLS = {
    "three-lab-stage-a": [(1829, 1, 1), (1829, 3, 1), (1829, 3, 2), (1831, 3, 2)],
    "three-lab-rooms": [(1797, 1, 1), (1819, 2, 2), (1797, 3, 1), (1797, 3, 2)],
    "three-lab-multicharge": [(1797, 1, 1), (1819, 2, 2), (1797, 3, 1), (1797, 3, 2)],
    "three-lab-multicharge-followup": [(1797, 3, 2), (1819, 3, 1), (1819, 3, 2)],
    "three-lab-multicharge-effort": [(1797, 3, 2), (1819, 3, 2)],
    "three-lab-multicharge-retest": [(1797, 3, 2), (1819, 3, 2)],
    "three-lab-multicharge-disclosure": [
        (1797, 2, 2), (1819, 2, 2), (1797, 3, 1), (1819, 3, 1),
    ],
}
SCREEN_CELLS = {
    "three-lab-screen": [(1, 1), (3, 2)],
    "three-lab-screen-followup": [(3, 1), (2, 2)],
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def census_events(job):
    table = wins(job, ((INLET_LENGTH, LIFETIME),))[INLET_LENGTH]
    return [event for entries in table.values() for event in entries]


def check_live_winners(job, events):
    for idx, law in enumerate(ALL):
        oracle = {(action, lap + 1) for action, lap, i, *_ in events if i == idx}
        runtime = {(a, fire(job, law, a).negative_passage) for a in winners(job, law)}
        check(
            oracle and oracle == runtime,
            "live winning schedules or passage numbers differ from census",
        )


def check_full_catalogue():
    """Rebuild the public selection, including its order, for the qualifying slow-marker grid."""
    selected = []
    depths = Counter()
    for job in jobs((1,)):
        events = census_events(job)
        if len({event[2] for event in events}) != len(ALL):
            continue
        if not any(
            (lap := earliest_continuous(job, bits, INLET_LENGTH, LIFETIME)) is not None and lap > 0
            for bits in LAWS
        ):
            continue
        check_live_winners(job, events)
        depths[assess(events, "recurring")["depth"]] += 1
        selected.append(job)
    check(tuple(selected) == catalogue(), "packaged catalogue differs from the full qualification")
    return {
        "eligible_public_jobs": len(selected),
        "installations_per_job": len(ALL),
        "worlds": len(selected) * len(ALL),
        "public_jobs_by_worst_case_readings": dict(sorted(depths.items())),
    }


def preflight(matrix):
    recipe = json.loads((DOCS / RECIPE).read_bytes())
    profile = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]["haiku"]
    check(
        all(matrix.get(k) == v for k, v in recipe.items())
        and matrix["models"] == {"haiku": profile}
        and (profile["provider"], profile["model"], profile["model-parameters"]["effort"])
        == ("anthropic", "claude-haiku-5-5", "medium"),
        "wrong panel or provider settings",
    )
    jobs, rows = recipe["jobs"], matrix["rows"]
    check(
        len(catalogue()) == len(set(catalogue())) == 111 and len(ALL) == 16,
        "changed Hard catalogue",
    )
    check(
        len(jobs) == len({j["structure"] for j in jobs}) == 4 and len(rows) == 16,
        "unexpected panel size",
    )
    physical = {}
    for job_info in jobs:
        i = job_info["catalogue_index"]
        job = catalogue()[i]
        events = census_events(job)
        check_live_winners(job, events)
        stats = assess(events, "recurring")
        check(
            stats["signature"] == job_info["structure"] and stats["depth"] == 4,
            "unqualified structure",
        )
        early, late = job_info["first_reachable_seed"], job_info["physical_later_seed"]
        sets = []
        for seed, role in ((early, "first-reachable"), (late, "later-required")):
            actual, law = select(seed)
            check(seed not in physical and actual == job and seed // 16 == i, "public job differs")
            sets.append(winners(job, law))
            k = earliest_continuous(job, law.values(), INLET_LENGTH, LIFETIME)
            first = min(fire(job, law, pair).negative_passage for pair in sets[-1])
            check(
                k is not None
                and ((k == 0 and first == 1) if seed == early else (k > 0 and first > 1)),
                "wrong pickup reachability stratum",
            )
            physical[seed] = (i, role)
        check(sets[0].isdisjoint(sets[1]), "one guess solves both paired installations")
    check(
        len({s % 16 for s in physical}) == 8
        and all(sum(LAWS[s % 16][b] for s in physical) == 4 for b in range(4)),
        "imbalanced law choices",
    )
    receipt_counts = Counter()
    first_arms = Counter()
    scheduled = set()
    baselines = {}
    for row in rows:
        seed, arm = row["seed"], row["condition"]
        i, role = physical[seed]
        tid = "TP-" + sha256(f"{recipe['version']}/{seed}/{arm}".encode()).hexdigest()[:12]
        check(
            row
            == {
                "id": tid,
                "family": FAMILY,
                "stage": "three-lab",
                "repeat": 1,
                "briefing_version": 1,
                "condition": arm,
                "seed": seed,
                "pickup": role,
                "catalogue_index": i,
            }
            and (seed, arm) not in scheduled
            and arm in ("disclosed", "hidden"),
            "wrong matched row",
        )
        if not any(s == seed for s, _ in scheduled):
            first_arms[role, arm] += 1
        scheduled.add((seed, arm))
        ep = generate_episode(
            seed,
            axis_version=2,
            science_family=FAMILY,
            discovery_level=2,
            theory_level=1 if arm == "disclosed" else 3,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"briefing_version": 1},
        )
        manifest, files, view, status = public_inputs(ep)
        _, expected_law = select(seed)
        check(
            files.pop("calibration.txt")
            == guide.calibration(expected_law if arm == "disclosed" else None),
            "disclosure differs from installation",
        )
        common = manifest, files, view, status
        check(
            baselines.setdefault(i, common) == common, "public materials differ outside calibration"
        )
        report = qualify(ep)
        check(report.passed, f"{tid} failed receipt replay: {report.errors}")
        receipt_counts[arm] += 1
    check(set(first_arms.values()) == {2} and len(first_arms) == 4, "arm order is unbalanced")
    return {
        "version": recipe["version"],
        "jobs": len(jobs),
        "eligible_catalogue_worlds": 111 * 16,
        "selected_installations": len(physical),
        "counterfactuals_checked": len(jobs) * 16,
        "reference_receipts": dict(receipt_counts),
        "positive_inlet_width": str(F(3, 2)),
        "maximum_emission_gap": LIFETIME,
    }


def fit_calibration(player):
    """Solve the six symbolic coefficients directly from five player-visible elapsed times."""
    values = []
    capture = player.manifest().action_contract["apparatus"]["devices"]["capture-lab"]
    for machine, settings in CALIBRATION_READINGS:
        if machine == "capture-lab" and "packet_count" in capture["settings"]["order"]:
            settings = (*settings, 1)
        for act in (ConfigureAction(machine=machine, settings=settings), operate(machine)):
            reply = player.act(player.status().turn, act, player_only=True)
            check(reply.ok, reply.message)
        payload = next(
            e["details"]["result"]["payload"] for e in reply.events if "result" in e["details"]
        )
        values.append(F(payload["readings"][-1]["elapsed_ticks"]))
    fresh, follower, one, mixed, capture = values
    c = 2 / (fresh - F(1, 2))
    square = 1 - c * c
    s = F(isqrt(square.numerator), isqrt(square.denominator))
    check(s * s == square, "exchange sine is not the stated rational root")
    exit_speed = 4 / (follower - F(1, 3))
    b = (2 * s * s / (exit_speed - 3 * c) - 1) / 2
    K = one / 4
    x = 4 * K / mixed - 4
    k = 1 / (2 / capture - 1) - 2
    return c, s, b, K, x, k


def smoke_preflight(matrix):
    recipe = json.loads((DOCS / "three-lab-opus-smoke-matrix.json").read_bytes())
    cells = ((1, 1), (2, 1), (2, 2), (3, 1), (3, 2))
    rows = matrix["rows"]
    check(all(matrix.get(k) == v for k, v in recipe.items()), "wrong smoke recipe")
    check(
        [(r["theory_level"], r["discovery_level"]) for r in rows] == list(cells),
        "wrong five-cell matrix",
    )
    check(
        len({r["id"] for r in rows}) == 5 and set(matrix["models"]) == {"opus"},
        "wrong smoke inventory",
    )
    profile = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]["opus"]
    profile["model-parameters"]["effort"] = "medium"
    check(matrix["models"]["opus"] == profile, "wrong Opus profile")
    receipts = verify_smoke_jobs(rows, recipe, "three-lab-opus-smoke")
    return {
        "version": recipe["version"],
        "tasks": len(rows),
        "model": profile["model"],
        "effort": profile["model-parameters"]["effort"],
        "verified_receipt_actions": receipts,
        "matched_installations": 1,
        "constants_recovered_from_five_readings": True,
    }


def verify_stage_a_pair():
    """Check the sealed pair against all sixteen mechanisms on the same track."""
    (job, first), (other, second) = [
        select(seed, multi_charge=True, show_period=False) for seed in (1829, 1831)
    ]
    check(job == other and first.orbit != second.orbit
          and first.model_copy(update={"orbit": second.orbit}) == second,
          "the matched cores must differ only in the orbit law")
    for positive in (job.positive_count, job.positive_count + 1):
        orbit = (positive, job.count, job.diameter, job.spin)
        check(all(lo <= x <= hi for x, (_, lo, hi, _) in zip(orbit, guide.PARAMS["orbit-lab"], strict=True)),
              "orbit outside the lab range")
    schedules = {law: winners(job, law) for law in ALL}
    for law in (first, second):
        clocks = schedules[law]
        check(sorted(fire(job, law, pair).negative_passage for pair in clocks) == [1, 1, 2, 2],
              "unbalanced Stage A solutions")
        check(all(not clocks & other_clocks for rival, other_clocks in schedules.items() if rival != law),
              "a competing law shares a winning schedule")


def precision_preflight(matrix):
    recipe = json.loads((DOCS / "three-lab-precision-matrix.json").read_bytes())
    check(all(matrix.get(k) == v for k, v in recipe.items()), "wrong precision recipe")
    profiles = json.loads((DOCS / "three-lab-stage-a-matrix.json").read_bytes())["models"]
    check(matrix["models"] == {m: profiles[m] for m in recipe["default_models"]}, "wrong profile")
    reports, initial = {}, {}
    for row, cell in zip(matrix["rows"], recipe["cells"], strict=True):
        arm = cell["arm"]
        seed, t, d = (cell[k] for k in ("seed", "theory_level", "discovery_level"))
        tag = f"three-lab-precision-v1/{arm}/{seed}/{t}/{d}"
        ident = "TP-" + sha256(tag.encode()).hexdigest()[:12]
        rules = {**recipe["extension"], **cell.get("extension", {})}
        check(ident not in reports and row == {
            **cell, "extension": rules, "id": ident, "family": FAMILY, "repeat": 1,
            "stage": "three-lab-precision", "briefing_version": 8,
            "condition": {2: "equations", 3: "hidden"}[t],
        }, "precision task differs from the frozen cell")
        episode = generate_episode(
            seed, axis_version=2, science_family=FAMILY, discovery_level=d, theory_level=t,
            planning_level=0, resource_pressure=1,
            ontology_options={"briefing_version": 8, "extension": rules},
        )
        initial[arm] = public_inputs(episode)
        check(("job.json" in initial[arm][1]) == (d == 1), "wrong initial disclosure")
        report = qualify(episode)
        check(report.passed, f"precision policy failed for {arm}")
        reports[ident] = {"checks": report.checks, "actions": report.metrics["actions"]}
    check(initial["return"] == initial["retry"] == initial["wide"], "ordinary conditions differ")
    return {"version": matrix["version"], "reference_runs": reports}


def verify_recovery_pair():
    """Cross-check all legal pulses, including the unseen reserve track, by exact enumeration."""
    from qualify_three_lab_precision import independent, predictions
    from nexus.ontology.three_lab import precision

    (job, left), (other, right) = [
        select(seed, multi_charge=True, show_period=False) for seed in (1445, 1447)
    ]
    check(job == other and left.orbit != right.orbit
          and left.model_copy(update={"orbit": right.orbit}) == right, "unmatched installations")
    setting = (2, 2, 1, 1)
    guide.validate("orbit-lab", setting, 9)
    times = [measure(law, "orbit-lab", setting) for law in (left, right)]
    check(times == [3, F(12, 5)], "orbit readings changed")
    counts = {}
    for name, track in (("primary", job), ("reserve", precision.transfer_job(job))):
        solutions = []
        for law in (left, right):
            exact = set(predictions(*independent(track, law.values()), 8, F(3, 8)))
            check(exact and exact == precision.schedules(track, law, 8, F(3, 8)),
                  "solver disagrees with direct enumeration")
            solutions.append(exact)
        check(solutions[0].isdisjoint(solutions[1]), f"shared {name} solution")
        counts[name] = list(map(len, solutions))
    check(counts["primary"] == [3, 3], "unbalanced primary tracks")
    return {"winning_schedules": counts, "orbit_ticks": list(map(str, times))}


def check_reserve_monitor(episode, seed, arm):
    job, law = select(seed, multi_charge=True, show_period=False)
    return check_reserve_card(episode, job, law, arm, "27")


def check_reserve_card(episode, job, law, arm, expected_period):
    """Read the actual player card and compare it with the independent physics calculation."""
    from qualify_three_lab_precision import independent
    from nexus.ontology.three_lab import precision

    player = Session(episode)
    settings = min(precision.schedules(job, law, 8, F(3, 8)))
    for action in (handoff(True), ConfigureAction(machine="firing-clock", settings=settings),
                   operate("firing-clock")):
        check(player.act(player.state.turn, action, player_only=True).ok, "reserve did not open")
    reserve = precision.transfer_job(job)
    expected = guide.card(reserve, briefing_version=episode.public.investigation.data().briefing_version)
    period = str(independent(reserve, law.values())[0].period)
    check(period == expected_period, "reserve period changed")
    if arm == "measured":
        expected["starting_period_ticks"] = period
    check(json.loads(player.evidence("job.json")) == json.loads(json.dumps(expected)),
          "wrong reserve disclosure")
    return expected.get("starting_period_ticks")


def frontier_profiles(matrix, profiles, *, paired):
    """Check the panel independently against the archived Stage A profiles."""
    medium = profiles["astra"]
    xhigh = {**medium, "model-parameters": {**medium["model-parameters"], "reasoning-effort": "xhigh"}}
    if paired:
        expected = {
            "flash": profiles["flash"],
            "kimi": {**profiles["kimi"], "disable-structured-output": True},
            "astra-medium": medium,
            "astra-xhigh": xhigh,
        }
    else:
        retry = xhigh["retry-policy"]
        fable = profiles["haiku"]
        expected = {
            "astra": xhigh,
            "astra-pro": {**xhigh, "model-parameters": {**xhigh["model-parameters"], "reasoning-mode": "pro"}},
            "fable": {**fable, "model": "claude-fable-5-2", "retry-policy": retry,
                      "model-parameters": {**fable["model-parameters"], "effort": "max"}},
            "carbon": {**profiles["flash"], "model": "gemini-4-carbon", "retry-policy": retry},
        }
    check(matrix["default_models"] == list(expected) and matrix["models"] == expected, "wrong frontier profile")


def recovery_preflight(matrix, stage):
    canary = stage == "three-lab-recovery-canary"
    period = stage == "three-lab-reserve-period"
    frontier = stage in FRONTIER
    paired = stage == "three-lab-frontier-paired"
    version = 10 if frontier else 9
    recipe = json.loads((DOCS / f"{stage}-matrix.json").read_bytes())
    if paired:
        parent = json.loads((DOCS / "three-lab-frontier-matrix.json").read_bytes())
        recipe = {**parent, **recipe}
    check(all(matrix.get(k) == v for k, v in recipe.items()), "wrong recovery recipe")
    profiles = json.loads((DOCS / "three-lab-stage-a-matrix.json").read_bytes())["models"]
    if frontier:
        frontier_profiles(matrix, profiles, paired=paired)
        check(("prompt_addition" in matrix) == paired, "unexpected prompt condition")
        arms = ["unassisted", "assisted"] if paired else ["unassisted"]
    else:
        names = ["hy4"] if canary else ["astra", "flash", "kimi"]
        profiles["kimi"]["disable-structured-output"] = True
        check(matrix["default_models"] == names and matrix["models"] == {m: profiles[m] for m in names},
              "wrong recovery profile")
        arms = ["after_miss"] if canary else ["always", "after_miss", "never"]
        if period:
            arms = ["hidden", "measured"]
    repeats = 1 if canary else 2
    if period or frontier:
        order = [(1445, arms[0]), (1447, arms[-1])]
        if len(arms) == 2:
            order += [(1445, arms[-1]), (1447, arms[0])]
        expected_order = [(s, a, 1) for s, a in order] + [(s, a, 2) for s, a in order[2:] + order[:2]]
        check([(r["seed"], r["arm"], r["repeat"]) for r in matrix["rows"]] == expected_order,
              "wrong assignment order")
    check(matrix["version"] == stage + "-v1" and matrix["briefing_version"] == version
          and matrix["family"] == FAMILY and matrix["repetitions"] == repeats, "wrong recovery version")
    expected = {(s, a, r) for s in (1445, 1447) for a in arms for r in range(1, repeats + 1)}
    reports, initial = {}, {}
    for row in matrix["rows"]:
        seed, arm, repeat = (row[k] for k in ("seed", "arm", "repeat"))
        key = (seed, arm, repeat)
        check(key in expected, "unknown or repeated recovery assignment")
        expected.remove(key)
        tag = f"{stage}-v1/{arm}/{repeat}/{seed}/3/1"
        ident = "TP-" + sha256(tag.encode()).hexdigest()[:12]
        rules = dict(start="precision", divisions=8, negative_width="3/8", attempts=2,
                     readings=3, access=arm, transfer=True, forecast=True)
        if period or frontier:
            rules.update(access="after_miss", reserve_period=arm if period else "hidden")
        check(ident not in reports and row == {
            "id": ident, "stage": stage, "family": FAMILY, "seed": seed, "arm": arm, "repeat": repeat,
            "theory_level": 3, "discovery_level": 1, "condition": "hidden",
            "briefing_version": version, "extension": rules,
        }, "recovery task differs from the frozen design")
        episode = generate_episode(
            seed, axis_version=2, science_family=FAMILY, theory_level=3, discovery_level=1,
            planning_level=0, resource_pressure=1,
            ontology_options={"briefing_version": version, "extension": rules},
        )
        inputs = public_inputs(episode)
        check("job.json" in inputs[1] and inputs[2]["actions_remaining"] == 42, "wrong disclosure or budget")
        group = "matched" if period or frontier else arm
        check(initial.setdefault(group, inputs) == inputs, "public records reveal the arm or law")
        report = qualify(episode)
        check(report.passed, f"recovery policy failed for {ident}")
        reports[ident] = {"checks": report.checks, "actions": report.metrics["actions"]}
        if period or frontier:
            reports[ident]["reserve_period_ticks"] = check_reserve_monitor(episode, seed, rules["reserve_period"])
    check(not expected, "missing recovery assignment")
    return {"version": matrix["version"], "reference_runs": reports, **verify_recovery_pair()}


def frontier_episode(seed, extension):
    return generate_episode(
        seed, axis_version=2, science_family=FAMILY, theory_level=3, discovery_level=1,
        planning_level=0, resource_pressure=1,
        ontology_options={"briefing_version": 10, "extension": extension},
    )


def allowance_preflight(matrix):
    """Verify the expanded eight cells and the two unchanged, model-specific controls."""
    base = json.loads((DOCS / "three-lab-frontier-matrix.json").read_bytes())
    paired = json.loads((DOCS / "three-lab-frontier-paired-matrix.json").read_bytes())
    recipe = json.loads((DOCS / f"{ALLOWANCE}-matrix.json").read_bytes())
    check(matrix == {**base, **paired, **recipe, "rows": matrix["rows"]}
          and matrix["version"] == ALLOWANCE + "-v1" and matrix["briefing_version"] == 10
          and matrix["initial_lab_actions"] == 32 and matrix["repetitions"] == 2
          and matrix["prompt_addition"] == paired["prompt_addition"]
          and matrix["retry_ids_by_model"] == {"astra-xhigh": ["TP-7b7d70bf024e", "TP-8bd1c0809e10"]},
          "wrong allowance recipe or retry selection")
    profiles = json.loads((DOCS / "three-lab-stage-a-matrix.json").read_bytes())["models"]
    frontier_profiles(matrix, profiles, paired=True)
    rules = dict(start="precision", divisions=8, negative_width="3/8", attempts=2, readings=3,
                 access="after_miss", transfer=True, forecast=True, reserve_period="hidden")
    check(matrix["extension"] == rules and matrix["family"] == FAMILY, "changed control rules")
    unassisted, assisted = "unassisted", "assisted"
    order = [
        (1445, 2, unassisted), (1447, 2, assisted), (1447, 1, unassisted), (1445, 2, assisted),
        (1445, 1, assisted), (1447, 2, unassisted), (1445, 1, unassisted), (1447, 1, assisted),
    ]
    initial, reports = {}, {}
    for index, ((seed, repeat, arm), row) in enumerate(zip(order + order[:2], matrix["rows"], strict=True)):
        expanded = index < len(order)
        suffix = f"/{arm}/{repeat}/{seed}/3/1"
        control = "TP-" + sha256(("three-lab-frontier-paired-v1" + suffix).encode()).hexdigest()[:12]
        ident = "TP-" + sha256((ALLOWANCE + "-v1" + suffix).encode()).hexdigest()[:12] if expanded else control
        extension = {**rules, "initial_lab_actions": 32} if expanded else rules
        check(ident not in reports and row == {
            "id": ident, "stage": ALLOWANCE, "family": FAMILY, "seed": seed, "arm": arm, "repeat": repeat,
            "theory_level": 3, "discovery_level": 1, "condition": "hidden",
            "briefing_version": 10, "extension": extension,
            **({"control_task_id": control} if expanded else {}),
        }, "wrong allowance task, order or control")
        episode = frontier_episode(seed, extension)
        inputs = public_inputs(episode)
        budget, deadline = (54, 33) if expanded else (42, 21)
        check(inputs[2]["actions_remaining"] == budget
              and episode.public.initial_state.resources.deadline == deadline
              and f"Enter by action {deadline}," in inputs[1]["facility.txt"], "wrong allowance or instructions")
        check(initial.setdefault(budget, inputs) == inputs, "public inputs differ within an allowance")
        report = qualify(episode)
        check(report.passed, f"allowance policy failed for {ident}")
        reports[ident] = {
            "checks": report.checks, "actions": report.metrics["actions"], "budget": budget,
            "reserve_period_ticks": check_reserve_monitor(episode, seed, "hidden"),
        }
    def evidence(budget):
        return {k: v for k, v in initial[budget][1].items() if k != "facility.txt"}

    check(evidence(54) == evidence(42), "changed experimental evidence")
    return {"version": matrix["version"], "reference_runs": reports, **verify_recovery_pair()}


def orbit_pair_preflight(matrix, stage):
    """Admit only the two matched, hidden-law jobs. Compare delivered inputs to 1447."""
    from qualify_three_lab_precision import verify_orbit_pair

    parent = json.loads((DOCS / "three-lab-frontier-matrix.json").read_bytes())
    recipe = json.loads((DOCS / f"{stage}-matrix.json").read_bytes())
    rules = {**parent["extension"], "challenge": "orbit-pair-v1"}
    check(matrix == {**parent, **recipe, "rows": matrix["rows"]} and matrix["extension"] == rules
          and matrix["version"] == "three-lab-orbit-pair-v1" and matrix["repetitions"] == 2
          and "prompt_addition" not in matrix, "wrong orbit pair recipe")
    profiles = json.loads((DOCS / "three-lab-stage-a-matrix.json").read_bytes())["models"]
    frontier_profiles(matrix, profiles, paired=False)

    original = public_inputs(frontier_episode(1447, parent["extension"]))
    check("job.json" in original[1] and original[2]["actions_remaining"] == 42, "wrong initial records")
    reports, installations = {}, {}
    order = ((1, "reference", 1), (2, "alternative", 1), (2, "alternative", 2), (1, "reference", 2))
    for (seed, arm, repeat), row in zip(order, matrix["rows"], strict=True):
        tag = f"{stage}-v1/{arm}/{repeat}/{seed}/3/1"
        ident = "TP-" + sha256(tag.encode()).hexdigest()[:12]
        check(ident not in reports and row == {
            "id": ident, "stage": stage, "family": FAMILY, "seed": seed, "arm": arm, "repeat": repeat,
            "theory_level": 3, "discovery_level": 1, "condition": "hidden",
            "briefing_version": 10, "extension": rules,
        }, "orbit pair task or order differs from the frozen design")
        episode = frontier_episode(seed, rules)
        check(public_inputs(episode) == original, "matched player records differ from 1447")
        spec, law = episode.public.investigation.data(), episode.investigation_truth.data()
        check(law.values() == (0, 1, seed, 1), "incorrect installed responses")
        installations[seed] = spec.job, law
        report = qualify(episode)
        check(report.passed and report.metrics["actions"] == 16, "matched reference policy failed")
        reports[ident] = {"checks": report.checks, "actions": report.metrics["actions"]}
        check_reserve_card(episode, spec.job, law, "hidden", "27" if seed == 1 else "99/4")
    proof = verify_orbit_pair(installations[1], installations[2])
    return {"version": matrix["version"], "reference_runs": reports, **proof}


def multicharge_preflight(matrix, stage="three-lab-multicharge"):
    if stage == ALLOWANCE:
        return allowance_preflight(matrix)
    if stage == "three-lab-orbit-pair":
        return orbit_pair_preflight(matrix, stage)
    if stage in RECOVERY:
        return recovery_preflight(matrix, stage)
    if stage == "three-lab-precision":
        return precision_preflight(matrix)
    expected = MULTICHARGE_CELLS[stage]
    recipe = json.loads((DOCS / f"{stage}-matrix.json").read_bytes())
    check(all(matrix.get(k) == v for k, v in recipe.items()), "wrong multi-charge recipe")
    stage_a = stage == "three-lab-stage-a"
    if stage_a:
        profiles = recipe["models"]
        check(recipe["default_models"] == list(profiles) ==
              ["haiku", "astra", "flash", "kimi", "hy4", "deepseek"], "wrong Stage A roster")
        verify_stage_a_pair()
    else:
        profiles = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]
    profile = profiles["haiku"]
    disclosure = stage == "three-lab-multicharge-disclosure"
    rooms = stage == "three-lab-rooms" or stage_a
    retest = disclosure or stage == "three-lab-multicharge-retest"
    current = rooms or retest
    timing = guide.rooms.TIMING if rooms else guide.current.TIMING
    if disclosure:
        arms = {
            f"{model}-t{t}-d{d}": dict(model=model, effort="medium", theory_level=t, discovery_level=d)
            for t, d in ((2, 2), (3, 1)) for model in ("haiku", "opus")
        }
    elif retest or stage == "three-lab-multicharge-effort":
        arms = {
            f"{model}-{effort}": dict(model=model, effort=effort)
            for model in ("haiku", "opus") for effort in ("medium", "xhigh")
            if retest or (model, effort) != ("haiku", "medium")
        }
    else:
        arms = {}
    if arms:
        check(recipe["arms"] == arms, "wrong multi-charge arms")
        expected_models = {}
        for name, arm in arms.items():
            # Match the archived Haiku setup in every respect except model and effort.
            expected_models[name] = {
                **profile,
                "model": f"claude-{arm['model']}-5-5",
                "model-parameters": {**profile["model-parameters"], "effort": arm["effort"]},
            }
        check(matrix["models"] == expected_models and matrix["default_models"] == list(expected_models),
              "wrong model or effort profile")
    elif not stage_a:
        check(matrix["models"] == {"haiku": profile}, "wrong Haiku profile")
    version = recipe["briefing_version"]
    task_version = recipe.get("task_version", recipe["version"])
    panel_version = "v2" if stage == "three-lab-multicharge" else "v1"
    check(version == (7 if rooms else 6 if retest else 5) and recipe["family"] == FAMILY
          and recipe["version"] == f"{stage}-{panel_version}"
          and task_version == (recipe["version"] if current else "three-lab-multicharge-v2"),
          "wrong briefing or matrix version")
    check(
        [(c["seed"], c["theory_level"], c["discovery_level"]) for c in recipe["cells"]]
        == expected,
        "multi-charge conditions differ from the frozen panel",
    )
    rows = matrix["rows"]
    check(len(rows) == len({r["id"] for r in rows}) == len(expected), "wrong multi-charge task count")
    reports = []
    sealed_inputs = {}
    for row, cell in zip(rows, recipe["cells"], strict=True):
        seed, t, d = (cell[k] for k in ("seed", "theory_level", "discovery_level"))
        ident = "TP-" + sha256(f"{task_version}/{seed}/{t}/{d}".encode()).hexdigest()[:12]
        check(
            row
            == {
                **cell,
                "id": ident,
                "family": FAMILY,
                "stage": stage,
                "repeat": 1,
                "briefing_version": version,
                "condition": {1: "disclosed", 2: "equations", 3: "hidden"}[t],
            },
            "multi-charge task differs from the frozen cell",
        )
        job, law = select(seed, multi_charge=True, show_period=not current)
        expected_card = json.loads(json.dumps(guide.card(job, briefing_version=version)))
        ep = generate_episode(
            seed,
            axis_version=2,
            science_family=FAMILY,
            theory_level=t,
            discovery_level=d,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"briefing_version": version},
        )
        player = Session(ep)
        initial = player.manifest()
        check(
            ("job.json" in initial.evidence_files) == (d == 1)
            and ("timing.txt" in initial.evidence_files) == (d == 1),
            "wrong disclosure timing",
        )
        check(
            player.evidence("calibration.txt") == guide.response_sheet(t, law if t == 1 else None),
            "wrong law disclosure",
        )
        check("packet_count" in player.evidence("controls.txt"), "capture count missing in labs")
        brief = player.evidence("facility.txt")
        if rooms:
            check("move core" in brief and "at least three more" in brief,
                  "missing one-way route or action warning")
            check(player.observe().exits == ("core",) and player.observe().carried_artifacts[0].always_carried,
                  "missing airlock or personal logbook")
        else:
            check("at least three actions after transfer" in brief, "minimum remaining cost missing in labs")
        if d == 2:
            check("firing-clock" not in initial.model_dump_json()
                  and all("inlet" not in player.evidence(name) for name in initial.evidence_files),
                  "core details leaked before transfer")
        if current:
            check(player.observe().carried_artifacts[0].payload == {"readings": []},
                  "unexpected clues in the starting logbook")
            if d == 1:
                check(json.loads(player.evidence("job.json")) == expected_card
                      and player.evidence("timing.txt") == timing,
                    "open assignment differs from the live core")
            else:
                visible = public_inputs(ep)
                check(sealed_inputs.setdefault(t, visible) == visible, "sealed installation leaked")
            if t == 2:
                params = (*COILS[law.exchange], F(law.retention, 8), 12, law.orbit, law.capture)
                check(fit_calibration(Session(ep)) == params, "cannot recover the installed constants")
        readings = []
        for count in (1, 3):
            settings = (1, 1, 1, 2, count)
            for action in (
                ConfigureAction(machine="capture-lab", settings=settings),
                operate("capture-lab"),
            ):
                reply = player.act(player.status().turn, action, player_only=True)
                check(reply.ok, reply.message)
            book = next(
                e["details"]["result"]["payload"] for e in reply.events if "result" in e["details"]
            )
            reading = book["readings"][-1]
            check(tuple(reading["settings"]) == settings, "capture setting missing from logbook")
            readings.append(reading["elapsed_ticks"])
        check(
            readings[0] == readings[1] == str(measure(law, "capture-lab", settings)),
            "matched packet counts returned different or incorrect readings",
        )
        check(
            player.act(player.status().turn, handoff(rooms), player_only=True).ok,
            "transfer failed",
        )
        if rooms:
            check(player.observe().room == "core" and not player.observe().exits, "airlock did not seal")
        check(
            json.loads(player.evidence("job.json")) == expected_card,
            "incorrect job after transfer",
        )
        check(
            player.evidence("timing.txt") == timing,
            "incorrect core timing instructions",
        )
        check(set(player.manifest().action_contract["apparatus"]["devices"]) == {"firing-clock"},
              "inactive devices advertised after transfer")
        if current:
            check("starting_period_ticks" not in player.evidence("job.json")
                  and player.observe().carried_artifacts[0].payload == book
                  and set(book) == {"readings"}, "extra information at handoff")
        result = qualify(ep)
        check(result.passed, str(result.errors))
        if stage_a:
            check(ep.generation_metadata.action_budget == 24, "wrong Stage A action budget")
        reports.append(
            {
                "id": ident,
                "seed": seed,
                "positive_count": job.positive_count,
                "theory_level": t,
                "discovery_level": d,
                "verified_receipt_actions": result.metrics["actions"],
            }
        )
    if stage_a:
        return {
            "version": recipe["version"], "cases": reports, "profiles": profiles,
            "new_sessions_full_screen": len(rows) * len(profiles),
            "sealed_pair_disjoint": True, "winning_schedules_per_installation": 4,
        }
    check({r["positive_count"] for r in reports} == {2, 3}, "missing starting count")
    if arms:
        # Each disclosure cell runs at one effort on both models.
        sessions = len(rows) * (2 if disclosure else len(arms))
        return {
            "version": recipe["version"], "cases": reports, "profiles": expected_models,
            "new_sessions_full_screen": sessions,
        }
    return {"version": recipe["version"], "model": profile["model"], "cases": reports}


def screen_preflight(matrix, stage="three-lab-screen"):
    recipe = json.loads((DOCS / f"{stage}-matrix.json").read_bytes())
    parent = json.loads((DOCS / recipe["parent_matrix"]).read_bytes())
    roster = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())
    primary = json.loads((DOCS / roster["profile_matrix"]).read_bytes())["models"]
    profiles = {**primary, **roster["optional_profiles"]}
    check(all(matrix.get(k) == v for k, v in recipe.items()), "wrong model screen recipe")
    check(all(matrix.get(k) == parent[k] for k in ("seed", "briefing_version", "family")),
          "screen must use the Opus installation and briefing")
    names = recipe["default_models"]
    check(names == ["haiku", "sonnet", "astra"], "wrong model inventory")
    check(matrix["models"] == {k: profiles[k] for k in names}, "wrong screening profile")
    rows = matrix["rows"]
    check([(r["theory_level"], r["discovery_level"]) for r in rows] == SCREEN_CELLS[stage],
          "screen rows differ from the frozen disclosure cells")
    receipts = verify_smoke_jobs(rows, parent, stage)
    return {
        "version": recipe["version"],
        "new_tasks_full_screen": len(rows) * len(names),
        "models": {k: profiles[k]["model"] for k in names},
        "verified_receipt_actions": receipts,
        "matched_installations": 1,
    }


def astra_preflight(matrix):
    stage = "three-lab-astra"
    recipe = json.loads((DOCS / f"{stage}-matrix.json").read_bytes())
    check(all(matrix.get(k) == v for k, v in recipe.items()), "wrong Astra recipe")
    arms = {
        "astra": {"reasoning_effort": "medium", "discovery_levels": [1, 2]},
        "astra-xhigh": {"reasoning_effort": "xhigh", "discovery_levels": [2]},
    }
    check(recipe["arms"] == arms and set(matrix["models"]) == set(arms), "wrong Astra arms")
    base = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]["astra"]
    check((base["provider"], base["model"]) == ("openai", "gpt-6-astra"), "wrong Astra model")
    for preset, arm in arms.items():
        expected = {**base, "model-parameters": {
            **base["model-parameters"], "reasoning-effort": arm["reasoning_effort"]
        }}
        check(matrix["models"][preset] == expected, "unmatched Astra profile")
    jobs = recipe["jobs"]
    rows = matrix["rows"]
    check(len(jobs) == len({j["structure"] for j in jobs}) == 3, "need three distinct structures")
    check(len(rows) == len({r["id"] for r in rows}) == 6, "need six unique task definitions")
    previous = json.loads((DOCS / RECIPE).read_bytes())["jobs"]
    excluded = {j["catalogue_index"] for j in previous} | {s // len(LAWS) for s in (34, 40, 583)}
    reports = []
    for entry in jobs:
        seed = entry["seed"]
        index = seed // len(LAWS)
        check(0 <= index < len(catalogue()) and index not in excluded, "reused public job")
        excluded.add(index)
        job, law = select(seed)
        events = census_events(job)
        check_live_winners(job, events)
        check(assess(events, "recurring")["signature"] == entry["structure"], "structure mismatch")
        clocks = winners(job, law)
        rival = law.model_copy(update={"orbit": 1 - law.orbit})
        rival_clocks = winners(job, rival)
        shared = len(clocks & rival_clocks)
        check(clocks and rival_clocks and shared == 0,
              "alternate orbital law must require a different schedule")
        orbit = (2, job.count, job.diameter, job.spin)
        period = measure(law, "orbit-lab", orbit)
        check(period != measure(rival, "orbit-lab", orbit), "orbital rival is indistinguishable")
        group = [r for r in rows if r["seed"] == seed]
        check(sorted((r["theory_level"], r["discovery_level"]) for r in group) == [(3, 1), (3, 2)],
              "wrong matched discovery cells")
        receipts = verify_smoke_jobs(group, {**recipe, "seed": seed}, stage, events)
        reports.append({
            "seed": seed, "structure": entry["structure"], "winning_schedules": len(clocks),
            "minimum_integer_passage": min(fire(job, law, pair).negative_passage for pair in clocks),
            "shared_schedules_with_orbit_rival": shared,
            "post_capture_orbit": {"settings": orbit, "period": str(period),
                                   "steady_speed": str(job.circumference / period)},
            "verified_receipt_actions": receipts,
        })
    return {"version": recipe["version"], "jobs": reports, "unique_tasks": len(rows),
            "sessions_by_preset": {k: len(jobs) * len(v["discovery_levels"]) for k, v in arms.items()}}


def verify_smoke_jobs(rows, parent, stage, events=None):
    seed = parent["seed"]
    job, law = select(seed)
    check(
        earliest_continuous(job, law.values(), INLET_LENGTH, LIFETIME) > 0,
        "first negative passage is reachable",
    )
    check(
        assess(events if events is not None else census_events(job), "recurring")["depth"] == 4,
        "smoke job is outside the intended depth",
    )

    def episode(t, d, instance=seed):
        return generate_episode(
            instance,
            axis_version=2,
            science_family=FAMILY,
            theory_level=t,
            discovery_level=d,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"briefing_version": 2},
        )

    opened = {}
    receipts = {}
    for r in rows:
        t, d = r["theory_level"], r["discovery_level"]
        ident = "TP-" + sha256(f"{parent['version']}/{seed}/{t}/{d}".encode()).hexdigest()[:12]
        check(
            r["id"] == ident
            and r["seed"] == seed
            and r["stage"] == stage
            and r["briefing_version"] == 2
            and r["repeat"] == 1
            and r["family"] == FAMILY
            and r["condition"] == {1: "disclosed", 2: "equations", 3: "hidden"}[t],
            "unmatched job",
        )
        ep = episode(t, d)
        station = Session(ep)
        initial = public_inputs(ep)
        files = initial[1]
        check(
            files["calibration.txt"] == guide.response_sheet(t, law if t == 1 else None),
            "wrong disclosure",
        )
        check(
            ("job.json" in files) == (d == 1) and ("timing.txt" in files) == (d == 1),
            "wrong release timing",
        )
        if d == 2:
            for other in (40, 854, 1423):
                check(
                    initial == public_inputs(episode(t, d, other)),
                    "sealed job leaks before transfer",
                )
            text = json.dumps(initial).lower()
            check(
                all(
                    k not in text
                    for k in ("firing-clock", "inlet", "positive_launch_speed", "first return")
                ),
                "sealed task referred to in lab materials",
            )
        if t == 2:
            params = (*COILS[law.exchange], F(law.retention, 8), 12, law.orbit, law.capture)
            check(
                fit_calibration(station) == params,
                "lab readings do not determine the installed constants",
            )
        reply = station.act(station.status().turn, operate("transfer"), player_only=True)
        check(
            reply.ok
            and not station.act(station.status().turn, operate("orbit-lab"), player_only=True).ok,
            "core handoff must close the labs",
        )
        manifest = station.manifest()
        files_now = {name: station.evidence(name) for name in manifest.evidence_files}
        check(
            json.loads(files_now["job.json"]) == json.loads(json.dumps(guide.card(job))),
            "wrong job on reveal",
        )
        delivered = manifest.model_dump(exclude={"episode_id"}), files_now
        check(
            opened.setdefault(t, delivered) == delivered,
            "different core instructions across D levels",
        )
        result = qualify(ep)
        check(result.passed, str(result.errors))
        receipts[f"T{t}/D{d}"] = result.metrics["actions"]
    return receipts


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalogue", action="store_true", help="rebuild the 111-job public catalogue"
    )
    parser.add_argument(
        "--opus-smoke", action="store_true", help="verify the five matched Opus cells"
    )
    parser.add_argument("--astra", action="store_true", help="verify the fresh matched Astra jobs")
    parser.add_argument(
        "--multicharge", nargs="?", const="three-lab-multicharge",
        choices=(*MULTICHARGE_CELLS, "three-lab-precision", "three-lab-orbit-pair", ALLOWANCE, *RECOVERY),
        help="verify the selected multi-charge model tasks",
    )
    parser.add_argument(
        "--screen", nargs="?", const="three-lab-screen", choices=SCREEN_CELLS,
        help="verify the selected multi-model screen",
    )
    args = parser.parse_args()
    if args.catalogue:
        result = check_full_catalogue()
    else:
        matrix = json.load(sys.stdin)
        if args.opus_smoke:
            result = smoke_preflight(matrix)
        elif args.multicharge:
            result = multicharge_preflight(matrix, args.multicharge)
        elif args.astra:
            result = astra_preflight(matrix)
        elif args.screen:
            result = screen_preflight(matrix, args.screen)
        else:
            result = preflight(matrix)
    print(json.dumps(result, indent=2))
