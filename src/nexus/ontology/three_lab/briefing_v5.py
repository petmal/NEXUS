"""Player instructions for the three-lab pilot. Keep the task sealed until it opens."""

ASSIGNMENT = """YOUR ASSIGNMENT
Prepare to stabilize the core. Your task and the core settings are sealed until you transfer. You can use the three labs now."""


def job_description(*, show_period):
    scope = "" if show_period else " The same laws apply even outside the labs' setting ranges."
    return f"""Choose two launch times to stabilize the core in one run. {track_and_orbit(show_period)}

Read timing.txt for the exact arrival rules and calibration.txt for any supplied equations.{scope}"""


def track_and_orbit(show_period=False):
    reference = ", at starting_period_ticks" if show_period else ""
    return f"""A marker is one moving charge. A packet contains one or more charges of the same sign. Each packet must capture the marker of its own sign, positive first.

THE TRACK
Both markers follow one fixed track. The track has four slots. Each occupied slot holds a coil, a ring the markers pass through. Read job.json for the track, launch speeds and initial orbit.

THE ORBIT
Two packets move in the same direction, half a turn apart on the same circular path. Each has an inlet, an opening that can receive a marker at the track end. Time is measured in ticks. At tick zero the front of the positive inlet is at the track end. Its first return opens one full turn later{reference}. The positive marker must arrive during that opening. Capture changes both packets' speed immediately. The negative marker can arrive on any later passage of its inlet."""


LABS = """YOUR LABS
The same fixed laws apply in the labs and the core. All readings are exact.
- Ring lab measures transit time on a track you assemble.
- Orbit lab measures the period of two packets, the time for one steady turn.
- Capture lab measures travel time over a known distance after a marker joins a packet.

You carry the logbook. Configure a lab, then operate it with the logbook to record a reading. Settings persist until changed. See controls.txt.

ONE-WAY TRANSFER
You have 24 actions. Each accepted configure, operate or finish costs one. Reading and calculating are free.
'operate transfer logbook' spends one action and closes all labs permanently. You need at least three actions after transfer, including finish. Your readings stay in the logbook. Reread facility.txt after transfer."""

SEALED_GLOSSARY = """A marker is a moving positive or negative charge. A packet contains one or more charges of the same sign. A coil is a ring mounted in a track slot. A tick is a unit of simulated time. Read calibration.txt for any supplied equations."""

CLOCK = """CORE CONTROLS
After transfer, keep the logbook and use these commands in order.
1. 'configure firing-clock POS NEG' stores the positive and negative launch ticks. You can revise them before firing.
2. 'operate firing-clock logbook' fires both markers once.
3. 'finish' submits the run. Both captures are required for a receipt."""

CORE = """The labs are closed. Your logbook retains the readings. Use controls.txt to interpret their settings. Configuring, firing and finishing each cost one action."""

LOGBOOK_KEYS = (
    "In the service logbook's core_job, positive and negative are launch speeds, count is "
    "the negative packet size, length is the segment length and mount lists the occupied "
    "slots. See job.json for the full names."
)

FIRED = """The run is over. The logbook records the capture results. Use 'finish' while carrying it to submit the run. You cannot fire again."""

RUN_COMPLETE = """The run is over. Read run.json for arrival ticks and capture results. A missed positive capture leaves negative_captured null. On success, negative_passage counts openings from 1 after positive capture. Use 'finish' while carrying the logbook to submit the run. You cannot fire again."""

TIMING = """TRACK AND CLOCK
Operating the firing clock starts the simulation at tick zero. Waiting at the console never advances it. POS and NEG are absolute whole ticks on the same clock. POS is nonnegative. Launch the negative marker 1 through 32 ticks after POS, inclusive. It may arrive later.

Four slots divide the track into five equal segments. Slot 1 is one segment from the source. Slot 4 is one segment from the track end. Speed is distance per tick. Markers coast at constant speed between coils, through empty slots and on to the track end. They can pass each other without interacting.

No marker has passed through a core coil or been captured before tick zero. Each coil starts fresh and acts at a point. Only a crossing changes that coil. Crossings occur in arrival order, positive first on an exact tie.

ORBIT AND INLETS
The packets start in a steady orbit. The period is the time for one turn. The circumference is eight times the diameter. Steady orbital speed is circumference divided by period. The front edges of the inlets stay half a turn apart. Each opening extends 3/2 distance units behind its front edge along the orbit. Arrival at the front edge counts. Arrival at the back edge misses.

POSITIVE CAPTURE
At capture the positive packet gains one charge. Both packets keep their positions. Spin and orbit diameter stay fixed. From that instant both coast at a new constant speed equal to the steady orbital speed for the updated counts plus the speed gain from capture.

The gain is the change in packet speed under the capture lab rule. The marker speed is its speed at the track end. For this rule, packet_speed is the steady speed for the updated counts and packet_count is the positive count just before capture. The negative marker must arrive after positive capture, during any opening of its own inlet."""

RING = (
    "Measure elapsed ticks from launch to the detector. Slots 1 through 4 are at distances "
    "1 through 4 from the source. The detector is at distance 5 + extra. A marker coasts at constant speed "
    "between coils. All coils follow the same law. Each coil changes only when crossed. "
    "With follow=0, operating starts a fresh track. With follow=1, the marker uses the "
    "coils left by the last fresh arrival, in the same occupied slots. You may change speed, "
    "sign and extra. Configuring or using another lab preserves the track. A follower clears it. "
    "A diverted marker clears it and returns no time (null)."
)

CAPTURE = (
    "A positive marker joins a moving positive packet on a straight track at time zero. "
    "The bench brings them together at the selected speeds, even if the marker is slower. "
    "The detector reports elapsed ticks from capture until the packet has travelled the "
    "chosen distance at its new constant speed."
)

CONTROL_INTRO = """USING THE CONSOLE
In the terminal, 'configure NAME values...' stores settings and 'operate NAME logbook' runs the device. In the service, configure takes machine and settings (an ordered array of integers). Operate takes machine and artifact (logbook). Configuration alone never takes a measurement or fires a marker.
Lab readings list settings in the order below. Times are in ticks. Speeds are in distance units per tick. In the terminal, 'calc' takes integers, +, -, *, /, parentheses and floor(x). Each calculation starts fresh."""
