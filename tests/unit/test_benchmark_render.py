"""The benchmark compiler must be safe before any provider or daemon exists."""

import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "examples/mindtrial"
RECIPE = ROOT / "docs/NEXUS-three-lab-matrix-v1.json"
HOST = runpy.run_path(str(EXAMPLES / "benchmark/render.py"))
IMAGE = "sha256:" + "a" * 64


def read(directory):
    settings = json.loads((directory / "config.yaml").read_bytes())["config"]
    suite = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]
    return settings, suite


def test_offline_compiler_renders_one_isolated_session_per_slot(tmp_path, monkeypatch):
    matrix = HOST["load_matrix"](RECIPE)
    # Hashing ordered assignments and unordered fields must survive a saved manifest.
    frozen = json.dumps(matrix, sort_keys=True)
    for wallet in matrix["budget"]["wallets"].values():
        monkeypatch.setenv(wallet["key_env"], "must-never-leak")
    hashes = HOST["compile_matrix"](json.loads(frozen), IMAGE)
    assert len(hashes) == len(set(hashes.values())) == 161
    games = matrix["assignments"]
    legacy = HOST["compile_matrix"](matrix, IMAGE, legacy=True)
    assert {s for s in hashes if legacy[s] != hashes[s]} == {
        g["slot"] for g in games if g["preset"] in {"pro", "ds"}
    }
    assert len({g["task"] for g in games}) == 10
    assert len({g["pair"] for g in games}) == 80
    assert [sum(g["stage"] == i for g in games) for i in range(1, 6)] == [38] * 4 + [8]
    for key, preset in matrix["presets"].items():
        assigned = [g for g in games if g["preset"] == key]
        starts = [g["seed"] for g in assigned[:4]]
        assert set(starts) == {1445, 1447, 936, 938}
        assert [g["seed"] for g in assigned[4:8]] == starts[::-1]
        assert [g["law"] for g in assigned[8:]] == (["A", "B"] if preset["orbit"] else [])
    for game in (HOST["CONTROL"], *games):
        target = tmp_path / game["slot"]
        HOST["render"](target, matrix, game, IMAGE)
        assert HOST["fingerprint"](target) == hashes[game["slot"]]
        assert not list((target / "results").iterdir())
        assert (target / "private-audits").stat().st_mode & 0o777 == 0o700
        cfg, suite = read(target)
        (provider,) = cfg["providers"]
        (run,) = provider["runs"]
        (task,) = suite["tasks"]
        (service,) = cfg["services"]
        assert task["name"] == game["task"] and task["disabled"] is False
        assert cfg["log-file"] == str(target / "results/execution.log")
        assert cfg["task-source"] == str(target / "tasks.yaml")
        assert cfg["output-dir"] == str(target / "results")
        assert cfg["output-basename"] == "mindtrial"
        assert provider["client-config"]["api-key"] == "" and "must-never-leak" not in str(cfg)
        assert provider["retry-policy"] == run["retry-policy"] == {"max-retry-attempts": 0}
        assert provider["max-parallel-requests-per-minute"] == 0
        assert not any("bind-mounts" in t for t in (*cfg["tools"], *cfg["validators"]))
        assert service["bind-mounts"] == [
            {"source": str(target / "private-audits"), "target": "/nexus-audits", "writable": True}
        ]
        assert suite["tool-selector"]["service-inputs"]["nexus"] == {
            "audit-dir": "/nexus-audits/{{ .Service.InstanceID }}"
        }
        world = task["tool-selector"]["service-inputs"]["nexus"]
        assert world["seed"] == str(game["seed"])
        if game["condition"] == "control":
            assert task["name"] == "NEXUS fresh-F05" and world["seed"] == "541"
            assert run["name"] == "luna-f05" and run["model-parameters"] == {"reasoning-summary": "auto"}
            assert suite["max-turns"] == 40
            assert suite["tool-selector"]["tools"] == [{"name": "nexus", "max-calls": 32}]
        else:
            if game["preset"] in {"pro", "ds"}:
                assert provider["client-config"].pop("request-timeout") == "15m"
            assert provider == matrix["presets"][game["preset"]]["provider_config"]
            assert suite["max-turns"] == 224
            assert suite["tool-selector"]["tools"] == [
                {"name": "nexus", "max-calls": 128}, {"name": "calculator", "max-calls": 96}
            ]
            options = json.loads(world["ontology-options"])
            assert options["briefing_version"] == 10
            assert options["extension"].get("challenge") == (
                "orbit-pair-v1" if game["condition"] == "orbit" else None
            )
    assert json.dumps(matrix, sort_keys=True) == frozen


