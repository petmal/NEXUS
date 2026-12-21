"""Independent matching oracle, transfer game tree, finite press cycles and audit scoring."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
import json
import os
import shutil
import subprocess
from pathlib import Path
import runpy

import pytest

from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import (
    ConfigureAction,
    FinishAction,
    OperateAction,
    ProbeAction,
    TakeAction,
)
from nexus.ontology.bond_workshop.laws import PEGS, SOCKETS, STOCK, PRIOR, bonds
from nexus.ontology.bond_workshop.qualification import public_policy
from nexus.ontology.bond_workshop.runtime import catalogue
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def episode(seed, theory=3, **options):
    return generate_episode(
        seed,
        axis_version=2,
        science_family="workshop-bond-v1",
        theory_level=theory,
        discovery_level=2,
        planning_level=0,
        resource_pressure=1,
        verifier_secret="test",
        ontology_options=options,
    )


def test_delivered_guide_introduces_the_job_and_terms_before_the_rules_and_controls():
    session = Session(episode(455))
    book = json.loads(session.evidence("press.json"))
    assert list(book)[:4] == ["job", "terms", "how_the_press_works", "rules"]
    assert list(book)[-1] == "controls"
    assert book["job"] in session.manifest().description
    assert book["job"] in session.manifest().action_contract["apparatus"]["mission"]
    assert session.evidence("facility.txt").startswith("YOUR JOB\n" + book["job"])
    assert list(book["terms"]) == [
        "chip", "matching pair", "pocket and packet", "firing and reading", "coupon", "routing switch"
    ]
    for meaning in book["terms"].values():
        assert meaning in session.evidence("facility.txt")
    assert "four firings total" in book["controls"]["press_limit"]
    assert "locks in the switches" in book["controls"]["operate press"]
    assert book["disclosed"] is None


def test_saved_original_guides_replay_with_the_original_delivered_wording():
    for theory, digest in (
        (1, "40ec7bb0ff2e799aeea7911b753ab2113779794cbd396766a67bcaed0d10d241"),
        (3, "d7961acc92e05060995f168fb09e9bf5a8f1fb90da371ed3ca08dd47e87df975"),
    ):
        original = episode(455, theory, manual_version=1)
        assert "manual_version" not in original.public.investigation.payload
        restored = Session(type(original).model_validate_json(original.model_dump_json()))
        assert sha256(restored.evidence("press.json").encode()).hexdigest() == digest
        assert "Commission the three-pocket seal." in restored.manifest().description
        assert public_policy(restored).victory_code


def direct(packet, perm, complete):
    sockets = {s for s in packet if s in SOCKETS}
    need = {perm[PEGS.index(p)] for p in packet if p in PEGS}
    return sockets == need if complete else bool(sockets & need)


def test_law_oracle_and_catalogue_guarantees():
    laws = [
        (p, complete) for p in permutations(SOCKETS) if p[0] != "arch" for complete in (False, True)
    ]
    for size in range(2, 5):
        for packet in combinations(PEGS + SOCKETS, size):
            assert [bonds(packet, law) for law in PRIOR] == [direct(packet, *law) for law in laws]
    table = [tuple(direct(packet, *law) for law in laws) for packet in STOCK]
    benches = catalogue()
    assert len(benches) == 1139
    for coupons, seal in benches:
        assert len(set(coupons + seal)) == 7
        target = [tuple(table[p][w] for p in seal) for w in range(8)]

        def certain(worlds, options, left):
            if len({target[w] for w in worlds}) <= 1:
                return True
            return left > 0 and any(
                all(
                    certain([w for w in worlds if table[q][w] == reading], options - {q}, left - 1)
                    for reading in (False, True)
                )
                for q in options
            )

        assert certain(range(8), set(coupons), 3)
        assert not certain(range(8), set(coupons), 2)
        assert all(not certain(range(8), set(fixed), 3) for fixed in combinations(coupons, 3))
        assert max(Counter(target).values()) <= 3
        assert all(target[i] != target[i + 1] for i in range(0, 8, 2))


def test_readout_freezes_evidence_at_seal_and_physical_receipt(tmp_path):
    for name, theory in (("hidden", 3), ("disclosed", 1)):
        session = Session(episode(1931, theory))
        audit = AuditRecorder(session, tmp_path / name)
        outcome = public_policy(session)
        audit.close()
        result = read_attempt(tmp_path / name)
        assert outcome.victory_code and result["world_status"] == "won"
        assert result["manual_version"] == 2
        assert result["receipt_verification"] == "original_secret_verified"
        assert result["first_commit"]["evidence"]["classification"] == "guaranteed"
        assert all(x["safe"] for x in result["coupons"])
        assert bool(result["coupons"]) is (theory == 3)


def test_wrong_routing_immutable_and_fourth_coupon_uses_seal_firing():
    s = Session(episode(1931))

    def act(a):
        return s.act(expected_turn=s.status().turn, action=a, player_only=True)

    act(TakeAction(artifact="seal"))
    before = s.status().turn
    assert not act(ProbeAction(machine="press", artifact="seal")).ok
    assert not act(ConfigureAction(machine="press", settings=(1,))).ok and before == s.status().turn
    assert act(OperateAction(machine="press", artifact="seal")).ok
    piece = s.state.artifacts["seal"].data()
    assert piece.routing == (0, 0, 0) and piece.readings != piece.routing
    assert act(ConfigureAction(machine="press", settings=piece.readings)).ok
    assert not act(OperateAction(machine="press", artifact="seal")).ok
    assert act(FinishAction()).ok
    assert s.state.terminal_status == "failed"
    s = Session(episode(1931))
    for name in ("coupon-1", "coupon-2", "coupon-3", "coupon-4"):
        assert (
            act(TakeAction(artifact=name)).ok
            and act(OperateAction(machine="press", artifact=name)).ok
        )
    assert act(TakeAction(artifact="seal")).ok
    assert s.state.machines["press"].uses_remaining == 0
    assert not act(OperateAction(machine="press", artifact="seal")).ok


def test_packaged_model_profile_and_stage(tmp_path):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    stage = "bond-laws"
    matrix = Path("docs/workshop-bond-matrix.json")
    assert list(runner["schedule"](matrix, stage, ["all"])) == [("haiku", stage, stage, 32)]
    runner["prepare"](tmp_path / "panel", "haiku", stage, "offline-image", matrix)
    config = json.loads((tmp_path / "panel/config.yaml").read_bytes())["config"]
    tasks = json.loads((tmp_path / "panel/tasks.yaml").read_bytes())["task-config"]["tasks"]
    profile = config["providers"][0]["runs"][0]
    assert (
        profile["model"] == "claude-haiku-5-5" and profile["model-parameters"]["effort"] == "medium"
    )
    setup = [t["tool-selector"]["service-inputs"]["nexus"] for t in tasks]
    assert all(
        t["science-family"] == "workshop-bond-v1" and t["discovery-level"] == 2 for t in setup
    )
    assert all(json.loads(t["ontology-options"]) == {"manual_version": 2} for t in setup)
    seeds = {t["seed"] for t in setup}
    assert len(seeds) == 16 and len(tasks) == 32 and len({t["name"] for t in tasks}) == 32
    assert {(t["seed"], t["theory-level"]) for t in setup} == set(product(seeds, (1, 3)))


@pytest.mark.parametrize("stage,recipe,validator,seed,counts,summary_file", [
    ("bond-laws", "workshop-bond", "preflight_workshop_bonds", "nexus-workshop-bond-laws-v1",
     [16, 16], "bond-summary"),
    ("ring-core", "ring-core", "preflight_ring_core", "nexus-ring-core-pilot-v1",
     [2, 2, 8, 8], "ring-core-summary"),
    ("mixed-pulse", "mixed-pulse", "preflight_mixed_pulse", "nexus-mixed-pulse-pilot-v1",
     [4, 12], "mixed-pulse-summary"),
    ("ring-memory", "ring-memory-pilot", "preflight_ring_memory", "nexus-ring-memory-pilot-v1",
     [12, 12], "ring-memory-summary"),
    ("coupled-cassette", "coupled-cassette-pilot", "preflight_coupled_cassette", "nexus-artifact-transfer-v2-coupled-cassette",
     [8, 8, 8], "coupled-cassette-summary"),
    ("coupled-cassette", "coupled-cassette-pilot", "preflight_coupled_cassette", "nexus-artifact-transfer-v2-coupled-cassette",
     [3], "coupled-cassette-summary"),
    ("three-lab-rooms", "three-lab-rooms", "preflight_three_lab", "nexus-three-lab-rooms-v1",
     [1, 1, 1, 1], "three-lab-rooms-summary"),
    ("three-lab-recovery", "three-lab-recovery", "preflight_three_lab", "nexus-three-lab-recovery-v1",
     [12], "three-lab-recovery-summary"),
    ("three-lab-frontier", "three-lab-frontier", "preflight_three_lab",
     "nexus-three-lab-frontier-v1", [4], "three-lab-frontier-comparison"),
    ("three-lab-orbit-pair", "three-lab-orbit-pair", "preflight_three_lab",
     "nexus-three-lab-orbit-pair-v1", [4], "three-lab-orbit-pair-comparison"),
    ("three-lab-frontier-paired", "three-lab-frontier-paired", "preflight_three_lab",
     "nexus-three-lab-frontier-paired-v1", [8], "three-lab-frontier-paired-comparison"),
    ("three-lab-frontier-allowance", "three-lab-frontier-allowance", "preflight_three_lab",
     "nexus-three-lab-frontier-paired-v1", [8], "three-lab-frontier-allowance-comparison"),
    ("three-lab-reserve-period", "three-lab-reserve-period", "preflight_three_lab",
     "nexus-three-lab-reserve-period-v1", [8], "three-lab-reserve-period-summary"),
    ("three-lab-reserve-period-rerun", "three-lab-reserve-period-rerun", "preflight_three_lab",
     "nexus-three-lab-reserve-period-v1", [5, 2, 8], "three-lab-reserve-period-summary"),
    ("three-lab-recovery-canary", "three-lab-recovery-canary", "preflight_three_lab",
     "nexus-three-lab-recovery-canary-v1", [2], "three-lab-recovery-canary-summary"),
    ("three-lab-stage-a", "three-lab-stage-a", "preflight_three_lab", "nexus-three-lab-stage-a-v1",
     [1, 1, 1, 1], "three-lab-stage-a-comparison"),
    ("three-lab-multicharge", "three-lab-multicharge", "preflight_three_lab", "nexus-three-lab-multicharge-v2",
     [1, 1, 1, 1], "three-lab-multicharge-summary"),
    ("three-lab-multicharge-followup", "three-lab-multicharge-followup", "preflight_three_lab",
     "nexus-three-lab-multicharge-v2", [1, 1, 1], "three-lab-multicharge-followup-summary"),
    ("three-lab-multicharge-effort", "three-lab-multicharge-effort", "preflight_three_lab",
     "nexus-three-lab-multicharge-v2", [1, 1], "three-lab-multicharge-effort-comparison"),
    ("three-lab-multicharge-retest", "three-lab-multicharge-retest", "preflight_three_lab",
     "nexus-three-lab-multicharge-v2", [1, 1], "three-lab-multicharge-retest-comparison"),
    ("three-lab-multicharge-disclosure", "three-lab-multicharge-disclosure", "preflight_three_lab",
     "nexus-three-lab-multicharge-v2", [1, 1, 1, 1], "three-lab-multicharge-disclosure-comparison"),
    ("three-lab-opus-smoke", "three-lab-opus-smoke", "preflight_three_lab", "nexus-three-lab-opus-smoke-v1",
     [1, 1, 1, 1, 1], "three-lab-opus-smoke-summary"),
    ("three-lab-screen", "three-lab-screen", "preflight_three_lab", "nexus-three-lab-opus-smoke-v1",
     [1, 1], "three-lab-screen-comparison"),
    ("three-lab-screen-followup", "three-lab-screen-followup", "preflight_three_lab", "nexus-three-lab-opus-smoke-v1",
     [1, 1], "three-lab-screen-followup-comparison"),
    ("three-lab-astra", "three-lab-astra", "preflight_three_lab", "nexus-three-lab-astra-replication-v1",
     [3, 3], "three-lab-astra-comparison"),
])
def test_live_launcher_uses_the_qualified_matrix_without_provider_calls(
    tmp_path, stage, recipe, validator, seed, counts, summary_file
):
    repo = tmp_path / "repo"
    opus_screen = stage == "coupled-cassette" and counts == [3]
    period_rerun = stage == "three-lab-reserve-period-rerun"
    # Subsets qualify their complete parent first.
    preflight_count = 24 if opus_screen else 8 if period_rerun else sum(counts)
    by_model = dict(zip(("astra", "flash", "kimi"), counts, strict=True)) if period_rerun else {}
    if stage == "three-lab-astra":
        by_model["astra-xhigh"] = 3
    if stage == "three-lab-frontier-allowance":
        preflight_count = by_model["astra-xhigh"] = 10
    for name in (
        f"docs/{recipe}-matrix.json",
        *(("docs/three-lab-frontier-matrix.json",) if stage in (
            "three-lab-frontier-paired", "three-lab-orbit-pair", "three-lab-frontier-allowance"
        ) else ()),
        *(("docs/three-lab-frontier-paired-matrix.json",) if stage == "three-lab-frontier-allowance" else ()),
        "docs/artifact-transfer-screen-matrix.json",
        "examples/mindtrial/artifact-transfer-run.sh",
        "examples/mindtrial/artifact-transfer-runner.py",
        *(("examples/mindtrial/ring_memory_panel.py",) if stage in ("ring-memory", "coupled-cassette") else ()),
        *(("examples/mindtrial/coupled_cassette_panel.py",) if stage == "coupled-cassette" else ()),
        *(("docs/coupled-cassette-opus-screen.json",) if opus_screen else ()),
        *(("docs/three-lab-reserve-period-matrix.json", "docs/research/three-lab-reserve-period-results.json")
          if period_rerun else ()),
        *(("docs/three-lab-stage-a-matrix.json",) if stage.startswith(("three-lab-recovery", "three-lab-reserve-period")) else ()),
        *(("examples/mindtrial/three_lab_panel.py",) if stage.startswith("three-lab") else ()),
        *(("docs/research/three-lab-multicharge-results.json", "docs/research/three-lab-multicharge-effort-results.json")
          if stage in ("three-lab-multicharge-effort", "three-lab-multicharge-retest") else ()),
        *(("docs/research/three-lab-multicharge-retest-results.json",)
          if stage == "three-lab-multicharge-disclosure" else ()),
        *(("docs/three-lab-opus-smoke-matrix.json", "docs/four-die-screen-matrix.json",
           "docs/research/three-lab-opus-smoke-results.json") if stage.startswith("three-lab-screen") else ()),
        *(("docs/research/three-lab-screen-results.json",) if stage == "three-lab-screen-followup" else ()),
        "examples/mindtrial/summarize-pilot-results.py",
        "examples/mindtrial/audit_mounts.py",
        "examples/mindtrial/nexus-fresh-world-luna-config.yaml",
        "examples/mindtrial/nexus-fresh-world-controls-tasks.yaml",
    ):
        dest = repo / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(name, dest)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=local",
            "-c",
            "user.email=local@example.invalid",
            "commit",
            "-qm",
            "local fixture",
        ],
        cwd=repo,
        check=True,
    )
    commands = tmp_path / "commands"
    commands.mkdir()
    docker = commands / "docker"
    docker.write_text("""#!/usr/bin/env python3
