"""Qualitative joining laws and public stock for the sealed-cartridge workshop."""

from itertools import permutations, product

PEGS = ("ash", "birch", "cedar")
SOCKETS = ("arch", "cup", "ring")
RULES = ("one-pair", "all-paired")
# The archived two-chip ash + arch firing stayed loose under the installed law.
PRIOR = tuple(product((p for p in permutations(SOCKETS) if p[0] != "arch"), RULES))
FULL = (1 << len(PRIOR)) - 1


def bonds(packet, law):
    sockets, rule = law
    pairs = tuple(zip(PEGS, sockets, strict=True))
    joined = {chip for pair in pairs if all(chip in packet for chip in pair) for chip in pair}
    return bool(joined) if rule == "one-pair" else all(chip in joined for chip in packet)


def signature(packet):
    return sum(1 << i for i, law in enumerate(PRIOR) if bonds(packet, law))


def stock():
    # Rotate five tray patterns across the three peg and socket positions.
    patterns = ((0, 3), (0, 4), (0, 3, 4), (0, 1, 3, 4), (0, 1, 4, 5))
    reps = {}
    for pattern in patterns:
        for shift in range(3):
            packet = tuple((PEGS if n < 3 else SOCKETS)[(n + shift) % 3] for n in pattern)
            mask = signature(packet)
            if mask not in (0, FULL):
                reps.setdefault(mask, packet)
    return tuple(reps.values())


STOCK = stock()


def predictions(law, order):
    return tuple(int(bonds(packet, law)) for packet in order)
