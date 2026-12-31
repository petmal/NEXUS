"""Validate the frozen three-lab design and compile isolated MindTrial invocations."""

from copy import deepcopy
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parents[1]
PANEL = runpy.run_path(str(HERE / "three_lab_panel.py"))
FIRST_RUN = runpy.run_path(str(HERE / "first_run.py"))
VERSION = "three-lab-benchmark-v1"
ORBIT = {"astra", "opus", "carbon", "qwen"}
# Independent of matrix object order, including after a sorted JSON round trip.
# Each key fixes its wallet, remote model, run name, effort and starting order.
ROSTER = {
    "astra": ("openai", "gpt-6.3-astra", "astra-xhigh", "xhigh", 0),
    "opus": ("anthropic", "claude-opus-5-6", "opus", "xhigh", 1),
    "carbon": ("google", "gemini-4-carbon", "carbon", "high", 0),
    "sol": ("openai", "gpt-6.2-sol", "sol", "xhigh", 1),
    "sonnet": ("anthropic", "claude-sonnet-5-6", "sonnet", "xhigh", 0),
    "neon": ("google", "gemini-4-neon", "neon", "high", 1),
    "qwen": ("alibaba", "qwen4-max", "qwen", "xhigh", 0),
    "kimi": ("moonshotai", "kimi-k3.1-pro", "kimi", "max", 1),
    "grok": ("xai", "grok-4.7", "grok", "xhigh", 0),
    "hy": ("openrouter", "tencent/hy4", "hy4", "high", 1),
    "pro": ("deepseek", "deepseek-v4-pro", "dspro", "max", 0),
    "ds": ("deepseek", "deepseek-flash", "dsflash", "max", 1),
    "medium": ("openai", "gpt-6.3-astra", "astra-medium", "medium", 0),
    "helium": ("google", "gemini-helium", "helium", "high", 1),
    "luna": ("openai", "gpt-6-luna", "luna", "medium", 0),
    "wonder": ("openrouter", "meta/muse-wonder", "muse", "max", 0),
    "mistral": ("mistralai", "mistral-5-flash", "mistral", "high", 1),
    "glm": ("openrouter", "z-ai/glm-5.4", "glm", "max", 0),
    "haiku": ("anthropic", "claude-haiku-5-5", "haiku", "medium", 1),
}
ENDPOINTS = {
    "alibaba": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
    "moonshotai": "https://api.moonshot.ai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
}
KEY_PREFIXES = {"alibaba": "DASHSCOPE", "moonshotai": "MOONSHOT", "mistralai": "MISTRAL"}
CONTROL = {"slot": "control", "preset": "control", "condition": "control",
           "task": "NEXUS fresh-F05", "seed": 541}
NO_RETRIES = {"max-retry-attempts": 0}
GLM_ROUTE = {"require_parameters": True, "order": ["reka", "modal"],
             "only": ["reka", "modal"], "allow_fallbacks": False}


def glm_parameters(matrix):
    return matrix["presets"]["glm"]["provider_config"]["runs"][0]["model-parameters"]


def revise_glm(matrix):
    """Derive the approved route without modifying the original recipe or other presets."""
    revised = deepcopy(matrix)
    _check(glm_parameters(revised)["provider"], {"require_parameters": True}, "original GLM route")
    glm_parameters(revised)["provider"] = deepcopy(GLM_ROUTE)
    return revised


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def _read(path):
    def invalid_constant(_):
        raise ValueError("non-finite JSON value")

    return json.loads(path.read_bytes(), object_pairs_hook=_unique, parse_constant=invalid_constant)


def _canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def _check(actual, expected, label):
    # JSON distinguishes false, 0, and 0.0. Never echo a rejected key or endpoint.
    if _canonical(actual) != _canonical(expected):
        raise ValueError(f"unexpected {label}")


def _keys(data, expected, label):
    if not isinstance(data, dict) or set(data) != set(expected):
        raise ValueError(f"missing or extra {label} fields")


