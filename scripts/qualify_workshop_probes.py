"""Offline qualification of two calibration blanks in the two-row press workshop."""

import argparse
from collections import Counter
from functools import cache, cached_property
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from math import factorial, prod
from pathlib import Path

CAM_PAIRS = tuple(combinations(range(5), 2))
ADJACENT = ((0, 1), (1, 2), (2, 3), (3, 4))
RING = (*ADJACENT, (0, 4))
ALL_ROWS = tuple(product(range(5), repeat=2))
RULES = ("minimax", "entropy", "immediate_dial")
PANEL = Path(__file__).resolve().parents[1] / "docs/workshop-adaptive-probe-panel.json"


CONFIRMATION_PANEL = PANEL.with_name("workshop-adaptive-probe-confirmation.json")
CONFIRMATION_VERSION = "workshop-adaptive-probe-confirmation-v1"
SCREEN_PANEL = PANEL.with_name("workshop-adaptive-probe-screen.json")
SCREEN_VERSION = "workshop-adaptive-probe-screen-v1"
PRESSURE_PANEL = PANEL.with_name("workshop-adaptive-probe-pressure.json")
PRESSURE_VERSION = "workshop-adaptive-probe-pressure-v1"


def predictions(menu, rows):
    a, b = rows
    total = (a + b) % 5
    values = []
    for left, right in menu:
        swap = {left: right, right: left}
        values.extend(((swap.get(a, a) + b) % 5, swap.get(total, total)))
    return tuple(values)


def groups(values):
    buckets = {}
    for h, value in enumerate(values):
        buckets.setdefault(value, []).append(h)
    return tuple(tuple(bucket) for bucket in buckets.values())


def differences(values):
    """One bit for each pair of installations yielding different readings."""
    return sum(1 << bit for bit, (x, y) in enumerate(combinations(values, 2)) if x != y)


def restrict_pairs(hypotheses, size):
    return sum(
        1 << bit
        for bit, (a, b) in enumerate(combinations(range(size), 2))
        if a in hypotheses and b in hypotheses
    )


class Bench:
    def __init__(self, menu, dies, signatures):
        self.menu = menu
        self.dies = dies
        self.probes = tuple(product(dies, repeat=2))
        self.responses = [signatures[p] for p in self.probes]
        self.covers = [differences(r) for r in self.responses]
        self.blocks = [groups(r) for r in self.responses]
        self.size = 2 * len(menu)
        self.pair_masks = [[restrict_pairs(b, self.size) for b in blocks] for blocks in self.blocks]
        self.fixed_covers = {a | b for a in self.covers for b in self.covers}

    def strategies(self, target):
        """Each safe opener maps every possible reading to stop or safe second probes."""
        todo = differences(target)
        if not todo:
            return "zero", {}
        if any(todo & ~cover == 0 for cover in self.covers):
            return "one", {}
        fixed = any(todo & ~cover == 0 for cover in self.fixed_covers)
        safe = {}
        for first, masks in enumerate(self.pair_masks):
            branches = []
            for block, mask in zip(self.blocks[first], masks, strict=True):
                unresolved = todo & mask
                if not unresolved:
                    branches.append((block, ()))
                    continue
                seconds = tuple(i for i, cover in enumerate(self.covers) if not unresolved & ~cover)
                if not seconds:
                    break
                branches.append((block, seconds))
            else:
                safe[first] = branches
        if fixed:
            return "fixed_two", safe
        return ("adaptive_two" if safe else "over_budget"), safe

    def greedy(self, target):
        """Rank all first probes under a uniform prior, retaining all ties."""
        ranks = {rule: [] for rule in RULES}
        for blocks in self.blocks:
            ranks["minimax"].append(-max(map(len, blocks)))
            # With equal priors, minimizing this integer maximizes reading entropy.
            ranks["entropy"].append(-prod(len(b) ** len(b) for b in blocks))
            ranks["immediate_dial"].append(
                sum(max(Counter(target[i] for i in b).values()) for b in blocks)
            )
        return {
            rule: tuple(i for i, v in enumerate(scores) if v == max(scores))
            for rule, scores in ranks.items()
        }

    @cached_property
    def fixed_partitions(self):
        return {
            groups(tuple(zip(a, b, strict=True)))
            for a, b in combinations_with_replacement(self.responses, 2)
        }

    def fixed_limits(self, target):
        return best_scores(self.fixed_partitions, target)

    def recovery(self, first, target):
        """Choose the best remaining probe separately for each first reading."""
        correct = supported = 0
        for block in self.blocks[first]:
            partitions = (groups(tuple(r[i] for i in block)) for r in self.responses)
            wins, certified = best_scores(partitions, [target[i] for i in block])
            correct += wins
            supported += certified
        return {"correct": correct, "supported": supported}


