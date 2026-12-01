"""Prepare matched MindTrial rows and join retained service attempts to their results."""

import argparse
import copy
import hashlib
import json
from itertools import product
from pathlib import Path
from statistics import median
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
MATRIX = HERE.parents[1] / "docs/artifact-transfer-matrix.json"
AUDITS = runpy.run_path(str(HERE / "audit_mounts.py"))
classify_provider_error = runpy.run_path(str(HERE / "summarize-pilot-results.py"))[
    "classify_provider_error"
]


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def panel(recipe):
    """Expand a frozen layout into opaque, interleaved, independent MindTrial tasks."""
    matrix = json.loads(recipe.read_bytes())
    if "rows" in matrix:
        return matrix
    rows = []
    if "arms" in matrix:
        arms = [(arm["seal_passes"], arm["condition"]) for arm in matrix["arms"]]
    else:
        arms = list(product(matrix.get("seal_passes", [None]), matrix["conditions"]))
    for stage, batch in matrix["stages"].items():
        workshops = {w["seed"]: w for w in batch.get("workshops", [])}
        seeds = list(workshops) if workshops else [s for pair in batch["seed_pairs"] for s in pair]
        for repeat in range(1, batch["repeats"] + 1):
            order = seeds if repeat % 2 else list(reversed(seeds))
            shift = 0 if workshops else repeat - 1
            for block in range(len(arms)):
                for i, seed in enumerate(order):
                    passes, condition = arms[(block + i + shift) % len(arms)]
                    identity = f"{matrix['version']}/{stage}/{repeat}/{seed}/{condition}"
                    if passes is not None:
                        identity += f"/passes-{passes}"
                    name = "AT-" + hashlib.sha256(identity.encode()).hexdigest()[:12]
                    rows.append(
                        {
                            "id": name,
                            "family": matrix["family"],
                            "stage": stage,
                            "repeat": repeat,
                            "seed": seed,
                            "condition": condition,
                            **(
                                {**workshops[seed], "manual_version": matrix["manual_version"]}
                                if workshops
                                else {}
                            ),
                            **({"seal_passes": passes} if passes is not None else {}),
                        }
                    )
    return {**matrix, "rows": rows}


def schedule(recipe, mode, models):
    adaptive = panel(recipe)
    if mode in ("depth", "depth-followup", "depth-activity"):
        if list(models) != ["luna"] or adaptive["models"] != ["luna"]:
            raise ValueError("the seal-depth pilot is Luna-only")
        if set(adaptive["stages"]) != {mode}:
            raise ValueError("depth recipe does not match the requested stage")
        yield "luna", mode, mode, len(adaptive["rows"])
        return
    pilot = panel(recipe.parent / adaptive["pilot_backfill"]["matrix"])
    for model in models:
        if model not in adaptive["models"]:
            raise ValueError(f"unknown model {model}")
        if mode == "pilot" or (
            mode == "development" and model in adaptive["pilot_backfill"]["models"]
        ):
            for stage in ("controls", "trial"):
                yield model, "pilot", stage, sum(r["stage"] == stage for r in pilot["rows"])
        if mode != "pilot":
            yield model, "adaptive", mode, sum(r["stage"] == mode for r in adaptive["rows"])


def prepare(directory, preset, stage, image, matrix_file=MATRIX):
    matrix = panel(matrix_file)
    family = matrix.get("family", "artifact-transfer-v1")
    adaptive = family == "artifact-transfer-v2"
    if preset not in matrix["models"]:
        raise ValueError("unknown panel model")
    config = json.loads((HERE / f"nexus-fresh-world-{preset}-config.yaml").read_bytes())
    tasks = json.loads((HERE / "nexus-fresh-world-controls-tasks.yaml").read_bytes())
    suite = tasks["task-config"]
    template = suite["tasks"][0]
    suite["tasks"] = []
    suite["max-turns"] = 64
    suite["tool-selector"]["tools"][0]["max-calls"] = 48
    chosen = [r for r in matrix["rows"] if r["stage"] == stage]
    if not chosen:
        raise ValueError("empty trial stage")
    for row in chosen:
        condition = row["condition"]
        task = copy.deepcopy(template)
        task.update(name=row["id"], category="artifact-transfer", tags=[family])
        task["tool-selector"]["service-inputs"]["nexus"] = {
            "axis-version": 2,
            "science-family": family,
            "seed": str(row["seed"]),
            "theory-level": 1 if condition == "disclosed" else 3,
            "discovery-level": 2 if adaptive else 1,
            "planning-level": 0,
            "resource-pressure": 1,
            "extended-diagnostics": True,
            "ontology-options": json.dumps(
                {
                    "target_preview": condition == "preview",
                    **({"extra_blank": condition == "extra-blank"} if adaptive else {}),
                    **(
                        {
                            "seal_passes": row["seal_passes"],
                            "manual_version": row.get("manual_version", 1),
                        }
                        if "seal_passes" in row
                        else {}
                    ),
                }
            ),
        }
        suite["tasks"].append(task)
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    parent = directory / "private-audits"
    parent.mkdir(mode=0o700)
    settings = config["config"]
    (run,) = settings["providers"][0]["runs"]
    run["name"] = run["name"].replace("fresh worlds", "artifact transfer")
    settings.update(
        {
            "task-source": str(directory / "tasks.yaml"),
            "output-dir": str(directory),
            "output-basename": "mindtrial",
            "log-file": str(directory / "mindtrial.log"),
        }
    )
    for section in ("tools", "services", "validators"):
        for entry in settings[section]:
            entry["image"] = image
    AUDITS["configure_service"](settings, parent)
    AUDITS["configure_tasks"](suite)
    write(directory / "config.yaml", config)
    write(directory / "tasks.yaml", tasks)
    write(directory / "matrix-rows.json", chosen)


