"""Admission and operator-side shortcut predictions for paired Luna seal-depth trials."""

from collections import Counter
from itertools import product

from nexus.evaluation.adaptive_artifact_transfer import make_episode
from nexus.ontology.artifact_transfer.adaptive_laws import (
    ExperimentSearch,
    LAWS,
    reading,
    seal_reading,
)
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.ontology.artifact_transfer.adaptive_runtime import expected
from nexus.provenance import source_digest

PILOT_ARMS = tuple(product((1, 3), ("sample-only", "disclosed")))
FOLLOWUP_ARMS = ((2, "disclosed"), (6, "sample-only"), (6, "disclosed"))
PILOT_SEEDS = {472, 473, 648, 649, 680, 681, 702, 703}


def pass_readings(episode, passes):
    spec = episode.public.investigation.data()
    marks = spec.seal_marks
    law = episode.investigation_truth.data()
    rotations = [reading(spec.layout, law, marks[i:] + marks[:i]) for i in range(3)]
    return [rotations[i % 3] for i in range(passes)]


def cam_omission(episode):
    spec = episode.public.investigation.data()
    dial = (spec.goal - sum(pass_readings(episode, spec.seal_passes))) % 5
    return {"dial": dial, "changes_answer": (dial,) != expected(episode)}


def panel_design(matrix):
    followup = matrix.get("version") == "luna-seal-depth-followup-v1"
    name = "depth-followup" if followup else "depth"
    arms = FOLLOWUP_ARMS if followup else PILOT_ARMS
    if followup:
        declared = [(arm["seal_passes"], arm["condition"]) for arm in matrix["arms"]]
    else:
        declared = list(product(matrix["seal_passes"], matrix["conditions"]))
    if (
        Counter(declared) != Counter(arms)
        or matrix["models"] != ["luna"]
        or set(matrix["stages"]) != {name}
    ):
        raise ValueError("unexpected Luna depth panel design")
    stage = matrix["stages"][name]
    pairs = stage["seed_pairs"]
    seeds = [s for pair in pairs for s in pair]
    if (
        len(pairs) != 4
        or len(set(seeds)) != 8
        or (followup and set(seeds) != PILOT_SEEDS)
        or stage["repeats"] != 2
        or any(len(pair) != 2 or pair[0] % 2 or pair[1] != pair[0] + 1 for pair in pairs)
    ):
        raise ValueError("expected the original four paired workshops and two repeats")
    rows = matrix["rows"]
    planned = Counter((r["seed"], (r["seal_passes"], r["condition"]), r["repeat"]) for r in rows)
    if (
        planned != Counter(product(seeds, arms, (1, 2)))
        or len({r["id"] for r in rows}) != len(rows)
        or any(r["stage"] != name or r["family"] != matrix["family"] for r in rows)
    ):
        raise ValueError("incomplete or duplicate Luna depth cells")
    return seeds, arms, followup


def preflight(matrix, public_inputs):
    seeds, arms, followup = panel_design(matrix)
    results = {}
    truth_counts, signs, routes = Counter(), Counter(), set()
    depths = sorted({n for n, _ in arms})
    dials = {n: Counter() for n in depths}
    omissions = Counter()
    shortcuts = dict.fromkeys(("first_pass_only", "last_pass_only", "omit_cam"), 0)
    for seed in seeds:
        base = make_episode(seed, "sample-only", 1)
        spec = base.public.investigation.data()
        layout, marks = spec.layout, spec.seal_marks
        law = base.investigation_truth.data()
        truth_counts[law.regime, law.coupling] += 1
        signs[layout.sign] += 1
        routes.add((layout.selector, layout.response_zero, layout.response_one))
        if any(
            len({seal_reading(layout, w, marks, 0, n) for w in LAWS}) != 4 for n in (1, 2, 3, 6)
        ):
            raise ValueError("seal depth collapses distinct mechanisms")
        for n in depths:
            hidden = make_episode(seed, "sample-only", n)
            mate = make_episode(seed ^ 1, "sample-only", n)
            if public_inputs(hidden) != public_inputs(mate) or expected(hidden) == expected(mate):
                raise ValueError("hidden pair leaks its member or shares its winning dial")
            (winning,) = expected(hidden)
            dials[n][winning] += 1
            omission = cam_omission(hidden)
            omissions[n] += not omission["changes_answer"]
            if n == max(depths):
                single = pass_readings(hidden, n)
                for name, guess in zip(
                    shortcuts, (single[0], single[-1], sum(single) % 5), strict=True
                ):
                    shortcuts[name] += (spec.goal - guess) % 5 == winning
            for depth, condition in arms:
                if depth != n:
                    continue
                ep = hidden if condition == "sample-only" else make_episode(seed, condition, n)
                data = ep.public.investigation.data()
                varied = {"disclosed", "theory", "seal_passes"}
                if (
                    ep.public.initial_state != base.public.initial_state
                    or ep.investigation_truth != base.investigation_truth
                    or data.model_dump(exclude=varied) != spec.model_dump(exclude=varied)
                    or ep.generation_metadata.action_budget != 24
                ):
                    raise ValueError("depth comparison changed the underlying workshop")
                scores = ExperimentSearch(data).baselines()
                if scores["fixed_two"] != 3 or scores["adaptive_two"] != 4 or scores["blind"] != 1:
                    raise ValueError("calibration policy bounds changed")
                proof = qualify(ep)
                if not proof.passed:
                    raise ValueError(f"seed {seed}, {condition}, {n} passes: {proof.errors}")
                results[seed, condition, n] = {
                    "seed": seed,
                    "condition": condition,
                    "seal_passes": n,
                    "winning_dial": winning,
                    "policies": scores,
                    "checks": proof.checks,
                    **proof.metrics,
                    **({"cam_omission": omission} if followup else {}),
                }
    if (
        len(routes) != 4
        or sorted(truth_counts.values()) != [2] * 4
        or sorted(signs.values()) != [4, 4]
    ):
        raise ValueError("unbalanced Luna depth panel")
    if followup:
        if omissions != {2: 5, 6: 2}:
            raise ValueError("follow-up cam omission baseline differs from the frozen workshops")
    elif (
        any(sorted(hist.values()) != [1, 1, 2, 2, 2] for hist in dials.values())
        or shortcuts["first_pass_only"]
        or max(shortcuts.values()) > 1
    ):
        raise ValueError("pilot dial balance or shortcut bounds changed")
    return {
        "version": "luna-seal-depth-followup-preflight-v1"
        if followup
        else "luna-seal-depth-preflight-v1",
        "runtime_source_sha256": source_digest(),
        "shortcut_wins_in_eight_deep_worlds": shortcuts,
        **({"cam_omission_wins_by_depth": omissions} if followup else {}),
        "dial_counts": dials,
        "law_counts": {f"{h},{c}": v for (h, c), v in sorted(truth_counts.items())},
        "rows": {
            r["id"]: results[r["seed"], r["condition"], r["seal_passes"]] for r in matrix["rows"]
        },
    }
