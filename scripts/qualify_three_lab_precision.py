"""Independently enumerate every admissible delay on briefing 8's finest grid.

Run with uv run python scripts/qualify_three_lab_precision.py. No provider calls.
The oracle reads layouts and law identifiers. It does not call the production
flight, capture, passage or interval solver to decide whether a schedule wins.
"""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import ceil, lcm
from typing import NamedTuple

from nexus.ontology.three_lab import installation, precision
from nexus.ontology.three_lab.schema import Extension


class Setup(NamedTuple):
    positive: F
    negative: F
    period: F
    circumference: int
    updated: F
    impact: F


def independent(job, bits):
    rotation, loss, interaction, saturates = bits
    c, s = ((F(12, 13), F(5, 13)), (F(4, 5), F(3, 5)))[rotation]
    v, u = F(job.positive), F(job.negative)
    tp = tn = F(0)
    for slot in range(1, 6):
        tp += job.length / v
        tn += job.length / u
        if slot in job.mount:
            # For gap one, positive arrives first or wins a tie. Delaying
            # negative cannot change the order or either exit speed.
            assert tp <= tn + 1
            u = c * u + s**2 * v / (1 + loss * v / 8)
            v *= c
    p, n, d = job.positive_count, job.count, job.diameter

    def frequency(q):
        if interaction == 2:
            return F(job.spin * q**2 * n**2, 2 * d**2 * (q**2 + 2 * q * n + n**2 + 2))
        return F(job.spin * (q * n + interaction * (q - 1) * (n - 1)), 12 * d * d)

    return Setup(tp, tn, 1 / frequency(p), 8 * d, 8 * d * frequency(p + 1), v), v / (1 + saturates * v)


def enumerate_delays(setup, gain):
    """Scan all whole POS and 497 legal sixteenth-tick delays via integer residues."""
    tp, tn, period, circumference, steady, _ = setup
    rate = steady + gain
    per_step = rate / 16
    # POS beyond the closing time cannot hit, even with zero flight time.
    for pos in range(ceil(period * (1 + F(3, 2 * circumference)))):
        x = (pos + tp) * circumference / period - circumference
        if not 0 <= x < F(3, 2):
            continue
        base = (tn - tp) * rate + x - circumference // 2
        scale = lcm(8, base.denominator, per_step.denominator)
        start, step = int(base * scale), int(per_step * scale)
        for i in range(16, 513):
            travelled = start + i * step
            if travelled < 0:
                continue
            lap, remainder = divmod(travelled, circumference * scale)
            if remainder < 3 * scale // 2:
                yield pos, 16 * pos + i, lap + 1, x, F(remainder, scale)


