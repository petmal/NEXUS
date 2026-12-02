"""Independent action, evidence and specimen-budget checks for the adaptive press."""

from collections import Counter, defaultdict
from itertools import product
import json

import pytest

from nexus.evaluation.adaptive_artifact_transfer import make_episode
from nexus.evaluation.artifact_transfer import read_attempt
from nexus.models.actions import (
    ConfigureAction,
    DropAction,
    FinishAction,
    OperateAction,
    ProbeAction,
    TakeAction,
)
from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.adaptive_generation import validate_episode
from nexus.ontology.artifact_transfer.adaptive_laws import MARKS, DIES, ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import decisions, public_policy
from nexus.ontology.artifact_transfer.adaptive_runtime import expected
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def act(session, action):
    return session.act(expected_turn=session.status().turn, action=action)


@pytest.mark.parametrize("seed", range(200, 212, 2))
def test_independent_probe_table_and_optimal_panels(seed):
    session = Session(make_episode(seed, "sample-only"))
    rec = json.loads(session.evidence("press.json"))
    layout = rec["layout"]
    spec = session.episode.public.investigation.data()
    # Independent coefficient vectors, read from the delivered manual.
    roles = [MARKS.index(layout[k]) for k in ("selector", "response_zero", "response_one")]
    rows = []
    for regime, coupling in product(range(2), repeat=2):
        weights = [0, 0, 0]
        weights[roles[0]] = regime
        weights[roles[1 + regime]] = coupling
        base = layout["offset"] + layout["sign"] * sum(
            w * m for w, m in zip(weights, rec["seal_marks"])
        )
        dial = (rec["goal"] - base) % 5
        tables = {
            (die, setting): (setting + layout["offset"] + layout["sign"] * weights[i]) % 5
            for i, die in enumerate(DIES)
            for setting in range(5)
        }
        rows.append((tables, dial))
    assert len({dial for _, dial in rows}) == 4
    # All 225 two-experiment schedules, including changing the dial and repeating a die.
    scores = []
    for panel in product(rows[0][0], repeat=2):
        groups = defaultdict(Counter)
        for table, dial in rows:
            groups[tuple(table[q] for q in panel)][dial] += 1
        scores.append(sum(max(g.values()) for g in groups.values()))
    assert max(scores) == ExperimentSearch(spec).baselines()["fixed_two"] == 3
    selector = f"{layout['selector']}-die"
    observed = {}
    for table, dial in rows:
        first = table[selector, 0]
        branch = "response_zero" if first == layout["offset"] else "response_one"
        second = table[f"{layout[branch]}-die", 0]
        assert (first, second) not in observed
        observed[first, second] = dial
    assert len(observed) == 4


@pytest.mark.parametrize("condition", ["sample-only", "extra-blank", "preview", "disclosed"])
def test_loss_of_guarantee_occurs_at_irreversible_preparation(tmp_path, condition):
    ep = make_episode(201, condition)
    s = Session(ep)
    recorder = AuditRecorder(s, tmp_path / "attempt")
    spec = ep.public.investigation.data()
    die = f"{spec.layout.response_zero}-die"
    # Merely holding the blank exposes no truth. Probe failures do not spend or change anything.
    assert act(s, TakeAction(artifact="blank-1")).ok
    for bad in (
        OperateAction(machine="press", artifact="blank-1"),
        ProbeAction(machine=die, artifact="blank-1"),
    ):
        old = s.state.model_copy(deep=True)
        assert not act(s, bad).ok and old == s.state
    assert act(s, OperateAction(machine=die, artifact="blank-1")).ok
    assert not act(s, OperateAction(machine=die, artifact="blank-1")).ok
    # A marked but unread specimen can still supply evidence. With three blanks this choice is safe.
    row = decisions(ep.public.investigation, s.trace)
    loss = row["first_preparation_losing_guarantee"]
    assert bool(loss) == (condition == "sample-only")
    if loss:
        assert loss == {"turn": 2, "artifact": "blank-1", "die": die}
    assert row["first_commit"] is None
    assert act(s, DropAction(artifact="blank-1")).ok
    assert act(s, TakeAction(artifact="blank-1")).ok
    assert not act(s, OperateAction(machine=die, artifact="blank-1")).ok
    assert act(s, TakeAction(artifact="seal")).ok
    assert not act(s, OperateAction(machine=die, artifact="seal")).ok
    assert not act(s, ProbeAction(machine=die, artifact="seal")).ok
    assert act(s, ConfigureAction(machine="press", settings=expected(ep))).ok
    assert act(s, OperateAction(machine="press", artifact="seal")).ok
    assert not act(s, OperateAction(machine="press", artifact="seal")).ok
    assert act(s, FinishAction()).victory_code
    recorder.close()
    audit = read_attempt(tmp_path / "attempt")
    assert audit["family"] == "artifact-transfer-v2" and audit["condition"] == condition
    assert audit["first_preparation_losing_guarantee"] == loss
    commit = audit["first_commit"]
    assert commit["correct"] and commit["evidence"]["classification"] == (
        "guaranteed" if condition == "disclosed" else "compatible"
    )