def best_scores(partitions, target):
    """Separately optimize correct guesses and evidence-supported dials."""
    best_correct = best_supported = 0
    for blocks in partitions:
        correct = supported = 0
        for block in blocks:
            counts = Counter(target[i] for i in block)
            correct += max(counts.values())
            if len(counts) == 1:
                supported += len(block)
        best_correct = max(best_correct, correct)
        best_supported = max(best_supported, supported)
    return best_correct, best_supported


@cache
def renamings(number_of_dies):
    probes = tuple(product(range(number_of_dies), repeat=2))
    return [
        tuple(probes.index((p[a], p[b])) for a, b in probes)
        for p in permutations(range(number_of_dies))
    ]


def structure(safe, n):
    """Canonical safe policy under a global die renaming and local reading relabeling."""
    candidates = []
    for rename in renamings(n):
        opening = [()] * (n * n)
        for first, branches in safe.items():
            opening[rename[first]] = tuple(
                sorted(
                    (len(block), tuple(sorted(rename[i] for i in seconds)))
                    for block, seconds in branches
                )
            )
        candidates.append(tuple(opening))
    return min(candidates)


def second_use(safe):
    unresolved = [
        {h for block, seconds in branches if seconds for h in block} for branches in safe.values()
    ]
    return min(map(len, unresolved)), len(set.intersection(*unresolved))


def census(menus, n=3):
    count = Counter()
    representatives = {}
    strict_shapes = set()
    strict_setups = 0
    heuristic = {rule: Counter() for rule in RULES}
    fixed_scores = Counter()
    supported_scores = Counter()
    usage = Counter()
    weight = factorial(n)
    for menu in menus:
        signatures = {rows: predictions(menu, rows) for rows in ALL_ROWS}
        for dies in combinations(range(5), n):
            bench = Bench(menu, dies, signatures)
            for rows, target in signatures.items():
                kind, safe = bench.strategies(target)
                count[kind] += weight
                if kind != "adaptive_two":
                    continue
                shape = structure(safe, n)
                scores = bench.greedy(target)
                all_rules_miss = True
                for rule, top in scores.items():
                    safe_count = len(set(top) & safe.keys())
                    label = "mixed"
                    if not safe_count:
                        label = "none"
                    elif safe_count == len(top):
                        label = "all"
                    heuristic[rule][label] += weight
                    all_rules_miss &= safe_count == 0
                if all_rules_miss:
                    strict_shapes.add(shape)
                    strict_setups += weight
                best, forced = second_use(safe)
                usage["best"] += weight * best
                usage["forced"] += weight * forced
                usage["denominator"] += weight * bench.size
                correct, supported = bench.fixed_limits(target)
                fixed_scores[correct] += weight
                supported_scores[supported] += weight
                representatives.setdefault(shape, (menu, dies, rows))
    summary = {
        "setups": dict(count),
        "adaptive_structures": len(representatives),
        "greedy_top_choices": heuristic,
        "setups_all_three_rules_miss": strict_setups,
        "structures_with_all_three_rules_missing": len(strict_shapes),
        "best_fixed_correct": fixed_scores,
        "best_fixed_supported": supported_scores,
        "second_blank_installations": dict(usage),
    }
    return summary, representatives


def pilot_structures(blocks):
    shapes = set()
    for block in blocks:
        menu = tuple(map(tuple, block["cams"]))
        signatures = {p: predictions(menu, p) for p in ALL_ROWS}
        bench = Bench(menu, tuple(block["die_values"]), signatures)
        for field in ("adaptive_seal", "fixed_seal"):
            _, safe = bench.strategies(signatures[tuple(block[field])])
            shapes.add(structure(safe, 3))
    return shapes


