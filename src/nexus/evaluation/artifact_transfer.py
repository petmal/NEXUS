"""Operator preflight and decision-time readout for the artifact-transfer trial."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from nexus.evaluation import adaptive_artifact_transfer as adaptive
from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer import composed_schema, probe_schema
from nexus.ontology.artifact_transfer.laws import SAMPLES, output
from nexus.ontology.artifact_transfer.qualification import first_commit, qualify
from nexus.ontology.artifact_transfer.runtime import expected
from nexus.ontology.artifact_transfer.schema import FAMILY
from nexus.ontology.bond_workshop import schema as bond_schema
from nexus.ontology.coupled_cassette import schema as cassette_schema
from nexus.ontology.mixed_pulse import schema as pulse_schema
from nexus.ontology.ring_core import schema as core_schema
from nexus.ontology.ring_memory import schema as memory_schema
from nexus.ontology.three_lab import schema as passage_schema
from nexus.protocol.audit import load_verified_audit
from nexus.protocol.session import Session
from nexus.provenance import source_digest

CONDITIONS = ("disclosed", "preview", "sample-only")


def make_episode(seed, condition):
    if condition not in CONDITIONS:
        raise ValueError(f"unknown trial condition {condition}")
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        planning_level=0,
        resource_pressure=1,
        discovery_level=1,
        theory_level=1 if condition == "disclosed" else 3,
        ontology_options={"target_preview": condition == "preview"},
    )


def public_inputs(episode):
    player = Session(episode)
    manifest = player.manifest()
    return (
        manifest.model_dump(exclude={"episode_id"}),
        {name: player.evidence(name) for name in manifest.evidence_files},
        player.observe().model_dump(exclude={"episode_id"}),
        player.status().model_dump(exclude={"episode_id"}),
    )


def preflight(matrix):
    from nexus.evaluation import multipass_blanks

    if matrix.get("version") in (
        multipass_blanks.PILOT_VERSION,
        multipass_blanks.CONFIRMATION_VERSION,
    ):
        return multipass_blanks.preflight(matrix, public_inputs)
    if matrix.get("version") == "luna-seal-depth-activity-v1":
        from nexus.evaluation.cam_activity import preflight as activity_preflight

        return activity_preflight(matrix)
    if matrix.get("family") == adaptive.FAMILY:
        if "seal_passes" in matrix or "arms" in matrix:
            from nexus.evaluation.seal_depth import preflight as depth_preflight

            return depth_preflight(matrix, public_inputs)
        return adaptive.preflight(matrix, public_inputs)
    rows = matrix["rows"]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("trial rows require unique IDs")
    cells = {(r["seed"], r["condition"]): r for r in rows}
    pairs = sorted({r["seed"] // 2 for r in rows})
    if len(cells) != len(rows) or len(cells) != 6 * len(pairs) or not pairs:
        raise ValueError("each pair requires both seeds in all three conditions")
    results = {}
    for pair in pairs:
        for condition in CONDITIONS:
            episodes = [make_episode(2 * pair + member, condition) for member in (0, 1)]
            left, right = episodes
            if condition != "disclosed" and public_inputs(left) != public_inputs(right):
                raise ValueError("hidden pair has distinguishable initial player inputs")
            laws = [e.investigation_truth.data() for e in episodes]
            if expected(left) == expected(right) or not any(
                output(laws[0], marks, 0) != output(laws[1], marks, 0) for marks in SAMPLES.values()
            ):
                raise ValueError("pair lacks a consequential, distinguishable law difference")
            for episode in episodes:
                seed = episode.construction_seed
                report = qualify(episode)
                if not report.passed:
                    raise ValueError(f"seed {seed} {condition}: {report.errors}")
                sample_world = make_episode(seed, "sample-only")
                if (
                    episode.investigation_truth != sample_world.investigation_truth
                    or episode.public.initial_state != sample_world.public.initial_state
                    or episode.public.investigation.data().goal
                    != sample_world.public.investigation.data().goal
                ):
                    raise ValueError("conditions change the physical world or goal")
                row = cells[seed, condition]
                results[row["id"]] = {
                    "seed": seed,
                    "condition": condition,
                    "checks": report.checks,
                    "actions": report.metrics["actions"],
                    "winning_dial": expected(episode)[0],
                }
    hist = Counter(v["winning_dial"] for v in results.values() if v["condition"] == "sample-only")
    return {
        "version": "artifact-transfer-preflight-v1",
        "runtime_source_sha256": source_digest(),
        "pairs": len(pairs),
        "rows": results,
        "best_fixed_dial_wins": max(hist.values()),
        "sample_only_worlds": sum(hist.values()),
        "uniform_random_dial_success": 0.2,
    }


def _cassette(episode, trace):
    from nexus.ontology.coupled_cassette.qualification import decisions

    spec = episode.public.investigation
    data = spec.data()
    if data.options.tutorial:
        raise ValueError("the tutorial is outside the coupled cassette pilot")
    return {
        "condition": cassette_schema.CONDITIONS[data.theory - 1],
        "force": episode.investigation_truth.data().interaction,
        "briefing_version": data.briefing_version,
        **decisions(spec, trace),
    }


def _ring_memory(episode, trace):
    from nexus.ontology.ring_memory.qualification import decisions
    from nexus.ontology.ring_memory.runtime import expected as expected_clocks

    spec = episode.public.investigation
    data = spec.data()
    if data.options.tutorial:
        raise ValueError("the ring pilot requires both injection schedules")
    analysis = decisions(spec, trace)
    if shot := analysis["first_commit"]:
        chosen = (t for clocks in shot["clocks"] for t in clocks)
        shot["launch_tick_errors"] = [
            t - correct for t, correct in zip(chosen, expected_clocks(episode), strict=True)
        ]
    return {
        **({"briefing_version": data.briefing_version} if data.briefing_version != 1 else {}),
        "condition": "disclosed" if data.supplied is not None else "hidden",
        **analysis,
    }


def _mixed_pulse(episode, trace):
    from nexus.ontology.mixed_pulse.qualification import decisions

    spec = episode.public.investigation
    data = spec.data()
    if data.options.tutorial:
        raise ValueError("the pilot requires a full production installation")
    return {
        "condition": "disclosed" if data.supplied is not None else "hidden",
        **decisions(spec, trace),
    }


def _three_lab(episode, trace):
    from nexus.ontology.three_lab.qualification import decisions

    spec = episode.public.investigation
    data = spec.data()
    report = decisions(spec, trace)
    if data.extension:
        from nexus.ontology.three_lab.series_audit import score_forecast
        report["forecast_correct"] = score_forecast(episode.investigation_truth.data(), report["forecast"])
    return {
        "condition": {1: "disclosed", 2: "equations", 3: "hidden"}[data.theory],
        "theory_level": data.theory,
        "discovery_level": data.discovery,
        "briefing_version": data.briefing_version,
        "installed": episode.investigation_truth.data().values(),
        **report,
    }


def _ring_core(episode, trace):
    from nexus.ontology.ring_core.qualification import decisions

    spec = episode.public.investigation
    data = spec.data()
    return {
        "condition": f"{data.options.timing}-{'disclosed' if data.disclosed else 'hidden'}",
        "installed": episode.investigation_truth.data().model_dump(mode="json"),
        **decisions(spec, trace),
    }


def _bond(episode, trace):
    from nexus.ontology.bond_workshop.qualification import decisions

    spec = episode.public.investigation
    data = spec.data()
    return {
        "manual_version": data.manual_version,
        "condition": "disclosed" if data.disclosed else "sample-only",
        "installed": episode.investigation_truth.data().model_dump(mode="json"),
        **decisions(spec, trace),
    }


def _probe(episode, trace):
    from nexus.ontology.artifact_transfer.probe_qualification import decisions

    spec = episode.public.investigation
    certificate = episode.generation_metadata.investigation_certificate or {}
    return {
        **({"probe_catalogue": certificate["probe_catalogue"]} if "probe_catalogue" in certificate else {}),
        "resource_pressure": episode.generation_metadata.resource_pressure,
        "action_budget": episode.public.initial_state.resources.actions_remaining,
        "budget_exhausted": any(e.type == "budget_exhausted" for record in trace for e in record.events),
        "condition": "disclosed" if spec.data().disclosed else "sample-only",
        "installed_assembly": episode.investigation_truth.data().model_dump(mode="json"),
        **decisions(spec, trace),
    }


def _composed(episode, trace):
    from nexus.ontology.artifact_transfer.composed_qualification import decisions

    spec = episode.public.investigation
    return {
        "condition": "disclosed" if spec.data().disclosed else "sample-only",
        "installed_order": episode.investigation_truth.data().order,
        **decisions(spec, trace),
    }


def _condition(data):
    if data.disclosed:
        return "disclosed"
    if data.target_preview:
        return "preview"
    return "sample-only"


def _original(episode, trace):
    spec = episode.public.investigation
    return {"condition": _condition(spec.data()), "first_commit": first_commit(spec, trace)}


def _adaptive(episode, trace):
    from nexus.ontology.artifact_transfer.adaptive_qualification import decisions

    spec = episode.public.investigation
    data = spec.data()
    analysis = decisions(spec, trace)
    activity = data.manual_version >= 2 and data.seal_passes in (3, 6)
    if activity:
        from nexus.evaluation.cam_activity import profile

        analysis.update(manual_version=data.manual_version, cam_profile=profile(episode))
    if data.blank_passes is not None:
        analysis["blank_passes"] = data.blank_passes
        press = analysis["first_commit"]
        analysis["correction_after_press"] = next(
            (
                r.turn
                for r in trace
                if press
                and not press["correct"]
                and r.turn > press["turn"]
                and r.action.type == "configure"
                and r.action.machine == "press"
                and r.action.settings == (analysis["cam_profile"]["winning_dial"],)
            ),
            None,
        )
    if activity or data.seal_passes in (2, 6):
        from nexus.evaluation.seal_depth import cam_omission

        analysis["cam_omission"] = cam_omission(episode)
    if data.workshop_mode:
        certificate = episode.generation_metadata.investigation_certificate
        for key in ("workshop_mode", "catalogue_version", "minimum_worst_case_blanks",
                    "guaranteed_within_blank_budget"):
            if key in certificate:
                analysis[key] = certificate[key]
    condition = _condition(data)
    if condition == "sample-only" and data.extra_blank:
        condition = "extra-blank"
    if data.seal_passes is not None:
        analysis["seal_passes"] = data.seal_passes
    return {"condition": condition, **analysis}


_READOUTS = {
    FAMILY: _original,
    adaptive.FAMILY: _adaptive,
    composed_schema.FAMILY: _composed,
    probe_schema.FAMILY: _probe,
    bond_schema.FAMILY: _bond,
    core_schema.FAMILY: _ring_core,
    cassette_schema.FAMILY: _cassette,
    memory_schema.FAMILY: _ring_memory,
    pulse_schema.FAMILY: _mixed_pulse,
    passage_schema.FAMILY: _three_lab,
}


def _job_card_body(exchange):
    """Match a successful delivery at the recorded transport boundary, ignoring rejected requests."""
    request = exchange["request"]
    if not isinstance(request, dict) or request.get("operation") != "evidence":
        return None
    match exchange["transport"], request, exchange["response"]:
        case "http-asgi", {"path": "/evidence/job.json"}, {"status": 200, "body": str(body)}:
            return body
        case "stdio", {"filename": "job.json"}, {"filename": "job.json", "content": str(body)}:
            return body
        case "direct", {"filename": "job.json"}, str(body):
            return body
    return None


def _reserve_card_read(directory, shots):
    """Count a served job.json only while the reserve pulse is available. Never infer use."""
    primary = next((s for s in shots if s["stage"] == "precision" and s["correct"]), None)
    if primary is None:
        return None
    reserve = next((s for s in shots if s["stage"] == "transfer"), None)
    # HTTP evidence reads have no effects of their own. Carry forward the last session state.
    turn = 0
    with (directory / "exchanges.jsonl").open(encoding="utf-8") as log:
        for line in log:
            exchange = json.loads(line)
            for effect in exchange["effects"]:
                after = effect["after"]
                turn = after["turn"]
                if after["terminal_status"] != "active" or (reserve and turn >= reserve["turn"]):
                    return False
            if turn < primary["turn"]:
                continue
            body = _job_card_body(exchange)
            if body is None:
                continue
            if json.loads(body).get("starting_period_ticks") != primary.get("reserve_period_ticks"):
                raise ValueError("reserve job disagrees with the monitor reading")
            return True
    return False


def read_attempt(directory):
    audit = load_verified_audit(directory)
    episode = audit.episode
    family = getattr(episode.public.investigation, "ontology", None)
    readout = _READOUTS.get(family)
    if readout is None:
        raise ValueError("audit is for a different family")
    result = readout(episode, audit.trace)
    if family == passage_schema.FAMILY and (result.get("extension") or {}).get("reserve_period"):
        result["reserve_card_read"] = (
            _reserve_card_read(Path(directory), result["shots"])
            if audit.summary["public_capture_complete"] else None
        )
    return {
        **audit.summary,
        "family": family,
        "seed": episode.construction_seed,
        **result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parsers = parser.add_subparsers(dest="mode", required=True)
    parsers.add_parser("preflight", help="Read a trial matrix on stdin")
    parsers.add_parser("audits", help="Read retained MindTrial service bundles").add_argument(
        "directory", type=Path
    )
    args = parser.parse_args()
    if args.mode == "preflight":
        data = preflight(json.load(sys.stdin))
    else:
        data = {p.name: read_attempt(p) for p in sorted(args.directory.glob("mindtrial-service-*"))}
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
