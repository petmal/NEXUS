"""State transitions for the linked trials. The engine charges every accepted command."""

from nexus.models.actions import FIRING_CLOCK
from nexus.models.events import EngineEvent

from . import guide, precision
from .installation import LABS
from .schema import Progress


def check_device(book, rules, machine):
    if machine not in LABS:
        return
    if book.core_job is not None and book.progress.extra_readings >= rules.readings:
        raise ValueError("no extra measurements remain. Use move core")


def check_settings(book, rules, machine, settings):
    check_device(book, rules, machine)
    stage = book.progress.stage
    if machine != FIRING_CLOCK or stage == "ordinary":
        guide.validate(machine, settings, 8)
    elif stage == "forecast":
        precision.check_forecast(settings)
    else:
        precision.launch(settings, rules.divisions)


def enter(episode, state, origin, book):
    spec = episode.public.investigation.data()
    rules = spec.extension
    first_entry = book.core_job is None
    if origin == "core":
        if not book.progress.can_return(rules):
            if spec.briefing_version >= 9:
                raise ValueError("the lab is locked. See facility.txt")
            raise ValueError("the lab is locked for this trial")
        for name in LABS:
            state.machines[name].uses_remaining = rules.readings - book.progress.extra_readings
        book = book.model_copy(update={"phase": "labs"})
    else:
        if first_entry:
            # The engine has charged the move. Expire only the unused part of
            # the extension, preserving every unspent action in the original shift.
            if rules.extra_lab_actions:
                state.resources.actions_remaining -= min(rules.extra_lab_actions, rules.entry_deadline - state.turn)
            job = spec.job or episode.investigation_truth.data().sealed_job
            book = book.model_copy(
                update={"core_job": job, "progress": book.progress.model_copy(update={"entered": True})}
            )
            state.resources.deadline = 23 if rules.start == "ordinary" else None
        book = book.model_copy(update={"phase": "core", "priming_shot": ()})
    state.artifacts["logbook"].payload = book.model_dump(mode="json")
    events = []
    if first_entry and spec.job is None:
        events.append(
            EngineEvent(type="work_order", details={"job": guide.card(book.core_job, briefing_version=spec.briefing_version)})
        )
    return tuple(events)


def operate_clock(book, law, rules, settings):
    progress = book.progress
    if progress.stage == "forecast":
        precision.check_forecast(settings)
        updated = progress.model_copy(update={"stage": "complete", "forecast": settings})
        return book.model_copy(update={"progress": updated, "phase": "fired"})

    job = book.core_job
    period = None
    run = precision.fire(job, law, progress.stage, settings, rules)
    if run.stage == "ordinary":
        stage = "precision" if run.negative_captured else "complete"
    elif (
        run.stage == "precision" and not run.negative_captured and progress.attempts + 1 < rules.attempts
    ):
        stage = "precision"
    elif run.stage == "precision" and run.negative_captured and rules.transfer:
        stage = "transfer"
        job = precision.transfer_job(job)
        if rules.reserve_period == "measured":
            period = str(job.period_for(law.orbit))
    else:
        stage = "forecast" if rules.forecast else "complete"

    progress = progress.model_copy(update={"stage": stage, "runs": (*progress.runs, run)})
    return book.model_copy(
        update={
            "progress": progress,
            "core_job": job,
            "reserve_period_ticks": period,
            "phase": "fired" if stage == "complete" else "core",
        }
    )


def accepted(progress: Progress, rules):
    return (
        progress.stage == "complete"
        and bool(progress.runs)
        and progress.runs[-1].stage == ("transfer" if rules.transfer else "precision")
        and progress.runs[-1].negative_captured is True
    )


def route(job, law, rules):
    """One winning sequence given a calibrated law and the first job."""
    from nexus.models.actions import ConfigureAction, FinishAction
    from .installation import winners
    from .runtime import operate

    decisions = []
    if rules.start == "ordinary":
        decisions.append(min(winners(job, law)))
    decisions.append(min(precision.winners(job, law, rules)))
    if rules.transfer:
        decisions.append(min(precision.winners(precision.transfer_job(job), law, rules)))
    if rules.forecast:
        decisions.append(precision.report_settings(law))
    for settings in decisions:
        yield ConfigureAction(machine=FIRING_CLOCK, settings=settings)
        yield operate(FIRING_CLOCK)
    yield FinishAction()
