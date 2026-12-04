"""Admit the matched Luna panel by playing each four-die workshop through to a receipt."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import networkx as nx

from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.ontology.artifact_transfer.four_die import CATALOGUE_VERSION
from nexus.provenance import source_digest


def fewest_safe_blanks(search, installed, candidates, remaining):
    """Shortest path for this mechanism among policies that guarantee every branch."""
    if len({search.answers[law] for law in candidates}) == 1:
        return 0
    # The caller starts with a solvable setup. Each recursive choice preserves solvability.
    safe_children = (
        group
        for die in search.dies
        if search.guaranteed(candidates, remaining - 1, [die])
        for group in search.groups(candidates, [die])
        if installed in group
    )
    return 1 + min(
        fewest_safe_blanks(search, installed, group, remaining - 1) for group in safe_children
    )


PILOT = "four-die"
CONFIRMATION = "four-die-confirmation"
MODES = ("catalogue", "random")


def frozen_seeds(stage):
    recipe = Path(__file__).resolve().parents[1] / f"docs/luna-{stage}-matrix.json"
    return json.loads(recipe.read_bytes())["stages"][stage]["seeds"]


def episode_for(seed, mode):
    return generate_episode(
        seed,
        axis_version=2,
        science_family="artifact-transfer-v2",
        theory_level=3,
        discovery_level=2,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"workshop_mode": mode},
    )


def decision_structure(search):
    """Preserve outcome partitions and seal-dial agreement under arbitrary relabeling."""
    graph = nx.Graph()
    for law in search.laws:
        graph.add_node(law, kind="mechanism")
    for field in (*search.dies, "seal"):
        graph.add_node(field, kind="seal" if field == "seal" else "die")
        for law in search.laws:
            value = search.answers[law] if field == "seal" else search.cells[field, law]
            group = (field, value)
            graph.add_node(group, kind="group")
            graph.add_edge(field, group)
            graph.add_edge(law, group)
    return graph


def preflight(matrix):
    rows = matrix["rows"]
    depths = {"catalogue": 3, "random": 2}
    pairs = defaultdict(dict)
    versions = {"luna-four-die-v1": PILOT, "luna-four-die-confirmation-v1": CONFIRMATION}
    stage = versions.get(matrix["version"])
    count = 16 if stage == CONFIRMATION else 8
    if (
        not stage
        or matrix["models"] != ["luna"]
        or len(rows) != 2 * count
        or len({r["id"] for r in rows}) != len(rows)
    ):
        raise ValueError(f"expected {2 * count} distinct Luna four-die tasks")

    structures = defaultdict(list)
    if stage == CONFIRMATION:
        seeds = {r["seed"] for r in rows}
        pilot = frozen_seeds(PILOT)
        if seeds != set(frozen_seeds(stage)) or seeds.intersection(pilot):
            raise ValueError("confirmation requires its frozen fresh seeds")
        for mode in MODES:
            for seed in pilot:
                spec = episode_for(seed, mode).public.investigation.data()
                structures[mode].append(decision_structure(ExperimentSearch(spec)))

    dials = defaultdict(Counter)
    report = {}
    for row in rows:
        seed, mode = row["seed"], row["workshop_mode"]
        if (
            mode not in depths
            or mode in pairs[seed]
            or row["stage"] != stage
            or row["family"] != matrix["family"]
            or matrix["family"] != "artifact-transfer-v2"
            or row["condition"] != "extra-blank"
            or row["repeat"] != 1
            or row["blank_passes"] != 6
            or row["seal_passes"] != 6
            or row["minimum_worst_case_blanks"] != depths[mode]
            or row.get("catalogue_version") != (CATALOGUE_VERSION if mode == "catalogue" else None)
        ):
            raise ValueError(f"unexpected four-die task {row['id']}")
        episode = episode_for(seed, mode)
        spec = episode.public.investigation.data()
        law = episode.investigation_truth.data()
        cert = episode.generation_metadata.investigation_certificate
        if (
            cert["minimum_worst_case_blanks"] != depths[mode]
            or cert.get("catalogue_version") != row.get("catalogue_version")
            or cert["workshop_mode"] != mode
            or not cert["guaranteed_within_blank_budget"]
        ):
            raise ValueError(f"generated workshop differs from scheduled arm for seed {seed}")
        replay = qualify(episode)
        if not replay.passed:
            raise ValueError(f"{seed} {mode}: {replay.errors}")
        search = ExperimentSearch(spec)
        if stage == CONFIRMATION:
            graph = decision_structure(search)
            same_kind = nx.algorithms.isomorphism.categorical_node_match("kind", None)
            if any(
                nx.is_isomorphic(graph, previous, node_match=same_kind)
                for previous in structures[mode]
            ):
                raise ValueError(f"reused {mode} decision structure at seed {seed}")
            structures[mode].append(graph)
        winning = search.answers[law]
        dials[mode][winning] += 1
        pairs[seed][mode] = (law, spec.goal)
        report[row["id"]] = {
            "seed": seed,
            "workshop_mode": mode,
            "mechanism": law.model_dump(),
            "goal": spec.goal,
            "winning_dial": winning,
            "minimum_worst_case_blanks": depths[mode],
            "fewest_blanks_on_guaranteed_policy": fewest_safe_blanks(search, law, search.laws, 3),
            "policy_blanks_used": (replay.metrics["actions"] - 4) // 3,
            "checks": replay.checks,
        }
    if len(pairs) != count or any(
        set(pair) != depths.keys() or pair["random"] != pair["catalogue"] for pair in pairs.values()
    ):
        raise ValueError(f"expected {count} pairs with identical mechanisms and goals")
    paired = [p["catalogue"] for p in pairs.values()]
    balanced = sorted((count + i) // 5 for i in range(5))
    if (
        sorted(Counter(law for law, _ in paired).values()) != [count // 8] * 8
        or sorted(Counter(goal for _, goal in paired).values()) != balanced
        or any(sorted(freq.values()) != balanced for freq in dials.values())
    ):
        raise ValueError("unbalanced mechanisms, targets or winning dials")
    return {"version": matrix["version"], "runtime_source_sha256": source_digest(), "rows": report}


def remaining_blank_evidence(search, readings, press):
    """Information still obtainable at commitment, using only the recorded blank observations."""
    laws = search.laws
    for sample in readings:
        laws = tuple(
            law
            for law in laws
            if (search.cells[sample["die"], law] + sample["dial"]) % 5 == sample["reading"]
        )
    dials = sorted({search.answers[law] for law in laws})
    if not laws or dials != press["possible_dials"]:
        raise ValueError("recorded seal evidence disagrees with the blank readings")
    if len(dials) == 1:
        return "already_settled"
    fresh = press["fresh_blanks"]
    marked = list(press["unread_marked_blanks"].values())
    choices = search.dies if fresh else marked
    if any(search.fixed(laws, [die]) == len(laws) for die in choices):
        return "one_more_blank_suffices"
    if search.guaranteed(laws, fresh, marked):
        return "several_more_blanks_suffice"
    return "no_remaining_guarantee"


def score_confirmation(rows, *, stage=CONFIRMATION):
    seeds = frozen_seeds(CONFIRMATION)
    pairs = {seed: {} for seed in seeds}
    presses = {}
    for name, row in rows.items():
        seed, mode = row["seed"], row["workshop_mode"]
        if (
            row["stage"] != stage
            or name != row["id"]
            or seed not in pairs
            or mode not in MODES
            or mode in pairs[seed]
        ):
            raise ValueError("unexpected or duplicate confirmation row")
        pairs[seed][mode] = None
        if row["harness"] not in ("Passed", "Failed") or len(row["attempts"]) != 1:
            continue
        (attempt,) = row["attempts"]
        press = attempt["first_commit"]
        if not press:
            continue
        if (
            attempt["seed"] != seed
            or attempt["workshop_mode"] != mode
            or not attempt["trace_replay_verified"]
            or not attempt["public_capture_complete"]
        ):
            raise ValueError("confirmation requires a matching verified audit")
        episode = episode_for(seed, mode)
        search = ExperimentSearch(episode.public.investigation.data())
        if press["correct"] != (
            press["dial"] == search.answers[episode.investigation_truth.data()]
        ):
            raise ValueError("recorded first press disagrees with the installed mechanism")
        presses[name] = remaining_blank_evidence(search, attempt["blank_readings"], press)
        pairs[seed][mode] = press["correct"]

    paired = Counter()
    for pair in pairs.values():
        catalogue, control = (pair.get(mode) for mode in MODES)
        if catalogue is None or control is None:
            paired["incomplete"] += 1
        elif catalogue and control:
            paired["both_correct"] += 1
        elif catalogue:
            paired["wrong_control_only"] += 1
        elif control:
            paired["wrong_catalogue_only"] += 1
        else:
            paired["both_wrong"] += 1
    wrong = paired["wrong_catalogue_only"] + paired["both_wrong"]
    if paired["incomplete"]:
        decision = "incomplete"
    elif wrong >= 8 and paired["wrong_catalogue_only"] > paired["wrong_control_only"]:
        decision = "confirmed"
    else:
        decision = "threshold_not_met"
    return {
        **({"decision": decision} if stage == CONFIRMATION else {}),
        "complete_pairs": len(seeds) - paired["incomplete"],
        "catalogue_wrong_in_complete_pairs": wrong,
        "paired": {
            k: paired[k]
            for k in (
                "both_correct",
                "wrong_catalogue_only",
                "wrong_control_only",
                "both_wrong",
                "incomplete",
            )
        },
        "remaining_blank_evidence_by_task": presses,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    scores = parser.add_mutually_exclusive_group()
    scores.add_argument(
        "--score-confirmation",
        action="store_true",
        help="Read the verified confirmation readout instead of the expanded matrix.",
    )
    scores.add_argument("--score-screen", action="store_true",
                        help="Score matched screen reads and blank evidence on the confirmation worlds.")
    args = parser.parse_args()
    data = json.load(sys.stdin)
    if args.score_confirmation or args.score_screen:
        data = score_confirmation(data, stage="four-die-screen" if args.score_screen else CONFIRMATION)
    else:
        data = preflight(data)
    print(json.dumps(data, indent=2))
