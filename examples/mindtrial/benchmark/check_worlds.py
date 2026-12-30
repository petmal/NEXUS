"""Read on stdin by the pinned NEXUS image. No credentials, mounts or network."""

from itertools import product
import json

from nexus.arithmetic import calculate
from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, MoveAction
from nexus.ontology.three_lab import installation, precision, runtime, series
from nexus.ontology.three_lab.qualification import public_policy
from nexus.protocol.session import Session
from nexus.protocol.transport import _validation_result
from nexus.verification.receipt import victory_receipt


def require(condition, message):
    if not condition:
        raise ValueError(message)


def generate(seed):
    extension = dict(start="precision", divisions=8, negative_width="3/8", attempts=2,
                     readings=3, access="after_miss", transfer=True, forecast=True,
                     reserve_period="hidden")
    if seed in (1, 2):
        extension["challenge"] = "orbit-pair-v1"
    return generate_episode(
        seed, axis_version=2, science_family="three-lab-passage-v1", theory_level=3,
        discovery_level=1, planning_level=0, resource_pressure=1,
        ontology_options={"briefing_version": 10, "extension": extension},
    )


def check_pair(left, right, separating):
    require(public_inputs(left) == public_inputs(right), "initial evidence discloses the law")
    laws = [ep.investigation_truth.data() for ep in (left, right)]
    for p, n, d, spin in product(range(1, 4), range(1, 4), range(1, 5), (1, 2)):
        readings = {installation.measure(law, "orbit-lab", (p, n, d, spin)) for law in laws}
        require((len(readings) == 2) == ((p, n) in separating), "wrong distinguishing measurement")


def play(episode, actions):
    session = Session(episode)
    for action in actions:
        reply = session.act(session.state.turn, action, player_only=True)
        require(reply.ok, "invalid reference action")
    return session


def check_orbit(episodes):
    spec = episodes[1].public.investigation.data()
    laws = [episodes[s].investigation_truth.data() for s in (1, 2)]
    primary = [precision.winners(spec.job, law, spec.extension) for law in laws]
    reserve = precision.transfer_job(spec.job)
    launches = [{w[0] for w in precision.winners(reserve, law, spec.extension)} for law in laws]
    require(primary[0] == primary[1] and launches == [{22, 23}, {20}], "orbit schedules changed")
    enter = MoveAction(target="core")
    miss = ConfigureAction(machine="firing-clock", settings=(29, 30, 0))
    read = ConfigureAction(machine="orbit-lab", settings=(1, 2, 4, 2))
    routes = [list(series.route(spec.job, law, spec.extension)) for law in laws]
    feedback = []
    for i, seed in enumerate((1, 2)):
        ep = episodes[seed]
        trial = play(ep, [enter, miss, runtime.operate("firing-clock"), *routes[i][:2]])
        feedback.append([row.events for row in trial.trace])
        require("starting_period_ticks" not in trial.evidence("job.json"), "reserve period disclosed")
        # Return after a miss, then use the correct reserve and complete the handover.
        recovered = play(ep, [
            enter, miss, runtime.operate("firing-clock"), MoveAction(target="lab"),
            read, runtime.operate("orbit-lab"), enter, *routes[i],
        ])
        require(recovered.state.terminal_status == "won", "recovery did not win")
        lost = play(ep, [enter, *routes[1 - i]])
        require(lost.state.terminal_status == "failed", "rival reserve unexpectedly succeeded")
    require(feedback[0] == feedback[1], "primary feedback differs")


def main():
    require(calculate("a=3/7; 2*a")["result"] == "6/7", "incorrect exact calculator result")
    try:
        calculate("a")
    except ValueError:
        pass
    else:
        raise ValueError("calculator retained a previous worksheet")
    episodes = {s: generate(s) for s in (1445, 1447, 936, 938, 1, 2)}
    for ep in episodes.values():
        session = Session(ep)
        spec = ep.public.investigation.data()
        require(session.state.resources.actions_remaining == 42 and spec.extension.entry_deadline == 21
                and "job.json" in session.manifest().evidence_files, "wrong game limits or briefing")
        reply = public_policy(session)
        require(session.state.terminal_status == "won" and reply.victory_code == victory_receipt(ep),
                "reference policy or receipt failed")
        require(_validation_result(reply.victory_code, "won", reply.victory_code)["correct"]
                and not _validation_result("NO_VICTORY", "won", reply.victory_code)["correct"],
                "receipt validation failed")
    for left, right in ((1445, 1447), (936, 938)):
        check_pair(episodes[left], episodes[right], {(2, 2), (2, 3), (3, 2), (3, 3)})
    check_pair(episodes[1], episodes[2], {(1, 2), (2, 1), (2, 2), (3, 3)})
    require(public_inputs(episodes[1]) == public_inputs(episodes[1447]), "orbit reference changed")
    check_orbit(episodes)
    print(json.dumps({"verified_installations": len(episodes), "orbit_pair_verified": True}))


if __name__ == "__main__":
    main()
