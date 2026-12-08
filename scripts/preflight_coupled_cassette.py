"""Bind the Haiku fixture to the independent census and replay each public policy to its receipt."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.coupled_cassette import guide, physics
from nexus.ontology.coupled_cassette.belief import candidates
from nexus.ontology.coupled_cassette.qualification import qualify
from nexus.ontology.coupled_cassette.schema import CONDITIONS, FAMILY

DOCS = Path(__file__).resolve().parents[1] / "docs"
VERSION = "coupled-cassette-pilot-v1"


def check(ok, error):
    if not ok:
        raise ValueError(error)


def certify_card(card):
    sets = []
    job = physics.CATALOGUE[card["catalogue_index"]]
    e, k = physics.orbit_settings(job)
    all_worlds = candidates(job)
    actions = {}
    for i, w in enumerate(all_worlds):
        wins = physics.winning_programs(job, w)
        check(wins, "public card has an unwinnable installation")
        ring = i // 2
        for program in wins:
            actions[program] = actions.get(program, 0) | 1 << (ring + 63 * w.interaction)
        sets.append(wins)
    maximal = []
    for mask in sorted(set(actions.values()), key=int.bit_count, reverse=True):
        if not any(mask & other == mask for other in maximal):
            maximal.append(mask)
    digest = sha256(b"".join(mask.to_bytes(48, "little") for mask in sorted(maximal))).hexdigest()[
        :24
    ]
    check(digest == card["structure"], "decision structure differs from independent census")
    disjoint = sum(sets[i].isdisjoint(sets[i + 1]) for i in range(0, len(sets), 2))
    check(
        disjoint == card["force_disjoint_ring_installations"],
        "law-pair overlap differs from census",
    )
    ring = card["ring_index"]
    check(
        sets[2 * ring].isdisjoint(sets[2 * ring + 1]),
        "selected force pair shares a winning schedule",
    )
    initial = (
        physics.period(job.diameter, job.spin, 1, job.negative_count, e, k, x) for x in (0, 1)
    )
    check(
        set(initial) == {job.starting_period} and job.negative_speed == card["negative_speed"],
        "incorrect public starting conditions",
    )
    for force in (0, 1):
        seed = card["seed_pair"][force]
        selected, law = physics.select(seed)
        check(
            selected == job and law == all_worlds[2 * ring + force],
            "seed does not select its advertised pair",
        )
        wins = sets[2 * ring + force]
        packed = bytes(i for program in sorted(wins) for i in program)
        check(
            card["winning_programs"][force]
            == {"count": len(wins), "sha256": sha256(packed).hexdigest()},
            "complete winning programs differ from the independent event solver",
        )
    return disjoint


def preflight(matrix):
    recipe = json.loads((DOCS / "coupled-cassette-pilot-matrix.json").read_bytes())
    profile = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]["haiku"]
    check(
        all(matrix.get(key) == value for key, value in recipe.items())
        and matrix["version"] == VERSION
        and matrix["family"] == FAMILY
        and matrix["briefing_version"] == 1
        and matrix["models"] == {"haiku": profile}
        and tuple(matrix["conditions"]) == CONDITIONS
        and (profile["provider"], profile["model"], profile["model-parameters"]["effort"])
        == ("anthropic", "claude-haiku-5-5", "medium"),
        "unexpected recipe, version or provider",
    )
    jobs = recipe["jobs"]
    check(
        len(jobs) == len({c["structure"] for c in jobs}) == 4
        and Counter(c["negative_speed"] for c in jobs) == {3: 2, 5: 2},
        "unbalanced structures or speed conditions",
    )
    disjoint = [certify_card(c) for c in jobs]
    rows = matrix["rows"]
    check(len(rows) == len({r["id"] for r in rows}) == 24, "expected 24 independent tasks")
    expected = {
        (seed, condition) for j in jobs for seed in j["seed_pair"] for condition in CONDITIONS
    }
    check({(r["seed"], r["condition"]) for r in rows} == expected, "incomplete matched triples")
    baselines = {}
    receipts = Counter()
    traces = []
    for index, row in enumerate(rows):
        block, slot = divmod(index, 8)
        j = (slot + block) % 4
        card = jobs[j]
        force = (slot // 4 + j) % 2
        condition = CONDITIONS[(j + force + block) % 3]
        theory = CONDITIONS.index(condition) + 1
        seed = card["seed_pair"][force]
        task_id = "CC-" + sha256(f"{VERSION}/{seed}/{condition}".encode()).hexdigest()[:12]
        check(
            row
            == {
                "id": task_id,
                "stage": "coupled-cassette",
                "family": FAMILY,
                "briefing_version": 1,
                "block": block + 1,
                "repeat": 1,
                "condition": condition,
                "theory": theory,
                "catalogue_index": card["catalogue_index"],
                "negative_speed": card["negative_speed"],
                "seed": seed,
                "force": force,
            },
            "unmatched scheduled task",
        )
        episode = generate_episode(
            seed,
            axis_version=2,
            science_family=FAMILY,
            discovery_level=2,
            theory_level=theory,
            planning_level=0,
            resource_pressure=1,
            verifier_secret="offline-cassette-check",
        )
        manifest, files, view, status = public_inputs(episode)
        supplied = json.loads(files.pop("calibration.json"))
        law = episode.investigation_truth.data()
        if theory == 3:
            check(supplied is None, "hidden law leaked")
        else:
            known = {"ring_pairs": guide.pairs(law.rings.stores), "e": law.exponent}
            if theory == 1:
                known.update(a=law.rings.a, b=law.rings.b, k=law.scale, x=force)
            check(
                supplied == {"laws": guide.LAWS, "installation": known}, "wrong theory disclosure"
            )
        common = manifest, files, view, status
        check(
            baselines.setdefault(j, common) == common,
            "paired public interface differs outside calibration",
        )
        report = qualify(episode)
        check(report.passed, str(report.errors))
        receipts[condition] += 1
        traces.append({"id": task_id, "actions": report.metrics["actions"]})
    return {
        "version": VERSION,
        "structures": 4,
        "counterfactual_worlds": 4 * 126,
        "matched_force_pairs": 4,
        "disjoint_installations_per_card": disjoint,
        "reference_receipts": dict(receipts),
        "reference_runs": traces,
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))