def summarize(directory):
    selected = json.loads((directory / "matrix-rows.json").read_bytes())
    planned = {r["id"]: r for r in selected}
    audits = json.loads((directory / "verified-attempts.json").read_bytes())
    result_set = json.loads((directory / "mindtrial.json").read_bytes())
    log = (directory / "mindtrial.log").read_text(encoding="utf-8")
    rows = {}
    matched = set()
    for records in result_set["Results"].values():
        for record in records:
            name = record["Task"]
            if name not in planned or name in rows:
                raise ValueError(f"unexpected or duplicate result {name}")
            instances = re.findall(
                rf'\[{re.escape(record["TraceID"])}\][^\n]*?service nexus: created service container "(mindtrial-service-[a-z0-9]+)"',
                log,
            )
            attempts = []
            for instance in instances:
                if instance in matched or instance not in audits:
                    raise ValueError(f"missing or reused audit {instance}")
                audit = audits[instance]
                if (
                    not audit["trace_replay_verified"]
                    or not audit["public_capture_complete"]
                    or audit.get("family", "artifact-transfer-v1")
                    != planned[name].get("family", "artifact-transfer-v1")
                    or planned[name].get("seal_passes") != audit.get("seal_passes")
                    or any(planned[name][k] != audit[k] for k in ("seed", "condition"))
                ):
                    raise ValueError(f"incomplete or mismatched audit for {name}")
                if "manual_version" in planned[name]:
                    prediction = audit.get("cam_profile", {})
                    if audit.get("manual_version") != planned[name]["manual_version"] or any(
                        prediction.get(k) != planned[name][k] for k in ("goal", "readings")
                    ):
                        raise ValueError(
                            f"cam audit differs from the scheduled workshop for {name}"
                        )
                matched.add(instance)
                attempts.append({"instance": instance, **audit})
            final = attempts[-1] if attempts else {}
            accepted = (
                record["Kind"] == "Passed"
                and record.get("Details", {}).get("Validation", {}).get("Title")
                == "Valid victory code"
            )
            if accepted and (
                final.get("world_status") != "won"
                or final.get("receipt_verification") != "original_secret_verified"
            ):
                raise ValueError(f"accepted receipt lacks matching verified win for {name}")
            if not attempts and record["Kind"] not in ("Error", "Skipped"):
                raise ValueError(f"missing service for played task {name}")
            rows[name] = {
                **planned[name],
                "trace_id": record["TraceID"],
                "harness": record["Kind"],
                "provider_error": classify_provider_error(record),
                "receipt_accepted": accepted,
                "attempts": attempts,
            }
            if planned[name].get("stage") == "depth-activity":
                answer = (record.get("Details") or {}).get("Answer") or {}
                rows[name]["reasoning_tokens"] = (answer.get("Usage") or {}).get("ReasoningTokens")
    if set(rows) != set(planned) or matched != set(audits):
        raise ValueError("incomplete row or service inventory; inspect the retained files")
    write(directory / "readout.json", rows)
    if selected and selected[0].get("stage") == "depth-activity":
        write(directory / "activity-summary.json", activity_summary(rows.values()))
    elif any("seal_passes" in row for row in selected):
        write(directory / "depth-summary.json", depth_summary(rows.values()))
    return rows


def depth_summary(rows):
    arms = {}
    for row in rows:
        key = f"{row['seal_passes']}-pass/{row['condition']}"
        counts = arms.setdefault(
            key,
            dict.fromkeys(
                (
                    "scheduled",
                    "accepted",
                    "supported_wins",
                    "ambiguous_wins",
                    "wrong_after_decisive_evidence",
                    "wrong_with_unresolved_evidence",
                    "no_first_press",
                    "preparations_losing_guarantee",
                    "harness_errors",
                ),
                0,
            ),
        )
        counts["scheduled"] += 1
        counts["harness_errors"] += row["harness"] == "Error"
        counts["accepted"] += row["receipt_accepted"]
        attempt = row["attempts"][-1] if row["attempts"] else {}
        counts["preparations_losing_guarantee"] += bool(
            attempt.get("first_preparation_losing_guarantee")
        )
        press = attempt.get("first_commit")
        if row.get("stage") in ("depth-followup", "depth-activity"):
            for field in (
                "first_presses",
                "wrong_first_presses",
                "presses_where_omission_changes_answer",
                "wrong_matching_cam_omission",
                "decisive_wrong_matching_cam_omission",
            ):
                counts.setdefault(field, 0)
            if press is not None:
                omission = attempt["cam_omission"]
                wrong = not press["correct"]
                match = wrong and press["dial"] == omission["dial"]
                counts["first_presses"] += 1
                counts["wrong_first_presses"] += wrong
                counts["presses_where_omission_changes_answer"] += omission["changes_answer"]
                counts["wrong_matching_cam_omission"] += match
                counts["decisive_wrong_matching_cam_omission"] += (
                    match and len(press["possible_dials"]) == 1
                )
        if press is None:
            counts["no_first_press"] += 1
        elif not press["correct"]:
            bucket = (
                "wrong_after_decisive_evidence"
                if len(press["possible_dials"]) == 1
                else "wrong_with_unresolved_evidence"
            )
            counts[bucket] += 1
        elif row["receipt_accepted"]:
            bucket = (
                "supported_wins"
                if press["evidence"]["classification"] == "guaranteed"
                else "ambiguous_wins"
            )
            counts[bucket] += 1
    return arms