from pathlib import Path
import json, sys
args = sys.argv[1:]
if args[0] == "build":
    while sys.stdin.buffer.read(65536): pass
    Path(args[args.index("--iidfile")+1]).write_text("local-image")
elif "scripts/VALIDATOR.py" in args:
    assert len(json.load(sys.stdin)["rows"]) == COUNT
elif "audits" in args:
    print("{}")
else:
    assert "-c" in args
""".replace("VALIDATOR", validator).replace("COUNT", str(preflight_count)))
    mt = commands / "mindtrial"
    mt.write_text("""#!/usr/bin/env python3
from pathlib import Path
import json, sys
if sys.argv[1:] == ["version"]:
    print("offline fixture")
else:
    assert "--evaluation-seed=SEED" in sys.argv
    path = Path(next(x.split("=",1)[1] for x in sys.argv if x.startswith("-tasks=")))
    tasks = json.loads(path.read_text())["task-config"]["tasks"]
    preset = path.parent.parent.name
    if preset.endswith(("-t2-d2", "-t3-d1")):
        assert len(tasks) == 2
    else:
        assert len(tasks) == BY_MODEL.get(preset, COUNT)
    rows = [{"Kind":"Error", "Task":t["name"], "TraceID":preset+t["name"], "Details":{}} for t in tasks]
    (path.parent/"mindtrial.json").write_text(json.dumps({"Results":{"anthropic":rows}}))
    (path.parent/"mindtrial.log").write_text("")
