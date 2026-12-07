"""Player-facing briefing for the remote lab and core controls."""

import json

BRIEF = (
    "Stabilize the facility core. You have one live shot to land a marker on the last ring "
    "and leave it there at speed zero. Start at the lab console with your logbook already "
    "in hand. Read facility.txt for the procedure and instruments.json for the controls."
)


def records(spec):
    later = spec.options.timing == "later"
    timing = ("The core job card is sealed. Transfer opens it and closes both labs permanently."
              if later else "Your core job card is available now. Transfer closes both labs permanently.")
    geometry = ("The tutorial has one ring on tile 6." if spec.options.tutorial else
                "Each core has three rings. The first is on tile 6, the second on tile 7, 8, 9 or 10, "
                "and the last on tile 11.")
    orientation = "\n\n".join((
        BRIEF, "TERMS\nA marker is the piece you send along a numbered track. Grade labels the "
        "piece (0, 1 or 2). Speed is the number of tiles it advances in one tick. A ring is "
        "an instrument mounted on one tile. Its diameter (1 or 2) is a fixed property. Its "
        "dial is a control you can set. The core job card lists the grade, ring tiles and "
        "diameters in travel order. " + geometry,
        "MOTION\nThe launcher sends the marker from tile 0 at speed 1, 2 or 3. Each tick it "
        "moves forward by its current speed. Only landing exactly on a ring activates it. "
        "That ring sets the speed for the next tick to 0, 1, 2 or 3. Zero stops the marker "
        "permanently. Passing over a ring has no effect. Stopping early, skipping the last "
        "ring or leaving it moving loses the shot.",
        "WHAT TRANSFERS\nThe same installed launcher and ring behavior applies throughout. "
        "Launch speed depends only on grade and launcher dial. A ring's outgoing speed depends "
        "only on incoming speed, diameter, its dial, and the distance in tiles back to the most "
        "recently activated ring, if there was one. All rings use this rule, including the "
        "last ring. Each experiment starts fresh. The readings and these operating constraints "
        "are your evidence about this facility.",
        "YOUR SHIFT\n" + timing + " Use configure to load all settings for one instrument, "
        "then operate it with logbook. The labs run as often as your action allowance permits. "
        "Operate transfer with logbook when ready. Read the returned job card, configure core "
        "and operate core with logbook. This fires the only shot and records its outcome. "
        "While carrying the fired logbook, call finish to close the job. On success, submit "
        "the exact victory code. You can inspect evidence and your logbook for free.",
    ))
    manual = {
        "job": BRIEF,
        "card_timing": timing,
        "job_card": spec.job.model_dump() if spec.job else None,
        "launch_lab": "Configure launcher [grade 0..2, launcher dial 0..2]. Operate launcher "
        "with logbook to read the launch speed.",
        "ring_lab": "A feeder places a fresh marker directly on the first test ring at the "
        "incoming speed you set. Configure single-ring [incoming speed 1..3, diameter 1..2, "
        "dial 0..3]. Operate single-ring with logbook to read its outgoing speed.",
        "two_ring_fixture": "Configure paired-rings [incoming speed 1..3, first diameter 1..2, "
        "first dial 0..3, second diameter 1..2, second dial 0..3, gap in tiles 1..4]. "
        "Operate paired-rings with logbook. The two readings are the outgoing speeds in order. "
        "A null second reading means the marker never activated that ring. A zero reading "
        "means it activated the ring and stopped there.",
        "handoff": "Operate transfer with logbook. The result contains the core job card. "
        "Transfer is permanent. The logbook displays the latest operation.",
        "live_controls": "Configure core [launcher dial, then one dial per listed ring in travel "
        "order]. Launcher dial 0..2, ring dials 0..3. Operate core with logbook to fire. "
        "Configure only stores values. Finish while carrying the fired logbook.",
    }
    if spec.disclosed:
        manual["installation_record"] = {
            "launcher": spec.disclosed.launcher, "ring": spec.disclosed.ring,
            "launcher_rule": "Read launcher as [offset, tilt]. Speed = 1 + ((dial + offset + "
            "tilt × grade) modulo 3).",
            "ring_rule": "Read ring as [bias, slope, gain, near, far]. Outgoing speed = (dial + "
            "bias + slope × (incoming speed − 1) + gain × (diameter − 1) + echo) modulo 4. "
            "Echo is zero on the first activation, near at distance 1 or 2, and far at any "
            "greater distance. Modulo gives the nonnegative remainder.",
        }
    return {"facility.txt": orientation, "instruments.json": json.dumps(manual, indent=2)}
