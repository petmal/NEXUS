"""Player briefing and job card for the ring lab and core."""

import json

from .laws import CASSETTES, GATES, PORTS

BRIEF = (
    "Stabilize the core in one firing. Choose when to launch each particle so it reaches "
    "its detector within the assigned time window. Read facility.txt for the controls "
    "and job.json for the routes and times."
)


def records(spec):
    job = spec.job
    schedules = (
        "one injection schedule"
        if len(job.services) == 1
        else "two independent injection schedules"
    )
    guide = "\n\n".join(
        (
            "YOUR JOB\nStabilize the core in one firing. An injection schedule sets launch times for "
            "two particles, called markers. One is positive and one is negative. Your job card "
            f"(job.json) calls for {schedules}. Choose whole clock ticks for the launches so each "
            "marker reaches its detector while its window is open.",
            "Four rings, A through D, are wired in pairs. A marker crossing a ring induces a current "
            "in that pair. At the next crossing through either ring, the current affects the marker's "
            "speed. The lab and core use the same wiring and law. In job.json, calibration_record gives "
            "the ring pairs and law settings when known. If it is null, use the lab to take measurements. "
            "Read ring-law.txt for the equations and travel times.",
            f"LAB\nYou carry a logbook and have {CASSETTES} cassettes. One cassette runs one experiment.\n"
            "After configure bench, enter the ring number (A=0, B=1, C=2, D=3), a speed from lab_speeds "
            "on the job card, and a charge setting (1 for positive, 0 for negative). For two markers, enter "
            "both triples in order. Each crosses one ring.\n"
            "operate bench logbook spends the cassette and reports each exit speed in order.",
            "CORE\noperate transfer logbook closes the lab permanently.\n"
            "configure core takes the schedule number, three digits for the positive launch tick, then four "
            "for the negative tick. For example, configure core 1 0 1 2 0 4 0 1 sets schedule 1 to ticks "
            "12 and 401. You can edit each schedule until firing.\n"
            "operate core logbook fires every schedule in one shot. Keep the logbook in hand and use "
            "finish to claim the receipt if every arrival met its window.",
        )
    )
    law_sheet = "\n\n".join(
        (
            "RING CURRENT\nBoth ring pairs start at zero current for each lab cassette and each core "
            "injection schedule. Between crossings the currents hold steady. Only the crossed pair changes.",
            "At a crossing, v is the entry speed, q is the charge (+1 or -1), and J is the pair's "
            "signed current before the crossing. The fixed law settings are integers a (0 to 6) and "
            "b (0 to 2). Both equations use the same entry speed and current.\n"
            "  Exit speed = (12*v - 5*q*J)/13\n"
            "  Current left in the pair = ((5*q*v + 12*J)/13) * (8/(8+a+b*v))\n"
            "The last factor is the fraction of induced current that remains in the pair. "
            "The law applies at every positive entry speed.",
            "TRAVEL TIME\nOn route AB, a marker crosses A at launch, travels the first listed distance "
            "to B, then the second to the detector. Each leg takes distance divided by the speed leaving "
            "its ring. Apply crossings in time order, positive first on a tie. Both ends of a launch "
            "range are allowed. Compare the exact arrival time with the window. Detector windows include "
            "the opening tick and exclude the closing tick.",
            "CALCULATIONS\nUse exact fractions. In the terminal, try calc x=3/7; 2*x. The calculator "
            "accepts integers, +, -, *, /, parentheses and floor(x), which rounds down. Names last one "
            "call. Use a calculator if your interface provides one, or calculate by hand. Neither costs a game action.",
        )
    )
    card = {
        "lab_speeds": job.lab_speeds,
        "injection_schedules": [
            {
                "number": number,
                "positive_route": schedule.routes[0],
                "negative_route": schedule.routes[1],
                "distances_after_crossings": schedule.distances,
            }
            for number, schedule in enumerate(job.services, 1)
        ],
        "markers": {
            name: {
                "launch_speed": speed,
                "launch_ticks_inclusive": slots,
                "detector_window": [gate, gate + 1],
            }
            for name, speed, slots, gate in (
                ("positive", 5, [0, 400], GATES[0]),
                ("negative", 7, [401, 1200], GATES[1]),
            )
        },
        "calibration_record": None,
    }
    if law := spec.supplied:
        card["calibration_record"] = {
            "a": law.a,
            "b": law.b,
            "ring_pairs": [
                "".join(r for r, pair in zip(PORTS, law.stores, strict=True) if pair == n)
                for n in (0, 1)
            ],
        }
    return {
        "facility.txt": guide,
        "job.json": json.dumps(card, indent=2),
        "ring-law.txt": law_sheet,
    }
