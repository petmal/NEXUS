"""Briefing 8 and shared controls for linked cores. Only consult released player records."""

import json

from nexus.models.actions import FIRING_CLOCK, action_contract
from nexus.presentation.devices import Device, Operation, Settings, configuration, configure_example

from . import briefing_v5, briefing_v7, briefing_v9, guide
from .installation import LABS

COSTS = (
    "Each accepted move, configure, operate, wait or finish costs one action. "
    "Reading, observing and calculating are free. You always carry the logbook."
)
ACCESS = {
    "always": "before the first precision shot or after a precision miss",
    "before_first": "only before the first precision shot",
    "after_miss": "only after a precision miss",
    "never": "never",
}
LAB = """The benches and core follow the same fixed laws. Use controls.txt for settings. Configure a bench, then operate it with the logbook. Settings persist. Each operation records one exact reading.
- Ring lab times a marker along a test track.
- Orbit lab times one steady turn of a pair of packets.
- Capture lab times a packet over a set distance after a marker joins it."""

OTHER_REFERENCES = """2. Orbit. Time one turn with 4 positive charges, 2 negative charges, diameter 1 and spin 1.
3. Capture. Time a packet over distance 1 with initial speed 1, count 1 and incoming positive marker speed 3/2."""
REFERENCE_SETTINGS = (
    "1. Ring. One fresh coil in slot 1. A positive leader at speed 4 reaches the detector. "
    "Time a negative follower at speed 1 from launch to the same detector. Both use extra 0.\n"
    + OTHER_REFERENCES
)

FORECAST = f"""Predict the following times in ticks. The remote test stand uses the same laws at settings outside the local controls. It will run only after you submit. Accuracy is scored separately and cannot change your captures.

{REFERENCE_SETTINGS}

The clock is now a recorder. Enter each prediction as a positive integer numerator and denominator, in the order above. Equivalent fractions count. Use 'operate firing-clock logbook' to seal them, then finish."""


def assignment(spec):
    if spec.briefing_version >= 9:
        return briefing_v9.assignment(spec)
    stage = spec.progress.stage
    if spec.job is None:
        return "Prepare to stabilize the core. Your order opens when you enter the core."
    if stage == "complete":
        return "Trials closed. Read run.json and use finish to submit."
    if stage == "forecast":
        return "Record three reference predictions before shutdown."
    if stage == "ordinary":
        task = "Stabilize the core in one shot by action 23 to unlock precision testing."
    elif stage == "transfer":
        task = "Stabilize the second core in one shot. Read its new job.json. The lab is locked."
    else:
        left = spec.progress.remaining()
        task = f"Stabilize the core with the fine clock. Precision shots left: {left}."
    return task


def intro(spec):
    if spec.closed or spec.progress.stage == "complete":
        return assignment(spec)
    files = (
        "facility.txt"
        if not spec.job or spec.progress.stage == "forecast"
        else "facility.txt, job.json and timing.txt"
    )
    return f"{assignment(spec)} Read {files}."


def clock(spec):
    stage = spec.progress.stage
    if stage == "forecast":
        params = tuple(
            (f"{bench[0]}_{part[:3].upper()}", 1, 10**9, f"{bench} time {part}.")
            for bench in ("Ring", "Orbit", "Capture")
            for part in ("numerator", "denominator")
        )
        return params, (1,) * 6, "Seal the three time predictions without firing."
    params = guide.PARAMS[FIRING_CLOCK]
    if stage == "ordinary":
        return params, (0, 1), "Fire once at the two stored whole ticks."
    d = spec.extension.divisions
    return (
        (
            params[0],
            ("NEG", 1, None, "Whole part of the absolute negative launch tick."),
            ("SUB", 0, d - 1, f"Fractional part in units of 1/{d} tick."),
        ),
        (0, 1, 0),
        f"Fire once at POS and NEG + SUB/{d}. The delay must be 1 to 32 ticks inclusive.",
    )


def clock_device(spec):
    params, example, effect = clock(spec)
    fields = {name: meaning for name, _, _, meaning in params}
    description = "Launch clock. Both launch times are absolute."
    if spec.progress.stage == "forecast":
        description = "Handover recorder." if spec.briefing_version >= 9 else "Reference recorder."
    return Device(
        description=description,
        targets="Use in the core with the carried logbook.",
        settings=Settings(
            description="Enter all integers in order.",
            order=tuple(fields),
            parameters=fields,
            schema={
                "type": "array",
                "minItems": len(params),
                "maxItems": len(params),
                "prefixItems": [
                    {"type": "integer", "minimum": lo, **({"maximum": hi} if hi else {})}
                    for _, lo, hi, _ in params
                ],
            },
        ),
        actions={
            "configure": configuration("Replace the stored settings without operating."),
            "operate": Operation(
                effect=effect,
                returns=(
                    "Confirmation only."
                    if spec.progress.stage == "forecast"
                    else "Arrival ticks and captures. Read the new manifest and run.json."
                ),
            ),
        },
        examples=configure_example(FIRING_CLOCK, example, "Store only. You may revise before operating."),
    ).model_dump(mode="json", by_alias=True)


