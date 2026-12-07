"""Player instructions for the bond workshop, in reading order."""

from .laws import PEGS, SOCKETS

JOB = (
    "Your job is to predict what the workshop press will do to three groups of chips. "
    "The piece you deliver is called the seal. It holds the groups in three separate "
    "compartments. For each group, predict whether the press will report loose (0) or bonded (1). "
    "Set the three switches to your predictions in compartment order before you press the seal. "
    "To win, all three predictions must match. Carry the pressed seal and call finish in the workshop."
)
BRIEF = JOB + " Read press.json for the parts, the possible rules and how to use the press."

TERMS = {
    "chip": "A small part. Each chip is either a peg or a socket. Ash, birch and cedar are peg types. "
    "Arch, cup and ring are socket types.",
    "matching pair": "One peg and one socket that fit each other. Every peg type fits exactly one "
    "socket type, and every socket type fits exactly one peg type.",
    "pocket and packet": "A pocket is a compartment in a piece. Its packet is the group of chips "
    "already inside it. Only chips in the same pocket can form pairs.",
    "firing and reading": "A firing is one use of the press on one piece. The reading is the "
    "result for a whole pocket, either 0 (loose) or 1 (bonded).",
    "coupon": "A disposable test piece with one pocket. Firing it gives one reading. "
    "The seal has three pockets and gives three readings in the listed order.",
    "routing switch": "One control for each seal pocket. Set it to 0 to send that pocket's "
    "contents to the loose outlet or 1 to send them to the bonded outlet. "
    "The switches select the outlets. The chips and the press rule determine the readings.",
}


def orientation():
    terms = "\n".join(f"{term.capitalize()} — {meaning}" for term, meaning in TERMS.items())
    return f"YOUR JOB\n{JOB}\n\nWORKSHOP TERMS\n{terms}\n\nRead press.json for this job's pieces, rules and controls."


def manual(spec, coupon_names):
    return {
        "job": JOB,
        "terms": TERMS,
        "how_the_press_works": "The same peg-to-socket matching and the same bonding rule apply "
        "to every pocket on every piece for the whole job. The press uses exactly one of these two rules.",
        "rules": {
            "one-pair": "The reading is 1 if the pocket contains at least one matching pair. "
            "Extra chips may remain unpaired. Otherwise the reading is 0.",
            "all-paired": "The reading is 1 only if every chip in the pocket belongs to a matching "
            "pair. Even one unpaired peg or socket makes the reading 0.",
        },
        "record": "An earlier firing on this press used a pocket containing only ash and arch. "
        "Its reading was 0 (loose).",
        "how_to_read_disclosed": "If disclosed is null, the installed matching and rule are "
        "unknown to you. If a record is supplied, rule names the installed bonding rule and "
        "sockets_for_pegs lists each peg's partner in the order shown in pegs.",
        "pegs": PEGS,
        "sockets": SOCKETS,
        "disclosed": spec.disclosed.model_dump() if spec.disclosed else None,
        "how_to_read_the_stock": "Each list names the chips in one pocket. Each coupon has its own "
        "list. Under seal_pockets, the first, second and third lists correspond to switches 1, 2 "
        "and 3 in that order. All pieces come preloaded.",
        "coupons": dict(zip(coupon_names, spec.coupons, strict=True)),
        "seal_pockets": spec.seal,
        "controls": {
            "press_limit": "You have four firings total, shared by the coupons and the seal. "
            "The seal needs one firing. Each piece can be fired only once.",
            "take": "Take a piece to carry it. You may carry more than one piece.",
            "configure press": "Supply three integers, each 0 or 1. They set the three routing "
            "switches in pocket order. All three start at 0.",
            "operate press": "Name a fresh piece you are carrying. The press fires it and displays "
            "its readings. When the seal fires, it locks in the switches as they stand at that "
            "moment. Changing them later cannot change the fired seal.",
            "finish": "Call finish in the workshop while carrying the fired seal. Three correct "
            "routes grant clearance and a victory receipt. Any mismatch ends the attempt. "
            "Calling finish without the carried, fired seal spends a turn.",
        },
    }