def test_public_policy_branches_after_only_public_readings_and_wins(tmp_path):
    second_dies = set()
    for seed in (200, 201):
        s = Session(make_episode(seed, "sample-only"))

        class Player:
            manifest, evidence, status, act = s.manifest, s.evidence, s.status, s.act

        assert public_policy(Player()).victory_code
        actions = [
            r.action.machine
            for r in s.trace
            if r.action.type == "operate" and r.action.machine in DIES
        ]
        assert len(actions) == 2
        second_dies.add(actions[1])
        row = decisions(s.episode.public.investigation, s.trace)
        assert row["first_preparation_losing_guarantee"] is None
        assert row["first_commit"]["evidence"]["classification"] == "guaranteed"
    assert len(second_dies) == 2


def test_preparing_both_blanks_before_observing_can_lose_the_guarantee():
    ep = make_episode(200, "sample-only")
    s = Session(ep)
    selector = ep.public.investigation.data().layout.selector
    for blank in ("blank-1", "blank-2"):
        assert act(s, TakeAction(artifact=blank)).ok
        assert act(s, OperateAction(machine=f"{selector}-die", artifact=blank)).ok
        loss = decisions(ep.public.investigation, s.trace)["first_preparation_losing_guarantee"]
        if blank == "blank-1":
            assert loss is None
        else:
            assert loss == {"turn": 4, "artifact": blank, "die": f"{selector}-die"}


def test_missed_repetition_and_reused_layout_are_rejected():
    from nexus.evaluation.adaptive_artifact_transfer import CONDITIONS, preflight
    from nexus.evaluation.artifact_transfer import public_inputs

    # Equal world seeds in two stages must fail even when qualification reuses a cached result.
    stages = {
        stage: {"seed_pairs": [[200, 201]], "repeats": 1}
        for stage in ("development", "confirmation")
    }
    rows = [
        {"id": f"{stage}/{seed}/{c}", "stage": stage, "repeat": 1, "seed": seed, "condition": c}
        for stage in stages
        for seed in (200, 201)
        for c in CONDITIONS
    ]
    with pytest.raises(ValueError, match="reuses"):
        preflight({"rows": rows, "stages": stages}, public_inputs)
    stages["confirmation"]["repeats"] = 2
    with pytest.raises(ValueError, match="scheduled"):
        preflight({"rows": rows, "stages": stages}, public_inputs)