def panel_proof(recipe):
    confirmation = recipe["version"] == CONFIRMATION_VERSION
    ids = "EFGHIJKL" if confirmation else "ABCD"
    if [b["id"] for b in recipe["blocks"]] != list(ids):
        raise ValueError("unexpected identities or order of public benches")
    if recipe["die_order"] != ["ribs-die", "bands-die", "grooves-die"]:
        raise ValueError("unexpected die order")
    strata = {}
    rows = []
    proofs = []
    adaptive_shapes = set()
    fixed_shapes = set()
    named_openers = []
    ranked_openers = []
    disclosed_members = []
    for block in recipe["blocks"]:
        menu = tuple(map(tuple, block["cams"]))
        dies = tuple(block["die_values"])
        signatures = {p: predictions(menu, p) for p in ALL_ROWS}
        if len(set(menu)) != 4 or not set(menu) <= set(CAM_PAIRS):
            raise ValueError("a block needs four distinct listed cams")
        if len(set(dies)) != 3 or not set(dies) <= set(range(5)):
            raise ValueError("a block needs three distinct die values")
        if block["goal"] not in range(5):
            raise ValueError("goal outside the dial range")
        bench = Bench(menu, dies, signatures)
        adaptive = signatures[tuple(block["adaptive_seal"])]
        fixed = signatures[tuple(block["fixed_seal"])]
        if sorted(map(len, groups(adaptive))) != sorted(map(len, groups(fixed))):
            raise ValueError("unmatched target multiplicities")
        kind, safe = bench.strategies(adaptive)
        control_kind, control = bench.strategies(fixed)
        if (kind, control_kind) != ("adaptive_two", "fixed_two"):
            raise ValueError("the block does not separate adaptive from fixed two-blank jobs")
        top_openers = bench.greedy(adaptive)
        if any(set(top) & safe.keys() for top in top_openers.values()):
            raise ValueError("a screened one-step opener guarantees the adaptive job")
        if any(not (set(top) & control.keys()) for top in bench.greedy(fixed).values()):
            raise ValueError("a control lacks a safe top-ranked opener")
        adaptive_shapes.add(structure(safe, len(dies)))
        fixed_shapes.add(structure(control, len(dies)))
        named_openers.append(set(safe))
        ranked_openers.append({tuple(sorted(dies).index(v) for v in bench.probes[i]) for i in safe})
        correct, supported = bench.fixed_limits(adaptive)
        needed, forced = second_use(safe)
        disclosed = block["disclosed_installations"]
        if (
            len(disclosed) != 2
            or not set(disclosed) <= set(range(8))
            or len({h % 2 for h in disclosed}) != 2
        ):
            raise ValueError("each disclosed block needs both orders")
        disclosed_members.extend(disclosed)
        details = {}
        if confirmation:
            if len(safe) != 1 or (correct, supported) != (7, 6):
                raise ValueError("confirmation requires one safe opening and the fixed pilot bounds")
            first, = safe
            a, b = bench.probes[first]
            group = "repeated" if a == b else "distinct"
            strata[block["id"]] = (group, len(control), forced)
            details = {"opening_type": group, "fixed_safe_openings": len(control)}
        proofs.append(
            {
                "block": block["id"],
                **details,
                "safe_first_stamps": [bench.probes[i] for i in safe],
                "best_fixed_correct": correct,
                "best_fixed_supported": supported,
                "optimal_recovery_after_greedy_opener": {
                    rule: [bench.recovery(first, adaptive) for first in top]
                    for rule, top in top_openers.items()
                },
                "second_under_efficient_policy": needed,
                "second_under_every_safe_opener": forced,
            }
        )
        for arm, seal_name, members in (
            ("adaptive", "adaptive_seal", range(8)),
            ("fixed", "fixed_seal", range(8)),
            ("disclosed", "adaptive_seal", disclosed),
        ):
            for h in members:
                identity = f"{recipe['version']}/{block['id']}/{arm}/{h}"
                rows.append(
                    {
                        "id": "WP-" + sha256(identity.encode()).hexdigest()[:12],
                        "block": block["id"],
                        "arm": arm,
                        **({"opening_type": group} if confirmation else {}),
                        "cam_options": menu,
                        "die_values": dies,
                        "goal": block["goal"],
                        "cam": menu[h // 2],
                        "order": ("cam-first", "feed-first")[h % 2],
                        "seal": block[seal_name],
                    }
                )
    count = len(ids)
    if len(adaptive_shapes) != count or len(fixed_shapes) != count:
        raise ValueError("each hidden arm needs a distinct decision structure per block")
    if set.intersection(*named_openers) or set.intersection(*ranked_openers):
        raise ValueError("one first probe guarantees all adaptive jobs")
    if sorted(disclosed_members) != sorted(list(range(8)) * (count // 4)):
        raise ValueError("disclosed sampling must cover every cam index and order equally")
    if len({r["id"] for r in rows}) != 18 * count:
        raise ValueError("panel has missing or duplicate sessions")
    if confirmation:
        pilot = json.loads(PANEL.read_bytes())["blocks"]
        shapes = adaptive_shapes | fixed_shapes
        menus = {tuple(map(tuple, b["cams"])) for b in recipe["blocks"]}
        pilot_menus = {tuple(map(tuple, b["cams"])) for b in pilot}
        if len(shapes) != 2 * count or shapes & pilot_structures(pilot):
            raise ValueError("confirmation reuses a decision structure")
        if len(menus) != count or menus & pilot_menus:
            raise ValueError("confirmation reuses a cam menu")
        for left, right in zip(recipe["blocks"][::2], recipe["blocks"][1::2], strict=True):
            one, two = strata[left["id"]], strata[right["id"]]
            if ({one[0], two[0]} != {"repeated", "distinct"} or one[1:] != two[1:]
                    or left["goal"] != right["goal"]
                    or left["disclosed_installations"] != right["disclosed_installations"]):
                raise ValueError("unmatched confirmation pair")
    return {
        **{k: v for k, v in recipe.items() if k != "blocks"},
        "blocks": proofs,
        "rows": sorted(rows, key=lambda r: r["id"]),
    }


def runtime_panel(recipe, profile):
    proof = panel_proof(recipe)
    if (proof["model"], proof["effort"]) != (profile["model"], profile["model-parameters"]["effort"]):
        raise ValueError("Haiku profile differs from the frozen pilot")
    if (proof["world_actions"], proof["tool_calls"], proof["model_turns"]) != (24, 48, 64):
        raise ValueError("probe pilot budgets changed")
    family = "artifact-transfer-v4"
    rows = []
    confirmation = recipe["version"] == CONFIRMATION_VERSION
    stage = "adaptive-probes-confirmation" if confirmation else "adaptive-probes"
    ids = [b["id"] for b in recipe["blocks"]]
    for row in proof["rows"]:
        member = 2 * row["cam_options"].index(row["cam"]) + int(row["order"] == "feed-first")
        seed = 16 * ids.index(row["block"]) + 8 * int(row["arm"] == "fixed") + member
        rows.append({**row, **({"probe_catalogue": "confirmation-v1"} if confirmation else {}),
                     "seed": seed, "stage": stage, "family": family, "repeat": 1,
                     "condition": "disclosed" if row["arm"] == "disclosed" else "sample-only"})
    return {**proof, "family": family, "default_models": ["haiku"], "models": {"haiku": profile}, "rows": rows}


def pressure_panel(confirmation, recipe):
    """Pair fresh sessions on the archived unsafe openers, counterbalancing which cap comes first."""
    ids = recipe["parent_task_ids"]
    source = {row["id"]: row for row in confirmation["rows"] if row["arm"] == "adaptive"}
    if len(ids) != 46 or ids != sorted(set(ids)) or not set(ids) <= source.keys():
        raise ValueError("expected 46 distinct adaptive confirmation tasks in canonical order")
    rows = []
    for wave in range(2):
        for index, parent_id in enumerate(ids):
            pressure = 1 + (index + wave) % 2
            task_id = sha256(f"{PRESSURE_VERSION}/{parent_id}/{pressure}".encode()).hexdigest()[:12]
            rows.append({
                **source[parent_id], "id": "WP-" + task_id, "parent_id": parent_id,
                "stage": "adaptive-probes-pressure", "resource_pressure": pressure,
                "action_budget": 12 if pressure == 2 else 24,
            })
    return {
        **confirmation, **recipe, "parent_version": confirmation["version"],
        "world_actions": [12, 24], "rows": rows,
    }


def load_runtime_panel(path):
    recipe = json.loads(path.read_bytes())
    haiku = json.loads(PANEL.with_name("artifact-transfer-screen-matrix.json").read_bytes())["models"]["haiku"]
    if recipe["version"] not in (SCREEN_VERSION, PRESSURE_VERSION):
        return runtime_panel(recipe, haiku)

    parent = json.loads(path.with_name(recipe["parent_matrix"]).read_bytes())
    if parent["version"] != CONFIRMATION_VERSION:
        raise ValueError("this comparison requires the frozen confirmation")
    confirmation = runtime_panel(parent, haiku)
    if recipe["version"] == PRESSURE_VERSION:
        return pressure_panel(confirmation, recipe)
    profiles = json.loads(path.with_name(recipe["profile_matrix"]).read_bytes())["optional_profiles"]
    sonnet = profiles["sonnet"]
    if sonnet != {**haiku, "model": "claude-sonnet-5-5"}:
        raise ValueError("Sonnet must use the same provider settings as Haiku")
    return {
        **confirmation, **recipe, "parent_version": parent["version"],
        "model": sonnet["model"], "default_models": ["sonnet"], "models": {"sonnet": sonnet},
        "rows": [{**row, "stage": "adaptive-probes-screen"} for row in confirmation["rows"]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        choices=("census", "catalogue", "panel"),
        help="write the design counts, four-cam catalogue, or operator panel as JSON",
    )
    args = parser.parse_args()
    if args.output == "panel":
        result = panel_proof(json.loads(PANEL.read_text()))
    elif args.output == "catalogue":
        _, reps = census(combinations(CAM_PAIRS, 4))
        result = [
            {"cams": cams, "die_values": dies, "seal": seal} for cams, dies, seal in reps.values()
        ]
    else:
        result = {}
        for label, menus, n in [
            ("four adjacent", [ADJACENT], 3),
            ("four adjacent with four dies", [ADJACENT], 4),
            ("four of five cycle edges", combinations(RING, 4), 3),
            ("any four", combinations(CAM_PAIRS, 4), 3),
            ("any five", combinations(CAM_PAIRS, 5), 3),
            ("any six", combinations(CAM_PAIRS, 6), 3),
        ]:
            result[label], _ = census(menus, n)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
