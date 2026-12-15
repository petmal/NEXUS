"""Room-based edition. The sealed briefing describes only the laboratory."""

from . import briefing_v5 as shared

ENTRY = "Entering the core seals the airlock behind you and closes the lab permanently."
OPEN = "Choose two launch times to stabilize the core in one run."
SEALED = "Prepare to stabilize the core. Your work order and core settings are sealed until you enter the core."


def intro(sealed):
    return f"{SEALED if sealed else OPEN} {ENTRY} Read facility.txt before leaving the lab."


LABS = """THE LABORATORY
The same fixed laws apply in the lab and the core. All readings are exact.
- The ring lab times a marker on a track you assemble.
- The orbit lab measures the period of two packets, the time for one steady turn.
- The capture lab measures travel time over a known distance after a marker joins a packet.

You always carry the logbook. Configure a bench, then operate it with the logbook to record a reading. Settings persist until changed. Read controls.txt for the commands and settings.

ONE-WAY AIRLOCK
Use 'move core' when ready. The airlock seals behind you. You cannot return to the lab or run more experiments. You keep your readings. Read facility.txt again inside the core.

You have 24 actions in total. Entering the core costs one. Leave at least three more for the work inside. Each accepted configure, operate, wait or finish also costs one. Observing, reading and calculating are free."""

CORE = """The airlock is sealed. The lab is closed. Your logbook still holds your readings. See controls.txt for their settings. Each accepted configure, operate, wait or finish costs one action."""

CLOCK = """IN THE CORE
1. 'configure firing-clock POS NEG' stores the positive and negative launch ticks. You can revise them before firing.
2. 'operate firing-clock logbook' fires both markers once.
3. 'finish' submits the run. Both captures are required for a receipt."""


def facility(sealed, phase):
    if sealed:
        return "\n\n".join(("YOUR ASSIGNMENT\n" + SEALED, shared.SEALED_GLOSSARY, LABS))
    if phase == "fired":
        return (
            "The run is over. Read run.json for arrival ticks and capture results. "
            "If the positive marker missed, negative_captured is null. "
            "On success, negative_passage counts openings from 1 after positive capture. "
            "Use 'finish' to submit the run. You cannot fire again."
        )
    task = shared.job_description(show_period=False)
    return "\n\n".join(("YOUR JOB\n" + task, LABS if phase == "labs" else CORE, CLOCK))


CLOCK_RULES = """TRACK AND CLOCK
Operating the firing clock starts the simulation at tick zero. Waiting never advances it. POS and NEG are absolute whole ticks on the same clock. POS is nonnegative. Launch the negative marker 1 through 32 ticks after POS, inclusive. It may arrive later."""


def arrival_rules(widths="The back edge follows 3/2 distance units behind it and closes the inlet."):
    return f"""Four slots divide the track into five equal segments. Slot 1 is one segment from the source. Slot 4 is one segment from the track end. Speed is distance per tick. Markers coast at constant speed between coils, through empty slots and on to the track end. They can pass each other without interacting.

No marker has passed through a core coil or been captured before tick zero. Each coil starts fresh and acts at a point. Only a crossing changes that coil. Crossings occur in arrival order, positive first on an exact tie.

ORBIT AND INLETS
The packets start in a steady orbit. The period is the time for one turn. The circumference is eight times the diameter. Steady orbital speed is circumference divided by period.

The front edges of the two inlets stay half a turn apart. The front edge reaches the track end first, opening the inlet. {widths} Arrival exactly at the front counts. Arrival exactly at the back misses. At tick zero the positive inlet is just opening. Its next opening, one full turn later, is the required first return.

POSITIVE CAPTURE
At capture the positive packet gains one charge. Both packets keep their positions. Spin and orbit diameter stay fixed. From that instant both coast at a new constant speed equal to the steady orbital speed for the updated counts plus the speed gain from capture.

The gain is the change in packet speed under the capture lab rule. The marker speed is its speed at the track end. For this rule, packet_speed is the steady speed for the updated counts and packet_count is the positive count just before capture. The negative marker must arrive after positive capture, during any opening of its own inlet."""


TIMING = CLOCK_RULES + "\n\n" + arrival_rules()