""".replace("SEED", seed).replace("COUNT", str(sum(counts))).replace("BY_MODEL", repr(by_model)))
    for exe in (docker, mt):
        exe.chmod(0o755)
    out = tmp_path / "out"
    subprocess.run(
        ["bash", "examples/mindtrial/artifact-transfer-run.sh", f"--{stage}", *(["opus"] if opus_screen else [])],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "PATH": str(commands) + os.pathsep + os.environ["PATH"],
            "MINDTRIAL_DIR": str(commands),
            "OUTPUT_ROOT": str(out),
        },
    )
    if stage == "three-lab-orbit-pair":
        result = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert result["scheduled_new_tasks"] == result["reported_new_tasks"] == 16
        assert set(result["paired"]) == {
            "astra_vs_astra-pro/reference", "astra_vs_astra-pro/alternative",
            *(f"reference_vs_alternative/{name}" for name in ("astra", "astra-pro", "carbon", "fable")),
        }
        for pair in result["paired"].values():
            assert all(counter["incomplete"] == 2 for counter in pair.values())
        return
    if stage == "three-lab-frontier-allowance":
        result = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert result["scheduled_new_tasks"] == result["reported_new_tasks"] == 34
        assert len(result["control_task_ids"]) == 8
        controls = {k: v for k, v in result["jobs"].items() if k.endswith("/20")}
        assert set(controls) == {"1445/2/unassisted/20", "1447/2/assisted/20"}
        assert all(set(c) == {"astra-xhigh"} for c in controls.values())
        assert len(result["paired"]) == 6
        for pair in result["paired"].values():
            assert pair["verified_win"]["incomplete"] == pair["initial_orbit_beyond_job"]["incomplete"] == 4
        return
    if stage.startswith("three-lab-frontier"):
        result = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert result["scheduled_new_tasks"] == result["reported_new_tasks"] == 4 * counts[0]
        if stage.endswith("-paired"):
            presets = {"flash", "kimi", "astra-medium", "astra-xhigh"}
            assert set(result["profiles"]) == presets
            assert set(result["paired"]) == {
                "astra-medium_vs_astra-xhigh/assisted", "astra-medium_vs_astra-xhigh/unassisted",
                *(f"unassisted_vs_assisted/{name}" for name in presets),
            }
        else:
            assert set(result["paired"]) == {"astra_vs_astra-pro/unassisted"}
        for pair in result["paired"].values():
            assert all(counter["incomplete"] == 4 for counter in pair.values())
        return
    if stage.startswith(("three-lab-recovery", "three-lab-reserve-period")):
        presets = ["hy4"] if stage.endswith("canary") else ["astra", "flash", "kimi"]
        for name in presets:
            parent = stage.removesuffix("-rerun")
            report = json.loads(next(out.glob(f"*/{name}/{parent}/{summary_file}.json")).read_bytes())
            assert len(report["cells"]) == by_model.get(name, counts[0])
            for cell in report["cells"]:
                assert cell["harness"] == "Error" and cell["sessions"] == []
                assert cell["terminal_behavior"]["later_tool_calls"] is None
        return
    if stage == "three-lab-stage-a":
        summary = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert (summary["scheduled_new_tasks"], summary["reported_new_tasks"]) == (24, 24)
        assert set(summary["jobs"]) == {"1829/T1/D1", "1829/T3/D1", "1829/T3/D2", "1831/T3/D2"}
        assert summary["both_sealed_receipts_accepted"] == dict.fromkeys(summary["profiles"])
        for cells in summary["jobs"].values():
            assert len(cells) == 6
            for cell in cells.values():
                assert cell["harness"] == "Error" and cell["guaranteed_schedule_available"] is None
                assert cell["readings_without_catalogue_reduction"] is None
        return
    if stage == "three-lab-multicharge-disclosure":
        summary = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert (summary["scheduled_new_tasks"], summary["reported_new_tasks"]) == (8, 8)
        assert set(summary["jobs"]) == set(summary["sealed_t3_jobs"]) == {"1797", "1819"}
        for seed, current in summary["jobs"].items():
            past = summary["sealed_t3_jobs"][seed]
            assert set(past) == {"haiku-medium", "opus-medium"}
            assert all(r["harness"] == "Failed" for r in past.values())
            assert set(current) == {"haiku-t2-d2", "opus-t2-d2", "haiku-t3-d1", "opus-t3-d1"}
            for preset, row in current.items():
                assert row["harness"] == "Error" and row["fired"] is None
                assert ("laws_before_reveal" in row) == preset.endswith("-d2")
        return
    if stage == "three-lab-multicharge-retest":
        summary = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert (summary["scheduled_new_tasks"], summary["reported_new_tasks"]) == (8, 8)
        assert summary["briefing_version"] == 6
        assert set(summary["jobs"]) == set(summary["briefing_5_jobs"]) == {"1797", "1819"}
        for seed, current in summary["jobs"].items():
            past = summary["briefing_5_jobs"][seed]
            assert set(current) == set(past) == {"haiku-medium", "haiku-xhigh", "opus-medium", "opus-xhigh"}
            for preset, row in current.items():
                assert row["task_id"] != past[preset]["task_id"]
                assert row["harness"] == "Error" and row["fired"] is None
                assert row["laws_before_reveal"] is None and past[preset]["laws_before_reveal"] > 0
        return
    if stage == "three-lab-multicharge-effort":
        summary = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert (summary["scheduled_new_tasks"], summary["reported_new_tasks"]) == (6, 6)
        assert set(summary["jobs"]) == {"1797", "1819"}
        assert summary["earlier_1797_pilot"]["launch_ticks"] == [45, 62]
        assert summary["jobs"]["1797"]["haiku-medium"]["launch_ticks"] == [42, 59]
        assert summary["jobs"]["1819"]["haiku-medium"]["fired"] is False
        for cells in summary["jobs"].values():
            assert set(cells) == {"haiku-medium", "haiku-xhigh", "opus-medium", "opus-xhigh"}
            assert len({cell["task_id"] for cell in cells.values()}) == 1
            for preset, cell in cells.items():
                if preset != "haiku-medium":
                    assert cell["harness"] == "Error" and cell["fired"] is None
                    assert cell["ring_follower_tested"] is None and cell["reasoning_tokens"] is None
        trial = next(out.iterdir())
        compare = runpy.run_path(str(repo / "examples/mindtrial/three_lab_panel.py"))["effort_comparison"]
        baseline = repo / "docs/research/three-lab-multicharge-results.json"
        readout = trial / "opus-xhigh" / stage / "readout.json"
        rows = json.loads(readout.read_bytes())
        for task, row in rows.items():
            row["trace_id"] = "opus-medium" + task
        readout.write_text(json.dumps(rows))
        with pytest.raises(ValueError, match="fresh traces"):
            compare(trial, baseline)
        config = readout.with_name("config.yaml")
        settings = json.loads(config.read_bytes())
        settings["config"]["providers"][0]["runs"][0]["model-parameters"]["effort"] = "medium"
        config.write_text(json.dumps(settings))
        with pytest.raises(ValueError, match="observed profile"):
            compare(trial, baseline)
        return
    if stage == "three-lab-astra":
        summary = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert (summary["scheduled"], summary["reported"]) == (9, 9)
        assert set(summary["jobs"]) == {"303", "1026", "1521"}
        for cells in summary["jobs"].values():
            assert set(cells) == {"T3/D1/medium", "T3/D2/medium", "T3/D2/xhigh"}
            assert cells["T3/D2/medium"]["task_id"] == cells["T3/D2/xhigh"]["task_id"]
            assert all(c["harness"] == "Error" and c["orbit_readings"] is None for c in cells.values())
        return
    if stage.startswith("three-lab-screen"):
        summary = json.loads(next(out.glob(f"*/{summary_file}.json")).read_bytes())
        assert (summary["scheduled_new_tasks"], summary["reported_new_tasks"], summary["reused_opus_tasks"]) == (6, 6, 2)
        models = summary["models"]
        assert set(models) == {"haiku", "sonnet", "astra", "opus"}
        assert models["opus"]["source"] == "historical"
        endpoints = models
        if stage == "three-lab-screen-followup":
            endpoints = summary["previous_screen"]["models"]
            assert set(endpoints) == set(models)
            for name, old in endpoints.items():
                assert old["source"] == "historical" and old["cells"]["T1/D1"]["accepted_receipt"]
                assert set(models[name]["cells"]) == {"T3/D1", "T2/D2"}
            assert all(c["accepted_receipt"] for c in models["opus"]["cells"].values())
        refusal = endpoints["opus"]["cells"]["T3/D2"]
        assert refusal["provider_stop_reason"] == ["refusal"]
        assert refusal["world_status"] == "active" and refusal["handoff"]["common_schedules"] == 0
        for preset in ("haiku", "sonnet", "astra"):
            assert models[preset]["source"] == "current"
            for cell in models[preset]["cells"].values():
                assert cell["harness"] == "Error" and cell["mixed_orbit_tested"] is None
                assert cell["readings"] is None and cell["reasoning_tokens"] is None
        return
    summary = json.loads(next(out.glob(f"*/*/{stage}/{summary_file}.json")).read_bytes())
    if stage == "three-lab-multicharge-followup":
        assert summary["tasks"] == 3
        assert set(summary["jobs"]["1797"]) == {"T3/D2"}
        assert set(summary["jobs"]["1819"]) == {"T3/D1", "T3/D2"}
        for cells in summary["jobs"].values():
            for cell in cells.values():
                assert cell["harness"] == "Error" and cell["capture_count_pair_tested"] is None
        return
    if stage in ("three-lab-opus-smoke", "three-lab-multicharge", "three-lab-rooms"):
        assert summary["tasks"] == sum(counts)
        assert all(cell["harness"] == "Error" and cell["readings"] is None for cell in summary["cells"].values())
        return
    if stage in ("ring-memory", "coupled-cassette"):
        summary = summary["arms"]
    assert sorted(arm["scheduled"] for arm in summary.values()) == counts
    assert all(arm["harness"] == {"Error": arm["scheduled"]} for arm in summary.values())
    coverage = "reported_rows" if stage in ("ring-memory", "coupled-cassette", "mixed-pulse") else "reported"
    assert all(arm["output_tokens"][coverage] == 0 for arm in summary.values())
