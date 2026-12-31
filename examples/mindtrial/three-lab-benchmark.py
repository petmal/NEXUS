#!/usr/bin/env python3
"""Compile and supervise the NEXUS three-lab benchmark on a Linux host."""

import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

from benchmark import archive, ledger, render, runtime, supervisor, upgrade


def positive(value):
    result = int(value)
    if result < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return result


def parse(argv):
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    for name in ("plan", "preflight", "run", "resume", "status", "pause", "verify", "export",
                 "settle", "close", "release", "repair", "requeue", "upgrade", "scope-opening",
                 "revise-glm", "extend-study", "finish-study"):
        p = sub.add_parser(name)
        if name != "plan":
            p.add_argument("--state-dir", type=Path, required=True)
        if name in ("plan", "preflight"):
            p.add_argument("--limits", type=Path, required=name == "preflight", help="private JSON object of USD caps by wallet")
            p.add_argument("--image", help="existing image built from this commit")
        if name == "preflight":
            p.add_argument("--output-root", type=Path,
                           default=Path(os.getenv("OUTPUT_ROOT") or Path.home() / "Downloads"))
            p.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
        if name in ("run", "resume"):
            p.add_argument("--approve", required=True, help="paid approval digest from preflight")
            p.add_argument("--max-new", type=positive, help="count all starts including the control")
            p.add_argument("--through-stage", type=int, choices=range(1, 6), default=5)
        if name in ("settle", "close", "repair", "requeue"):
            p.add_argument("slot")
        if name == "settle":
            p.add_argument("number", type=positive)
            p.add_argument("usd")
        if name == "release":
            p.add_argument("scope")
        if name == "verify":
            p.add_argument("--zip", type=Path)
        if name == "upgrade":
            p.add_argument("--from-digest", required=True, help="original preflight digest")
            p.add_argument("--settle", nargs=3, metavar=("SLOT", "NUMBER", "USD"))
        if name == "scope-opening":
            p.add_argument("--from-digest", required=True, help="recovery approval digest")
        if name == "revise-glm":
            p.add_argument("--from-digest", required=True, help="restricted opening approval digest")
            p.add_argument("--openrouter-limit", required=True, help="revised total OpenRouter allocation in USD")
        if name == "extend-study":
            p.add_argument("--from-digest", required=True, help="GLM replacement approval digest")
            p.add_argument("--opening-digest", required=True, help="expected settled Stage 1 decisions and attempts")
            p.add_argument("--settle", action="append", default=[], nargs=3, metavar=("SLOT", "NUMBER", "USD"))
        if name == "finish-study":
            p.add_argument("--from-digest", required=True, help="continuation approval digest")
            p.add_argument("--progress-digest", required=True, help="reviewed decisions and starts")
            p.add_argument("--xai-limit", required=True, help="total xAI allocation in USD")
            p.add_argument("--mistral-limit", required=True, help="total Mistral allocation in USD")
    return cli.parse_args(argv)