@pytest.mark.parametrize("passes", [1, 2, 3, 6])
def test_cam_preview_press_and_receipt_against_independent_oracle(tmp_path, passes):
    # Calculate from delivered mark positions with modular cubing (equivalent to swapping 2 and 3).
    # Probe at all five dials before a single irreversible press, covering all hidden settings.
    for seed in (472, 473, 648, 649, 680, 681, 702, 703):
        ep = make_episode(seed, "preview", passes)
        session = Session(ep)
        audit = AuditRecorder(session, tmp_path / str(seed))
        manual = json.loads(session.evidence("press.json"))
        assert manual["seal_passes"] == passes and "single-pass output" in manual["seal_press"]
        law = ep.investigation_truth.data()
        layout = manual["layout"]
        roles = manual["mark_order"]
        m = manual["seal_marks"]
        selector = roles.index(layout["selector"])
        response = roles.index(layout[("response_zero", "response_one")[law.regime]])
        base = [
            (
                layout["offset"]
                + layout["sign"]
                * (law.regime * m[(selector + i) % 3] + law.coupling * m[(response + i) % 3])
            )
            % 5
            for i in range(3)
        ]
        carry = base[0]
        for index in range(1, passes):
            carry = (carry**3 + base[index % 3]) % 5
        assert act(session, TakeAction(artifact="seal")).ok
        for dial in range(5):
            assert act(session, ConfigureAction(machine="press", settings=(dial,))).ok
            result = act(session, ProbeAction(machine="press", artifact="seal"))
            assert result.events[0]["details"]["result"]["payload"]["reading"] == (carry + dial) % 5
        winning = (manual["goal"] - carry) % 5
        assert act(session, ConfigureAction(machine="press", settings=(winning,))).ok
        press = act(session, OperateAction(machine="press", artifact="seal"))
        assert press.events[0]["details"]["result"]["payload"]["reading"] == manual["goal"]
        assert act(session, FinishAction()).victory_code
        audit.close()
        decision = read_attempt(tmp_path / str(seed))
        assert decision["seal_passes"] == passes
        if passes in (2, 6):
            shortcut = (manual["goal"] - sum(base[i % 3] for i in range(passes))) % 5
            assert decision["cam_omission"] == {
                "dial": shortcut,
                "changes_answer": shortcut != winning,
            }
        assert decision["first_commit"]["possible_dials"] == [winning]
        assert decision["first_commit"]["fresh_blanks"] == 2
        assert decision["first_commit"]["evidence"]["classification"] == "guaranteed"


def test_seal_manual_describes_automatic_passes_and_scalar_carry():
    def new_workshop(seed):
        return generate_episode(
            seed, axis_version=2, science_family="artifact-transfer-v2", theory_level=3,
            discovery_level=2, planning_level=0, resource_pressure=1,
            ontology_options={"seal_passes": 6},
        )

    current = new_workshop(472)
    previous = make_episode(472, "sample-only", 6)
    for episode in (current, previous):
        validate_episode(episode)
    assert "manual_version" not in previous.public.investigation.payload
    assert current.public.investigation.data().manual_version == 3
    benchmark = make_episode(472, "sample-only", 6, manual_version=2)
    validate_episode(benchmark)
    frozen = json.loads(Session(benchmark).evidence("press.json"))
    old = json.loads(Session(previous).evidence("press.json"))
    new = json.loads(Session(current).evidence("press.json"))
    assert new == json.loads(Session(new_workshop(473)).evidence("press.json"))
    assert "blank stops after one pass" in Session(current).evidence("facility.txt")
    assert "blank stops after one pass" not in Session(benchmark).evidence("facility.txt")
    blank = new.pop("blank_press")
    assert "exactly one pass at your configured dial" in blank
    assert "immediately displays that single-pass output" in blank
    assert new == frozen
    text = new.pop("seal_press")
    assert "exchanges carry positions" in old.pop("seal_press")
    assert new == old and new["disclosed"] is None
    assert "operate the press once" in text and "all the passes automatically" in text
    assert "carry, a single number from 0 to 4" in text
    assert "cam acts on the previous carry" in text
    assert "turns 2 into 3 and 3 into 2" in text
    assert "0, 1 or 4 passes through unchanged" in text


def test_cam_readout_preserves_ambiguous_dials_and_usable_blanks():
    session = Session(make_episode(472, "sample-only", 3))
    spec = session.episode.public.investigation
    data = spec.data()
    for action in (
        TakeAction(artifact="blank-1"),
        OperateAction(machine=f"{data.layout.selector}-die", artifact="blank-1"),
        OperateAction(machine="press", artifact="blank-1"),
        TakeAction(artifact="seal"),
        OperateAction(machine="press", artifact="seal"),
    ):
        assert act(session, action).ok
    press = decisions(spec, session.trace)["first_commit"]
    assert len(press["possible_dials"]) == 2 and press["fresh_blanks"] == 1
    assert len(press["distinguishing_dies"]) == 1 and not press["unread_marked_blanks"]
    legacy = make_episode(472, "sample-only")
    assert "seal_passes" not in legacy.public.investigation.payload
    assert "seal_press" not in json.loads(Session(legacy).evidence("press.json"))


