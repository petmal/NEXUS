"""The same public job, operating instructions and controls for human and service play."""

from fractions import Fraction
import json

from nexus.models.actions import FIRING_CLOCK, OperateAction, action_contract
from nexus.presentation.devices import (
    Device,
    Example,
    Operation,
    Settings,
    configure_example,
    configuration,
)
from .installation import LABS, LIFETIME
from .physics import COILS, Job
from .schema import FAMILY

BRIEF = (
    "Stabilize the core. Choose when to fire two charged markers so each reaches its matching "
    "orbiting packet at the end of the track. One live run releases both markers. Read facility.txt for the procedure. In the terminal, type 'evidence facility.txt'."
)

FACILITY = """YOUR JOB
A marker is one moving charge. A packet is a group of charges of the same sign. Two packets orbit the core half a turn apart. Fire a positive marker into the positive packet, then a negative marker into the negative packet. Both must be captured in one run.

WHERE THEY MEET
Both markers follow the same straight track to the orbit. Each packet has an inlet, a short opening that can receive a marker as the packet passes the track end. The positive marker must arrive during the positive inlet's first return. Capturing it changes the orbital speed immediately. The negative marker may arrive on the first negative inlet passage after positive capture or on any subsequent passage.

YOUR CONSOLE
You already carry the logbook. All three labs and the core are operated remotely from this console. A tick measures simulated travel time. A turn counts a player action. Reading, calculating or waiting at the console cannot advance the core clock. Tick zero begins when you fire the live run.

1. Read job.json for the fixed track, launch speeds and orbit. Spin is the orbit apparatus setting. Counts give the number of charges in each packet. Read timing.txt for distances and pickup boundaries. Read calibration.txt to see which laws are on file.
2. Use the labs as needed. A coil is a ring mounted in a track slot. The ring lab measures travel along a track, the orbit lab times a steady orbit, and the capture lab measures the speed gained at capture. Each installation has fixed laws. The same laws apply in the core. controls.txt gives settings, units and command syntax.
3. When ready, use 'operate transfer logbook'. This closes all three labs permanently. Your record of their readings stays in the logbook.
4. Set both whole-tick emission times with 'configure firing-clock POS NEG'. You may revise them. 'operate firing-clock logbook' fires both markers once. Keep the logbook and use 'finish' to claim the victory receipt if they both hit.

You have 24 actions. Each configure, operate or finish costs one. In terminal play, 'evidence job.json', 'help ring-lab', 'log' and 'calc 7/3' are free."""

TIMING = """TRACK AND CLOCK
Speed is distance travelled per tick. The source is at position 0. Four coil slots and the track end divide the track into five equal segments. Slots are numbered 1 to 4 in travel order. job.json lists the occupied slots and segment length. Each coil acts at a point. A marker coasts at constant speed between coils. A segment takes its length divided by that speed. A core run starts with all coils fresh. Each coil has its own state. Markers can be in flight together and pass each other between coils. Each coil acts in arrival order, positive first on an exact tie.

POS and NEG are absolute emission times on the same clock. POS is a nonnegative integer. NEG must be 1 through 32 ticks after POS, inclusive. This is how long the source can hold the second marker after releasing the first. A marker already in flight can arrive after that time. Its arrival time equals its own emission time plus its track travel time.

ORBIT AND INLETS
The circumference (distance around one turn) is eight times the listed diameter. The period is the time for one full turn. For an undisturbed pair, the steady orbital speed is circumference divided by period. At tick zero the leading edge of the positive inlet is at the end of the track. Its first return begins one starting period later. Each inlet is 3/2 distance units long along the orbit. An arrival exactly at the leading edge counts. One exactly at the trailing edge misses.

At positive capture, add one to the positive packet's charge count. The core immediately sets the speed of BOTH packets to the steady orbital speed for the new counts plus the speed increment from capture. The increment depends on the marker's speed when it reaches the packet. The diameter, spin, positions and half-turn spacing stay fixed through this speed change. The pair then coasts at its new speed.

To locate the negative inlet, measure how far the positive inlet has already passed the track end when the positive marker arrives. Call this distance x. The leading edge of the negative inlet then has half a circumference minus x left to travel to the track end. It travels another full circumference between successive openings. At any constant speed u, an inlet stays open for (3/2)/u ticks. The negative marker must arrive after positive capture. The second hit completes the job."""

HIDDEN = (
    "This installation has no calibration sheet. You can measure track travel times, "
    "steady orbital periods and capture times in the three labs. timing.txt gives the "
    "rules for applying those measurements together in the core."
)