@pytest.mark.parametrize(("stage", "index"), [("frontier", 0), ("orbit-pair", -8)])
def test_render_matches_shipped_unassisted_game_and_is_not_overwritten(tmp_path, stage, index):
    historical = runpy.run_path(str(EXAMPLES / "artifact-transfer-runner.py"))
    name = f"three-lab-{stage}"
    historical["prepare"](tmp_path / "old", "astra", name, IMAGE, ROOT / f"docs/{name}-matrix.json")
    old_cfg, old_suite = read(tmp_path / "old")
    matrix = HOST["load_matrix"](RECIPE)
    target = tmp_path / "new"
    game = matrix["assignments"][index]
    HOST["render"](target, matrix, game, IMAGE)
    cfg, suite = read(target)
    assert cfg["tools"] == old_cfg["tools"] and cfg["validators"] == old_cfg["validators"]
    assert suite["tool-selector"] == old_suite["tool-selector"]
    (task,) = suite["tasks"]
    original = old_suite["tasks"][0]
    original["name"] = task["name"]
    for row in (task, original):
        inputs = row["tool-selector"]["service-inputs"]["nexus"]
        inputs["ontology-options"] = json.loads(inputs["ontology-options"])
    assert task == original
    with pytest.raises(FileExistsError):
        HOST["render"](target, matrix, game, IMAGE)
    before = HOST["fingerprint"](target)
    cfg["providers"][0]["runs"][0]["model"] = "different"
    (target / "config.yaml").write_text(json.dumps({"config": cfg}))
    assert HOST["fingerprint"](target) != before
    cfg["services"][0]["bind-mounts"][0]["source"] = str(tmp_path / "old/private-audits")
    (target / "config.yaml").write_text(json.dumps({"config": cfg}))
    with pytest.raises(ValueError, match="audit mount"):
        HOST["fingerprint"](target)


@pytest.mark.parametrize(("path", "replacement"), [
    ("live_authorized", True),
    ("protocol.orbit.ontology_options.extension.challenge", "different"),
    ("protocol.prompt", "hint"),
    ("protocol.max_calls.nexus", 600),
    ("assignments.0.seed", 1447),
    ("assignments.152.law", "B"),
    ("assignments.9.task", "hint"),
    ("assignments.5.position", 2),
    ("presets.opus.provider_config.retry-policy.max-retry-attempts", 1),
    ("presets.qwen.provider_config.runs.0.disable-structured-output", True),
    ("presets.kimi.provider_config.client-config.endpoint", "https://unexpected.example"),
    ("presets.pro.provider_config.client-config.request-timeout", "5m"),
    ("presets.hy.provider_config.runs.0.model-parameters.provider.require_parameters", 1),
    ("presets.hy.provider_config.runs.0.model-parameters.extra", True),
    ("presets.medium.provider_config.runs.0.model-parameters.reasoning-effort", "xhigh"),
    ("presets.astra.provider_config.runs.0.pricing.output-per-million", 0),
    ("budget.wallets.google.key_env", "OPENAI_API_KEY"),
    ("budget.wallets.openrouter.baseline_usd", "0.01"),
    ("budget.totals.weaker_cache_usd", "0"),
    ("control.max_paid_starts", 2),
    ("execution.max_workers_per_wallet", 2),
])
def test_reject_unsafe_or_inconsistent_inputs(tmp_path, path, replacement):
    matrix = json.loads(RECIPE.read_bytes())
    current = matrix
    *steps, field = path.split(".")
    for key in steps:
        current = current[int(key) if key.isdigit() else key]
    current[field] = replacement
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(matrix))
    with pytest.raises(ValueError):
        HOST["load_matrix"](changed)


def test_matrix_requires_unique_keys_and_exact_assignment_inventory(tmp_path):
    matrix = json.loads(RECIPE.read_bytes())
    changed = tmp_path / "changed.json"
    changed.write_text('{"version":"hidden",' + RECIPE.read_text()[1:])
    with pytest.raises(ValueError, match="duplicate JSON key"):
        HOST["load_matrix"](changed)
    games = matrix["assignments"]
    for rows in (games[:-1], games + [games[0]], [games[1], games[0], *games[2:]]):
        changed.write_text(json.dumps(dict(matrix, assignments=rows)))
        with pytest.raises(ValueError, match="assignment"):
            HOST["load_matrix"](changed)


def test_world_preflight_runs_as_stdin_against_local_engine():
    check = EXAMPLES / "benchmark/check_worlds.py"
    result = subprocess.run([sys.executable, "-"], input=check.read_bytes(), capture_output=True, check=True)
    assert json.loads(result.stdout) == {"verified_installations": 6, "orbit_pair_verified": True}