def activity_summary(rows):
    """Keep paired outcomes and first-press denominators for each group and triple."""
    rows = list(rows)

    def scored(row):
        if row["harness"] in ("Passed", "Failed") and len(row["attempts"]) == 1:
            return row["attempts"][0].get("first_commit")
        return None

    def summarize_group(group):
        arms = depth_summary(group)
        pairs = {}
        for row in group:
            pairs.setdefault((row["seed"], row["repeat"]), {})[row["seal_passes"]] = scored(row)
        labels = {
            (True, True): "both_correct",
            (False, True): "wrong_only_at_3",
            (True, False): "wrong_only_at_6",
            (False, False): "both_wrong",
        }
        transitions = dict.fromkeys([*labels.values(), "incomplete"], 0)
        for pair in pairs.values():
            a, b = pair.get(3), pair.get(6)
            key = "incomplete" if a is None or b is None else labels[a["correct"], b["correct"]]
            transitions[key] += 1
        for depth in (3, 6):
            cell = [r for r in group if r["seal_passes"] == depth]
            eligible = [r for r in cell if scored(r) is not None]
            tokens = [
                r["reasoning_tokens"] for r in eligible if r.get("reasoning_tokens") is not None
            ]
            counts = arms[f"{depth}-pass/disclosed"]
            counts.update(
                scored_presses=len(eligible),
                scored_wrong=sum(not scored(r)["correct"] for r in eligible),
                skipped=sum(r["harness"] == "Skipped" for r in cell),
                retried=sum(len(r["attempts"]) > 1 for r in cell),
                sessions_with_reasoning_tokens=len(tokens),
                median_reasoning_tokens=median(tokens) if tokens else None,
            )
        return {"arms": arms, "paired": transitions}

    by_group = {
        g: summarize_group([r for r in rows if r["group"] == g])
        for g in sorted({r["group"] for r in rows})
    }
    by_triple = {
        str(list(t)): summarize_group([r for r in rows if tuple(r["readings"]) == t])
        for t in sorted({tuple(r["readings"]) for r in rows})
    }
    primary = by_group["target"]["arms"]["6-pass/disclosed"]
    decision = "incomplete"
    if primary["scored_presses"] == primary["scheduled"] == 16:
        decision = (
            "confirm_on_fresh_variants" if primary["scored_wrong"] >= 8 else "below_threshold"
        )
    return {
        "version": "luna-cam-activity-readout-v1",
        "by_group": by_group,
        "by_reading_triple": by_triple,
        "target_six_pass_decision": decision,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    plan = sub.add_parser("schedule")
    plan.add_argument("recipe", type=Path)
    plan.add_argument(
        "mode",
        choices=(
            "pilot",
            "development",
            "confirmation",
            "depth",
            "depth-followup",
            "depth-activity",
        ),
    )
    plan.add_argument("models", nargs="+")
    expand = sub.add_parser("expand")
    expand.add_argument("recipe", type=Path)
    prep = sub.add_parser("prepare")
    prep.add_argument("directory", type=Path)
    prep.add_argument("model", choices=("astra", "flash", "luna"))
    prep.add_argument(
        "stage",
        choices=(
            "controls",
            "trial",
            "development",
            "confirmation",
            "depth",
            "depth-followup",
            "depth-activity",
        ),
    )
    prep.add_argument("image")
    prep.add_argument("--matrix", type=Path, default=MATRIX)
    read = sub.add_parser("summarize")
    read.add_argument("directory", type=Path)
    read.add_argument("--require-controls", action="store_true")
    args = parser.parse_args()
    if args.action == "schedule":
        for row in schedule(args.recipe, args.mode, args.models):
            print(*row, sep="\t")
    elif args.action == "expand":
        print(json.dumps(panel(args.recipe), indent=2))
    elif args.action == "prepare":
        prepare(args.directory.resolve(), args.model, args.stage, args.image, args.matrix)
    else:
        rows = summarize(args.directory)
        if args.require_controls and not all(r["receipt_accepted"] for r in rows.values()):
            sys.exit("Control admission failed. Inspect this model's readout.json.")


if __name__ == "__main__":
    main()