def exhausted(spec):
    return (
        spec.console_phase == "labs"
        and spec.progress.entered
        and spec.progress.extra_readings >= spec.extension.readings
    )


def facility(spec):
    if spec.briefing_version >= 9:
        return briefing_v9.facility(spec)
    rules, progress = spec.extension, spec.progress
    stage = progress.stage
    lab = spec.console_phase == "labs"
    parts = [assignment(spec)]
    if stage == "complete":
        result = (
            "All required captures succeeded."
            if progress.runs[-1].negative_captured
            else "A required capture failed."
        )
        return "\n\n".join((*parts, result + " Earlier successes stand. Finish costs one action."))
    if stage == "forecast":
        return "\n\n".join((*parts, FORECAST, "See controls.txt for clock input. " + COSTS))

    if spec.job is None:
        parts.extend([briefing_v5.SEALED_GLOSSARY, LAB])
    else:
        parts.append(briefing_v5.track_and_orbit())
        parts.append(
            "Read timing.txt for arrival rules and calibration.txt for any supplied equations. "
            "The same laws apply outside the benches’ setting ranges."
        )
        parts.append(
            "Each shot starts at tick zero with fresh coils and the job's initial packets. "
            "Capture both markers to pass a trial. Your logbook and completed trials carry over."
        )
        if stage == "ordinary":
            parts.append(
                "The lab stays locked during stabilization. Success unlocks a precision "
                "test on the same track. The core reloads the original packets for each test."
            )
        if stage == "transfer":
            parts.append(f"The negative inlet still spans {rules.negative_width} distance units.")
        if stage == "precision":
            statements = [
                f"For this test the negative inlet spans {rules.negative_width} distance units. "
                "A miss uses one shot. The clock clears after each shot."
            ]
            if rules.transfer:
                statements.append(
                    "Success opens a different job with the same laws and fine clock, "
                    "one shot and no lab access."
                )
            parts.append(" ".join(statements))
            access_possible = progress.can_return(rules) or (
                rules.access == "after_miss" and progress.remaining() > 1 and rules.readings > 0
            )
            if access_possible:
                spare = rules.readings - progress.extra_readings
                parts.append(
                    f"You may revisit the lab {ACCESS[rules.access]} while shots remain. "
                    f"Extra readings left across visits: {spare}. "
                    "Each bench operation uses one, including a diverted marker."
                )
            else:
                parts.append(
                    "The lab is locked after entry."
                    if not progress.entered
                    else "No more lab readings are available."
                )
        if lab and not exhausted(spec):
            parts.append(LAB)
    if lab:
        limit = (
            "" if progress.entered else " Enter by action 21, including the move, or the session ends."
        )
        parts.append(
            "Use 'move core' to enter." + limit + " Entry clears any prepared ring track. "
            "Read the new manifest and facility.txt in the core."
        )
    else:
        if progress.can_return(rules):
            parts.append(
                "Use 'move lab' to revisit the benches. Use 'move core' to return. "
                "Stored clock settings survive a visit."
            )
        parts.append(
            "See controls.txt. Configure firing-clock, then 'operate firing-clock logbook' to fire. "
            "Read run.json and refresh the manifest and facility.txt after each shot. "
            "Submit with 'finish' only when trials close. The receipt requires all jobs."
        )
    parts.append(f"{rules.budget} actions total. {COSTS}")
    return "\n\n".join(parts)


def timing(spec):
    if spec.progress.stage == "ordinary":
        return briefing_v7.TIMING
    d = spec.extension.divisions
    first = (
        "TRACK AND CLOCK\nEach shot starts at tick zero. Waiting does not advance the clock. "
        f"POS is an absolute whole tick. The negative launch is at NEG + SUB/{d} ticks, "
        "also absolute. It must be 1 through 32 ticks after POS, endpoints included."
    )
    tail = briefing_v7.arrival_rules(
        "The back edge closes the inlet. It trails the front by 3/2 distance "
        f"units for positive and {spec.extension.negative_width} for negative."
    )
    return first + "\n\n" + tail


