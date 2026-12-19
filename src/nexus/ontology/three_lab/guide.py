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
from . import briefing_v5 as current
from . import briefing_v7 as rooms
from .installation import LABS, LIFETIME
from .physics import COILS, TRACK_SEGMENTS, Job, MultiChargeJob, MultiChargeLayout
from .schema import FAMILY

BRIEF = (
    "Stabilize the core. Choose when to fire two charged markers so each reaches its matching "
    "orbiting packet at the end of the track. One live run releases both markers. Read facility.txt for the procedure. In the terminal, type 'evidence facility.txt'."
)

LEGACY_JOB_INTRO = """YOUR JOB
A marker is one moving charge. A packet is a group of charges of the same sign. Two packets orbit the core half a turn apart. Fire a positive marker into the positive packet, then a negative marker into the negative packet. Both must be captured in one run.

WHERE THEY MEET
Both markers follow the same straight track to the orbit. Each packet has an inlet, a short opening that can receive a marker as the packet passes the track end. The positive marker must arrive during the positive inlet's first return. Capturing it changes the orbital speed immediately. The negative marker may arrive on the first negative inlet passage after positive capture or on any subsequent passage."""

LAB_CONSOLE = """YOUR CONSOLE
You already carry the logbook. All three labs and the core are operated remotely from this console. A tick measures simulated travel time. A turn counts a player action. Reading, calculating or waiting at the console cannot advance the core clock. Tick zero begins when you fire the live run.

1. Read job.json for the fixed track, launch speeds and orbit. Spin is the orbit apparatus setting. Counts give the number of charges in each packet. Read timing.txt for distances and pickup boundaries. Read calibration.txt to see which laws are on file.
2. Use the labs as needed. A coil is a ring mounted in a track slot. The ring lab measures travel along a track, the orbit lab times a steady orbit, and the capture lab measures the speed gained at capture. Each installation has fixed laws. The same laws apply in the core. controls.txt gives settings, units and command syntax.
3. When ready, use 'operate transfer logbook'. This closes all three labs permanently. Your record of their readings stays in the logbook.
4. Set both whole-tick emission times with 'configure firing-clock POS NEG'. You may revise them. 'operate firing-clock logbook' fires both markers once. Keep the logbook and use 'finish' to claim the victory receipt if they both hit.

You have 24 actions. Each configure, operate or finish costs one. In terminal play, 'evidence job.json', 'help ring-lab', 'log' and 'calc 7/3' are free."""

TRACK_AND_CLOCK = """TRACK AND CLOCK
Speed is distance travelled per tick. The source is at position 0. Four coil slots and the track end divide the track into five equal segments. Slots are numbered 1 to 4 in travel order. job.json lists the occupied slots and segment length. Each coil acts at a point. A marker coasts at constant speed between coils. A segment takes its length divided by that speed. A core run starts with all coils fresh. Each coil has its own state. Markers can be in flight together and pass each other between coils. Each coil acts in arrival order, positive first on an exact tie.

POS and NEG are absolute emission times on the same clock. POS is a nonnegative integer. NEG must be 1 through 32 ticks after POS, inclusive. This is how long the source can hold the second marker after releasing the first. A marker already in flight can arrive after that time. Its arrival time equals its own emission time plus its track travel time."""

LEGACY_ORBIT = """ORBIT AND INLETS
The circumference (distance around one turn) is eight times the listed diameter. The period is the time for one full turn. For an undisturbed pair, the steady orbital speed is circumference divided by period. At tick zero the leading edge of the positive inlet is at the end of the track. Its first return begins one starting period later. Each inlet is 3/2 distance units long along the orbit. An arrival exactly at the leading edge counts. One exactly at the trailing edge misses.

At positive capture, add one to the positive packet's charge count. The core immediately sets the speed of BOTH packets to the steady orbital speed for the new counts plus the speed increment from capture. The increment depends on the marker's speed when it reaches the packet. The diameter, spin, positions and half-turn spacing stay fixed through this speed change. The pair then coasts at its new speed.

To locate the negative inlet, measure how far the positive inlet has already passed the track end when the positive marker arrives. Call this distance x. The leading edge of the negative inlet then has half a circumference minus x left to travel to the track end. It travels another full circumference between successive openings. At any constant speed u, an inlet stays open for (3/2)/u ticks. The negative marker must arrive after positive capture. The second hit completes the job."""

