"""Compare the full one-room and two-room catalogues with free, offline reference play."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import product
import json
from multiprocessing import get_context

from qualify_three_lab_multicharge import schedules

from nexus.engine import replay
from nexus.generator import generate_episode
from nexus.models.episode import PrivateEpisode
from nexus.ontology.three_lab.installation import catalogue, fire, winners
from nexus.ontology.three_lab.physics import LAWS
from nexus.ontology.three_lab.qualification import decisions, public_policy
from nexus.ontology.three_lab.schema import FAMILY
from nexus.protocol.session import Session
from nexus.verification.receipt import victory_receipt


def require(condition, message):
    if not condition:
        raise ValueError(message)


def play(seed, theory, discovery, version):
    episode = generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        theory_level=theory,
        discovery_level=discovery,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"briefing_version": version},
    )
    episode = PrivateEpisode.model_validate_json(episode.model_dump_json())
    player = Session(episode)
    start = player.manifest()
    key = f"seed {seed}, T{theory}/D{discovery}, briefing {version}"
    files = set(start.evidence_files)
    expected = {"facility.txt", "controls.txt", "calibration.txt"}
    if discovery == 1:
        expected.update(("job.json", "timing.txt"))
    require(files == expected, f"initial disclosure differs at {key}")
    calibration = player.evidence("calibration.txt")
    result = public_policy(player)
    proof = decisions(episode.public.investigation, player.trace)
    commit = proof["first_commit"]
    require(proof["handoff"] and commit and commit["correct"], f"missing handoff or capture at {key}")
    require(commit["evidence"]["classification"] == "guaranteed", f"unsupported firing at {key}")
    require(result.victory_code == victory_receipt(episode), f"invalid receipt at {key}")
    require(replay(episode, player.trace) == player.state, f"failed replay at {key}")
    require(episode.generation_metadata.action_budget == 24, f"wrong allowance at {key}")
    require(result.current_turn <= episode.generation_metadata.guaranteed_policy_action_count,
            f"exceeded reference bound at {key}")
    spec = episode.public.investigation.data()
    law = episode.investigation_truth.data()
    job = law.sealed_job or spec.job
    require((law.sealed_job is None) == (discovery == 1), f"wrong work order at {key}")
    return job, law, calibration, player.evidence("job.json"), proof, result.current_turn


def compare(seed):
    actions = {}
    installation = None
    for t, d in product((1, 2, 3), (1, 2)):
        before = play(seed, t, d, 6)
        after = play(seed, t, d, 7)
        require(before == after, f"reference behaviour changed at seed {seed}, T{t}/D{d}")
        actions[f"T{t}/D{d}"] = after[-1]
        job, law = after[:2]
        physical = (job, law.values())
        if installation is None:
            installation = physical
            # Disclosure and movement never enter the physical acceptance rule.
            original = winners(*before[:2])
            clocks = winners(job, law)
            # Check both versions against the separate census calculation of pickup windows.
            census, _ = schedules(job, job.positive_count, law.values())
            require(clocks and original == clocks == census, f"winning schedules differ at seed {seed}")
            passages = []
            for pair in sorted(clocks):
                shot = fire(job, law, pair)
                require(shot.negative_captured and shot == fire(*before[:2], pair),
                        f"capture or passage changed at seed {seed}")
                passages.append((*pair, shot.negative_passage))
        require(installation == physical, f"installation changed across conditions at seed {seed}")
    return actions, passages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    layouts = catalogue(multi_charge=True, orbit=None)
    cases = len(layouts) * len(LAWS)
    counts = {}
    signature = sha256()
    total = first_passage = 0
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=get_context("spawn")) as pool:
        for seed, (actions, passages) in enumerate(pool.map(compare, range(cases), chunksize=8)):
            for cell, cost in actions.items():
                counts.setdefault(cell, Counter())[cost] += 1
            signature.update(json.dumps([seed, passages], separators=(",", ":")).encode() + b"\n")
            total += len(passages)
            first_passage += sum(index == 1 for _, _, index in passages)
    print(json.dumps({
        "briefings": [6, 7],
        "layouts": len(layouts),
        "installations": cases,
        "matched_winning_schedules_across_installations": total,
        "first_passage_schedules": first_passage,
        "later_passage_schedules": total - first_passage,
        "schedules_and_passages_sha256": signature.hexdigest(),
        "matched_reference_pairs": cases * len(counts),
        "verified_receipts_and_replays": 2 * cases * len(counts),
        "reference_action_counts_per_briefing": counts,
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
