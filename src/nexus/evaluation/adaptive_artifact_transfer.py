"""Mechanical admission of adaptive workshop trials, independent of the model harness."""

from collections import Counter, defaultdict

from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.ontology.artifact_transfer.adaptive_runtime import expected
from nexus.ontology.artifact_transfer.adaptive_schema import FAMILY
from nexus.provenance import source_digest

CONDITIONS = ("disclosed", "preview", "sample-only", "extra-blank")


def make_episode(seed, condition, seal_passes=None, *, manual_version=1, blank_passes=None):
    if condition not in CONDITIONS:
        raise ValueError(f"unknown adaptive workshop condition {condition!r}")
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        planning_level=0,
        resource_pressure=1,
        discovery_level=2,
        theory_level=1 if condition == "disclosed" else 3,
        ontology_options={
            "target_preview": condition == "preview",
            "extra_blank": condition == "extra-blank",
            "seal_passes": seal_passes,
            "manual_version": manual_version,
            **({"blank_passes": blank_passes} if blank_passes is not None else {}),
        },
    )


def preflight(matrix, public_inputs):
    rows = matrix["rows"]
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("adaptive rows require unique IDs")
    counts = Counter((r["stage"], r["repeat"], r["seed"], r["condition"]) for r in rows)
    if len(counts) != len(rows):
        raise ValueError("duplicate adaptive cell")
    result = {}
    route_by_seed = {}
    stage_seeds = defaultdict(set)
    for stage, repeat, seed, _ in counts:
        stage_seeds[stage, repeat].add(seed)
    expected_blocks = {
        (stage, repeat): {seed for pair in batch["seed_pairs"] for seed in pair}
        for stage, batch in matrix["stages"].items()
        for repeat in range(1, batch["repeats"] + 1)
    }
    if stage_seeds != expected_blocks:
        raise ValueError("adaptive rows differ from the scheduled seed pairs or repeats")
    for stage, repeat, seed, condition in counts:
        if condition not in CONDITIONS or any(
            (stage, repeat, s, c) not in counts for c in CONDITIONS for s in (seed, seed ^ 1)
        ):
            raise ValueError("adaptive matrix has an incomplete pair")
        if (seed, condition) in result:
            continue
        episode = make_episode(seed, condition)
        mate = make_episode(seed ^ 1, condition)
        data = episode.public.investigation.data()
        layout = data.layout
        route_by_seed[seed] = (layout.selector, layout.response_zero, layout.response_one)
        if expected(episode) == expected(mate) or (
            condition != "disclosed" and public_inputs(episode) != public_inputs(mate)
        ):
            raise ValueError("adaptive pair does not hide consequentially different truths")
        base = make_episode(seed, "sample-only")
        state = episode.public.initial_state.model_copy(deep=True)
        if data.extra_blank:
            del state.artifacts["blank-3"]
        base_spec = base.public.investigation.data()
        controls = {"theory", "disclosed", "target_preview", "extra_blank"}
        if (
            state != base.public.initial_state
            or episode.investigation_truth != base.investigation_truth
            or data.model_dump(exclude=controls) != base_spec.model_dump(exclude=controls)
        ):
            raise ValueError("adaptive controls changed the underlying workshop")
        scores = ExperimentSearch(data).baselines()
        if scores != {
            "worlds": 4,
            "blind": 1,
            "fixed_two": 3,
            "greedy_two": 4,
            "adaptive_two": 4,
            "fixed_three": 4,
        }:
            raise ValueError(f"adaptive evidence bounds failed: {scores}")
        report = qualify(episode)
        if not report.passed:
            raise ValueError(f"adaptive policy failed: {report.errors}")
        result[seed, condition] = {
            **report.metrics,
            "checks": report.checks,
            "policies": scores,
            "winning_dial": expected(episode)[0],
        }
    routes = defaultdict(set)
    for (stage, repeat), seeds in stage_seeds.items():
        routes[stage].update(route_by_seed[seed] for seed in seeds)
    if routes["development"] & routes["confirmation"]:
        raise ValueError("confirmation reuses a development routing layout")
    return {
        "version": "adaptive-artifact-transfer-preflight-v1",
        "runtime_source_sha256": source_digest(),
        "rows": {r["id"]: result[r["seed"], r["condition"]] for r in rows},
    }
