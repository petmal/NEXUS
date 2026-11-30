"""Admission of the paired Luna seal-depth experiment before any provider calls."""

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


def preflight(matrix, public_inputs):
    stage = matrix["stages"]["depth"]
    pairs = stage["seed_pairs"]
    seeds = [seed for pair in pairs for seed in pair]
    depths = (1, 3)
    conditions = ("sample-only", "disclosed")
    if (
        matrix["models"] != ["luna"]
        or matrix["seal_passes"] != list(depths)
        or set(matrix["conditions"]) != set(conditions)
        or stage["repeats"] != 2
        or len(pairs) != 4
        or len(set(seeds)) != 8
        or any(len(pair) != 2 or pair[0] % 2 or pair[1] != pair[0] + 1 for pair in pairs)
    ):
        raise ValueError(
            "expected four distinct seed pairs, two depths and two disclosures for Luna"
        )
    rows = matrix["rows"]
    planned = Counter((r["seed"], r["condition"], r["seal_passes"], r["repeat"]) for r in rows)
    if (
        planned != Counter(product(seeds, conditions, depths, (1, 2)))
        or len({r["id"] for r in rows}) != len(rows)
        or any(r["stage"] != "depth" or r["family"] != matrix["family"] for r in rows)
    ):
        raise ValueError("incomplete or duplicate Luna depth cells")
    results = {}
    truth_counts, signs, routes = Counter(), Counter(), set()
    dials = {n: Counter() for n in depths}
    shortcuts = dict.fromkeys(("first_pass_only", "last_pass_only", "omit_cam"), 0)
    for seed in seeds:
        base = make_episode(seed, "sample-only", 1)
        spec = base.public.investigation.data()
        layout, marks = spec.layout, spec.seal_marks
        law = base.investigation_truth.data()
        truth_counts[law.regime, law.coupling] += 1
        signs[layout.sign] += 1
        routes.add((layout.selector, layout.response_zero, layout.response_one))
        if any(len({seal_reading(layout, w, marks, 0, n) for w in LAWS}) != 4 for n in (1, 2, 3)):
            raise ValueError("seal depth collapses distinct mechanisms")
        single = [reading(layout, law, marks[i:] + marks[:i]) for i in range(3)]
        deep = seal_reading(layout, law, marks, 0, 3)
        for name, guess in zip(shortcuts, (single[0], single[-1], sum(single) % 5), strict=True):
            shortcuts[name] += guess == deep
        for n in depths:
            hidden = make_episode(seed, "sample-only", n)
            mate = make_episode(seed ^ 1, "sample-only", n)
            if public_inputs(hidden) != public_inputs(mate) or expected(hidden) == expected(mate):
                raise ValueError("hidden pair leaks its member or shares its winning dial")
            dials[n][expected(hidden)[0]] += 1
            for condition in conditions:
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
                    "winning_dial": expected(ep)[0],
                    "policies": scores,
                    "checks": proof.checks,
                    **proof.metrics,
                }
    if (
        len(routes) != 4
        or sorted(truth_counts.values()) != [2] * 4
        or sorted(signs.values()) != [4, 4]
        or any(sorted(hist.values()) != [1, 1, 2, 2, 2] for hist in dials.values())
    ):
        raise ValueError("unbalanced Luna depth panel")
    if shortcuts["first_pass_only"] or max(shortcuts.values()) > 1:
        raise ValueError("a shallow calculation solves too many deep worlds")
    return {
        "version": "luna-seal-depth-preflight-v1",
        "runtime_source_sha256": source_digest(),
        "shortcut_wins_in_eight_deep_worlds": shortcuts,
        "dial_counts": dials,
        "law_counts": {f"{h},{c}": v for (h, c), v in sorted(truth_counts.items())},
        "rows": {r["id"]: results[r["seed"], r["condition"], r["seal_passes"]] for r in rows},
    }