def calibration(law):
    if law is None:
        return HIDDEN
    c, s = COILS[law.exchange]
    return f"""INSTALLED LAWS
Ring track
A coil carries a signed current J, initially zero on a fresh track. A marker enters with speed v and charge q (+1 or -1). Let c={c}, s={s} and b={law.retention}. Using the entry values in both lines, compute
  exit speed = c*v - s*q*J
  new J = (s*q*v + c*J)*8/(8+b*v)
Only the crossed coil changes. Travel time uses the speed in each segment. A nonpositive exit speed diverts the marker before the detector.

Steady orbit
Let p and n be the positive and negative packet counts (both positive integers), d the diameter and a the spin setting. With x={law.orbit}, the period is
  P = 12*d*d / (a*(p*n + x*(p-1)*(n-1)))
The steady orbital speed is the circumference divided by P.

Capture
Let v be the marker's impact speed. The speed increment is {"v" if law.capture == 0 else "v/(1+v)"}. On the straight capture bench, add the increment to the selected packet speed. In the core, add it to the steady speed for the new packet counts as described in timing.txt."""


def card(job):
    return {
        "occupied_slots_from_source": job.mount,
        "segment_length": job.length,
        "positive_launch_speed": job.positive,
        "negative_launch_speed": job.negative,
        "diameter": job.diameter,
        "spin": job.spin,
        "initial_positive_count": 1,
        "initial_negative_count": job.count,
        "starting_period_ticks": str(job.period),
    }


def job_from_card(data):
    return Job(
        tuple(data["occupied_slots_from_source"]),
        data["segment_length"],
        data["positive_launch_speed"],
        data["negative_launch_speed"],
        data["diameter"],
        data["spin"],
        data["initial_negative_count"],
    )


# Each row gives the accepted numerical range and the meaning printed by both help surfaces.
SLOTS = tuple(
    (f"slot{i}", 0, 1, f"Slot {i} from the source. 0 empty, 1 coil.") for i in range(1, 5)
)
PARAMS = {
    "ring-lab": (
        *SLOTS,
        ("speed", 1, 3, "Launch speed in distance units per tick."),
        ("sign", 0, 1, "0 negative, 1 positive."),
        ("extra", 0, 2, "Extra distance beyond the usual track end to the detector."),
        ("follow", 0, 1, "0 starts fresh, 1 uses the preceding fresh shot's coils."),
    ),
    "orbit-lab": (
        ("positive", 1, 3, "Number of positive charges."),
        ("negative", 1, 3, "Number of negative charges (enter a positive count)."),
        ("diameter", 1, 4, "Diameter of the orbit in distance units."),
        ("spin", 1, 2, "Spin setting printed on the apparatus."),
    ),
    "capture-lab": (
        ("numerator", 1, 3, "Top of the marker speed fraction."),
        ("denominator", 1, 2, "Bottom of the fraction. Speeds allowed: 1/2, 1, 2, 3."),
        ("packet_speed", 1, 3, "Packet speed before capture in distance units per tick."),
        ("distance", 1, 4, "Distance from capture point to detector."),
    ),
    FIRING_CLOCK: (
        ("POS", 0, None, "Tick when the positive marker leaves the source."),
        ("NEG", 1, None, "Tick when the negative marker leaves, 1 to 32 ticks after POS."),
    ),
}
DESCRIPTIONS = {
    "ring-lab": "Time a single marker from launch to detection. The four slots divide the lab track "
    "into five unit segments. Fresh clears all coils. A follower uses the same occupied slots after "
    "the fresh marker has arrived. Configuring a bench does not run a shot or clear coils. You may change speed, sign and detector distance. After one "
    "follower the bench clears. Using another lab preserves the prepared track. A diverted marker "
    "gives no detector time (null).",
    "orbit-lab": "Time one full turn of an undisturbed pair of packets. Each run starts with the chosen counts.",
    "capture-lab": "At time zero a positive marker catches a moving positive packet on a straight "
    "track. The detector times the packet from capture to the end of the chosen distance. Its speed "
    "over that distance is constant. The bench isolates the same capture increment used in the core.",
    "transfer": "Switch the console from the labs to the core. The switch is permanent.",
    FIRING_CLOCK: "Store the two absolute emission times. The track and coil positions on the core job card are fixed.",
}
EXAMPLES = {
    "ring-lab": (0, 0, 0, 0, 1, 1, 0, 0),
    "orbit-lab": (1, 1, 2, 1),
    "capture-lab": (1, 1, 1, 1),
    FIRING_CLOCK: (0, 1),
}


