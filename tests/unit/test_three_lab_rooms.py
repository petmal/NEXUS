"""Briefing 7 as seen by the terminal, session, service, and offline verifier."""

from io import StringIO
import json
from pathlib import Path
import runpy

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
import pytest
from typer.testing import CliRunner

from nexus.cli import app
from nexus.engine import canonical_hash, replay
from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.io import save_episode
from nexus.models.actions import (
    ConfigureAction,
    DropAction,
    FinishAction,
    MoveAction,
    ProbeAction,
    TakeAction,
    WaitAction,
)
from nexus.ontology.three_lab import runtime
from nexus.ontology.three_lab.installation import LABS
from nexus.ontology.three_lab.qualification import decisions, public_policy
from nexus.ontology.three_lab.schema import FAMILY
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.http import create_single_session_app
from nexus.protocol.session import Session
from nexus.protocol.stdio import run_jsonl
from nexus.render.commands import candidates

ROOT = Path(__file__).resolve().parents[2]
ENTER = MoveAction(target="core")
RING = ConfigureAction(machine="ring-lab", settings=(1, 0, 0, 0, 1, 1, 0, 0))


def game(d, *, seed=1797, t=3, **options):
    return generate_episode(
        seed, axis_version=2, science_family=FAMILY, discovery_level=d, theory_level=t,
        planning_level=0, resource_pressure=1, ontology_options=options,
    )


def check_controls(session, names, moving=False):
    manifest = session.manifest()
    contract = manifest.action_contract
    schema = contract["schema"]
    validator = Draft202012Validator(schema)
    verbs = set(schema["discriminator"]["mapping"])
    assert set(contract["apparatus"]["devices"]) == set(names)
    assert verbs == {item["type"] for item in contract["reference"]}
    assert not verbs.intersection(("take", "drop", "probe"))
    assert ("move" in verbs) == moving
    assert validator.is_valid(ENTER.model_dump(mode="json")) == moving
    assert not validator.is_valid({"type": "move", "target": "lab"})
    assert not validator.is_valid(runtime.operate("transfer").model_dump(mode="json"))
    for item in contract["reference"]:
        validator.validate(item["example"])
    view = session.observe()
    assert candidates("move ", verbs, (), view, schema=schema) == (["core"] if moving else [])
    for verb in ("configure ", "operate "):
        assert candidates(verb, verbs, (), view, schema=schema) == sorted(names)
    assert view.carried_artifacts[0].always_carried
    return view.carried_artifacts[0].payload


def reject(session, *actions):
    before = canonical_hash(session.state)
    count = len(session.trace)
    for action in actions:
        response = session.act(session.state.turn, action, player_only=True)
        assert not response.ok and not response.events and not response.victory_code
        assert canonical_hash(session.state) == before and len(session.trace) == count