ORBIT = """START OF THE RUN
No marker has passed through a core coil or been captured before tick zero. Each core coil starts in the same state as a fresh lab coil. The two packets start in a steady orbit with the charge counts and measured period shown in job.json. The period is the time for one turn. The circumference is eight times the diameter.

INLETS AND CAPTURE
The packets travel in the same direction, half a turn apart. At tick zero the front edge of the positive inlet is at the track end. The positive marker must arrive during that inlet's first return. Each inlet is 3/2 distance units long along the orbit. An arrival at the front edge counts. An arrival at the back edge misses.

The positive capture adds one charge to the positive packet. At that instant both packets keep their positions. Their common speed immediately becomes the steady orbital speed for the new counts plus the speed gain from that capture, as on the capture bench. Spin and orbit diameter stay fixed. The pair coasts at its new speed. The negative marker must reach its inlet on any passage after positive capture."""

HIDDEN = (
    "This installation has no calibration sheet. You can measure track travel times, "
    "steady orbital periods and capture times in the three labs. timing.txt gives the "
    "rules for applying those measurements together in the core."
)

LAB_BRIEF = (
    "Prepare to stabilize the core. You can experiment in three labs. "
    "The core assignment opens after a one-way transfer. Read facility.txt to begin."
)

LAB_FACILITY = """YOUR ASSIGNMENT
You will be asked to stabilize the core. The work order and core configuration are sealed until you transfer. You may use the labs now to learn how this installation behaves. The same laws apply in the labs and in the core.

THE THREE LABS
A marker is a moving positive or negative charge. A packet is a group of charges of one sign. A coil is a ring you can install in a slot on a straight track. A tick is a unit of simulated time.
The ring lab times a marker from launch to detection on a track you assemble. The orbit lab measures one turn of a pair of packets. The capture lab measures travel over a known distance after a marker joins a packet. Read controls.txt for the settings and calibration.txt for any supplied theory.

YOUR LOGBOOK AND TRANSFER
You already carry the logbook. Configure an instrument with its settings, then operate it with the logbook to record a reading. You have 24 actions for both parts of the job. Each successful configure or operate spends one. Reading and using the calculator are free.
When ready, use 'operate transfer logbook'. This closes the labs permanently and opens the core work order. Your readings remain in the logbook. Read facility.txt again after transfer for your task. In the terminal, type 'evidence facility.txt'."""

UNKNOWN_LAWS = (
    "No response equations or calibration constants are on file. "
    "You can measure elapsed time in all three labs. The instruments report exact readings."
)

LEGACY_CORE_INTRO = """YOUR CORE TASK
Fire two markers along the fixed track. The positive marker must reach the positive packet's inlet on its first return. Its capture immediately changes the orbit. The negative marker must then reach the negative inlet on any passage. An inlet is the opening that can accept a marker as a packet passes the end of the track."""

CORE_CONSOLE = """The labs are closed. Your readings remain in the logbook. Read job.json for the installation and timing.txt for the starting positions, the motion after capture and the exact pickup boundaries. Read calibration.txt for any supplied lab theory.

Set both whole-tick emission times with 'configure firing-clock POS NEG'. POS is the positive marker's emission tick. NEG is the negative marker's emission tick on the same clock, 1 through 32 ticks after POS. You can revise the stored times. 'operate firing-clock logbook' fires both markers once. Keep the logbook and use 'finish' to claim clearance after both captures."""


CORE_LAYOUT = """Fire two markers, one positive and one negative. Each must reach a packet of the same sign in a single run. A marker is one moving charge. A packet is a group of charges.

THE TRACK
Both markers travel from the source to the same fixed track end. Four slots divide the track into five equal segments. Slot 1 is one segment from the source. Slot 4 is one segment from the track end. An occupied slot holds a coil. A marker coasts through an empty slot. The job card lists the occupied slots, the length of one segment (segment_length) and the full distance from source to track end (track_length).

THE ORBIT
The two packets travel in the same direction around the center of the core, half a turn apart on the same circular path. Each carries an inlet, an opening that can receive a marker as it passes the track end.

At tick zero the front edge of the positive inlet is at the track end. Its first return opens one full turn later, at starting_period_ticks. The positive marker must arrive during that opening. Its capture changes the speed of both packets immediately. The negative marker must then arrive while the negative inlet passes the track end. Any passage after positive capture counts."""


