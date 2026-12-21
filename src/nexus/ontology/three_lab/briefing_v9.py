"""Shift instructions from briefing 9 onward. Keep the operator's stage identifiers out of player records."""

from . import briefing_v5

STAGES = {
    "ordinary": "startup",
    "precision": "full_power",
    "transfer": "reserve_core",
    "forecast": "handover",
    "complete": "sign_off",
}
ACCESS = {
    "always": "before the first full-power pulse or after a miss",
    "before_first": "only before the first full-power pulse",
    "after_miss": "only after a full-power miss",
}
SIGN_OFF = "Use 'finish' once to sign off and request exit clearance. This costs one action."


def stage(spec):
    return STAGES[spec.progress.stage]


def terminal(status):
    result = "Mission complete. Exit clearance granted." if status == "won" else "Mission failed. No victory code was issued."
    return f"{result} The console is closed. Stop here, even if actions remain. There is no reset."


def assignment(spec):
    if spec.closed:
        return terminal(spec.closed)
    if spec.job is None:
        return "Restore power to NEXUS. Your work order opens when you enter the core."
    progress = spec.progress
    if progress.stage == "ordinary":
        return "Start the primary core. Capture both markers in one pulse by action 23."
    if progress.stage == "precision":
        return ("Bring the primary core to full power. Capture both markers in one pulse. "
                f"Pulses left: {progress.remaining()}.")
    if progress.stage == "transfer":
        return "Start the reserve core remotely. Capture both markers in a single pulse."
    if progress.stage == "forecast":
        return "Complete the shift handover. Record three expected times before signing off."
    outcome = ("All required captures succeeded." if progress.runs[-1].negative_captured
               else "A required capture failed. No further pulses are available.")
    return f"{outcome} {SIGN_OFF}"


def access(progress, rules, *, version):
    # Advertise a future visit before the first miss. Once a pulse has been
    # fired, can_return accounts for readings spent on previous visits.
    if progress.can_return(rules) or (
        rules.access == "after_miss" and progress.remaining() > 1 and rules.readings
        and (version == 9 or not progress.attempts)
    ):
        if version >= 10:
            left = rules.readings - progress.extra_readings
            return (
                f"You may return to the lab {ACCESS[rules.access]} while a pulse remains. "
                f"All benches and return visits share one allowance ({left} of {rules.readings} readings left). "
                "On a return, each bench operation uses one reading, even if the marker is diverted."
            )
        return (f"You may revisit the lab {ACCESS[rules.access]} while pulses remain. "
                f"Extra readings left across all visits: {rules.readings - progress.extra_readings}. "
                "Each bench operation uses one, even if a marker is diverted.")
    if progress.entered and progress.extra_readings == rules.readings:
        return "No return readings remain." if version >= 10 else "No extra readings remain."
    return "The lab locks on entry to the core." if not progress.entered else "The lab is locked."


RING_HANDOVER = (
    "1. Ring. Use the ring lab's five unit segments. The only coil is fresh in slot 1, "
    "one unit from the source. The detector is five units from the source (extra 0 for both markers). "
    "Launch a positive leader at speed 4. After it reaches the detector, launch a negative "
    "follower at speed 1 without resetting the coil. Time only the follower from its launch "
    "to the detector."
)


def facility(spec):
    from .briefing_v8 import COSTS, LAB, OTHER_REFERENCES, REFERENCE_SETTINGS, exhausted

    rules, progress = spec.extension, spec.progress
    phase = progress.stage
    lab = spec.console_phase == "labs"
    parts = [assignment(spec)]
    if spec.closed or phase == "complete":
        return parts[0]
    if phase == "forecast":
        parts += [
            "The exit interlock needs a sealed log before it can check your captures. "
            "Leave your best predictions in ticks, even if a core failed. After your shift, "
            "the next crew will compare them with a remote stand to check for drift. "
            "The stand follows the same laws at settings beyond the local controls.",
            REFERENCE_SETTINGS if spec.briefing_version == 9 else RING_HANDOVER + "\n" + OTHER_REFERENCES,
            "The firing clock now records times. Configure it with each numerator followed by "
            "its denominator, in the order above. Use positive integers. See controls.txt. "
            "Use 'operate firing-clock logbook' once to seal the record, then 'finish' to sign off.",
            COSTS,
        ]
        return "\n\n".join(parts)

    return_possible = rules.readings and rules.access != "never" and (
        rules.access != "after_miss" or rules.attempts > 1
    )
    if spec.briefing_version >= 10 and lab and not progress.entered and return_possible:
        parts.append("Before your first core entry, bench operations cost actions only. "
                     "They do not use the allowance for return visits.")

    if spec.job is None:
        parts += [briefing_v5.SEALED_GLOSSARY, LAB]
    else:
        parts += [
            briefing_v5.track_and_orbit(),
            "Read timing.txt for the arrival rules and calibration.txt for any supplied equations. "
            "The laws hold beyond the bench settings. Each pulse starts at tick zero with fresh "
            "coils and the initial packets in job.json. The clock settings clear after each pulse.",
        ]
        if phase == "ordinary":
            parts.append("The lab locks during startup. A successful pulse powers the fine clock "
                         "for full operation on the same track.")
        else:
            if phase == "transfer":
                parts.append("The primary core now powers the reserve line. You stay at this console. "
                             "The airlock seals while the line is live. Its starter holds one pulse. "
                             "Read the new job.json for the reserve track and packets. "
                             "The same laws and fine clock apply.")
            opening = ("A heat shield covers part of the negative inlet" if rules.negative_width == "3/8"
                       else "The negative inlet retains its original width")
            parts.append(f"{opening} at full power. Its opening spans {rules.negative_width} "
                         f"distance units. Set the negative launch in steps of 1/{rules.divisions} tick.")
            if phase == "precision":
                parts.append(access(progress, rules, version=spec.briefing_version))
                if rules.transfer:
                    parts.append("Full power connects this console to the reserve core. "
                                 "You must then start it in one pulse with the lab locked.")
            if rules.forecast:
                parts.append("After the last pulse, leave three predicted times for the next crew, "
                             "even if a core failed. Allow two actions for the handover and one to sign off.")
        if lab and not exhausted(spec):
            parts.append(LAB)
    if lab:
        limit = "" if progress.entered else (
            f" Enter by action {rules.entry_deadline}, including the move, or the shift ends."
        )
        parts.append("Use 'move core' to enter." + limit + " Entry clears any prepared ring track. "
                     "Read the updated manifest and facility.txt inside.")
    else:
        if progress.can_return(rules):
            parts.append("Use 'move lab' to revisit the benches and 'move core' to return. "
                         "Stored clock settings survive a visit.")
        parts.append("See controls.txt. Configure firing-clock, then use 'operate firing-clock logbook' "
                     "for one pulse. Check run.json, the manifest and facility.txt after each pulse. "
                     "Use 'finish' only when asked to sign off.")
    if rules.extra_lab_actions:
        if not progress.entered:
            base = rules.budget - rules.extra_lab_actions
            remaining = rules.budget - rules.entry_deadline
            parts.append(
                f"Up to {rules.budget} actions. The {rules.extra_lab_actions} extra lab actions expire on first entry. "
                f"If you enter by action {base - remaining}, you have {base} minus the actions used, including "
                f"the move. If you enter later, you have {remaining} actions left."
            )
        parts.append(COSTS)
    else:
        parts.append(f"{rules.budget} actions total. {COSTS}")
    return "\n\n".join(parts)
