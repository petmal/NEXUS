"""Offline test of the ten-reading strategy designed after Stage C.

Run with the project environment. No provider calls. Only the measurements
and the revealed job card reach predict(). The four live-world checks use
the public interface. The equally weighted catalogue sweep scores predictions
directly for speed.
"""

import json
from collections import Counter
from fractions import Fraction as F
from math import ceil

from nexus.engine.replay import replay
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction
from nexus.ontology.three_lab import guide, installation, physics, runtime
from nexus.ontology.three_lab.schema import FAMILY
from nexus.protocol.session import Session
from nexus.verification.receipt import victory_receipt

# All settings are fixed before the sealed job opens. Four single-coil tests
# give two fresh tracks and two followers. Each new track clears the previous one.
PLAN = (
    ("ring-lab", (1, 0, 0, 0, 1, 1, 0, 0)),
    ("ring-lab", (1, 0, 0, 0, 1, 0, 0, 1)),
    ("ring-lab", (1, 0, 0, 0, 2, 1, 0, 0)),
    ("ring-lab", (1, 0, 0, 0, 1, 0, 0, 1)),
    ("orbit-lab", (1, 1, 1, 1)),
    ("orbit-lab", (1, 1, 2, 1)),
    ("orbit-lab", (2, 1, 1, 1)),
    ("orbit-lab", (2, 2, 1, 1)),
    ("capture-lab", (1, 1, 1, 1, 1)),
    ("capture-lab", (2, 1, 1, 1, 1)),
)