def response_sheet(theory, law):
    if theory == 3:
        return UNKNOWN_LAWS
    values = "The installation constants c, s, b, K, x and k are fixed and uncalibrated."
    if theory == 1:
        c, s = COILS[law.exchange]
        values = (
            f"Installed constants: c={c}, s={s}, b={Fraction(law.retention, 8)}, "
            f"K=12, x={law.orbit}, k={law.capture}."
        )
    return f"""LAB EQUATIONS
{values}

Ring lab. A marker enters a coil with speed v and charge q (+1 or -1). J is that coil's signed current on entry. A fresh coil has J=0. Use the same entry values in both equations:
  exit speed = c*v - s*q*J
  new current = (s*q*v + c*J)/(1+b*v)
Here c and s are positive, c*c + s*s = 1, and b is nonnegative. Speed stays constant between coils. A nonpositive exit speed diverts the marker.

Orbit lab. Let p count positive charges and n count negative charges. Both counts are positive integers. Let d be the diameter and a the spin setting. P measures ticks per full turn:
  P = K*d*d / (a*(p*n + x*(p-1)*(n-1)))
K is positive and x is nonnegative.

Capture lab. Let v be the incoming marker's speed and u the packet's speed before capture. The packet coasts after capture at:
  u + h(v), where h(v) = v/(1+k*v)
k is nonnegative. A distance divided by the speed over that distance gives the elapsed time."""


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


def card(job, *, briefing_version=2):
    data = {
        "occupied_slots_from_source": job.mount,
        "segment_length": job.length,
        "positive_launch_speed": job.positive,
        "negative_launch_speed": job.negative,
        "diameter": job.diameter,
        "spin": job.spin,
        "initial_positive_count": job.positive_count,
        "initial_negative_count": job.count,
    }
    if briefing_version < 6:
        data["starting_period_ticks"] = str(job.period)
    if briefing_version >= 3:
        data["track_length"] = TRACK_SEGMENTS * job.length
    return data


