"""Original player records for validation and replay of the first ring pilot."""

import json

from .laws import CASSETTES, GATES, PORTS

BRIEF = (
    "Time the marker launches so every marker reaches its detector during its assigned "
    "one-tick window. The facility allows one core firing. Read facility.txt, then job.json."
)


def records(spec):
    job = spec.job
    guide = "\n\n".join(
        (
            BRIEF,
            "THE JOB\nA service is one run of the core. Each service sends a positive marker first, "
            "then a negative marker. Each marker crosses two labelled ring ports and reaches a detector. "
            "Set one integer launch tick per marker. All services must succeed in the same firing.",
            "RINGS AND STORES\nThe ports are A, B, C and D. Two ports share each of two stores. "
            "A store holds a signed quantity called current, J. Two ports sharing a store read and "
            "write the same J. Only the store used at a crossing changes. Current persists between "
            "crossings without time decay. Both stores start at zero for each fresh cassette or service.",
            "A CROSSING\nUse the entry speed v, charge q (+1 or -1), and current J immediately before "
            "the crossing. The new speed is (12*v - 5*q*J)/13. The induced current is "
            "(5*q*v + 12*J)/13. The store retains rho(v) times that induced current. At every "
            "positive entry speed in both rooms, rho(v) = 8/(8+a+b*v). The installation fixes "
            "a (an integer from 0 to 6), b (0 to 2), and the port pairing. The job card includes "
            "a calibration record when the installation has a current certificate.",
            "LAB CONTROLS\nYour logbook is already in hand. A cassette sends one or two markers, "
            "in order. Each marker enters at its selected rack speed, crosses exactly one port, and "
            "is caught. Configure bench with [port,speed,polarity] for each marker in order. Ports "
            "A/B/C/D use buttons 0/1/2/3. Use the actual rack speed and polarity button 1 for positive "
            "or 0 for negative. For two markers submit six integers. Operate bench with logbook to "
            f"spend one of {CASSETTES} cassettes and read each exact exit speed. Configuring alone takes "
            "one action and uses no cassette.",
            "CORE TRACKS\nThe two routes and distances for each service are printed in travel order. "
            "A marker crosses its first ring at launch, travels distance 1 at the new speed, crosses "
            "its second ring at that entry speed, then travels distance 2 at its final speed. Each "
            "leg takes distance/speed ticks. Both markers share stores. Rings act in crossing-time order, "
            "positive first on a tie. The positive detector window closes before the negative launch slot opens. "
            "Gate intervals include the "
            "opening tick and exclude the closing tick. The detector uses exact times.",
            "FIRING\nOperate transfer with logbook to close the lab permanently. Then configure core "
            "once per service with eight integers: service number, three decimal digits of the positive "
            "launch tick, four decimal digits of the negative launch tick. Include leading zeroes. "
            "For example, service 1 with clock displays 012 and 0401 is entered as [1,0,1,2,0,4,0,1]. "
            "You may edit clocks before firing. Operate core with logbook to fire all services together "
            "and read the arrivals. While carrying the fired logbook, call finish and return the victory receipt.",
            "ARITHMETIC DESK\nThe calculator evaluates exact fractions using integers, +, -, *, /, "
            "parentheses and floor(x). Within a calculation you can name intermediate values, e.g. "
            "x=3/7; y=2*x; floor(8+y). Names last for that call. In interactive play enter calc followed "
            "by the expression. In MindTrial use the calculator tool. Calculations use no world actions.",
        )
    )
    card = {
        "lab_speeds": job.lab_speeds,
        "services": [
            {
                "number": i,
                "positive_route": s.routes[0],
                "negative_route": s.routes[1],
                "distances_after_crossings": s.distances,
            }
            for i, s in enumerate(job.services, 1)
        ],
        "launch_speeds_positive_negative": [5, 7],
        "launch_slots_inclusive": [[0, 400], [401, 1200]],
        "detector_windows_positive_negative": [[t, t + 1] for t in GATES],
        "calibration_record": None,
    }
    if law := spec.supplied:
        card["calibration_record"] = {
            "a": law.a,
            "b": law.b,
            "shared_ports": [
                "".join(p for p, s in zip(PORTS, law.stores, strict=True) if s == n) for n in (0, 1)
            ],
        }
    return {"facility.txt": guide, "job.json": json.dumps(card, indent=2)}