@pytest.mark.parametrize("discovery", [1, 2])
def test_atomic_entry_keeps_measurements_and_changes_device_access(discovery):
    ep = game(discovery)
    session = Session(ep)
    assert ep.public.investigation.data().briefing_version == 7
    assert ep.generation_metadata.room_count == 2
    assert session.observe().room == "lab" and session.observe().exits == ("core",)
    assert check_controls(session, LABS, moving=True) == {"readings": []}
    assert "move core" in session.evidence("facility.txt")
    assert "transfer" not in session.evidence("controls.txt")
    clock = ConfigureAction(machine="firing-clock", settings=runtime.expected(ep))
    fixed = (TakeAction(artifact="logbook"), DropAction(artifact="logbook"))
    reject(session, *fixed, runtime.operate("transfer"), clock, runtime.operate("firing-clock"))
    assert session.act(0, RING).ok and session.act(1, runtime.operate("ring-lab")).ok
    assert session.state.artifacts["logbook"].data().priming_shot
    payload = check_controls(session, LABS, moving=True)
    assert len(payload["readings"]) == 1
    entry = session.act(2, ENTER)
    assert entry.ok and entry.current_turn == 3 and entry.observation.actions_remaining == 21
    assert session.act(2, ENTER).duplicate and len(session.trace) == 3
    assert entry.observation.room == "core" and entry.observation.exits == ()
    assert not session.state.artifacts["logbook"].data().priming_shot
    assert check_controls(session, ["firing-clock"]) == payload
    assert "starting_period_ticks" not in session.evidence("job.json")
    assert "back edge follows 3/2" in session.evidence("timing.txt")
    assert "move core" not in session.evidence("facility.txt")
    assert "operate ring-lab" not in session.evidence("controls.txt")
    reject(session, *fixed, MoveAction(target="lab"), ENTER, RING, runtime.operate("orbit-lab"),
           ProbeAction(machine="firing-clock", artifact="logbook"))
    assert session.act(3, clock).ok and session.act(4, runtime.operate("firing-clock")).ok
    assert check_controls(session, []) == payload
    reject(session, clock, runtime.operate("firing-clock"))
    assert json.loads(session.evidence("run.json"))["negative_captured"]
    assert session.act(5, FinishAction()).victory_code
    assert replay(ep, session.trace) == session.state
    audit = decisions(ep.public.investigation, session.trace)
    assert len(audit["experiments"]) == 1 and audit["handoff"]["turn"] == 3
    h = audit["handoff"]
    assert h["worlds_before_reveal"] == h["remaining_worlds"] * (127 if discovery == 2 else 1)


@pytest.mark.parametrize("discovery", [1, 2])
def test_start_files_and_live_access_match_on_http_and_jsonl(tmp_path, discovery):
    ep = game(discovery)
    save_episode(ep, tmp_path)
    client = TestClient(create_single_session_app(ep))
    initial = client.get("/manifest").json()
    attached = {p.name for p in (tmp_path / "attachments").iterdir()}
    assert set(initial["evidence_files"]) == attached
    assert client.get("/evidence/run.json").status_code == 404
    for name in ("job.json", "timing.txt"):
        assert (name in attached) == (discovery == 1)
        assert client.get("/evidence/" + name).status_code == (200 if discovery == 1 else 404)
    if discovery == 2:
        assert public_inputs(ep) == public_inputs(game(2, seed=1819))
        assert all(term not in json.dumps(public_inputs(ep))
                   for term in ("firing-clock", "inlet", "positive_launch_speed", "first return"))
    move = ENTER.model_dump(mode="json")
    response = client.post("/action", json={"expected_turn": 0, "action": move}).json()
    assert response["ok"] and response["observation"]["room"] == "core"
    assert "positive_launch_speed" not in json.dumps(response)
    assert client.get("/evidence/timing.txt").status_code == 200
    requests = [
        {"operation": "manifest"},
        {"operation": "action", "action": move},
        {"operation": "manifest"},
        {"operation": "evidence", "filename": "job.json"},
    ]
    out = StringIO()
    run_jsonl(ep, StringIO("".join(json.dumps(r) + "\n" for r in requests)), out)
    _, start, moved, opened, job = map(json.loads, out.getvalue().splitlines())
    assert start == initial and moved["ok"]
    assert opened == client.get("/manifest").json()
    assert json.loads(job["content"]) == client.get("/evidence/job.json").json()
    assert Session(ep).manifest().model_dump(mode="json") == initial


def test_last_possible_entry_and_reference_audit(tmp_path):
    ep = game(2)
    session = Session(ep)
    for i in range(20):
        assert session.act(i, WaitAction()).ok
    for action in runtime.physical_plan(ep):
        receipt = session.act(session.state.turn, action)
    assert receipt.victory_code and receipt.current_turn == 24
    before, after = (Session(game(2, briefing_version=v)) for v in (6, 7))
    for player in (before, after):
        directory = tmp_path / str(player.episode.public.investigation.data().briefing_version)
        recorder = AuditRecorder(player, directory)
        assert public_policy(player).victory_code
        recorder.close()
    old, new = (read_attempt(tmp_path / str(version)) for version in (6, 7))
    assert new["trace_replay_verified"] and new["public_capture_complete"]
    assert new["receipt_verification"] == "original_secret_verified"
    assert new["briefing_version"] == 7
    for key in ("experiments", "handoff", "first_commit"):
        assert new[key] == old[key]