def predictions(setup, gain, divisions, width):
    """Schedules and minimum distance from an inlet edge for a fitted model."""
    return {
        (pos, *divmod(neg // (16 // divisions), divisions)): min(x, F(3, 2) - x, y, width - y)
        for pos, neg, _, x, y in enumerate_delays(setup, gain)
        if y < width and neg % (16 // divisions) == 0
    }


def verify_orbit_pair(reference, alternative):
    """Prove the observation partition and both clocks using the independent grid scan."""
    from nexus.ontology.three_lab import guide

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    job, left = reference
    other, right = alternative
    require(reference == installation.select(1447, multi_charge=True, show_period=False)
            and job == other and left.model_copy(update={"orbit": 2}) == right,
            "matched tracks or other responses changed")
    differences = set()
    for p, n, d, s in product(range(1, 4), range(1, 4), range(1, 5), (1, 2)):
        settings = p, n, d, s
        guide.validate("orbit-lab", settings, 10)
        times = [installation.measure(w, "orbit-lab", settings) for w in (left, right)]
        require(times == [F(12 * d**2, s * (2 * p * n - p - n + 1)),
                          F(2 * d**2 * (p**2 + 2 * p * n + n**2 + 2), s * p**2 * n**2)],
                "unexpected orbit reading")
        if times[0] != times[1]:
            differences.add(settings)
    separating = [(1, 2), (2, 1), (2, 2), (3, 3)]
    require(differences == {(*pair, d, s) for pair in separating for d in range(1, 5) for s in (1, 2)},
            "wrong distinguishing settings")

    counts, launches, periods = {}, {}, {}
    for name, track in (("primary", job), ("reserve", precision.transfer_job(job))):
        setups = [independent(track, law.values()) for law in (left, right)]
        periods[name] = [[str(t.period), str(t.circumference / t.updated)] for t, _ in setups]
        solutions = []
        for law, (setup, gain) in zip((left, right), setups, strict=True):
            exact = set(predictions(setup, gain, 8, F(3, 8)))
            require(exact and exact == precision.schedules(track, law, 8, F(3, 8)),
                    "matched interval solver disagrees with enumerated delays")
            solutions.append(exact)
        counts[name] = list(map(len, solutions))
        launches[name] = [sorted({s[0] for s in values}) for values in solutions]
        if name == "primary":
            # Same flights, gain and pre/post rates imply equal feedback even on a miss.
            require(setups[0] == setups[1] and solutions[0] == solutions[1], "different primary physics")
        else:
            require(set(launches[name][0]).isdisjoint(launches[name][1]), "shared reserve launch")
    require(counts == {"primary": [3, 3], "reserve": [8, 4]} and launches["reserve"] == [[22, 23], [20]],
            "matched solution sets changed")
    return {"distinguishing_charge_pairs": separating, "distinguishing_settings": len(differences),
            "steady_periods": periods, "winning_schedules": counts, "positive_launch_ticks": launches}


def qualify():
    assert __debug__, "run with assertions enabled"
    jobs = installation.catalogue(multi_charge=True, orbit=None)
    assert len(set(jobs)) == 127
    starts = defaultdict(set)
    excluded, diagnostic = [], []
    totals = defaultdict(int)
    reuse = Counter()
    cases = list(product((8, 16), (F(3, 8), F(3, 2))))
    rules = {(d, w): Extension(divisions=d, negative_width=str(w)) for d, w in cases}
    for seed, (job, bits) in enumerate(product(jobs, product((0, 1), repeat=4))):
        law = installation.installation(bits)
        assert installation.select(seed, multi_charge=True, show_period=False) == (job, law)
        setup, gain = independent(job, bits)
        actual = installation.path_for(job, law, 1)
        assert not actual.overtook
        assert (actual.positive_time, actual.negative_time, actual.impact) == (
            setup.positive,
            setup.negative,
            setup.impact,
        )
        residues = list(enumerate_delays(setup, gain))
        ordinary = {(p, n // 16) for p, n, *_ in residues if n % 16 == 0}
        assert ordinary and ordinary == installation.winners(job, law)
        starts[job].update(p for p, *_ in residues)
        for d, w in cases:
            expected = {
                (p, *divmod(n * d // 16, d)): lap
                for p, n, lap, _, y in residues
                if n * d % 16 == 0 and y < w
            }
            assert expected.keys() == precision.winners(job, law, rules[d, w]), (seed, d, w)
            totals[f"{d} divisions, width {w}"] += len(expected)
            if not expected:
                assert d == 8 and w == F(3, 8)
                excluded.append(seed)
            # Replay a witness at each end through the chronological event model.
            for timing in {min(expected), max(expected)} if expected else ():
                run = precision.fire(job, law, "precision", timing, rules[d, w])
                assert run.negative_passage == expected[timing]
        exact = precision.winners(job, law, rules[8, F(3, 8)])
        reused = {(p, n, 0) for p, n in ordinary}
        if exact:
            overlap = reused & exact
            reuse.update(
                playable=1,
                ordinary_pairs=len(reused),
                reusable_pairs=len(overlap),
                some_reuse=bool(overlap),
                all_reusable=overlap == reused,
            )
        if bits[-1] and 1 < setup.impact < 3:
            # Line through the measured gains at speeds one and three.
            line = (setup.impact + 3) / 8
            wide = predictions(setup, line, 1, F(3, 2))
            if {(p, n) for p, n, _ in wide} != ordinary:
                continue
            thin = predictions(setup, line, 8, F(3, 8))
            if thin and exact and exact.isdisjoint(thin) and exact.isdisjoint(reused):
                diagnostic.append(seed)
    assert excluded == [422, 1442]
    assert diagnostic == [241, 245, 515, 899, 1097, 1413, 1445, 1447, 1799, 1909, 1935, 1989]
    for job in jobs:
        other = precision.transfer_job(job)
        assert other in jobs and other.mount != job.mount
        assert starts[job].isdisjoint(starts[other])
        assert jobs.index(other) not in {s // 16 for s in excluded}
    identities = {
        precision.predictions(installation.installation(bits)) for bits in product((0, 1), repeat=4)
    }
    assert len(identities) == 16
    return {
        "installations": len(jobs) * 16,
        "winning_schedules": dict(totals),
        "ordinary_reuse_on_narrow_eighths": dict(reuse),
        "excluded_at_eighths_narrow_only": excluded,
        "transfer_layouts_checked": len(jobs),
        "distinct_reference_triples": len(identities),
        "capture_line_cases": diagnostic,
    }


def play_catalogue(excluded):
    """Exercise the full public session, including the independently graded reference times."""
    from nexus.engine import replay
    from nexus.generator import generate_episode
    from nexus.ontology.three_lab.qualification import decisions, public_policy
    from nexus.ontology.three_lab.schema import FAMILY
    from nexus.ontology.three_lab.series_audit import score_forecast
    from nexus.protocol.session import Session
    from nexus.verification.receipt import victory_receipt

    turns = Counter()
    for seed in range(2032):
        rules = {"divisions": 16 if seed in excluded else 8, "forecast": True}
        episode = generate_episode(
            seed,
            axis_version=2,
            science_family=FAMILY,
            discovery_level=2,
            theory_level=3,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"briefing_version": 8, "extension": rules},
        )
        session = Session(episode)
        result = public_policy(session)
        assert result.victory_code == victory_receipt(episode)
        assert result.current_turn <= episode.generation_metadata.guaranteed_policy_action_count
        assert session.state == replay(episode, session.trace)
        report = decisions(episode.public.investigation, session.trace)
        assert report["ordinary"] and report["precision_first"] and report["transfer"]
        assert all(s["evidence"]["classification"] == "guaranteed" for s in report["shots"])
        assert all(score_forecast(episode.investigation_truth.data(), report["forecast"]).values())
        turns[result.current_turn] += 1
    return dict(turns)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("qualification requires assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sessions", action="store_true", help="also play all 2,032 sealed installations"
    )
    args = parser.parse_args()
    report = qualify()
    if args.sessions:
        report["verified_sessions_by_turn_count"] = play_catalogue(
            report["excluded_at_eighths_narrow_only"]
        )
    print(json.dumps(report, indent=2))