def predict(readings, job, *, joint=True):
    """Fit a simple model and return launch candidates with predicted margins."""
    t1, y1, t2, y2, p11, doubled, p21, last_period, c1, c2 = readings
    # Four units beyond the coil. Assume a constant speed ratio for fresh
    # coils. Interpolate the extra speed per unit of leading marker speed.
    a = 4 / (t1 - 1)
    assert 4 / (t2 - F(1, 2)) == 2 * a
    b1 = 4 / (y1 - 1) - a
    b2 = (4 / (y2 - 1) - a) / 2
    v = F(job["positive_launch_speed"])
    u = F(job["negative_launch_speed"])
    tp, tn = F(0), F(0)
    for slot in range(1, 6):
        tp += job["segment_length"] / v
        tn += job["segment_length"] / u
        if slot in job["occupied_slots_from_source"]:
            # Assume the positive marker always crosses first.
            u = a * u + v * (b1 + (v - 1) * (b2 - b1))
            v *= a

    # Symmetric bilinear fit to frequency. The diameter check supports the
    # square scaling used for period. Linear dependence on spin is assumed.
    assert doubled == 4 * p11
    d, spin = job["diameter"], job["spin"]
    p, n = job["initial_positive_count"], job["initial_negative_count"]
    f, g = 1 / p11, 1 / p21
    # In the comparison policy the last orbit test is (1,2) instead.
    # Predict the missing corner by multiplying the two measured ratios.
    h = 1 / last_period if joint else g * (1 / last_period) / f

    def frequency(count):
        x, y = count - 1, n - 1
        return (f + (g - f) * (x + y) + (h - 2 * g + f) * x * y) * spin / (d * d)

    # Fit a straight line to capture gains at speeds 1 and 2 and assume it
    # transfers to other packet speeds and counts. Both lines may extrapolate.
    gain = 1 / c1 - 1 + (v - 1) * (1 / c2 - 1 / c1)
    circumference = 8 * d
    period = 1 / frequency(p)
    before = circumference / period
    after = circumference * frequency(p + 1) + gain
    width = F(3, 2)
    candidates = {}
    for pos in range(max(0, ceil(period - tp)), ceil(period + width / before - tp)):
        x = (pos + tp - period) * before
        for delay in range(1, 33):
            distance = (delay + tn - tp) * after - (circumference // 2 - x)
            y = distance % circumference
            if distance >= 0 and y < width:
                candidates[pos, pos + delay] = min(x, width - x, y, width - y)
    return candidates


def choose(candidates):
    # Prefer the largest predicted distance from the closest inlet edge.
    return min(candidates, key=lambda k: (-candidates[k], k), default=None)


def play(seed):
    episode = generate_episode(
        seed, axis_version=2, science_family=FAMILY, theory_level=3, discovery_level=2,
        planning_level=0, resource_pressure=1, ontology_options={"briefing_version": 7},
    )
    player = Session(episode)
    assert not {"job.json", "timing.txt"}.intersection(player.manifest().evidence_files)

    def act(action):
        reply = player.act(player.status().turn, action, player_only=True)
        assert reply.ok, reply.message
        return reply

    readings = []
    for name, settings in PLAN:
        act(ConfigureAction(machine=name, settings=settings))
        reply = act(runtime.operate(name))
        entry = next(event["details"]["result"]["payload"]["readings"][-1]
                     for event in reply.events if "result" in event["details"])
        readings.append(F(entry["elapsed_ticks"]))
    act(runtime.handoff(True))
    job = json.loads(player.evidence("job.json"))
    candidates = predict(readings, job)
    selection = choose(candidates)
    assert selection is not None
    # The player has already moved to the core.
    for action in runtime.commit(selection, rooms=True)[1:]:
        result = act(action)
    assert result.current_turn == 24 and result.victory_code == victory_receipt(episode)
    assert replay(episode, player.trace) == player.state
    return dict(seed=seed, predicted=sorted(candidates), selected=selection,
                receipt_verified=True, actions=result.current_turn)


def catalogue():
    # Evaluator only. Simulate the same observations in every world, then
    # query the installed solver only to grade the controller's predictions.
    layouts = installation.catalogue(multi_charge=True, orbit=None)
    counts, control = Counter(), Counter()
    for bits in physics.LAWS:
        law = installation.installation(bits)
        readings = []
        for index, (machine, settings) in enumerate(PLAN):
            follows = machine == "ring-lab" and settings[-1] == 1
            prepared = PLAN[index - 1][1] if follows else ()
            readings.append(installation.measure(law, machine, settings, prepared))
        single = readings.copy()
        single[7] = installation.measure(law, "orbit-lab", (1, 2, 1, 1))
        for job in layouts:
            candidates = predict(readings, guide.card(job, briefing_version=7))
            choice = choose(candidates)
            alternative = choose(predict(single, guide.card(job, briefing_version=7), joint=False))
            truth = installation.winners(job, law)
            control["selected_win"] += int(alternative in truth)
            control["only_joint_wins"] += int(choice in truth and alternative not in truth)
            control["only_single_wins"] += int(choice not in truth and alternative in truth)
            if job.positive_count > 1:
                control["multi_start_worlds"] += 1
                control["multi_start_joint_wins"] += int(choice in truth)
                control["multi_start_single_wins"] += int(alternative in truth)
            assert truth
            counts["worlds"] += 1
            counts["same_winning_set"] += int(set(candidates) == truth)
            counts["any_working_prediction"] += int(bool(set(candidates) & truth))
            counts["selected_win"] += int(choice in truth)
            counts["selected_miss"] += int(choice is not None and choice not in truth)
            counts["no_prediction"] += int(choice is None)
    assert counts["worlds"] == 2032
    assert counts["selected_win"] - control["selected_win"] == (
        control["only_joint_wins"] - control["only_single_wins"]
    )
    return dict(joint_measurement=dict(counts), product_control=dict(control))


def worksheet_check():
    """Reconstruct C01 using the two observed single-coil follower times.

    Hold the first launch, packet speed and gain fixed. Only the final
    ordinary shot was played. Narrowing the negative inlet and changing
    the clock here are offline sensitivity checks on the same trajectory.
    """
    job, law = installation.select(1989, multi_charge=True, show_period=False)
    path = installation.path_for(job, law, 1)
    attenuation = 4 / (F(16, 3) - 1)
    # The first follower had opposite sign, the second had the same sign.
    low = 4 / (F(1897, 752) - F(1, 2)) - 2 * attenuation
    high = (attenuation - 4 / (F(198, 29) - 1)) / 2
    assert (low, high) == (F(200, 1521), F(20, 169))

    def transit(coefficient):
        positive, negative = F(2), F(1)
        elapsed = 3 / negative
        for _ in range(4):
            negative = attenuation * negative + coefficient(positive) * positive
            positive *= attenuation
            elapsed += 3 / negative
        return elapsed

    flights = {
        "first_constant": transit(lambda v: high),
        "last_constant": transit(lambda v: low),
        "linear_interpolation": transit(lambda v: low + (v - 1) * (high - low)),
        "installed": path.negative_time,
    }
    assert flights["first_constant"] == F(48854242223, 4034263296)
    assert flights["last_constant"] == F(121920034332181, 10367350391552)
    speed = F(3, 2) + path.impact / (1 + path.impact)
    start = 24 + path.positive_time
    offset = start - 32
    assert 0 <= offset < F(3, 2) and speed == F(293043, 140066)

    def timings(t, divisor, width):
        results = []
        for i in range(25 * divisor, 56 * divisor + 1):
            arrival = F(i, divisor) + t
            if physics.passage(offset, arrival - start, speed, 32, width) is not None:
                results.append(i / divisor)
        return results

    results = {}
    for key, time in flights.items():
        results[key] = dict(transit=float(time),
                            standard=timings(time, 1, F(3, 2)),
                            wide_eighths=timings(time, 8, F(3, 2)),
                            precision=timings(time, 8, F(3, 8)))
    actual = results["installed"]["precision"]
    assert actual == [28.125, 43.375, 43.5]
    assert results["linear_interpolation"]["precision"] == actual
    assert set(results["last_constant"]["precision"]).isdisjoint(actual)
    assert results["installed"]["standard"] == [44]
    probe = installation.measure(law, "ring-lab", (1, 0, 0, 0, 1, 0, 0, 1),
                                 (1, 0, 0, 0, 3, 1, 0, 0))
    predicted = 1 + 4 / (attenuation + 3 * (2 * high - low))
    assert (predicted, probe) == (F(664, 157), F(2438, 579))
    return dict(negative_launches_for_pos_24=results, speed_3_linear=str(predicted),
                speed_3_measured=str(probe))


if __name__ == "__main__":
    trials = [play(seed) for seed in (1829, 1831, 1989, 1991)]
    print(json.dumps(dict(replayed=trials, catalogue=catalogue(), astra=worksheet_check()), indent=2))