@pytest.mark.parametrize("width", [60, 80, 120])
@pytest.mark.parametrize("discovery", [1, 2])
def test_human_commands_and_help_follow_room(tmp_path, width, discovery):
    ep = game(discovery)
    pos, neg = runtime.expected(ep)
    save_episode(ep, tmp_path)
    result = CliRunner().invoke(
        app, ["play", str(tmp_path / "private.json")], env={"COLUMNS": str(width)},
        input=(
            "help\nevidence facility.txt\nevidence job.json\nmove core\nhelp\n"
            "evidence facility.txt\nevidence job.json\nevidence timing.txt\n"
            f"configure firing-clock {pos} {neg}\noperate firing-clock logbook\nhelp\nfinish\n"
        ),
    )
    assert result.exit_code == 0, result.exception
    lab, core = result.stdout.split("Airlock sealed.")
    assert "move core" in lab and ("Unknown file" in lab) == (discovery == 2)
    assert ("occupied_slots_from_source" in lab) == (discovery == 1)
    assert "occupied_slots_from_source" in core and "Device help: help firing-clock" in core
    assert "Victory receipt: NX-" in core and "…" not in result.stdout
    assert "operate transfer" not in result.stdout and "probe MACHINE" not in result.stdout
    for action in (ENTER, runtime.operate("firing-clock")):
        compact = " ".join(result.stdout.split())
        assert json.dumps(action.model_dump(mode="json")) in compact or (
            " ".join(action.model_dump_json(indent=2).split()) in compact
        )


def test_generated_model_tasks_can_move_but_cannot_drop_or_preview(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-rooms"
    recipe = ROOT / "docs/three-lab-rooms-matrix.json"
    directory = tmp_path / "run"
    host["prepare"](directory, "haiku", stage, "test-image", recipe)
    config = json.loads((directory / "config.yaml").read_bytes())["config"]
    tasks = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]["tasks"]
    tool = config["tools"][0]
    validator = Draft202012Validator(tool["parameters"])
    assert len(tasks) == 4 and len({task["prompt"] for task in tasks}) == 1
    for task in tasks:
        assert "entering the core" in task["prompt"]
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert json.loads(inputs["ontology-options"]) == {"briefing_version": 7}
        ep = game(inputs["discovery-level"], seed=int(inputs["seed"]), t=inputs["theory-level"])
        session = Session(ep)
        for action in runtime.physical_plan(ep):
            request = {"operation": "action", "action": action.model_dump(mode="json")}
            validator.validate({"request": request})
            Draft202012Validator(session.manifest().action_contract["schema"]).validate(request["action"])
            response = session.act(session.state.turn, action, player_only=True)
            assert response.ok
        assert response.victory_code
    for verb in ("take", "drop", "probe"):
        assert not validator.is_valid({"request": {"operation": "action", "action": {"type": verb}}})
    assert not any(term in tool["description"] for term in ("firing-clock", "inlet", "transfer"))