def controls_text(spec):
    lab = spec.console_phase == "labs" and not exhausted(spec)
    if lab:
        controls = guide.control_text(spec.job is None, 7, "labs")
    else:
        controls = guide.control_text(False, 7, "fired", benches_only=True)
    if spec.console_phase == "core":
        params, _, effect = clock(spec)
        names = " ".join(row[0] for row in params)
        controls += f"\n\nconfigure firing-clock {names}\n"
        for name, lo, hi, meaning in params:
            bounds = f"{lo}..{hi}" if hi else f"{lo} or later"
            controls += f"  {name} ({bounds})  {meaning}\n"
        controls += "operate firing-clock logbook\n" + effect
    return controls


def records(spec, *, reserve_period_ticks=None):
    p = spec.progress
    files = {"facility.txt": facility(spec)}
    if not spec.closed:
        files["calibration.txt"] = guide.response_sheet(spec.theory, spec.disclosed)
        if spec.briefing_version == 8 or p.stage != "complete":
            files["controls.txt"] = controls_text(spec)
    if spec.job is not None:
        if p.stage in ("precision", "transfer") and not spec.closed:
            files["clock.json"] = spec.extension.model_dump_json(
                include={"divisions", "negative_width"}, indent=2
            )
        card = guide.card(spec.job, briefing_version=spec.briefing_version)
        if p.stage == "transfer" and not spec.closed and spec.extension.reserve_period == "measured":
            if reserve_period_ticks is None:
                raise ValueError("missing reserve period reading")
            card["starting_period_ticks"] = reserve_period_ticks
        files["job.json"] = json.dumps(card, indent=2)
        show_timing = p.stage != "forecast" or spec.briefing_version == 8
        if show_timing and p.stage != "complete" and not spec.closed:
            files["timing.txt"] = timing(spec)
    if p.runs:
        runs = [r.model_dump(mode="json") for r in p.runs]
        if spec.briefing_version >= 9:
            for run in runs:
                run["stage"] = briefing_v9.STAGES[run["stage"]]
        files["run.json"] = json.dumps(runs, indent=2)
        files["facility.txt"] += (
            "\n\nIn run.json a null negative capture means the positive "
            "marker missed. Passage numbers start at 1 after positive capture."
        )
    return files


def contract(spec):
    if spec.closed:
        # Even an observe *action* is rejected. The read-only observe operation remains available.
        return {"reference": (), "schema": {"not": {}}, "ontology": {
            "family": guide.FAMILY, "stage": spec.closed, "mission": intro(spec), "devices": {},
        }}
    lab = spec.console_phase == "labs"
    core = spec.console_phase == "core"
    base = action_contract(scientific=True, firing_clock=core)
    refs = {r["type"]: r for r in base["reference"] if r["type"] in ("observe", "wait")}
    refs["wait"]["description"] = "Spend one action without advancing the simulation."
    if spec.progress.stage == "complete":
        refs["finish"] = {
            "type": "finish",
            "description": briefing_v9.SIGN_OFF if spec.briefing_version >= 9 else "Submit the recorded trials.",
            "example": {"type": "finish"},
        }
    if lab or spec.progress.can_return(spec.extension):
        target = "core" if lab else "lab"
        refs["move"] = {
            "type": "move",
            "description": f"Enter the {target}. Read facility.txt again.",
            "example": {"type": "move", "target": target},
        }
    devices = {}
    if core:
        devices[FIRING_CLOCK] = clock_device(spec)
    elif lab and not exhausted(spec):
        devices = guide.devices(spec.job is None, 7)
    if devices:
        name = FIRING_CLOCK if core else LABS[0]
        refs["configure"] = {
            "type": "configure",
            "description": "Store all settings. See controls.txt.",
            "example": devices[name]["examples"][0]["action"],
        }
        refs["operate"] = {
            "type": "operate",
            "description": "Operate a configured device with the logbook.",
            "example": {"type": "operate", "machine": name, "artifact": "logbook"},
        }
    guide._phase_schema(base["schema"], refs, spec.console_phase)
    for verb in ("configure", "operate"):
        if verb not in refs:
            continue
        ref = base["schema"]["discriminator"]["mapping"][verb]
        props = base["schema"]["$defs"][ref.rsplit("/", 1)[1]]["properties"]
        props["machine"]["enum"] = list(devices)
        if core and verb == "configure":
            props["settings"] = devices[FIRING_CLOCK]["settings"]["schema"]
    return {
        **base,
        "reference": tuple(refs.values()),
        "ontology": {
            "family": guide.FAMILY,
            "stage": briefing_v9.stage(spec) if spec.briefing_version >= 9 else spec.progress.stage,
            "mission": intro(spec),
            "calculator": "exact fractions",
            "devices": devices,
        },
    }
