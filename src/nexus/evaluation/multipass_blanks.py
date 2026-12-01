"""Admission for the matched single- and six-pass calibration experiment."""

from collections import Counter, defaultdict
from itertools import product

from nexus.evaluation.adaptive_artifact_transfer import make_episode
from nexus.evaluation.cam_activity import TARGET_TRIPLES, profile
from nexus.evaluation.seal_depth import cam_omission
from nexus.ontology.artifact_transfer.adaptive_laws import LAWS, ExperimentSearch, marking_dies
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.provenance import source_digest

STAGE = "depth-blanks"
FIXTURES = {1859, 1839, 1742, 1239, 1972, 1502, 1234, 1684}
ARMS = [{"seal_passes": 6, "blank_passes": n, "condition": "sample-only"} for n in (1, 6)]


def preflight(matrix, public_inputs):
    if (
        matrix["version"] != "luna-multipass-blanks-v1"
        or matrix["family"] != "artifact-transfer-v2"
        or matrix["models"] != ["luna"]
        or matrix["manual_version"] != 4
        or matrix["arms"] != ARMS
        or set(matrix["stages"]) != {STAGE}
    ):
        raise ValueError("unexpected multi-pass blank design")
    stage = matrix["stages"][STAGE]
    worlds = {w["seed"]: w for w in stage["workshops"]}
    rows = matrix["rows"]
    if (
        stage["repeats"] != 1
        or len(worlds) != len(stage["workshops"])
        or len(worlds) != 32
        or not FIXTURES.issubset(worlds)
        or any(worlds[s]["fixture"] != s or worlds[s]["group"] != "target" for s in FIXTURES)
        or len({r["id"] for r in rows}) != len(rows)
        or Counter((r["seed"], r["blank_passes"]) for r in rows) != Counter(product(worlds, (1, 6)))
    ):
        raise ValueError("expected all eight reference fixtures and both arms of all 32 worlds")

    frozen = {}
    public_by_fixture = {}
    laws = defaultdict(set)
    high_triples = Counter()
    for seed, world in worlds.items():
        fixture = world["fixture"]
        if fixture not in FIXTURES:
            raise ValueError("unknown reference fixture")
        control = make_episode(seed, "sample-only", 6, manual_version=4, blank_passes=1)
        for n in (1, 6):
            ep = (
                control
                if n == 1
                else make_episode(seed, "sample-only", 6, manual_version=4, blank_passes=n)
            )
            data = ep.public.investigation.data()
            if (
                data.disclosed is not None
                or data.target_preview
                or data.extra_blank
                or ep.generation_metadata.action_budget != 24
                or ep.public.initial_state != control.public.initial_state
                or ep.investigation_truth != control.investigation_truth
                or data.model_dump(exclude={"blank_passes"})
                != control.public.investigation.data().model_dump(exclude={"blank_passes"})
            ):
                raise ValueError("paired workshops differ beyond the blank cycle")
            inputs = public_inputs(ep)
            if public_by_fixture.setdefault((fixture, n), inputs) != inputs:
                raise ValueError(
                    "the public setup distinguishes hidden mechanisms within a fixture"
                )
            search = ExperimentSearch(data)
            scores = search.baselines()
            if (
                scores["blind"] != 1
                or scores["adaptive_two"] != 4
                or scores["fixed_two"] != (4 if n == 1 else 3)
                or max(search.fixed(LAWS, [die]) for die in marking_dies(data)) == 4
            ):
                raise ValueError("blank experiments fail the certified information bounds")
            cam = profile(ep)
            omission = cam_omission(ep)
            group = {0: "zero", 2: "cancellation", 3: "target"}.get(cam["active_exchanges"])
            if (
                group != world["group"]
                or omission["changes_answer"] != (group == "target")
                or any(cam[k] != world[k] for k in ("goal", "readings"))
            ):
                raise ValueError("workshop differs from its planned seal trajectory")
            proof = qualify(ep)
            if not proof.passed:
                raise ValueError(
                    f"public policy failed for seed {seed}, blank passes {n}: {proof.errors}"
                )
            frozen[seed, n] = {
                **world,
                **cam,
                "blank_passes": n,
                "policies": scores,
                "checks": proof.checks,
                **proof.metrics,
            }
        laws[fixture].add(control.investigation_truth.data())
        if world["group"] == "target":
            high_triples[tuple(world["readings"])] += 1
    if any(truths != set(LAWS) for truths in laws.values()) or high_triples != dict.fromkeys(
        TARGET_TRIPLES, 4
    ):
        raise ValueError("incomplete hidden-law or high-activity trajectory coverage")
    for row in rows:
        if (
            row["stage"] != STAGE
            or row["repeat"] != 1
            or row["manual_version"] != 4
            or row["condition"] != "sample-only"
            or row["seal_passes"] != 6
            or row["family"] != matrix["family"]
            or any(row[k] != v for k, v in worlds[row["seed"]].items())
        ):
            raise ValueError("expanded task differs from its scheduled workshop")
    return {
        "version": matrix["version"],
        "runtime_source_sha256": source_digest(),
        "rows": {r["id"]: frozen[r["seed"], r["blank_passes"]] for r in rows},
    }
