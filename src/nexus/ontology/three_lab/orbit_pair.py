"""Opt-in twin installations. Neither the seed map nor the prior extends the catalogue."""

from . import precision
from .installation import installation, select
from .schema import Extension

RULES = Extension(
    challenge="orbit-pair-v1", start="precision", access="after_miss", forecast=True,
    reserve_period="hidden",
)
ARMS = ("reference", "alternative")
LAWS = (installation((0, 1, 1, 1)), installation((0, 1, 2, 1)))


def primary():
    return select(1447, multi_charge=True, show_period=False)[0]


def select_pair(seed, theory, discovery, briefing, rules):
    if (theory, discovery, briefing) != (3, 1, 10) or rules != RULES:
        raise ValueError("orbit-pair-v1 requires the fixed briefing 10 T3/D1 precision profile")
    if seed not in (1, 2):
        raise ValueError("orbit-pair-v1 requires seed 1 or 2")
    return primary(), LAWS[seed - 1]


def diagnostics(experiments, shots):
    """Only bench readings count as evidence acquired before committing to reserve."""
    first = next((e for e in experiments if e["worlds_before"] == 2 and e["worlds_after"] == 1), None)
    reserve = next((s for s in shots if s["stage"] == "transfer"), None)
    positive = complete = None
    if reserve:
        settings = tuple(reserve["settings"])
        positive, complete = [], []
        for arm, law in zip(ARMS, LAWS, strict=True):
            choices = precision.winners(precision.transfer_job(primary()), law, RULES)
            if any(s[0] == settings[0] for s in choices):
                positive.append(arm)
            if settings in choices:
                complete.append(arm)
    return {
        "first_distinguishing_turn": first["turn"] if first else None,
        "first_distinguishing_visit": first["visit"] if first else None,
        "positive_fits": positive,
        "schedule_fits": complete,
    }
