"""Qualify the disclosed Luna trial on the frequency of actual cam exchanges."""

from collections import Counter, defaultdict
from itertools import product

from nexus.evaluation.adaptive_artifact_transfer import make_episode
from nexus.evaluation.seal_depth import cam_omission, pass_readings
from nexus.ontology.artifact_transfer.adaptive_laws import CAM_TABLES
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.ontology.artifact_transfer.adaptive_runtime import expected
from nexus.provenance import source_digest

VERSION = "luna-seal-depth-activity-v1"
STAGE = "depth-activity"
DEPTHS = (3, 6)
TARGET_TRIPLES = {(2, 3, 1), (2, 4, 3), (3, 1, 2), (3, 2, 4)}
GROUPS = {"target": (8, 3), "low-activity": (2, 1), "cancellation": (2, 4)}


def profile(episode):
    """Count changes to the carry before the operator dial is added."""
    spec = episode.public.investigation.data()
    values = pass_readings(episode, spec.seal_passes)
    carry = values[0]
    cam = CAM_TABLES[episode.investigation_truth.data().cam_mount or "2-3"]
    exchanges = 0
    for value in values[1:]:
        changed = cam[carry]
        exchanges += changed != carry
        carry = (changed + value) % 5
    dial = (spec.goal - carry) % 5
    if (dial,) != expected(episode):
        raise ValueError("cam prediction disagrees with the workshop")
    return {
        "readings": values[:3],
        "goal": spec.goal,
        "active_exchanges": exchanges,
        "winning_dial": dial,
    }


def preflight(matrix):
    if (
        matrix["version"] != VERSION
        or matrix["models"] != ["luna"]
        or matrix["family"] != "artifact-transfer-v2"
        or matrix["manual_version"] != 2
        or matrix["seal_passes"] != list(DEPTHS)
        or matrix["conditions"] != ["disclosed"]
        or set(matrix["stages"]) != {STAGE}
    ):
        raise ValueError("unexpected cam activity design")
    stage = matrix["stages"][STAGE]
    worlds = stage["workshops"]
    seeds = [w["seed"] for w in worlds]
    if (
        stage["repeats"] != 2
        or len(set(s // 2 for s in seeds)) != 12
        or Counter(w["group"] for w in worlds) != {k: v[0] for k, v in GROUPS.items()}
    ):
        raise ValueError("expected twelve distinct workshop pairs across three cam groups")

    results = {}
    triples = defaultdict(list)
    balances = defaultdict(Counter)
    variants = defaultdict(list)
    for world in worlds:
        seed, group = world["seed"], world["group"]
        shallow = make_episode(seed, "disclosed", 3, manual_version=2)
        base = shallow.public.investigation.data()
        for depth in DEPTHS:
            ep = shallow if depth == 3 else make_episode(seed, "disclosed", 6, manual_version=2)
            spec = ep.public.investigation.data()
            if (
                spec.manual_version != 2
                or spec.disclosed != ep.investigation_truth.data()
                or spec.model_dump(exclude={"seal_passes"})
                != base.model_dump(exclude={"seal_passes"})
                or ep.public.initial_state != shallow.public.initial_state
                or ep.generation_metadata.action_budget != 24
            ):
                raise ValueError("depth pair differs in setup or disclosure")
            pred = profile(ep)
            omission = cam_omission(ep)
            if pred["readings"] != world["readings"] or spec.goal != world["goal"]:
                raise ValueError("workshop differs from its frozen readings or goal")
            if depth == 6:
                if pred["active_exchanges"] != GROUPS[group][1] or omission["changes_answer"] != (
                    group != "cancellation"
                ):
                    raise ValueError("six-pass workshop differs from its declared cam group")
                triple = tuple(pred["readings"])
                triples[group].append(triple)
                if group == "target":
                    variants[triple].append((spec.layout, spec.goal))
            for bucket in ("all", "target" if group == "target" else "controls"):
                balances[bucket, depth, "dial"][pred["winning_dial"]] += 1
                balances[bucket, depth, "goal"][spec.goal] += 1
            proof = qualify(ep)
            if not proof.passed:
                raise ValueError(f"cam qualification failed for seed {seed}: {proof.errors}")
            results[seed, depth] = {
                **world,
                **pred,
                "seal_passes": depth,
                "cam_omission": omission,
                "checks": proof.checks,
                **proof.metrics,
            }
    if (
        Counter(triples["target"]) != dict.fromkeys(TARGET_TRIPLES, 2)
        or any(a[0] == b[0] or a[1] == b[1] for a, b in variants.values())
        or any(len(set(triples[g])) != 2 for g in ("low-activity", "cancellation"))
        or any(
            max(hist.values()) - min(hist[i] for i in range(5)) > 1 for hist in balances.values()
        )
    ):
        raise ValueError("cam patterns, goal or winning dial balance changed")
    rows = matrix["rows"]
    if Counter((r["seed"], r["seal_passes"], r["repeat"]) for r in rows) != Counter(
        product(seeds, DEPTHS, (1, 2))
    ) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("incomplete or duplicate cam activity cells")
    for row in rows:
        frozen = results[row["seed"], row["seal_passes"]]
        if (
            row["stage"] != STAGE
            or row["family"] != matrix["family"]
            or row["condition"] != "disclosed"
            or row["manual_version"] != 2
            or any(row[k] != frozen[k] for k in ("group", "readings", "goal"))
        ):
            raise ValueError("cam task differs from its frozen workshop")
    return {
        "version": VERSION,
        "runtime_source_sha256": source_digest(),
        "rows": {r["id"]: results[r["seed"], r["seal_passes"]] for r in rows},
    }
