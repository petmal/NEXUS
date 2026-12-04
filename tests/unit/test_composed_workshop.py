"""An independent two-wheel oracle and real-session checks for the commissioned seal."""

from itertools import permutations, product
import json
from pathlib import Path
import runpy

import pytest

from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, TakeAction
from nexus.ontology.artifact_transfer.composed_laws import DIES, MECHANISMS, fixtures, reading
from nexus.ontology.artifact_transfer.composed_workshop import compiled, validate_episode
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def oracle(mount, order, rows, dial):
    register = rows[0]
    a, b = map(int, mount.split("-"))
    if len(rows) == 2:
        for part in ("feed", "cam") if order == "feed-first" else ("cam", "feed"):
            if part == "feed":
                register = (register + rows[1]) % 5
            else:
                register = {a: b, b: a}.get(register, register)
    return (register + dial) % 5


def test_finite_catalogue_matches_independent_interpreter():
    admitted = set()
    for mount in ("1-2", "2-3"):

        def outputs(rows):
            return tuple(oracle(mount, law.order, rows, 0) for law in MECHANISMS)

        for size in (1, 2):
            for rows, law, dial in product(product(range(5), repeat=size), MECHANISMS, range(5)):
                assert reading(mount, law, rows, dial) == oracle(mount, law.order, rows, dial)
        for values in permutations(range(5), 3):
            responses = {p: outputs(p) for p in product(values, repeat=2)}
            separating = {p for p, (a, b) in responses.items() if a != b}
            if not any(pair[::-1] not in separating for pair in separating):
                continue
            copies = {
                tuple((v + shift) % 5 for v in pair)
                for pair in responses.values()
                for shift in range(5)
            }
            for seal in product(range(5), repeat=2):
                a, b = outputs(seal)
                if a != b and (a, b) not in copies:
                    admitted.add((mount, values, seal))
    assert len(admitted) == 126 and admitted == set(fixtures())


@pytest.mark.parametrize("mount", ["1-2", "2-3"])
def test_press_manual_explains_current_register_and_preserves_earlier_games(mount):
    seed = 2 * next(i for i, (cam, _, _) in enumerate(fixtures()) if cam == mount)
    episode = generate_episode(
        seed, axis_version=2, science_family="artifact-transfer-v3",
        discovery_level=2, theory_level=3, planning_level=0, resource_pressure=1,
    )
    manual = json.loads(Session(episode).evidence("press.json"))
    a, b = mount.split("-")
    assert manual["installed_cam"] == mount and manual["disclosed"] is None
    drive = manual["drive"]
    assert f"changes {a} to {b} and {b} to {a}" in drive
    assert "one-row piece goes straight to the gauge" in drive
    assert "cam acts on the value from row 1, then the feed adds row 2 modulo 5" in drive
    assert "two rows modulo 5, then the cam acts on that result" in drive
    assert "(final register + dial) modulo 5" in drive
    assert episode.public.investigation.payload["manual_version"] == 2

    older, _, _ = compiled(seed, 3, episode.public.episode_id, manual_version=1)
    saved = episode.model_copy(update={"public": older})
    validate_episode(saved)
    assert "manual_version" not in saved.public.investigation.payload
    old_manual = json.loads(Session(saved).evidence("press.json"))
    assert "The cam swaps the two register values" in old_manual["drive"]


@pytest.mark.parametrize("seed", [32, 33])
@pytest.mark.parametrize("plan", ["informative", "reversed", "single", "none"])
def test_public_actions_first_press_and_replay(tmp_path, seed, plan):
    ep = generate_episode(
        seed,
        axis_version=2,
        science_family="artifact-transfer-v3",
        discovery_level=2,
        theory_level=3,
        planning_level=0,
        resource_pressure=1,
    )
    s = Session(ep)
    rec = AuditRecorder(s, tmp_path / "audit")
    manual = json.loads(s.evidence("press.json"))
    parts = manual["dies"]
    mount = manual["installed_cam"]

    def distinct(names):
        values = [parts[n] for n in names]
        return len({oracle(mount, law.order, values, 0) for law in MECHANISMS}) == 2

    pair = next(q for q in permutations(DIES, 2) if distinct(q) and not distinct(q[::-1]))

    def act(action):
        r = s.act(s.state.turn, action)
        assert r.ok, r.message
        return r

    if plan != "none":
        act(TakeAction(artifact="blank-1"))
        for die in {"informative": pair, "reversed": pair[::-1], "single": pair[:1]}[plan]:
            act(OperateAction(machine=die, artifact="blank-1"))
        if plan != "single":
            before = s.state.turn
            assert not s.act(before, OperateAction(machine=pair[0], artifact="blank-1")).ok
            assert s.state.turn == before
        act(ConfigureAction(machine="press", settings=(4,)))
        act(OperateAction(machine="press", artifact="blank-1"))
        assert not s.act(s.state.turn, OperateAction(machine="press", artifact="blank-1")).ok
    # Deliberately make a correct physical guess even on unsupported paths.
    law = ep.investigation_truth.data()
    dial = (manual["goal"] - oracle(mount, law.order, manual["seal_marks"], 0)) % 5
    act(TakeAction(artifact="seal"))
    assert not s.act(s.state.turn, OperateAction(machine=pair[0], artifact="seal")).ok
    act(ConfigureAction(machine="press", settings=(dial,)))
    act(OperateAction(machine="press", artifact="seal"))
    assert act(FinishAction()).victory_code
    rec.close()
    audit = read_attempt(tmp_path / "audit")
    assert (
        audit["trace_replay_verified"]
        and audit["receipt_verification"] == "original_secret_verified"
    )
    commit = audit["first_commit"]
    assert commit["correct"] and (len(commit["possible_orders"]) == 1) == (plan == "informative")
    assert (audit["first_guarantee_loss"] is None) == (plan == "informative")
    assert (audit["blank_experiment"] is None) == (plan == "none")


def test_composition_panel_public_twins_controls_and_runner(tmp_path):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    recipe = Path("docs/workshop-composition-matrix.json")
    stage = "composition"
    assert list(runner["schedule"](recipe, stage, ["all"])) == [("haiku", stage, stage, 32)]
    matrix = runner["panel"](recipe)
    gate = runpy.run_path("scripts/preflight_workshop_composition.py")["preflight"]
    report = gate(matrix)
    assert (
        len(report["tasks"]),
        report["labeled_experiment_masks"],
        report["experiment_masks_up_to_die_renaming"],
    ) == (32, 54, 10)
    assert sorted(report["separations_per_fixed_pair"].values()) == [4] * 4 + [5] * 5
    with pytest.raises(ValueError, match="composition task"):
        gate({**matrix, "rows": [matrix["rows"][0]] * 32})
    runner["prepare"](tmp_path / "run", "haiku", stage, "image", recipe)
    suite = json.loads((tmp_path / "run/tasks.yaml").read_bytes())["task-config"]
    for task, row in zip(suite["tasks"], matrix["rows"], strict=True):
        args = task["tool-selector"]["service-inputs"]["nexus"]
        assert args["science-family"] == row["family"] == "artifact-transfer-v3"
        assert task["name"] == row["id"] and args["seed"] == str(row["seed"])
        assert args["discovery-level"] == 2 and args["theory-level"] == (
            1 if row["condition"] == "disclosed" else 3
        )
        assert "ontology-options" not in args