def _schedule():
    order = list(ROSTER)
    for block in range(10):
        stage, position = block // 2 + 1, block % 2 + 1
        repeat = 2 if 4 <= block < 8 else 1
        for key in order[block:] + order[:block]:
            if stage == 5:
                if key not in ORBIT:
                    continue
                condition, seed, law = "orbit", position, "AB"[position - 1]
            else:
                first = (1447, 1445, 938, 936) if ROSTER[key][-1] else (1445, 1447, 936, 938)
                seed = first[block] if repeat == 1 else first[7 - block]
                condition, law = "standard", None
            task = PANEL["task_id"](f"{VERSION}/{condition}/{repeat}", seed, 3, 1)
            yield dict(slot=f"{key}-{condition}-{seed}-{repeat}", pair=f"{key}-s{stage}",
                       stage=stage, position=position, preset=key, condition=condition,
                       seed=seed, repeat=repeat, law=law, task=task)


def _parameters(key, wallet, effort):
    if wallet == "google":
        return {"thinking-level": effort, "media-resolution": "high", "thinking-summaries": "auto",
                "text-response-format": False, "text-response-format-with-tools": False}
    if wallet == "anthropic":
        return {"effort": effort, "max-tokens": 65536, "prompt-cache-ttl": "5m",
                "legacy-structured-output": False, "thinking-display": "summarized", "stream": True}
    params = {"reasoning-effort": effort}
    if wallet == "openai":
        params.update({"text-response-format": False, "reasoning-summary": "auto"})
    if wallet == "deepseek":
        params["max-tokens"] = 65536
        if key == "pro":
            params["thinking"] = "enabled"
    if wallet == "openrouter":
        params["provider"] = {"require_parameters": True}
    if key in ("grok", "glm", "qwen", "kimi", "hy"):
        params["max-completion-tokens"] = 64000 if key == "hy" else 65536
    if key in ("qwen", "kimi"):
        params.update({"response-format": "text", "stream": True})
    if key == "qwen":
        params.update({"enable-thinking": True, "preserve-thinking": True,
                       "thinking-display": "summarized"})
    return params


def _provider(key, prices):
    wallet, model, name, effort, _ = ROSTER["luna" if key == "control" else key]
    client = {"api-key": ""}
    if wallet in ENDPOINTS:
        client["endpoint"] = ENDPOINTS[wallet]
    run = {"model": model, "name": name, "max-requests-per-minute": 10,
           "retry-policy": NO_RETRIES, "model-parameters": _parameters(key, wallet, effort),
           "pricing": prices}
    if key == "control":
        run.update({"name": "luna-f05", "model-parameters": {"reasoning-summary": "auto"},
                    "disable-structured-output": False})
    if wallet == "openrouter" or key == "pro":
        run["text-only"] = True
    if wallet == "openrouter" or key in ("pro", "kimi"):
        run["disable-structured-output"] = True
    return {"name": wallet, "client-config": client, "max-parallel-requests-per-minute": 0,
            "retry-policy": NO_RETRIES, "runs": [run]}