def test_six_pass_keeps_the_original_qualified_fixture_inventory():
    from nexus.ontology.artifact_transfer.adaptive_generation import ROUTES, cam_layouts
    from nexus.ontology.artifact_transfer.adaptive_laws import LAWS, seal_reading
    from nexus.ontology.artifact_transfer.adaptive_schema import GenerationOptions

    inventory = [fixture for route in ROUTES for fixture in cam_layouts(route)]
    assert len(inventory) == len(set(inventory)) == 36
    for layout, marks in inventory:
        for n in (1, 2, 3, 6):
            assert len({seal_reading(layout, w, marks, 0, n) for w in LAWS}) == 4
    for invalid in (0, 4, 5, 7, 6.0, True):
        with pytest.raises(ValueError):
            GenerationOptions(seal_passes=invalid)


@pytest.mark.parametrize("seed", [3158, 3159, 1239, 5247])
@pytest.mark.parametrize("depth,blank_passes", [(3, 3), (6, 1), (6, 6)])
def test_compound_dies_use_the_published_cycle_and_shift_the_dial_once(seed, depth, blank_passes):
    ep = make_episode(seed, "sample-only", depth, manual_version=4, blank_passes=blank_passes)
    validate_episode(ep)
    world = ep.investigation_truth.data()
    for name in DIES:
        player = Session(ep)
        manual = json.loads(player.evidence("press.json"))
        assert manual["disclosed"] is None and manual["blank_passes"] == blank_passes
        assert "only the seal" not in manual["press_cycle"].lower()
        assert "Only this final reading appears" in manual["press_cycle"]
        layout, marks = manual["layout"], manual["dies"][name]
        selector = MARKS.index(layout["selector"])
        response = MARKS.index(layout["response_one" if world.regime else "response_zero"])
        carry = 0
        for i in range(blank_passes):
            value = (
                world.regime * marks[(selector + i) % 3]
                + world.coupling * marks[(response + i) % 3]
            )
            carry = (carry**3 + layout["offset"] + layout["sign"] * value) % 5
        assert act(player, TakeAction(artifact="blank-1")).ok
        assert act(player, ConfigureAction(machine="press", settings=(3,))).ok
        assert act(player, OperateAction(machine=name, artifact="blank-1")).ok
        result = act(player, OperateAction(machine="press", artifact="blank-1"))
        piece = result.events[0]["details"]["result"]["payload"]
        assert tuple(piece["marks"]) == tuple(marks)
        assert piece["reading"] == (carry + 3) % 5
        audit = decisions(ep.public.investigation, player.trace)
        assert audit["blank_readings"][0]["die"] == name
        assert expected(ep)[0] in audit["blank_readings"][0]["possible_dials"]
        assert not act(player, OperateAction(machine="press", artifact="blank-1")).ok


def test_multicycle_blank_audit_and_late_dial_change(tmp_path):
    ep = make_episode(1239, "sample-only", 6, manual_version=4, blank_passes=6)
    player = Session(ep)
    recorder = AuditRecorder(player, tmp_path / "attempt")
    (winning,) = expected(ep)
    for a in (
        TakeAction(artifact="blank-1"),
        OperateAction(machine="ribs-die", artifact="blank-1"),
        OperateAction(machine="press", artifact="blank-1"),
        TakeAction(artifact="seal"),
        ConfigureAction(machine="press", settings=((winning + 1) % 5,)),
        OperateAction(machine="press", artifact="seal"),
        ConfigureAction(machine="press", settings=(winning,)),
        FinishAction(),
    ):
        assert act(player, a).ok
    recorder.close()
    audit = read_attempt(tmp_path / "attempt")
    assert audit["trace_replay_verified"] and audit["blank_passes"] == 6
    assert not audit["first_commit"]["correct"] and audit["correction_after_press"] == 7
    assert audit["first_commit"]["possible_dials"] == audit["blank_readings"][0]["possible_dials"]


def test_calibration_cycles_require_an_explicit_supported_manual_and_depth():
    from nexus.ontology.artifact_transfer.adaptive_schema import GenerationOptions

    for seal, blank, manual in [
        (6, 3, 4),
        (3, 6, 4),
        (6, True, 4),
        (6, 6, 3),
        (6, None, 4),
        (None, 1, 4),
        (2, 2, 4),
        (3, 1.0, 4),
    ]:
        with pytest.raises(ValueError):
            GenerationOptions(seal_passes=seal, blank_passes=blank, manual_version=manual)