def test_stage_a_preserves_the_six_mindtrial_profiles_and_identical_tasks(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-stage-a"
    recipe = ROOT / f"docs/{stage}-matrix.json"
    expected = {
        # Provider, model, effort, rate, transient retries from MindTrial v45.
        "haiku": ("anthropic", "claude-haiku-5-5", "medium", 10, 0),
        "astra": ("openai", "gpt-6-astra", "medium", 20, 3),
        "flash": ("google", "gemini-3.8-flash", "high", 3, 0),
        "kimi": ("moonshotai", "kimi-k3.1-pro", "max", 3, 5),
        "hy4": ("openrouter", "tencent/hy4", "high", 10, 2),
        "deepseek": ("deepseek", "deepseek-flash", "max", 15, 0),
    }
    assert list(host["schedule"](recipe, stage, ["all"])) == [
        (name, stage, stage, 4) for name in expected
    ]
    assert list(host["schedule"](recipe, stage, ["hy4"])) == [("hy4", stage, stage, 4)]
    suites = set()
    params = {}
    for name, settings in expected.items():
        directory = tmp_path / name
        host["prepare"](directory, name, stage, "image", recipe)
        suites.add((directory / "tasks.yaml").read_bytes())
        config = json.loads((directory / "config.yaml").read_bytes())["config"]
        (provider,) = config["providers"]
        (run,) = provider["runs"]
        retry = run.get("retry-policy", provider["retry-policy"])
        params[name] = options = run["model-parameters"]
        effort, = (options[k] for k in ("effort", "thinking-level", "reasoning-effort") if k in options)
        assert (provider["name"], run["model"], effort, run["max-requests-per-minute"],
                retry["max-retry-attempts"]) == settings
        assert retry["initial-delay-seconds"] == 30
        assert run.get("disable-structured-output", False) == (name == "hy4")
        assert run.get("text-only", False) == (name == "hy4")
        assert [tool["name"] for tool in config["tools"]] == ["nexus", "calculator"]
    assert params["haiku"]["prompt-cache-ttl"] == "5m"
    assert params["haiku"]["thinking-display"] == "summarized"
    assert params["haiku"]["stream"] and params["kimi"]["stream"]
    assert params["astra"]["text-response-format"] is False
    assert params["flash"]["text-response-format-with-tools"] is False
    assert params["kimi"]["response-format"] == "text"
    assert "response-format" not in params["hy4"]
    assert params["hy4"]["max-completion-tokens"] == 64000
    assert params["haiku"]["max-tokens"] == params["deepseek"]["max-tokens"] == 65536
    assert params["kimi"]["max-completion-tokens"] == 65536
    (suite,) = suites
    tasks = json.loads(suite)["task-config"]["tasks"]
    assert len({t["name"] for t in tasks}) == 4
    assert len({t["prompt"] for t in tasks}) == 1
    inputs = [t["tool-selector"]["service-inputs"]["nexus"] for t in tasks]
    assert [(int(i["seed"]), i["theory-level"], i["discovery-level"]) for i in inputs] == [
        (1829, 1, 1), (1829, 3, 1), (1829, 3, 2), (1831, 3, 2)
    ]


def test_stage_a_keeps_the_two_sealed_jobs_separate_and_checks_receipts(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-stage-a"
    recipe = ROOT / f"docs/{stage}-matrix.json"
    directory = tmp_path / "hy4" / stage
    matrix = host["panel"](recipe)
    host["prepare"](directory, "hy4", stage, "image", recipe)
    (tmp_path / "revision.txt").write_text("offline")
    (tmp_path / "matrix.json").write_text(json.dumps(matrix))
    (tmp_path / "schedule.tsv").write_text(f"hy4\t{stage}\t{stage}\t4\n")
    compare = host["passages"]()["stage_a_comparison"]
    assert compare(tmp_path)["both_sealed_receipts_accepted"] == {"hy4": None}
    results, logs, audits = [], [], {}
    run_config = {
        "Model": "tencent/hy4", "MaxRequestsPerMinute": 10, "TextOnly": True,
        "DisableStructuredOutput": True,
        "RetryPolicy": {"MaxRetryAttempts": 2, "InitialDelaySeconds": 30},
        "ModelParameters": matrix["models"]["hy4"]["model-parameters"],
    }
    for index, planned in enumerate(matrix["rows"]):
        episode = game(planned["discovery_level"], seed=planned["seed"], t=planned["theory_level"])
        session = Session(episode)
        service = f"mindtrial-service-{index}"
        audit = directory / "private-audits" / service
        recorder = AuditRecorder(session, audit)
        assert public_policy(session).victory_code
        recorder.close()
        audits[service] = read_attempt(audit)
        logs.append(f'[trace{index}] service nexus: created service container "{service}"')
        results.append({
            "Provider": "openrouter", "Task": planned["id"], "TraceID": f"trace{index}",
            "Kind": "Passed", "RunConfig": run_config,
            "Details": {"Validation": {"Title": "Valid victory code"}},
        })
    (directory / "verified-attempts.json").write_text(json.dumps(audits))
    (directory / "mindtrial.log").write_text("\n".join(logs))
    records = directory / "mindtrial.json"
    records.write_text(json.dumps({"Results": {"openrouter": results}}))
    rows = host["summarize"](directory)
    path = directory / "readout.json"
    report = compare(tmp_path)
    assert report["both_sealed_receipts_accepted"] == {"hy4": True}
    first, second = (report["jobs"][f"{s}/T3/D2"]["hy4"] for s in (1829, 1831))
    assert first["launch_ticks"] != second["launch_ticks"]
    assert all(c["guaranteed_schedule_available"] and c["mixed_orbit_tested"]
               and c["ring_follower_tested"] for c in (first, second))
    for outcome, verdict in (("Failed", False), ("Error", None), ("Skipped", None)):
        rows[second["task_id"]].update(harness=outcome, receipt_accepted=False)
        path.write_text(json.dumps(rows))
        assert compare(tmp_path)["both_sealed_receipts_accepted"] == {"hy4": verdict}
    rows[second["task_id"]]["trace_id"] = rows[first["task_id"]]["trace_id"]
    path.write_text(json.dumps(rows))
    with pytest.raises(ValueError, match="fresh traces"):
        compare(tmp_path)
    run_config["TextOnly"] = False
    records.write_text(json.dumps({"Results": {"openrouter": results}}))
    with pytest.raises(ValueError, match="run settings mismatch"):
        host["summarize"](directory)


def test_briefing_seven_observations_and_physical_outcomes():
    """Check the public experiment records against the instruments and the core."""
    import csv

    from nexus.ontology.three_lab.installation import fire, measure, select, winners
    from nexus.ontology.three_lab.qualification import ALL

    research = ROOT / "docs/research"
    report = json.loads((research / "three-lab-briefing-7-results.json").read_bytes())
    sessions = report["sessions"]
    assert len(sessions) == len({row["session"] for row in sessions}) == 55
    assert sum(len(row["readings"]) for row in sessions) == 436
    with (research / "three-lab-sessions.csv").open(encoding="utf-8") as stream:
        summary = [r for r in csv.DictReader(stream) if r["briefing"] == "7" and
                   r["series"] in {"stage-a", "stage-b", "stage-c", "stage-d", "stage-c-retry"}]

    for row, record in zip(sessions, summary, strict=True):
        assert (row["seed"], row["preset"], row["condition"], row["outcome"]) == (
            int(record["seed"]), record["model"], record["condition"], record["outcome"]
        )
        job, installed = select(row["seed"], multi_charge=True, show_period=False)
        laws = {installed} if row["condition"] == "T1/D1" else set(ALL)
        for bench, settings, ticks, *preparation in row["readings"]:
            laws = {law for law in laws if str(measure(law, bench, settings, *preparation)) == ticks}
        assert installed in laws and len(laws) == row["compatible_laws"]
        choices = [winners(job, law) for law in laws]
        assert len(frozenset.intersection(*choices)) == row["common_schedules"]
        if row["launch_ticks"] is None:
            assert row["support"] is row["positive_capture"] is row["negative_capture"] is None
            assert not row["verified_receipt"] and row["accepted_receipt"] is None
            continue
        ticks = tuple(row["launch_ticks"])
        hits = sum(ticks in schedules for schedules in choices)
        expected = "guaranteed" if hits == len(laws) else "compatible" if hits else "contradicted"
        assert row["support"] == expected
        shot = fire(job, installed, ticks)
        assert shot.positive_captured is row["positive_capture"]
        assert shot.negative_captured is row["negative_capture"]
        assert shot.negative_passage == row["negative_passage"]
        assert bool(shot.negative_captured) == row["verified_receipt"] == (row["world"] == "won")
        if row["accepted_receipt"] is not None:
            assert row["accepted_receipt"] == row["verified_receipt"]


def test_empirical_policy_completes_four_sealed_jobs():
    play = runpy.run_path(str(ROOT / "scripts/three_lab_empirical.py"))["play"]
    for seed in (1829, 1831, 1989, 1991):
        trial = play(seed)
        assert trial["receipt_verified"] and trial["actions"] == 24
