"""Private, source-bound research bundles for one session.

The destination contains the compiled world and its verifier secret. It must not
be mounted into the player sandbox. Exchange/trace journals survive ordinary
process interruption; only a closed manifest claims a finished export.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import logging
import os
import platform
import tempfile
from io import StringIO
from pathlib import Path
from threading import Lock

from nexus.engine.canonical import canonical_bytes, canonical_hash
from nexus.engine.replay import replay
from nexus.io import parse_trace
from nexus.models.episode import PrivateEpisode
from nexus.models.events import TraceRecord
from nexus.models.world import TerminalStatus
from nexus.presentation import public_input_binding
from nexus.provenance import source_digest
from nexus.protocol.public_transcript import VERSION as TRANSCRIPT_VERSION
from nexus.protocol.public_transcript import PublicTranscript

VERSION = "nexus-audit-bundle-v1"
FILES = ("private.json", "binding.json", "exchanges.jsonl", "trace.jsonl", "outcome.json")
REQUEST_COUNTERS = ("invalid_actions", "duplicate_requests", "protocol_conflicts")


def _world_binding(episode) -> dict:
    """Facts derivable from the compiled world, unlike host/provider provenance."""
    return {
        "version": VERSION,
        "episode_id": episode.public.episode_id,
        "protocol_version": episode.public.protocol_version,
        **public_input_binding(episode.public),
        "generation_metadata": episode.generation_metadata.model_dump(mode="json"),
        "initial_state_sha256": canonical_hash(episode.public.initial_state),
    }


def _verify_game_outcome(episode, records, outcome):
    """Recompute game-derived diagnostics; free requests require a separate audit.

    Accepted actions cannot establish invalid/retry/conflict or construction-check
    counts. Preserve that boundary even when a transcript claims full coverage.
    """
    from nexus.protocol.session import Session

    reconstructed = Session(episode)
    for record in records:
        if not reconstructed.act(reconstructed.state.turn, record.action).ok:
            raise ValueError("audit session reconstruction mismatch")
    if outcome["evaluator_finalized"]:
        reconstructed.finalize_attempt()
    expected = reconstructed.operator_snapshot()
    for field in ("world", "status", "performance", "evidence_witnesses", "physical_continuation"):
        if field not in outcome:
            raise ValueError(f"audit {field} mismatch: missing field")
        actual, wanted = outcome[field], expected[field]
        if field == "performance" and isinstance(actual, dict) and isinstance(wanted, dict):
            actual, wanted = dict(actual), dict(wanted)
            if actual.get("actions_used") != len(records):
                raise ValueError("audit performance mismatch: actions_used differs from journal length")
            for name in REQUEST_COUNTERS:
                value = actual.pop(name, None)
                if type(value) is not int or value < 0:
                    raise ValueError(f"audit performance mismatch: invalid {name}")
                wanted.pop(name)
        if canonical_bytes(actual) != canonical_bytes(wanted):
            raise ValueError(f"audit {field} mismatch")
    return expected


def _atomic_json(path: Path, value: object) -> None:
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as handle:
            temporary = Path(handle.name)
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class AuditRecorder:
    """Single writer for a new operator-owned directory; never overwrites a run."""

    def __init__(self, session, directory: Path, transcript: PublicTranscript | None = None):
        self.session = session
        self.directory = Path(directory)
        self.transcript = transcript if transcript is not None else session.public_transcript
        if self.transcript.sink is not None:
            raise ValueError("this transcript already has an audit recorder")
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=False)
        self._lock = Lock()
        self._coverage = None
        self._cursor = 0
        self._closed = False
        self._write_error = False
        episode = session.episode
        binding = {
            **_world_binding(episode),
            "runtime_source_sha256": source_digest(),
            "python_version": platform.python_version(),
            "provider_identity": None,
            "scope": "One local NEXUS session; provider identity, inference settings and billing belong to the external harness.",
        }
        _atomic_json(self.directory / "private.json", episode.model_dump(mode="json"))
        _atomic_json(self.directory / "binding.json", binding)
        for name in ("exchanges.jsonl", "trace.jsonl"):
            with (self.directory / name).open("x", encoding="utf-8"):
                pass
            (self.directory / name).chmod(0o600)
        _atomic_json(self.directory / "manifest.json", {"version": VERSION, "closed": False})
        self.checkpoint()
        self.transcript.attach(self._append_exchange)

    def _append_exchange(self, encoded: str) -> None:
        with self._lock:
            if self._closed:
                raise OSError("audit recorder is closed")
            try:
                with (self.directory / "exchanges.jsonl").open("a", encoding="utf-8") as handle:
                    handle.write(encoded + "\n")
            except OSError:
                self._write_error = True
                raise

    def checkpoint(self) -> None:
        # Session calls can hold the session lock while writing an exchange.
        # Do not hold the writer lock while requesting a snapshot.
        with self._lock:
            if self._closed:
                return
            start = self._cursor
        records = self.session.trace_snapshot(start=start)
        with self._lock:
            if self._closed:
                return
            try:
                with (self.directory / "trace.jsonl").open("a", encoding="utf-8") as handle:
                    for record in records[self._cursor - start :]:
                        handle.write(record.model_dump_json() + "\n")
                        self._cursor += 1
            except OSError:
                self._write_error = True
                raise

    def close(self) -> None:
        if self._closed:
            return
        self.checkpoint()
        state, trace, outcome = self.session.audit_snapshot()
        outcome.update(
            canonical_state_sha256=canonical_hash(state),
            trace_state_sha256=canonical_hash(replay(self.session.episode, list(trace))),
        )
        _atomic_json(self.directory / "outcome.json", outcome)
        # Detach before taking the writer lock. A sink runs under the transcript
        # lock and can be waiting for the writer. Retain coverage for a failed close.
        if self._coverage is None:
            self._coverage = self.transcript.detach(self._append_exchange)
        transcript = self._coverage
        with self._lock:
            manifest = {
                "version": VERSION,
                "closed": True,
                "complete": transcript["complete"] and not self._write_error,
                "exchange_count": transcript["exchange_count"],
                "exchanges_seen": transcript["exchanges_seen"],
                "accepted_actions": len(trace),
                "transcript_version": transcript["version"],
                "files_sha256": {
                    name: _file_digest(self.directory / name)
                    for name in FILES
                },
                "scope": "Private operator bundle. Checksums detect changed bytes, not external authenticity. A missing closed manifest denotes an interrupted export.",
            }
            _atomic_json(self.directory / "manifest.json", manifest)
            self._closed = True

    def checkpoint_safely(self) -> None:
        """Keep recording failures out of the player action response."""
        try:
            self.checkpoint()
        except OSError:
            logging.getLogger("nexus.operator").exception("audit trace write failed")


def _file_digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _checked_text(path: Path, checksums: dict[str, str]) -> str:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != checksums[path.name]:
        raise ValueError(f"audit file checksum mismatch: {path.name}")
    return raw.decode("utf-8")


def _verify_exchanges(path: Path, manifest: dict) -> int:
    """Hash the journal as we check its order. Keep only one exchange in memory."""
    digest = hashlib.sha256()
    seen = manifest["exchanges_seen"]
    count = previous = 0
    with path.open("rb") as handle:
        for line in handle:
            digest.update(line)
            exchange = json.loads(line.decode("utf-8"))
            sequence = exchange.get("sequence") if isinstance(exchange, dict) else None
            if type(sequence) is not int or not previous < sequence <= seen:
                raise ValueError("audit exchange sequence mismatch")
            previous = sequence
            count += 1
    if digest.hexdigest() != manifest["files_sha256"][path.name]:
        raise ValueError(f"audit file checksum mismatch: {path.name}")
    if count != manifest["exchange_count"]:
        raise ValueError("audit record count mismatch")
    # Strictly increasing integers in [1, seen] give full coverage iff the counts match.
    if manifest["complete"] and count != seen:
        raise ValueError("audit complete flag contradicts exchange coverage")
    return count


@dataclasses.dataclass(frozen=True)
class VerifiedAudit:
    """Operator-only inputs. Only the summary belongs in the verification response."""

    summary: dict
    episode: PrivateEpisode = dataclasses.field(repr=False)
    trace: list[TraceRecord] = dataclasses.field(repr=False)


def verify_bundle(directory: Path) -> dict:
    """Verify the game and capture integrity, excluding public response semantics and provider settings."""
    return load_verified_audit(directory).summary


def load_verified_audit(directory: Path) -> VerifiedAudit:
    """Return the same episode and committed actions used for checksum and replay checks."""
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if (
        not isinstance(manifest, dict)
        or manifest.get("version") != VERSION
        or manifest.get("closed") is not True
    ):
        raise ValueError("audit bundle is unsupported or not closed; retain it as partial evidence")
    checksums = manifest.get("files_sha256")
    if not isinstance(checksums, dict) or set(checksums) != set(FILES):
        raise ValueError("audit bundle has an invalid file inventory")
    for name in FILES:
        if (directory / name).is_symlink():
            raise ValueError(f"audit file checksum mismatch: {name}")
    binding = json.loads(_checked_text(directory / "binding.json", checksums))
    if binding["runtime_source_sha256"] != source_digest():
        raise ValueError("audit runtime source differs; use the recorded NEXUS revision")
    episode = PrivateEpisode.model_validate_json(_checked_text(directory / "private.json", checksums))
    for key, expected in _world_binding(episode).items():
        if key not in binding or canonical_bytes(binding[key]) != canonical_bytes(expected):
            raise ValueError(f"audit world binding mismatch: {key}")
    if (
        type(manifest.get("complete")) is not bool
        or manifest.get("transcript_version") != TRANSCRIPT_VERSION
    ):
        raise ValueError("audit manifest has invalid capture flag or transcript version")
    for key in ("accepted_actions", "exchange_count", "exchanges_seen"):
        if type(manifest.get(key)) is not int or manifest[key] < 0:
            raise ValueError(f"audit manifest has invalid {key}")
    exchange_count = _verify_exchanges(directory / "exchanges.jsonl", manifest)
    records = parse_trace(StringIO(_checked_text(directory / "trace.jsonl", checksums)))
    if len(records) != manifest["accepted_actions"]:
        raise ValueError("audit record count mismatch")
    first_turn = episode.public.initial_state.turn + 1
    if any(record.turn != turn for turn, record in enumerate(records, first_turn)):
        raise ValueError("audit journal must contain only committed actions in turn order")
    state = replay(episode, records)
    outcome = json.loads(_checked_text(directory / "outcome.json", checksums))
    if type(outcome.get("evaluator_finalized")) is not bool:
        raise ValueError("audit evaluator_finalized must be boolean")
    if canonical_hash(state) != outcome["trace_state_sha256"]:
        raise ValueError("audit trace state mismatch")
    if outcome["evaluator_finalized"] and state.terminal_status == TerminalStatus.ACTIVE:
        state.terminal_status = TerminalStatus.FAILED
    if canonical_hash(state) != outcome["canonical_state_sha256"]:
        raise ValueError("audit lifecycle state mismatch")
    verified_outcome = _verify_game_outcome(episode, records, outcome)
    summary = {
        "version": VERSION,
        "episode_id": episode.public.episode_id,
        "trace_replay_verified": True,
        "receipt_verification": "original_secret_verified"
        if any(r.victory_code for r in records)
        else "no_receipt_in_trace",
        "public_capture_complete": manifest["complete"],
        "public_responses_semantically_verified": False,
        "game_metrics_verified": True,
        "world_qualification_rechecked": False,
        "unverified_outcome_fields": [
            *(f"performance.{name}" for name in REQUEST_COUNTERS),
            "assistance", "provider_stop_reason", "receipt_validation",
        ],
        "accepted_actions": len(records),
        "exchange_count": exchange_count,
        "world_status": state.terminal_status.value,
        "physical_continuation": verified_outcome["physical_continuation"],
    }
    return VerifiedAudit(summary, episode, records)
