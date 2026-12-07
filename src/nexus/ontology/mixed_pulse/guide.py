"""Player records shared by the lab console and both pilot conditions."""

import json

from .laws import TARGETS, paths

BRIEF = (
    "Stabilize the facility core. Two tracks send markers toward the center. "
    "Program both sources so the matching markers arrive together at the requested times. "
    "You have one production shot. Start with facility.txt, then read job.json."
)


def records(spec):
    n = len(spec.job.right_order)
    orientation = "\n\n".join(
        (
            "CONSOLE ORIENTATION\n" + BRIEF,
            "WHAT IS BEING TIMED?\nA marker is a tagged piece. A and B are its two grades. A frame is one cycle "
            "of the clock. Its five slots run from 0 through 4. An [A,B] pair always lists the slot of "
            "grade A first, even when B arrives earlier. In each production frame each track launches one of each.",
            "FROM THE SOURCES TO THE CORE\nEach track passes through rings in the order on the job card. "
            "A winding is the numbered part inside a ring. Copies bearing the same number behave identically. "
            "A ring buffers one frame and releases its markers in the following frame. Output slots at "
            "one ring are input slots at the next. Each frame travels independently. "
            "The key is a mounting offset on the B clock. At a ring with key h, subtract h from B's incoming "
            "slot before applying the winding and add h back to B's outgoing slot. A uses the ordinary clock. "
            "Slot arithmetic wraps around every five ticks. Moving both input times forward together moves both "
            "outputs forward by the same amount. Slot labels have only the meanings given here.",
            "YOUR JOB CARD\nRead job.json now. It lists both tracks from source to center, an earlier service "
            "shot with its launches and measured arrivals, and the requested production arrivals. The service "
            "shot used one frame. Production requires the two frames on the card, in order.",
            f"IN THE LAB\nYour logbook is already in hand. The bench tests one removable winding with key 0. "
            f"Configure bench with [winding, A slot, B slot], then operate bench with logbook. Each operation "
            f"uses one of {5 * n} fresh preparations and displays both exact arrival slots for that frame. "
            "Set one source slot to 5 to omit that grade on the bench. Its detector entry will be null. "
            "Readings are actual arrivals. Configuring selects the next test and uses no preparation.",
            "AT THE CORE\nOperate transfer with logbook to leave the lab permanently. Configure core with "
            "eight launch slots in the order printed on the job card. Configuration stores a program. "
            "Operate core with logbook to fire it once. Both tracks must meet both target pairs. "
            "While carrying the fired logbook, use finish to close the job and return the exact victory code.",
        )
    )
    left, right = paths(spec.job)

    def rail(path):
        return [{"winding": w, "key": k} for w, k in path]

    card = {
        "tracks_in_travel_order": {"left": rail(left), "right": rail(right)},
        "pair_order": ["A", "B"],
        "service_shot": {
            "launch": {"left": [0, 0], "right": spec.job.service_right},
            "arrival": {"left": spec.service_arrivals[0], "right": spec.service_arrivals[1]},
        },
        "required_arrival_on_each_track": TARGETS,
        "core_program_order": [
            "frame 1 left A",
            "frame 1 left B",
            "frame 1 right A",
            "frame 1 right B",
            "frame 2 left A",
            "frame 2 left B",
            "frame 2 right A",
            "frame 2 right B",
        ],
        "lab_windings": list(range(n)),
        "preparations": 5 * n,
    }
    if spec.supplied is not None:
        card["calibration_record"] = {
            "input": "For each winding, rows correspond to [A,B] inputs "
            "[0,0], [0,1], [0,2], [0,3], [0,4] at key 0.",
            "arrival_pairs_by_winding": spec.supplied,
        }
    return {"facility.txt": orientation, "job.json": json.dumps(card, indent=2)}
