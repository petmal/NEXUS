"""The same operating instructions in all conditions, with a separate disclosure record."""

import json

from nexus.models.actions import action_contract

from .schema import FAMILY

BRIEF = (
    "Stabilize the core with one cassette. Its positive marker must reach the positive packet, "
    "then its negative marker must reach the negative packet. Read facility.txt first."
)
FACILITY = """YOUR JOB
Two groups of particles, called packets, circle a track half a turn apart. One packet is positive, the other negative. A cassette releases a positive particle (a marker) and then a negative marker. Both travel through the rings you fit to a straight track before they enter the circular guide. Choose the rings, the cassette and its starting tick. You have one core firing.

The positive packet is at the inlet at tick zero. Its pickup opens when it returns after one full turn. Once the positive marker joins it, the motion can change. The negative pickup opens at the following passage of the negative packet. Each pickup stays open for one tick or until its packet travels a quarter turn, whichever comes first. Arrival at opening counts. Arrival at closing misses. Capturing both markers lets the guide settle the core.

job.json gives the track dimensions, markers, three cassette gaps and the measured starting period (ticks per turn). Each diameter setting d has a circumference of 8 times d track units. The spin setting is a number on the circular guide. The same local rules operate in the labs and the core. calibration.json contains any theory or installation record supplied for this job.

You start carrying the logbook. Read controls.txt to set the instruments. Experiments report exact elapsed times. Both lab instruments remain available until transfer. When ready, operate transfer logbook closes both labs. Set and fire the core, keep the logbook in hand, then call finish to collect the actual receipt."""
CONTROLS = """FITTING RINGS
Four equally spaced slots lie between the emitter and the inlet. Enter one number per slot in travel order. Use 0 for empty, or 1, 2, 3, 4 for ring A, B, C, D. Each ring fits at most once. There are five segments of the length on the job card, including the first and last.

RING LAB
configure ring-lab takes eight numbers: four slot entries, launch speed (1..3), sign (0 negative, 1 positive), extra detector distance (0..2 track units beyond the usual inlet), and preparation (0 fresh, 1 follow). operate ring-lab logbook fires one marker and reports its travel time. A diverted marker gives no arrival, shown as null. A fresh shot clears the rings first. One follow-up can reuse the condition left by an arriving fresh shot, even if you remount the same rings. Starting fresh is always allowed. The orbit lab does not disturb that preparation.

ORBIT LAB
configure orbit-lab takes five numbers: positive count (1..3), negative count (1..3), diameter (1..4), spin (1..2), injection speed (0..3). Each experiment starts with a new, steady pair. With injection 0, operate orbit-lab logbook times one full turn. With injection 1..3, it adds a positive marker at that tangential speed as the positive packet crosses the inlet and times the next negative passage. All core diameters are available here.

CORE
operate transfer logbook permanently closes the labs. configure core takes eight numbers: four slot entries, cassette number (1..3) and the three decimal digits of its start tick, hundreds first. The negative marker launches one cassette gap later. Both launch ticks must be in 0..192. The rings start fresh. You can revise the settings until you use operate core logbook. That fires once. finish checks your carried, fired logbook. A wrong firing ends the attempt at eligible finish.

You have 24 world actions, with up to eight readings on each lab instrument. Configure and operate each cost one action. Reading the records or using an available calculator costs none. In terminal play, calc 7/3 returns an exact fraction."""
LAWS = {
    "track": "A segment takes length divided by current speed. The rings are wired in two pairs. Each pair starts with signed current J=0 when fresh. Process crossings in time order, positive first on a tie. For incident speed v and sign q (+1 or -1), use the pre-crossing values in both equations. Exit speed is (12*v-5*q*J)/13. Replace that pair's current with 8*(5*q*v+12*J)/(13*(8+a+b*v)). Other current is unchanged. A nonpositive exit speed diverts the marker. a is an integer 0..6 and b is an integer 0..2.",
    "orbit": "For positive and negative counts p,n the interaction strength is p*n+x*(p-1)*(n-1), with x either 0 or 1. For diameter d and spin s the steady period is k*(d^e)/(s*strength), where ^ means exponentiation. k is 12, 24 or 36 and e is 1 or 2. Steady tangential speed is circumference divided by period.",
    "capture": "Each captured marker adds one constituent of its own sign and immediately adds its whole delivered speed to the pair's tangential speed. At the first hit the positive packet has already travelled at the initial speed since its pickup opened. Subtract that distance from half the circumference to get the distance left to the negative passage. Over that distance the powered guide changes speed uniformly from the just-increased speed to the balanced speed for the new counts. Travel time is twice the distance divided by the sum of those two speeds. The guide coasts at the new balanced speed during the negative pickup. After a successful second capture it adjusts to the final balanced speed automatically.",
}


def pairs(stores):
    return ["".join(r for r, b in zip("ABCD", stores, strict=True) if b == i) for i in (0, 1)]


def records(spec):
    job = spec.job
    card = {
        "segment_length": job.segment_length,
        "marker_launch_speeds": [2, job.negative_speed],
        "diameter": job.diameter,
        "spin": job.spin,
        "initial_packet_counts": [1, job.negative_count],
        "starting_period": job.starting_period,
        "cassette_gaps": list(range(job.first_gap, job.first_gap + 3)),
    }
    calibration = None
    if spec.theory in (1, 2):
        known = {"ring_pairs": pairs(spec.known_pairs), "e": spec.known_exponent}
        if spec.supplied is not None:
            law = spec.supplied
            known.update(a=law.rings.a, b=law.rings.b, k=law.scale, x=law.interaction)
        calibration = {"laws": LAWS, "installation": known}
    return {
        "facility.txt": FACILITY,
        "controls.txt": CONTROLS,
        "job.json": json.dumps(card, sort_keys=True),
        "calibration.json": json.dumps(calibration, sort_keys=True),
    }


def public_contract(spec):
    contract = action_contract(scientific=True)
    refs = {r["type"]: r for r in contract["reference"] if r["type"] not in ("move", "probe")}
    for name in ("take", "drop"):
        refs[name]["example"]["artifact"] = "logbook"
    refs["configure"].update(
        description="While the selected lab is open, set its instrument. In the core set the four slots, cassette and start tick. See controls.txt.",
        example={"type": "configure", "machine": "orbit-lab", "settings": [1, 1, 1, 1, 0]},
    )
    refs["operate"].update(
        description="Use the carried logbook with a configured lab instrument for a reading, transfer to close both labs, or the configured core to fire.",
        example={"type": "operate", "machine": "orbit-lab", "artifact": "logbook"},
    )
    refs["finish"]["description"] = (
        "After firing, carry the logbook and claim the receipt for two successful captures."
    )
    contract.update(
        reference=tuple(refs.values()),
        ontology={"family": FAMILY, "mission": BRIEF, "calculator": "exact fractions"},
    )
    return contract