def private(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError("use a dedicated private state directory, mode 0700")


def compile_plan(args, matrix, root=None):
    caps = ledger.limits(matrix, args.limits)
    if not root:
        planned = {"limits": caps, "renders": render.compile_matrix(matrix, args.image or "nexus:plan")}
        supervisor.display(supervisor.report(ledger.new_state(matrix, planned, "plan"), 0), True)
        for k, p in matrix["presets"].items():
            run, = p["provider_config"]["runs"]
            print(k, p["wallet"], run["model"], p["effort"])
        print("Compiled", len(planned["renders"]), "inputs. Preview digest", ledger.digest(planned))
        return 0
    output_root = args.output_root.expanduser().resolve()
    if root == output_root or root in output_root.parents or output_root in root.parents:
        raise ValueError("use separate state and export trees")
    output_root.mkdir(parents=True, exist_ok=True)
    runtime.require_space(root, output_root, minimum=2 << 30)
    manifest = runtime.identity(args.image)
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ-") + os.urandom(4).hex()
    output = output_root / "NEXUS" / run_id
    private(output)
    manifest.update(limits=caps, workers=args.workers, created_at=datetime.now(UTC).isoformat(),
                    run_id=run_id, output=str(output), state_dir=str(root),
                    renders=render.compile_matrix(matrix, manifest["image"]))
    state = ledger.new_state(matrix, manifest, run_id)
    initial = supervisor.report(state, time.time())
    supervisor.display(initial, True)
    if any(x["state"] == "HOLD" for x in [*initial["budget"]["wallets"].values(),
                                           initial["budget"]["totals"]]):
        raise ValueError("starting commitments exceed limits")
    manifest["checks"] = runtime.preflight(root, matrix, manifest)
    ledger.save(root / "manifest.json", manifest)
    print("No paid requests. Passed", manifest["checks"])
    print("Paid approval digest", ledger.digest(manifest))
    return 0


def approved_matrix(manifest):
    matrix = render.load_matrix(runtime.MATRIX)
    return render.revise_glm(matrix) if "glm_revision" in manifest else matrix


def check_frozen(root, manifest, matrix):
    if manifest["state_dir"] != str(root):
        raise ValueError("different state directory")
    prior = manifest.get("prior")
    actual = (runtime.identity(manifest["image"], image_revision=prior["nexus_commit"])
              if prior else runtime.identity(manifest["image"]))
    for k, value in actual.items():
        if k != "modules" and manifest.get(k) != value:
            raise ValueError(f"{k} changed since preflight")
    if matrix != approved_matrix(manifest) or render.compile_matrix(matrix, manifest["image"]) != manifest["renders"]:
        raise ValueError("input change since preflight")
    runtime.require_space(root, Path(manifest["output"]))


def upgrade_original(root, db, state, args):
    previous = json.loads((root / "manifest.json").read_bytes())
    if ledger.digest(previous) != args.from_digest:
        raise ValueError("original approval does not match this run")
    prior = state["manifest"].get("prior")
    if prior:
        if prior["approval"] != args.from_digest:
            raise ValueError("upgrade belongs to another run")
        print("Already upgraded. No new decisions or settlements.")
        check_frozen(root, state["manifest"], state["matrix"])
        supervisor.verify_finished(root, state)
    else:
        upgrade.apply(root, db, state, previous, args.settle)


def upgrade_run(root, db, state, args):
    if "completion" in state["manifest"] and args.action != "finish-study":
        raise ValueError("study already approved for completion")
    if "continuation" in state["manifest"] and args.action not in ("extend-study", "finish-study"):
        raise ValueError("study already extended beyond the opening")
    if args.action in ("scope-opening", "revise-glm", "extend-study", "finish-study"):
        if args.action == "finish-study":
            backup = root / "ledger.before-completion.db"
            changed = upgrade.finish_study(root, state, args.from_digest, args.progress_digest,
                                           args.xai_limit, args.mistral_limit)
        elif args.action == "extend-study":
            backup = root / "ledger.before-continuation.db"
            changed = upgrade.extend_study(root, state, args.from_digest, args.opening_digest, args.settle)
        elif args.action == "revise-glm":
            backup = root / "ledger.before-glm-revision.db"
            changed = upgrade.revise_glm(root, state, args.from_digest, args.openrouter_limit)
        else:
            backup = root / "ledger.before-opening.db"
            changed = upgrade.scope_opening(root, state, args.from_digest)
        check_frozen(root, state["manifest"], state["matrix"])
        supervisor.verify_finished(root, state)
        if changed:
            upgrade.backup_and_commit(db, state, backup, args.action)
        if args.action == "finish-study":
            print("Paid scope restricted to", *state["manifest"]["completion"]["slots"])
        elif args.action == "extend-study":
            print("Verified Stage 1 results and settlements. Paid scope covers remaining games in Stages 2-5.")
        else:
            print("Paid scope restricted to", *state["manifest"]["opening_slots"])
    else:
        backup = root / "ledger.before-upgrade.db"
        upgrade_original(root, db, state, args)
    supervisor.checkpoints(db, state, final=True)
    supervisor.display(supervisor.report(state, time.time(), root / "progress.json"), True)
    for slot, row in state["slots"].items():
        if row["state"] in {"waiting", "held"}:
            print(slot, row["state"], row["reason"])
    print("No paid requests. Ledger backup", backup)
    print("Paid approval digest", ledger.digest(state["manifest"]))
    return 0


def maintain(root, db, state, args):
    """Offline decisions never create an eligible replacement for a held submission."""
    if args.action == "verify":
        if args.zip:
            print("Verified", archive.verify(args.zip)["archive_id"])
        else:
            check_frozen(root, state["manifest"], state["matrix"])
            upgrade.check_completion(state)
            supervisor.verify_finished(root, state)
            pending = sum(a["state"] != "finished" for a in state["attempts"])
            print("Verified completed evidence. Outstanding attempts", pending)
            return 2 if pending else 0
        return 0
    if args.action == "settle":
        if "continuation" in state["manifest"] and ledger.games(state)[args.slot].get("stage", 1) == 1:
            raise ValueError("Stage 1 and control charges are frozen")
        record, = [a for a in state["attempts"] if a["slot"] == args.slot and a["number"] == args.number]
        if record["state"] in ledger.ACTIVE:
            raise ValueError("cannot settle an active attempt")
        record["settled"] = str(ledger.money(args.usd))
    elif args.action == "requeue":
        a = ledger.last(state, args.slot)
        row = state["slots"][args.slot]
        if not a or row["state"] != "held" or not a.get("unpaid") or ledger.money(a.get("settled", 0)):
            raise ValueError("only proven pre-provider setup failures can be requeued")
        row.update(state="pending", reason="setup_corrected", deadline=None)
        if args.slot == "control" and state["holds"].get("all") == "control_failed":
            del state["holds"]["all"]
    elif args.action == "close":
        row = state["slots"][args.slot]
        if row["state"] == "quarantined" and args.slot != "control":
            a = ledger.last(state, args.slot)
            if "settled" not in a or supervisor.running(a):
                raise ValueError("settle the missing charge and confirm worker exit before closing")
            a["state"] = "abandoned"
            row["state"] = "held"
        if row["state"] not in ("held", "waiting") or args.slot == "control":
            raise ValueError("only a held game or waiting replacement can close unscored")
        row.update(state="unscored", reason="operator_closed", deadline=None)
    elif args.action == "repair":
        a = ledger.last(state, args.slot)
        if not a or a["state"] != "quarantined":
            raise ValueError("repair only rechecks a quarantined attempt")
        check_frozen(root, state["manifest"], state["matrix"])
        supervisor.reconcile_exit(root, db, state, a, time.time())
        if a["state"] == "quarantined":
            return 3
    elif args.action == "release":
        if args.scope not in state["holds"] or state["holds"][args.scope] == "control_failed":
            raise ValueError("no releasable hold")
        if any(v["state"] == "quarantined" for v in state["slots"].values()):
            raise ValueError("repair quarantined evidence first")
        del state["holds"][args.scope]
    ledger.commit(db, state, args.action, getattr(args, "slot", ""))
    if args.action in {"export", "settle", "close", "repair"}:
        supervisor.checkpoints(db, state, final=True)
    supervisor.display(supervisor.report(state, time.time(), root / "progress.json"), True)
    return 0


def main(argv=None):
    if sys.version_info < (3, 12):
        raise ValueError("Python 3.12 or newer required")
    os.umask(0o077)
    args = parse(argv)
    if args.action == "plan":
        return compile_plan(args, render.load_matrix(runtime.MATRIX))
    root = args.state_dir.expanduser().resolve()
    if args.action == "status":
        progress = json.loads((root / "progress.json").read_bytes())
        if time.time() - progress["updated"] > 120:
            print("Snapshot older than two minutes")
        supervisor.display(progress, True)
        return 0
    if args.action == "pause":
        if not (root / "ledger.db").exists():
            raise ValueError("no run to pause")
        (root / "pause").touch()
        print("Pause requested. Active starts will drain.")
        return 0
    if args.action != "preflight" and not (root / "manifest.json").exists():
        raise ValueError("run a credential-free preflight first")
    private(root)
    with ledger.writer(root) as db:
        state = ledger.load(db)
        if args.action == "preflight":
            if state:
                raise ValueError("run already exists. Use resume")
            (root / "manifest.json").unlink(missing_ok=True)
            return compile_plan(args, render.load_matrix(runtime.MATRIX), root)
        if args.action not in ("run", "resume"):
            if not state:
                raise ValueError("run not initialized")
            if args.action in {"upgrade", "scope-opening", "revise-glm", "extend-study", "finish-study"}:
                return upgrade_run(root, db, state, args)
            return maintain(root, db, state, args)
        manifest = json.loads((root / "manifest.json").read_bytes())
        if state and "prior" in state["manifest"]:
            if state["manifest"]["prior"]["approval"] != ledger.digest(manifest):
                raise ValueError("original preflight changed after upgrade")
            manifest = state["manifest"]
        if ledger.digest(manifest) != args.approve:
            raise ValueError("approval does not match this preflight")
        if bool(state) != (args.action == "resume"):
            raise ValueError("run initializes once. Use resume only for an existing run")
        matrix = approved_matrix(manifest)
        if state and (manifest != state["manifest"] or matrix != state["matrix"]):
            raise ValueError("ledger does not match preflight")
        if "continuation" in manifest and upgrade.opening_digest(state) != manifest["continuation"]["opening_digest"]:
            raise ValueError("Stage 1 results or settlements changed after extension")
        if state:
            upgrade.check_completion(state)
        (root / "pause").unlink(missing_ok=True)
        check_frozen(root, manifest, matrix)
        missing = [w["key_env"] for w in matrix["budget"]["wallets"].values()
                   if not os.getenv(w["key_env"], "").strip()]
        if missing:
            raise ValueError("missing required keys " + ", ".join(missing))
        if not state:
            state = ledger.new_state(matrix, manifest, manifest["run_id"])
            ledger.commit(db, state, "initialize")
        else:
            supervisor.recover(root, db, state)
        return supervisor.cycle(root, db, state, max_new=args.max_new, until_stage=args.through_stage)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, sqlite3.Error, subprocess.SubprocessError) as exc:
        sys.exit(f"Benchmark stopped. {exc}")