def job_from_card(data):
    track = (
        tuple(data["occupied_slots_from_source"]),
        data["segment_length"],
        data["positive_launch_speed"],
        data["negative_launch_speed"],
        data["diameter"],
        data["spin"],
        data["initial_negative_count"],
    )
    if data["initial_positive_count"] == 1:
        return Job(*track)
    if "starting_period_ticks" not in data:
        return MultiChargeLayout(*track, positive_count=data["initial_positive_count"])
    return MultiChargeJob(
        *track,
        positive_count=data["initial_positive_count"],
        starting_period_ticks=data["starting_period_ticks"],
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
CAPTURE_BENCH = (
    "At time zero a positive marker catches a moving positive packet on a straight "
    "track. The detector times the packet from capture to the end of the chosen distance. Its speed "
    "over that distance is constant."
)
DESCRIPTIONS = {
    "ring-lab": "Time a single marker from launch to detection. The four slots divide the lab track "
    "into five unit segments. Fresh clears all coils. A follower uses the same occupied slots after "
    "the fresh marker has arrived. Configuring a bench does not run a shot or clear coils. You may change speed, sign and detector distance. After one "
    "follower the bench clears. Using another lab preserves the prepared track. A diverted marker "
    "gives no detector time (null).",
    "orbit-lab": "Time one full turn of an undisturbed pair of packets. Each run starts with the chosen counts.",
    "capture-lab": CAPTURE_BENCH
    + " The bench isolates the same capture increment used in the core.",
    "transfer": "Switch the console from the labs to the core. The switch is permanent.",
    FIRING_CLOCK: "Store the two absolute emission times. The track and coil positions on the core job card are fixed.",
}
EXAMPLES = {
    "ring-lab": (0, 0, 0, 0, 1, 1, 0, 0),
    "orbit-lab": (1, 1, 2, 1),
    FIRING_CLOCK: (0, 1),
}


def parameters(machine, briefing_version):
    params = PARAMS.get(machine, ())
    if machine == "ring-lab" and briefing_version >= 5:
        return (
            *params[:5],
            ("sign", 0, 1, "0 selects a negative charge (-1), 1 a positive charge (+1)."),
            params[6],
            ("follow", 0, 1, "0 fresh, 1 follower on the prepared track."),
        )
    if machine == "capture-lab" and briefing_version >= 4:
        return (*params, ("packet_count", 1, 3, "Number of charges in the packet before capture."))
    return params


def validate(machine, values, briefing_version):
    params = parameters(machine, briefing_version)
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


def device_description(name, labs_only, briefing_version):
    if briefing_version >= 5:
        if name == "ring-lab":
            return current.RING
        if name == "capture-lab":
            return current.CAPTURE
        if name == FIRING_CLOCK:
            if briefing_version >= 7:
                return "Store two absolute launch ticks in the core. Operating fires the single live run."
            return "After transfer, store two absolute launch ticks. Operating fires the single live run."
        if name == "transfer":
            return "Close the labs permanently. Keep the logbook and read facility.txt again."
    if labs_only and name == "capture-lab":
        return CAPTURE_BENCH
    return DESCRIPTIONS[name]


def listed_devices(labs_only, briefing_version, phase):
    for name in DESCRIPTIONS:
        if briefing_version >= 7 and (name == "transfer" or (phase == "labs" and name == FIRING_CLOCK)):
            continue
        if labs_only and name == FIRING_CLOCK:
            continue
        yield name


def devices(labs_only, briefing_version, phase="labs"):
    result = {}
    for name in listed_devices(labs_only, briefing_version, phase):
        description = device_description(name, labs_only, briefing_version)
        if phase == "fired" or (phase == "core" and name != FIRING_CLOCK):
            continue
        bench = name in LABS
        availability = "while the labs are open" if bench or name == "transfer" else "after transfer"
        if briefing_version >= 7:
            availability = "in the lab" if bench else "in the core"
        targets = f"Operate {name} with the carried logbook {availability}."
        effect, returned = {
            "transfer": (
                "Permanently close the labs and open the core work order."
                if labs_only
                else "Permanently close the labs and enable the firing clock.",
                "Read facility.txt for your assignment." if labs_only else "Core control enabled.",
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
        if briefing_version >= 5 and name == "ring-lab":
            returned = "Exact elapsed ticks, or null if the marker was diverted."
        actions = {"operate": Operation(effect=effect, returns=returned)}
        params = parameters(name, briefing_version)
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
                    # The component bounds also admit 3/2, which the bench rejects.
                    **({"not": {"prefixItems": [{"const": 3}, {"const": 2}]}}
                       if name == "capture-lab" and briefing_version >= 6 else {}),
                },
            )
            actions["configure"] = configuration(
                "Stores the settings without running the instrument."
            )
            values = (
                tuple(lo for _, lo, _, _ in params) if name == "capture-lab" else EXAMPLES[name]
            )
            example = configure_example(name, values, "Only stores these settings.")
            example = (example[0].model_copy(update={"requires": f"Use {name} {availability}."}),)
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


def control_text(labs_only, briefing_version, phase="labs", *, benches_only=False):
    sections = [current.CONTROL_INTRO] if briefing_version >= 5 else [
        "USING THE CONSOLE\nIn terminal play, 'configure NAME values...' stores a setting. "
        "'operate NAME logbook' runs the named device. In the service, send a configure action "
        "with machine and settings (an integer array), or an operate action with machine and "
        "artifact set to logbook."
        + ("" if labs_only else " The firing clock stays idle until operated.")
    ]
    for name in listed_devices(labs_only, briefing_version, phase):
        if benches_only and name not in LABS:
            continue
        if phase != "labs" and name == "transfer":
            continue
        archived = phase == "fired" or (phase == "core" and name in LABS)
        description = device_description(name, labs_only, briefing_version)
        label = " (recorded settings)" if benches_only else " (closed)"
        lines = [name.upper() + (label if archived else ""), description]
        params = parameters(name, briefing_version)
        if params:
            prefix = "Recorded settings" if archived else "configure " + name
            lines.append(prefix + " " + " ".join(p[0] for p in params))
            lines.extend(
                f"  {key} ({lo}..{hi})  {meaning}"
                if hi is not None
                else f"  {key} ({lo} or later)  {meaning}"
                for key, lo, hi, meaning in params
            )
        if not archived:
            lines.append(f"operate {name} logbook")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def fired_text(spec):
    return current.RUN_COMPLETE if spec.briefing_version >= 6 else current.FIRED


def records(spec):
    if spec.extension:
        from . import briefing_v8
        return briefing_v8.records(spec)
    sheet = (
        calibration(spec.disclosed)
        if spec.briefing_version == 1
        else response_sheet(spec.theory, spec.disclosed)
    )
    if spec.briefing_version >= 5:
        sealed = spec.job is None
        phase = spec.console_phase
        files = {
            "controls.txt": control_text(sealed, spec.briefing_version, phase),
            "calibration.txt": sheet,
        }
        if not sealed:
            files["job.json"] = json.dumps(card(spec.job, briefing_version=spec.briefing_version), indent=2)
            files["timing.txt"] = rooms.TIMING if spec.briefing_version >= 7 else current.TIMING
            if spec.discovery == 2 and spec.briefing_version == 5:
                files["controls.txt"] += "\n\n" + current.LOGBOOK_KEYS
        if spec.briefing_version >= 7:
            files["facility.txt"] = rooms.facility(sealed, phase)
            return files
        if sealed:
            parts = (current.ASSIGNMENT, current.SEALED_GLOSSARY, current.LABS)
        elif phase == "fired":
            parts = (fired_text(spec),)
        else:
            intro = "YOUR JOB" if phase == "labs" else "YOUR CORE TASK"
            console = current.LABS if phase == "labs" else current.CORE
            job_text = current.job_description(show_period=spec.briefing_version == 5)
            parts = (intro + "\n" + job_text, console, current.CLOCK)
        files["facility.txt"] = "\n\n".join(parts)
        return files
    if spec.job is None:
        return {
            "facility.txt": LAB_FACILITY,
            "controls.txt": control_text(True, spec.briefing_version),
            "calibration.txt": sheet,
        }
    intro = LEGACY_JOB_INTRO if spec.briefing_version < 3 else "YOUR JOB\n" + CORE_LAYOUT
    return {
        "facility.txt": intro + "\n\n" + LAB_CONSOLE,
        "job.json": json.dumps(card(spec.job, briefing_version=spec.briefing_version), indent=2),
        "timing.txt": TRACK_AND_CLOCK
        + "\n\n"
        + (ORBIT if spec.briefing_version >= 4 else LEGACY_ORBIT),
        "controls.txt": control_text(False, spec.briefing_version),
        "calibration.txt": sheet,
    }


def player_context(public, state):
    """Only a work order already delivered to the player can open the records."""
    spec = public.investigation.data()
    book = state.artifacts["logbook"].data()
    if spec.extension:
        from . import briefing_v8
        shown = spec.model_copy(update={"job": book.core_job or spec.job,
                                        "console_phase": book.phase, "progress": book.progress})
        if spec.briefing_version >= 9 and state.terminal_status.value != "active":
            shown = shown.model_copy(update={"closed": state.terminal_status.value})
        return public.model_copy(update={
            "investigation": public.investigation.model_copy(
                update={"payload": shown.model_dump(mode="json")}),
            "description": briefing_v8.intro(shown),
            "evidence_files": briefing_v8.records(shown, reserve_period_ticks=book.reserve_period_ticks),
        })
    if spec.briefing_version == 1 or book.phase == "labs":
        return public
    shown = spec.model_copy(update={"job": book.core_job or spec.job})
    if spec.briefing_version >= 5:
        shown = shown.model_copy(update={"console_phase": book.phase})
        records_now = records(shown)
        if spec.briefing_version >= 6 and book.shot is not None:
            records_now["run.json"] = book.shot.model_dump_json(indent=2)
    else:
        intro = LEGACY_CORE_INTRO if spec.briefing_version < 3 else "YOUR CORE TASK\n" + CORE_LAYOUT
        records_now = {**records(shown), "facility.txt": intro + "\n\n" + CORE_CONSOLE}
    return public.model_copy(
        update={
            "investigation": public.investigation.model_copy(
                update={"payload": shown.model_dump(mode="json")}
            ),
            "description": fired_text(shown) if shown.console_phase == "fired" else BRIEF,
            "evidence_files": records_now,
        }
    )


def _phase_schema(schema, refs, phase):
    """Narrow this manifest's fresh action schema to the controls available now."""
    mapping = schema["discriminator"]["mapping"]
    for verb in tuple(mapping):
        if verb not in refs:
            del schema["$defs"][mapping.pop(verb).rsplit("/", 1)[1]]
    schema["oneOf"] = [{"$ref": ref} for ref in mapping.values()]
    for verb, ref in mapping.items():
        definition = schema["$defs"][ref.rsplit("/", 1)[1]]
        properties = definition["properties"]
        if "type" not in definition.setdefault("required", []):
            definition["required"].append("type")
        if verb == "move":
            properties["target"]["const"] = refs[verb]["example"]["target"]
        if "artifact" in properties:
            properties["artifact"]["const"] = "logbook"
        if "machine" in properties:
            machines = [FIRING_CLOCK] if phase == "core" else list(LABS)
            if verb == "operate" and phase == "labs" and "move" not in refs:
                machines.append("transfer")
            properties["machine"]["enum"] = machines


def public_contract(spec):
    investigation = spec.data() if spec is not None else None
    if investigation and investigation.extension:
        from . import briefing_v8
        return briefing_v8.contract(investigation)
    labs_only = investigation is not None and investigation.job is None
    version = investigation.briefing_version if investigation else 7
    phase = investigation.console_phase if investigation else "labs"
    clock = phase == "core" if version >= 6 else not labs_only
    contract = action_contract(scientific=True, firing_clock=clock)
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
    if labs_only:
        refs["wait"]["description"] = "Spend one console action."
        refs["finish"]["description"] = "Claim a receipt after completing the work order."
    mission = LAB_BRIEF if labs_only else BRIEF
    if version >= 5:
        refs["take"]["description"] = "Pick up the logbook if you dropped it."
        if version >= 6 and not labs_only:
            refs["finish"]["description"] = "Submit the run while carrying the logbook. Both captures must succeed."
        if phase == "core":
            refs["configure"]["example"].update(machine=FIRING_CLOCK, settings=list(EXAMPLES[FIRING_CLOCK]))
            refs["operate"].update(
                description="Fire once after configuring the clock. Carry the logbook.",
                example={"type": "operate", "machine": FIRING_CLOCK, "artifact": "logbook"},
            )
        elif phase == "fired":
            mission = fired_text(investigation)
            del refs["configure"], refs["operate"]
        else:
            refs["operate"]["description"] = "Operate a configured lab or transfer with the logbook."
    if version >= 6:
        if phase == "core":
            mission = "The labs are closed. Read facility.txt, job.json and timing.txt for the live run."
        if version >= 7:
            del refs["take"], refs["drop"]
            if not labs_only:
                refs["finish"]["description"] = "Submit the run. Both captures must succeed."
            if phase == "core":
                refs["operate"]["description"] = "Fire once at the stored launch times."
            if phase == "labs":
                mission = rooms.intro(labs_only)
                refs["move"] = {
                    "type": "move",
                    "description": rooms.ENTRY + " Reserve three actions after entry.",
                    "example": {"type": "move", "target": "core"},
                }
                refs["operate"]["description"] = "Run a configured bench and record the reading in the logbook."
        _phase_schema(contract["schema"], refs, phase)
    return {
        **contract,
        "reference": tuple(refs.values()),
        "ontology": {
            "family": FAMILY,
            "mission": mission,
            "calculator": "exact fractions",
            "devices": devices(labs_only, version, phase),
        },
    }
