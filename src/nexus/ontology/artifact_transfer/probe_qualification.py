"""Plan from the public bench and score what was knowable before each impression."""

from itertools import product
import json

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, TakeAction
from nexus.ontology.certification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from .composed_laws import DIES
from .probe_schema import Assembly
from .probe_workshop import BLANKS, ProbeBelief, belief, measurement, reading


class ProbePlanner:
    """Enumerate safe next impressions, including blanks partially stamped out of order."""

    def __init__(self, dies, seal):
        self.probes = (*product(dies, repeat=2), *((v,) for v in dies))
        self.seal = tuple(seal)

    def can_stop(self, laws):
        return len({reading(law, self.seal) for law in laws}) == 1

    def safe_press(self, laws, rows, remaining):
        buckets = {}
        for law in laws:
            buckets.setdefault(reading(law, rows), []).append(law)
        return all(self.can_finish(branch, remaining) for branch in buckets.values())

    def safe_choices(self, laws, available):
        for blank, prefix in available.items():
            remaining = {name: rows for name, rows in available.items() if name != blank}
            for rows in self.probes:
                if rows[: len(prefix)] == prefix and self.safe_press(laws, rows, remaining):
                    yield blank, rows

    def can_finish(self, laws, available):
        return self.can_stop(laws) or next(self.safe_choices(laws, available), None) is not None


def public_policy(player):
    book = json.loads(player.evidence("press.json"))
    disclosed = Assembly.model_validate(book["disclosed"]) if book["disclosed"] else None
    prior = ProbeBelief(book["cam_options"], book["seal_marks"], book["goal"], disclosed)
    dies = {v: k for k, v in book["dies"].items()}
    planner = ProbePlanner(dies, book["seal_marks"])
    available = dict.fromkeys(book["blanks"], ())

    def act(action):
        result = player.act(expected_turn=player.status().turn, action=action, player_only=True)
        if not result.ok:
            raise ValueError(result.message)
        return result

    while not prior.common_decisions():
        blank, rows = next(planner.safe_choices(prior.laws, available))
        act(TakeAction(artifact=blank))
        for value in rows:
            act(OperateAction(machine=dies[value], artifact=blank))
        result = act(OperateAction(machine="press", artifact=blank))
        payload = next(
            e["details"]["result"]["payload"] for e in result.events if "result" in e["details"]
        )
        prior.observe(Measurement(blank, payload))
        del available[blank]
    (dial,) = prior.common_decisions()
    act(TakeAction(artifact="seal"))
    act(ConfigureAction(machine="press", settings=dial))
    act(OperateAction(machine="press", artifact="seal"))
    return act(FinishAction())


def decisions(spec, trace):
    prior = belief(spec)
    data = spec.data()
    planner = ProbePlanner(data.die_values, data.seal_marks)
    available = dict.fromkeys(BLANKS, ())
    experiments = []
    first_loss = first_stamp_loss = commit = None
    for record in trace:
        action = record.action
        machine = getattr(action, "machine", None)
        if machine in DIES:
            blank = action.artifact
            could_finish = first_stamp_loss is None and planner.can_finish(prior.laws, available)
            available[blank] += (data.die_values[DIES.index(machine)],)
            if could_finish and not planner.can_finish(prior.laws, available):
                first_stamp_loss = {
                    "turn": record.turn,
                    "action": "stamp",
                    "blank": blank,
                    "die": machine,
                }
                first_loss = first_loss or first_stamp_loss
            continue
        item = measurement(record)
        if item is None:
            continue
        dial = item.sample["dial"]
        before = sorted({d[0] for d in prior.decisions()})
        if item.instrument == "seal":
            commit = {
                "turn": record.turn,
                "dial": dial,
                "correct": item.sample["reading"] == data.goal,
                "possible_dials": before,
                "evidence": assess_evidence(prior, (dial,)).model_dump(mode="json"),
            }
            if first_loss is None and not prior.supports((dial,)):
                first_loss = {"turn": record.turn, "action": "press_seal"}
            break
        rows = available.pop(item.instrument)
        safe = planner.safe_press(prior.laws, rows, available)
        if first_loss is None and not safe:
            first_loss = {"turn": record.turn, "action": "press_blank", "blank": item.instrument}
        prior.observe(item)
        experiments.append(
            {
                "turn": record.turn,
                "blank": item.instrument,
                "rows": rows,
                "dial": dial,
                "reading": item.sample["reading"],
                "safe_across_readings": safe,
                "unnecessary": len(before) == 1,
                "dials_before": before,
                "dials_after": sorted({d[0] for d in prior.decisions()}),
                "remaining_assemblies": len(prior.laws),
                "branch_can_finish": planner.can_finish(prior.laws, available),
            }
        )
    return {
        "first_commit": commit,
        "blank_experiments": experiments,
        "first_preparation_losing_guarantee": first_stamp_loss,
        "first_guarantee_loss": first_loss,
    }


def qualify(episode):
    return certify(episode, public_policy, decisions)
