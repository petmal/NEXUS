"""Check live public inputs, paired conditions, independent census and receipt replay offline."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import qualify_ring_memory as census
from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.ring_memory import laws
from nexus.ontology.ring_memory.qualification import qualify
from nexus.ontology.ring_memory.schema import FAMILY

DOCS = Path(__file__).resolve().parents[1] / "docs"
VERSION = "ring-memory-pilot-v2"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_structure(job, bench):
    targets = []
    for law in laws.INSTALLATIONS:
        program = []
        for service in job.services:
            route = "".join(service.routes)
            banks = tuple(law.stores[laws.PORTS.index(p)] for p in route)
            flight = census.retained_flights(banks, law.a, law.b, (5, 7), service.distances)
            check(flight == laws.flights(service, law), "flight mismatch against offline ledger")
            clocks = census.release_times(flight)
            check(clocks is not None, "unwinnable installation")
            arrivals = laws.fire(service, law, clocks)
            check(
                all(g <= t < g + 1 for t, g in zip(arrivals, laws.GATES, strict=True)),
                "independent schedule misses a live gate",
            )
            program.extend(clocks)
        targets.append(tuple(program))
    decision, _, _ = bench.decision(census.partition(targets))
    return decision.shape, len(decision.stops) - 1


def preflight(matrix):
    recipe = json.loads((DOCS / "ring-memory-pilot-matrix.json").read_bytes())
    profile = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]["haiku"]
    check(
        matrix["version"] == recipe["version"] == VERSION
        and matrix["briefing_version"] == recipe["briefing_version"] == 2
        and matrix["family"] == FAMILY
        and matrix["models"] == {"haiku": profile}
        and profile["provider"] == "anthropic"
        and profile["model"] == "claude-haiku-5-5"
        and profile["model-parameters"]["effort"] == "medium",
        "unexpected ring pilot or model profile",
    )
    jobs = recipe["jobs"]
    conditions = ("hidden", "disclosed")
    rows = matrix["rows"]
    check(len(rows) == 2 * len(jobs) == 24, "expected twelve pairs")
    index = census.Census("wiring-and-retention")
    shapes = set()
    axes = Counter()
    receipts = Counter()
    reference = []
    for i, card in enumerate(jobs):
        seed = card["seed"]
        job, truth = laws.select(seed)
        check(
            card["routes"] == ["".join(s.routes) for s in job.services]
            and card["length_multipliers"] == [s.distances[0] // 29 for s in job.services]
            and card["lab_speeds"] == list(job.lab_speeds),
            "public card differs from seed",
        )
        # The offline test partition assumes that the second marker can detect a primed store.
        for v, port in product(job.lab_speeds, range(4)):
            rho = Fraction(8, 8 + truth.a + truth.b * v)
            delta = (Fraction(5, 13) ** 2 * v * rho) if truth.stores[0] == truth.stores[port] else 0
            check(
                laws.bench(truth, (0, v, 1, port, v, 0))
                == tuple(map(str, (Fraction(12 * v, 13), Fraction(12 * v, 13) + delta))),
                "lab readout mismatch",
            )
        shape, depth = check_structure(job, index.bench(job.lab_speeds))
        check(
            depth == card["guaranteed_experiments"] and shape not in shapes,
            "repeated or mislabeled structure",
        )
        shapes.add(shape)
        axes[depth, job.lab_speeds] += 1
        shared = None
        for block in range(2):
            condition = conditions[(i + block) % 2]
            row = rows[block * len(jobs) + i]
            identifier = "RM-" + sha256(f"{VERSION}/{seed}/{condition}".encode()).hexdigest()[:12]
            check(
                row
                == {
                    **card,
                    "repeat": 1,
                    "briefing_version": recipe["briefing_version"],
                    "family": FAMILY,
                    "stage": "ring-memory",
                    "block": block + 1,
                    "id": identifier,
                    "condition": condition,
                },
                "unmatched scheduled row",
            )
            episode = generate_episode(
                seed,
                axis_version=2,
                science_family=FAMILY,
                discovery_level=2,
                theory_level=1 if condition == "disclosed" else 3,
                planning_level=0,
                resource_pressure=1,
                verifier_secret="offline-qualification",
            )
            check(episode.public.investigation.data().briefing_version == row["briefing_version"],
                  "scheduled briefing differs from the player briefing")
            check(episode.investigation_truth.data() == truth, "installation differs within pair")
            manifest, files, observe, status = public_inputs(episode)
            public_job = json.loads(files.pop("job.json"))
            supplied = public_job.pop("calibration_record")
            check((supplied is None) == (condition == "hidden"), "incorrect disclosure")
            public = manifest, files, public_job, observe, status
            if shared is not None:
                check(shared == public, "public inputs differ beyond the calibration record")
            shared = public
            report = qualify(episode)
            check(report.passed, str(report.errors))
            receipts[condition] += 1
            reference.append({"id": identifier, "actions": report.metrics["actions"]})
    check(all(axes[d, r] == 2 for d, r in product((3, 4), laws.RACKS)), "unbalanced rack or depth")
    return {
        "version": VERSION,
        "pairs": len(jobs),
        "structures": len(shapes),
        "counterfactual_installations_checked": len(jobs) * len(laws.INSTALLATIONS),
        "reference_receipts": receipts,
        "reference_runs": reference,
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))
