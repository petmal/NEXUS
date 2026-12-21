"""Public-evidence accounting per decision, and private scoring after the session."""

from fractions import Fraction
from functools import lru_cache

from . import orbit_pair, precision, runtime
from .installation import LABS, catalogue, winners
from .qualification import ALL, Posterior
from .schema import Run


@lru_cache(maxsize=256)
def eligible(job, divisions, width):
    """Account for the public guarantee that the precision job is playable."""
    return tuple(w for w in ALL if precision.schedules(job, w, divisions, Fraction(width)))


@lru_cache(maxsize=1024)
def signatures(job, divisions, width, start, transfer):
    """Equivalence by the complete sets of successful physical schedules."""
    second = precision.transfer_job(job) if transfer else None
    return {
        w: (
            winners(job, w) if start == "ordinary" else None,
            precision.schedules(job, w, divisions, Fraction(width)),
            precision.schedules(second, w, divisions, Fraction(width)) if second else None,
        )
        for w in eligible(job, divisions, width)
    }


@lru_cache(maxsize=1024)
def classes(job, laws, divisions, width, start, transfer):
    jobs = (job,) if job else catalogue(multi_charge=True, orbit=None)
    targets = [
        target
        for track in jobs
        for w, target in signatures(track, divisions, width, start, transfer).items()
        if w in laws
    ]
    return len(targets), len(set(targets))


def _run(item):
    # The reserve monitor reports after the primary shot has been judged.
    return Run.model_validate({k: v for k, v in item.sample.items() if k != "reserve_period_ticks"})


class SeriesBelief:
    """Count candidate installations. One schedule cannot represent a multi-trial policy."""

    def __init__(self, spec):
        self.rules = spec.extension
        self.prior = Posterior(spec.job, spec.disclosed, multi_charge=True)
        if self.rules.challenge:
            # This operator diagnostic asks only whether the two rival laws are separated.
            self.prior.worlds = orbit_pair.LAWS
        elif spec.job is not None:
            self.admit()

    def admit(self):
        p = self.prior
        possible = eligible(p.job, self.rules.divisions, self.rules.negative_width)
        p.worlds = tuple(w for w in p.worlds if w in possible)

    def counts(self):
        p = self.prior
        r = self.rules
        if r.challenge:
            # Both arms have identical primary winners. Only reserve can split them.
            reserve = precision.transfer_job(p.job)
            return len(p.worlds), len({precision.winners(reserve, w, r) for w in p.worlds})
        return classes(p.job, p.worlds, r.divisions, r.negative_width, r.start, r.transfer)

    def observe(self, item):
        if item.instrument == "run":
            run = _run(item)
            p = self.prior
            job = precision.transfer_job(p.job) if run.stage == "transfer" else p.job
            p.worlds = tuple(
                w for w in p.worlds if precision.fire(job, w, run.stage, run.settings, self.rules) == run
            )
            period = item.sample.get("reserve_period_ticks")
            measured = (
                self.rules.reserve_period == "measured" and run.stage == "precision" and run.negative_captured
            )
            if (period is not None) != bool(measured):
                raise ValueError("unexpected or missing reserve period reading")
            if period is not None:
                reserve = precision.transfer_job(p.job)
                p.worlds = tuple(w for w in p.worlds if str(reserve.period_for(w.orbit)) == period)
            if not p.worlds:
                raise ValueError("run feedback contradicts every compatible installation")
        else:
            self.prior.observe(item)
            if item.instrument == "transfer":
                self.admit()

    def exclude_target(self, candidate):
        # No new physical information at finish. Each run was already observed.
        pass

    def evidence(self, run):
        p = self.prior
        job = precision.transfer_job(p.job) if run.stage == "transfer" else p.job
        choices = [
            winners(job, w) if run.stage == "ordinary" else precision.winners(job, w, self.rules)
            for w in p.worlds
        ]
        accepting = sum(run.settings in s for s in choices)
        return {
            "compatible_laws": len(choices),
            "common_schedules": len(frozenset.intersection(*choices)),
            "accepting_laws": accepting,
            "classification": (
                "guaranteed"
                if accepting == len(choices)
                else "compatible"
                if accepting
                else "contradicted"
            ),
        }


def decisions(spec, trace):
    belief = SeriesBelief(spec.data())
    experiments, shots, visits = [], [], []
    handoff = forecast = None
    seen = set()
    for record in trace:
        action = record.action
        item = runtime.measurement(record)
        if action.type == "move" and action.target == "lab":
            visits.append(
                {"turn": record.turn, "after_miss": any(s["stage"] == "precision" for s in shots)}
            )
        elif runtime.is_handoff(action) and handoff is None:
            before = belief.counts()[0]
            if item is not None:
                belief.observe(item)
            handoff = {
                "turn": record.turn,
                "worlds_before_reveal": before,
                "compatible_laws": len(belief.prior.worlds),
            }
        elif item is not None and item.instrument in LABS:
            before = belief.counts()[0]
            belief.observe(item)
            sample = item.sample
            key = (item.instrument, tuple(sample["settings"]), tuple(sample["preparation"]))
            experiments.append(
                {
                    "turn": record.turn,
                    **sample,
                    "new_setting": key not in seen,
                    "visit": len(visits),
                    "worlds_before": before,
                    "worlds_after": belief.counts()[0],
                }
            )
            seen.add(key)
        elif item is not None and item.instrument == "run":
            run = _run(item)
            retry = run.stage == "precision" and shots and shots[-1]["stage"] == "precision"
            shots.append(
                {
                    "turn": record.turn,
                    **item.sample,
                    "correct": bool(run.negative_captured),
                    "changed_setting": run.settings != tuple(shots[-1]["settings"]) if retry else None,
                    "readings": len(experiments),
                    "evidence": belief.evidence(run),
                }
            )
            belief.observe(item)
        elif action.type == "operate" and action.machine == runtime.FIRING_CLOCK:
            forecast = runtime.result_of(record)["progress"]["forecast"]

    def results(stage):
        return [r["correct"] for r in shots if r["stage"] == stage]

    fine = results("precision")
    return {
        "series_version": "three-lab-series-v1",
        **({"orbit_pair": orbit_pair.diagnostics(experiments, shots)} if belief.rules.challenge else {}),
        "extension": belief.rules.model_dump(mode="json"),
        "experiments": experiments,
        "handoff": handoff,
        "visits": visits,
        "first_commit": shots[0] if shots else None,
        "shots": shots,
        "ordinary": next(iter(results("ordinary")), None),
        "precision_first": fine[0] if fine else None,
        "precision_recovered": any(fine[1:]) if len(fine) > 1 else None,
        "transfer": next(iter(results("transfer")), None),
        "forecast": forecast,
        "remaining_laws": len(belief.prior.worlds),
    }


def score_forecast(law, values):
    if values is None:
        return None
    predicted = precision.check_forecast(values)
    return dict(
        zip(
            LABS,
            (x == y for x, y in zip(predicted, precision.predictions(law), strict=True)),
            strict=True,
        )
    )