def validate(machine, values):
    params = PARAMS.get(machine, ())
    if (
        not params
        or len(values) != len(params)
        or any(
            num < low or (high is not None and num > high)
            for num, (_, low, high, _) in zip(values, params)
        )
    ):
        raise ValueError(f"invalid settings for {machine}. See controls.txt or help {machine}.")
    if machine == "capture-lab" and Fraction(*values[:2]) not in (Fraction(1, 2), 1, 2, 3):
        raise ValueError("capture-lab accepts marker speeds 1/2, 1, 2 or 3")
    if machine == FIRING_CLOCK and not 1 <= values[1] - values[0] <= LIFETIME:
        raise ValueError("NEG must be 1 through 32 ticks after POS")


def devices():
    result = {}
    for name, description in DESCRIPTIONS.items():
        bench = name in LABS
        phase = "while the labs are open" if bench or name == "transfer" else "after transfer"
        targets = f"Operate {name} with the carried logbook {phase}."
        effect, returned = {
            "transfer": (
                "Permanently close the labs and enable the firing clock.",
                "Core control enabled.",
            ),
            FIRING_CLOCK: (
                "Fire once at the stored times.",
                "Arrival times, capture outcomes and the negative passage if caught.",
            ),
        }.get(
            name,
            (
                "Run one experiment with the stored settings.",
                "Elapsed ticks in the logbook as an exact fraction or integer.",
            ),
        )
        actions = {"operate": Operation(effect=effect, returns=returned)}
        params = PARAMS.get(name)
        if params:
            ranges = [
                {"type": "integer", "minimum": lo, **({"maximum": hi} if hi is not None else {})}
                for _, lo, hi, _ in params
            ]
            fields = {k: label for k, _, _, label in params}
            settings = Settings(
                description="Enter all values in the order shown.",
                order=tuple(fields),
                parameters=fields,
                schema={
                    "type": "array",
                    "minItems": len(params),
                    "maxItems": len(params),
                    "prefixItems": ranges,
                },
            )
            actions["configure"] = configuration(
                "Stores the settings without running the instrument."
            )
            example = configure_example(name, EXAMPLES[name], "Only stores these settings.")
            example = (example[0].model_copy(update={"requires": f"Use {name} {phase}."}),)
        else:
            settings = None
            example = (
                Example(
                    requires="The labs are open and you carry the logbook.",
                    action=OperateAction(machine=name, artifact="logbook"),
                    effect=effect,
                ),
            )
        result[name] = Device(
            description=description,
            targets=targets,
            settings=settings,
            actions=actions,
            examples=example,
        ).model_dump(mode="json", by_alias=True)
    return result


def control_text():
    sections = [
        "USING THE CONSOLE\nIn terminal play, 'configure NAME values...' stores a setting. "
        "'operate NAME logbook' runs the named device. In the service, send a configure action "
        "with machine and settings (an integer array), or an operate action with machine and "
        "artifact set to logbook. The firing clock stays idle until operated."
    ]
    for name, description in DESCRIPTIONS.items():
        lines = [name.upper(), description]
        if name in PARAMS:
            lines.append("configure " + name + " " + " ".join(p[0] for p in PARAMS[name]))
            lines.extend(
                f"  {key} ({lo}..{hi})  {meaning}"
                if hi is not None
                else f"  {key} ({lo} or later)  {meaning}"
                for key, lo, hi, meaning in PARAMS[name]
            )
        lines.append(f"operate {name} logbook")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def records(spec):
    return {
        "facility.txt": FACILITY,
        "job.json": json.dumps(card(spec.job), indent=2),
        "timing.txt": TIMING,
        "controls.txt": control_text(),
        "calibration.txt": calibration(spec.disclosed),
    }


def public_contract(spec):
    contract = action_contract(scientific=True, firing_clock=True)
    refs = {r["type"]: r for r in contract["reference"] if r["type"] not in ("move", "probe")}
    for op in ("take", "drop"):
        refs[op]["example"]["artifact"] = "logbook"
    refs["configure"].update(
        description="Store the listed settings while the instrument is available.",
        example={"type": "configure", "machine": "orbit-lab", "settings": [1, 1, 2, 1]},
    )
    refs["operate"].update(
        description="Use the named device with the carried logbook. See controls.txt.",
        example={"type": "operate", "machine": "orbit-lab", "artifact": "logbook"},
    )
    refs["wait"]["description"] = (
        "Spends one action on the console. The simulated clock starts only when you fire."
    )
    refs["finish"]["description"] = (
        "Claim a receipt for two successful captures while carrying the fired logbook."
    )
    return {
        **contract,
        "reference": tuple(refs.values()),
        "ontology": {
            "family": FAMILY,
            "mission": BRIEF,
            "calculator": "exact fractions",
            "devices": devices(),
        },
    }