def _money(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError("expected a dollar amount")
    amount = Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        raise ValueError("invalid dollar amount")
    return amount


def _preset_costs(key, profile):
    wallet, _, _, effort, flag = ROSTER[key]
    _keys(profile, ("label", "effort", "wallet", "order_flag", "orbit", "provider_config",
                    "planning_costs", "rate_reference"), key)
    _check([profile[x] for x in ("wallet", "effort", "order_flag", "orbit")],
           [wallet, effort, flag, key in ORBIT], key)
    if not all(isinstance(profile[k], str) and profile[k] for k in ("label", "rate_reference")):
        raise ValueError(f"invalid {key} model label or price reference")
    provider = profile["provider_config"]
    prices = provider["runs"][0]["pricing"]
    expected = _provider(key, prices)
    if key == "glm" and provider["runs"][0]["model-parameters"].get("provider") == GLM_ROUTE:
        expected["runs"][0]["model-parameters"]["provider"] = GLM_ROUTE
    _check(provider, expected, f"{key} provider settings")
    fields = ["input-per-million", "cache-read-per-million", "output-per-million"]
    if wallet in ("openai", "anthropic", "moonshotai"):
        fields.append("cache-write-per-million")
    _keys(prices, ["currency", *fields], f"{key} pricing")
    if prices["currency"] != "USD" or any(type(prices[f]) not in (float, int) for f in fields):
        raise ValueError(f"invalid {key} rate card")
    inp, read, out, *writes = map(_money, (prices[f] for f in fields))
    if not inp or not out:
        raise ValueError(f"missing {key} price")
    costs = profile["planning_costs"]
    _keys(costs, ("standard", "orbit") if key in ORBIT else ("standard",), f"{key} costs")
    for plan in costs.values():
        _keys(plan, ("proxy_tokens", "baseline_usd", "weaker_cache_usd"), f"{key} forecast")
        total, hits, fills, output = plan["proxy_tokens"]
        if (any(type(v) is not int or v < 0 for v in plan["proxy_tokens"])
                or total < hits + fills or not total or not output):
            raise ValueError(f"invalid {key} proxy tokens")
        # The selector's weaker-cache forecast retains up to 90% on these profiles.
        weaker = min(hits, (9 * total + 5) // 10) if (
            wallet in ("openai", "google") or key in ("opus", "sonnet")
        ) else 0
        for field, reads in (("baseline_usd", hits), ("weaker_cache_usd", weaker)):
            written = fills + hits - reads if fills else 0
            cost = ((total - reads - written) * inp + reads * read
                    + written * (writes[0] if writes else inp) + output * out) / 1_000_000
            if _money(plan[field]) != cost:
                raise ValueError(f"incorrect {key} {field}")


def _budget(matrix):
    budget, presets, games = matrix["budget"], matrix["presets"], matrix["assignments"]
    wallets = budget["wallets"]
    _keys(wallets, {p["wallet"] for p in presets.values()}, "wallets")
    _check(budget, {"currency": "USD", "baseline_excludes_control_and_retries": True,
                    "planning_cap_includes_control_and_retries": True,
                    "proxy_token_order": ["total input including cache", "cache reads",
                                          "cache writes", "output including reasoning"],
                    "wallets": wallets, "totals": budget["totals"]}, "budget policy")

    def verify(row, selected, *extra):
        _keys(row, ("games", "baseline_usd", "weaker_cache_usd", *extra), "budget summary")
        _check(row["games"], len(selected), "game count")
        for field in ("baseline_usd", "weaker_cache_usd"):
            total = sum(_money(presets[g["preset"]]["planning_costs"][g["condition"]][field])
                        for g in selected)
            if _money(row[field]) != total:
                raise ValueError(f"inconsistent {field} total")

    verify(budget["totals"], games, "planning_cap_usd")
    for name, row in wallets.items():
        _check(row["key_env"], KEY_PREFIXES.get(name, name.upper()) + "_API_KEY", "key mapping")
        verify(row, [g for g in games if presets[g["preset"]]["wallet"] == name],
               "planning_cap_usd", "key_env")
    if _money(budget["totals"]["planning_cap_usd"]) > sum(
        _money(row["planning_cap_usd"]) for row in wallets.values()
    ):
        raise ValueError("global budget exceeds wallet allocations")
    cumulative = Decimal(0)
    for stage, row in zip(range(1, 6), matrix["stages"], strict=True):
        _check(row["stage"], stage, "stage order")
        verify(row, [g for g in games if g["stage"] == stage], "stage", "cumulative_baseline_usd")
        cumulative += _money(row["baseline_usd"])
        if cumulative != _money(row["cumulative_baseline_usd"]):
            raise ValueError("incorrect cumulative forecast")


def _validate(matrix):
    _keys(matrix, ("version", "as_of", "purpose", "live_authorized", "sources", "protocol",
                   "execution", "control", "budget", "stages", "presets", "assignments"), "matrix")
    _check(matrix["version"], VERSION, "matrix version")
    _check(matrix["live_authorized"], False, "template authorization")
    _keys(matrix["sources"], ("mindtrial_tag", "mindtrial_commit", "nexus_reference",
                              "selector", "rate_card_as_of"), "sources")
    metadata = (matrix["as_of"], matrix["purpose"], matrix["execution"]["order"],
                *matrix["sources"].values())
    if not all(isinstance(value, str) and value for value in metadata):
        raise ValueError("invalid matrix metadata")
    _check(matrix["sources"]["mindtrial_tag"], "v0.27.1", "MindTrial tag")
    _check(matrix["sources"]["mindtrial_commit"], "e4bae028626df1046fac852bd0b72ba0539e1904",
           "MindTrial source")
    _check(matrix["execution"], dict(
        max_workers=3, max_workers_per_wallet=1, max_paid_starts_per_slot=3,
        retry_wait_seconds=[1800, 10800], jitter_seconds=[0, 600], provider_delay_field="retry_after_ns",
        stage_order=list(range(1, 6)), order=matrix["execution"]["order"]), "execution limits")
    rules = dict(start="precision", divisions=8, negative_width="3/8", attempts=2, readings=3,
                 access="after_miss", transfer=True, forecast=True, reserve_period="hidden")
    protocol = dict(
        prompt="unassisted", actions=42, initial_lab_actions=20, enter_core_by=21,
        max_turns=224, max_calls={"nexus": 128, "calculator": 96}, extended_diagnostics=True,
        fresh_history=True, validator="nexus-victory",
        response_result_format="Return the exact victory_code for won or NO_VICTORY for failed. No other text.",
    )
    for kind in ("standard", "orbit"):
        extension = rules if kind == "standard" else dict(rules, challenge="orbit-pair-v1")
        protocol[kind] = dict(
            axis_version=2, science_family="three-lab-passage-v1", theory_level=3,
            discovery_level=1, planning_level=0, resource_pressure=1,
            ontology_options={"briefing_version": 10, "extension": extension},
        )
    _check(matrix["protocol"], protocol, "unassisted protocol")
    _check(matrix["assignments"], list(_schedule()), "assignment or pair order")
    _keys(matrix["presets"], ROSTER, "roster")
    for key, profile in matrix["presets"].items():
        _preset_costs(key, profile)
    prices = matrix["presets"]["luna"]["provider_config"]["runs"][0]["pricing"]
    _check(matrix["control"], dict(
        task=CONTROL["task"], seed=CONTROL["seed"], wallet="openai", max_turns=40,
        max_calls={"nexus": 32}, max_paid_starts=1, scored=False, allowance_usd="0.50",
        provider_config=_provider("control", prices)), "F05 control")
    _budget(matrix)


def load_matrix(path: Path) -> dict:
    matrix = _read(path)
    try:
        _validate(matrix)
    except (KeyError, TypeError, IndexError, InvalidOperation) as error:
        raise ValueError("incomplete or malformed three-lab matrix") from error
    return matrix


def _paths(directory):
    return {"task-source": str(directory / "tasks.yaml"),
            "log-file": str(directory / "results/execution.log"),
            "output-dir": str(directory / "results"), "output-basename": "mindtrial"}


def render(directory: Path, matrix: dict, game: dict, image: str, *, legacy=False) -> None:
    """Create one new attempt from a validated matrix, without a model request."""
    directory = directory.absolute()
    if not image:
        raise ValueError("missing image identity")
    if game["slot"] == "control":
        _check(game, CONTROL, "control assignment")
        profile = matrix["control"]
        run = profile["provider_config"]["runs"][0]
        FIRST_RUN["prepare"](directory, profile["wallet"], run["model"], image=image)
        directory.chmod(0o700)
        config, tasks = (_read(directory / f"{key}.yaml") for key in ("config", "tasks"))
        settings, suite = config["config"], tasks["task-config"]
        settings["services"][0]["bind-mounts"][0]["source"] = str(directory / "private-audits")
        (task,) = suite["tasks"]
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        _check((task["name"], inputs["seed"]), (game["task"], str(game["seed"])), "control task")
    else:
        if game not in matrix["assignments"]:
            raise ValueError("unknown benchmark assignment")
        profile = matrix["presets"][game["preset"]]
        protocol = matrix["protocol"]
        world = protocol[game["condition"]]
        directory.mkdir(mode=0o700, parents=True, exist_ok=False)
        (directory / "private-audits").mkdir(mode=0o700)
        config = _read(HERE / "nexus-fresh-world-luna-config.yaml")
        tasks = _read(HERE / "nexus-fresh-world-controls-tasks.yaml")
        settings, suite = config["config"], tasks["task-config"]
        task = suite["tasks"][0]
        suite["tasks"] = [task]
        task.update(name=game["task"], category="artifact-transfer", tags=[world["science_family"]])
        inputs = {k.replace("_", "-"): v for k, v in world.items()}
        inputs["ontology-options"] = json.dumps(world["ontology_options"], sort_keys=True)
        inputs.update({"seed": str(game["seed"]), "extended-diagnostics": True})
        task["tool-selector"]["service-inputs"]["nexus"] = inputs
        PANEL["add_calculator"](settings, suite, task, image, briefing=10)
        _check(task["prompt"], PANEL["SHIFT_PROMPT"], "benchmark prompt")
        _check(task["response-result-format"], protocol["response_result_format"], "result format")
        for section in ("services", "validators", "tools"):
            for entry in settings[section]:
                entry["image"] = image
        FIRST_RUN["AUDITS"]["configure_service"](settings, directory / "private-audits")
        FIRST_RUN["AUDITS"]["configure_tasks"](suite)
    limits = matrix["control"] if game["slot"] == "control" else matrix["protocol"]
    _check(suite["max-turns"], limits["max_turns"], "turn limit")
    tools = [{"name": k, "max-calls": limits["max_calls"][k]}
             for k in ("nexus", "calculator") if k in limits["max_calls"]]
    _check(suite["tool-selector"]["tools"], tools, "tool limits")
    _check(suite["validation-rules"], {"custom-validator": "nexus-victory"}, "validator")
    _check(task["disabled"], False, "disabled task")
    if any(t.get("bind-mounts") for t in (*settings["validators"], *settings["tools"])):
        raise ValueError("unexpected bind mount outside service")
    provider = profile["provider_config"]
    if profile["wallet"] == "deepseek" and not legacy:
        # Long reasoning turns can exceed the SDK's five-minute request timeout.
        # Apply the transport setting to new inputs without mutating the frozen matrix.
        client = provider["client-config"] | {"request-timeout": "15m"}
        provider = provider | {"client-config": client}
    settings["providers"] = [provider]
    settings.update(_paths(directory))
    (directory / "results").mkdir(mode=0o700)
    for filename, doc in (("config.yaml", config), ("tasks.yaml", tasks)):
        (directory / filename).write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n",
                                          encoding="utf-8")


def fingerprint(directory: Path) -> str:
    """Check all location-specific fields before replacing them with relative paths."""
    directory = directory.absolute()
    config = _read(directory / "config.yaml")
    settings = config["config"]
    for key, target in _paths(directory).items():
        _check(settings[key], target, "attempt path")
    settings.update(_paths(Path(".")))
    (service,) = settings["services"]
    (mount,) = service["bind-mounts"]
    _check(mount, dict(source=str(directory / "private-audits"), target="/nexus-audits",
                       writable=True), "audit mount")
    mount["source"] = "private-audits"
    return sha256(_canonical([config, _read(directory / "tasks.yaml")])).hexdigest()


def compile_matrix(matrix: dict, image: str, *, legacy=False) -> dict:
    """Compile all slots. Legacy renders are only for checking pre-upgrade inputs."""
    _validate(matrix)
    result = {}
    with TemporaryDirectory() as temp:
        for game in (CONTROL, *matrix["assignments"]):
            directory = Path(temp) / game["slot"]
            render(directory, matrix, game, image, legacy=legacy)
            result[game["slot"]] = fingerprint(directory)
    return result
