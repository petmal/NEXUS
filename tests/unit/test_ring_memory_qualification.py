"""Independent physics, public calibration and small belief-search checks."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
import json
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[2]
Q = runpy.run_path(str(ROOT / "scripts/qualify_ring_memory.py"))


def direct(mounts, route, speeds, ring, attenuation=(0, 0)):
    """Rotor plus passive energy ledger, in physical units, one crossing at a time."""
    c, s = (F(k, ring[-1]) for k in ring[:2])
    banks = dict.fromkeys(range(5), F(0))
    deposited = F(0)
    legs = []
    a, b = attenuation
    for u, q, path in zip(speeds, (1, -1), (route[:2], route[2:]), strict=True):
        for port in path:
            key = mounts[port]
            old = banks[abs(key)]
            sign = 1 if key >= 0 else -1
            out = c * u - s * q * sign * old
            induced = s * q * sign * u + c * old
            current = 8 * induced / (8 + a + b * u) if key else F(0)
            deposited += (induced**2 - current**2) / 2
            assert deposited >= 0
            assert u * u + old * old == out * out + induced * induced
            banks[abs(key)] = current
            legs.append(out)
            u = out
    assert (
        sum(v * v for v in speeds)
        == legs[1] ** 2 + legs[3] ** 2 + sum(x * x for x in banks.values()) + 2 * deposited
    )
    return legs


def test_scaled_transfer_map_matches_energy_ledger_and_original_hand_example():
    for family in ("global", "local", "one-bank", "two-bank", "three-bank"):
        for mounts in Q["laws"](family):
            for route in ((0, 1, 0, 1), (2, 0, 3, 1), (2, 3, 3, 0)):
                for ring in (Q["ORIGINAL"], Q["GENTLE"]):
                    coeff = Q["coefficients"](mounts, route, ring)
                    actual = [F(5 * x + 7 * y, ring[2] ** 4) for x, y in coeff]
                    assert actual == direct(mounts, route, (5, 7), ring)
    ledger = [0, 5, 0, 0, 0]
    assert Q["cross"](1, 0, 20, ledger, (4, 3, 5)) == 20 and ledger[1] == 5
    assert Q["literal_arrivals"]((1, 1), 145, (58, 152), True) == (310, 320)
    assert Q["literal_arrivals"]((1, 1), 10, (58, 152), False) == (310, 320)
    # At delay 1 the negative reaches ring 2 first.
    assert Q["literal_arrivals"]((1, 1), 1, (58, 152), True)[1] == 51 + F(152, F(4, 5) * F(29, 25))
    cases = Q["literal"]()["cases"]
    assert cases["5,7/58,152"]["shared_targets"] == 0
    assert [
        cases[f"5,7/{x},{y}"]["one_tick_gate"]["shared_targets"] for x, y in Q["GEOMETRIES"]
    ] == [159, 158, 144]
    for live, delay in ((False, 19), (True, 35)):
        times = Q["literal_arrivals"]((5, 7), delay, (58, 152), live)
        assert tuple(t // 1 for t in times) == (62, 63)


def test_public_reconstruction_and_gate_boundaries():
    c, s = F(12, 13), F(5, 13)
    for mounts, a, b in Q["laws"]("wiring-and-retention"):

        def paired_read(p, r, u):
            old = s * u * F(8, 8 + a + b * u) if mounts[p] == mounts[r] else 0
            return c + s * old

        # Two distinct marker speeds on the same port recover the retention law.
        rates = [(s * s * u / (paired_read(0, 0, u) - c) - 1) * 8 for u in (1, 3)]
        slope = (rates[1] - rates[0]) / 2
        offset = rates[0] - slope
        # At most two cross-port pairings suffice since the ports form two pairs.
        matched = next((p for p in (1, 2) if paired_read(0, p, 1) != c), 3)
        recovered = tuple(1 if p in (0, matched) else 2 for p in range(4))
        assert (offset, slope) == (a, b)
        for route in ((0, 1, 2, 3), (3, 1, 3, 1), (3, 0, 1, 0)):
            legs = direct(recovered, route, (5, 7), (12, 5, 13), (offset, slope))
            flight = tuple(58 / v + 152 / w for v, w in zip(legs[::2], legs[1::2], strict=True))
            ids = Q["relabel"]((tuple(mounts[p] for p in route),))[0]
            assert Q["retained_flights"](ids, a, b, (5, 7), (58, 152)) == flight
            for time, target, travel in zip(
                Q["release_times"](flight), (400, 1200), flight, strict=True
            ):
                assert target <= time + travel < target + 1
                assert time - 1 + travel < target and time + 1 + travel >= target + 1
    assert Q["release_times"]((F(3), F(7, 2))) == (397, 1197)


def test_blind_and_capped_oracle_independently_and_symmetry_weights():
    fam = "two-bank"
    mounts = Q["laws"](fam)
    tests = [[Q["gram"](w, i, j) for w in mounts] for i, j in Q["PAIRS"]]
    route = (0, 1, 2, 3)
    answers = []
    for w in mounts:
        legs = direct(w, route, (5, 7), Q["GENTLE"])
        answers.append(
            tuple(
                target - (11 / v + 17 / u) // 1
                for target, v, u in zip((400, 1200), legs[::2], legs[1::2], strict=True)
            )
        )

    @cache
    def best(group, cap):
        lucky = max(Counter(answers[i] for i in group).values())
        if cap == 0 or lucky == len(group):
            return lucky
        scores = [lucky]
        for obs in tests:
            parts = [tuple(i for i in group if obs[i] == lab) for lab in (-1, 0, 1)]
            if max(map(len, parts)) < len(group):
                scores.append(sum(best(p, cap - 1) for p in parts if p))
        return max(scores)

    card = Q["evaluate"](fam, Q["GENTLE"], route, (11, 17), (5, 7), 1)
    root, fixed, _ = Q["Census"](fam).bench(None).decision(card.targets)
    assert root.caps == tuple(best(tuple(range(36)), d) for d in range(7))
    assert len(root.stops) - 1 == 5 and fixed == 6
    raw = Q["Census"]("global")
    for r in Q["CARDS"]:
        raw.add([Q["evaluate"]("global", Q["ORIGINAL"], r, (11, 17), (5, 7), 1)], 1)
    assert raw.report() == Q["population"]("global", Q["ORIGINAL"], (5, 7), ((11, 17),))


def test_recorded_population_and_evidence_denominators():
    report = json.loads((ROOT / "docs/research/ring-memory-census.json").read_bytes())
    assert report["literal"] == Q["literal"]()
    for row in report["rows"].values():
        assert row["public_draws"] == sum(
            row.get(k, 0) for k in ("public_infeasible", "public_qualified", "public_lab_ambiguous")
        )
        p, w = row["public_qualified"], row["worlds_qualified"]
        assert p * row["laws"] == w == sum(row["world_realized"].values())
        assert w == sum(row["world_shortest_certificate"].values())
        assert p == sum(row["public_minimax"].values())
        assert row["structures"] == sum(row["structures_by_minimax"].values())
        assert row["world_best_guess_with_cap"]["6"] == w
    r = report["rows"]["gentle/two-jobs-varied"]
    assert r["public_draws"] == 432 * 431 // 2 and r["structures"] == 116
    assert report["rows"]["gentle/one-long-of-two"]["oracle_any_scaled_replay_wins"] == 0
    assert (
        len(list(product(range(1, 5), range(5, 9)))) * 144**2
        == report["rows"]["retention/corridors-full"]["public_draws"]
    )


def test_balanced_recipes_cover_every_structure_and_high_only_laws_are_indistinguishable():
    data = json.loads((ROOT / "docs/research/ring-memory-census.json").read_bytes())
    census = Q["Census"]("wiring-and-retention")
    for entry in data["balanced_recipes"]:
        rack = tuple(entry["lab_speeds"])
        cards = []
        for route, length in zip(entry["routes"], entry["length_multipliers"], strict=True):
            indices = tuple("ABCD".index(p) for p in route)
            cards.append(
                Q["speed_card"]("wiring-and-retention", indices, (29 * length, 76 * length), (5, 7))
            )
        census.add(cards, 1, rack)
    assert len(census.seen) == len(data["balanced_recipes"]) == 133
    assert census.totals["public_qualified"] == 133
    assert data["high_only_rival"]["public_setups_with_indistinguishable_conflict"] == 133
    for v in (1, 2, 3):
        for a, b in Q["RETENTION"]:
            assert F(8, 8 + a + b * v) == F(8, 8 + a + b * v + max(0, v - 3))
    assert data["balanced_rounding_correct"]["4"] == 133 * 63
