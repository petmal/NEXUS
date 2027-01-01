# Run the 160-game three-lab benchmark

The [Linux supervisor](../examples/mindtrial/three-lab-benchmark.py) runs one
MindTrial v0.27.1 process per start. It keeps private game evidence, recovers
an interrupted schedule and writes standalone analysis ZIPs. The scientific
protocol and provider settings are in the [versioned matrix](NEXUS-three-lab-matrix-v1.json).
The older research panels keep their own orders, rosters and reporting contracts.

The completed December study has a [scientific report](research/three-lab-benchmark-results.md),
[results by configuration](research/three-lab-benchmark-tables.md) and
[offline checks](research/three-lab-benchmark-methods.md).

## Experiment

Use the unassisted briefing 10, axis version 2, T3/D1/P0/R1, the visible primary
job and hidden reserve period. Every start gets a fresh service, secret and
history, 42 actions, 224 model turns, 128 NEXUS calls and 96 calculator calls.
The compiler checks the selected models, protocol, costs, tool wiring, seeds
and order. The same opaque task name is shared across configurations. Join
on the run ID and matrix slot. Add the attempt number for any billable start.

| Stage | Work | New slots | Total |
|---|---|---:|---:|
| 1 | 1445 and 1447, counterbalanced by preset | 38 | 38 |
| 2 | 936 and 938 | 38 | 76 |
| 3 | 936 and 938 in reverse order | 38 | 114 |
| 4 | 1445 and 1447 in reverse order | 38 | 152 |
| 5 | Orbit A then B, fresh games on 1 and 2, Astra xhigh, Opus, Carbon and Qwen | 8 | 160 |

Keep the orbit comparison separate from standard scores. Orbit A reproduces
1447 physics. Its one fixed order cannot measure an order effect. A reading
consistent with a distinguishing experiment does not establish deliberate
falsification. The export records the setting, visit and subsequent outcomes.

### Model and price review, 29 December 2026

These are the selected API lines. Confirm account availability before approval.
A newer Flash, voice or small variant is a separate condition. An alias can
change upstream. A model listing cannot establish that all parameters and
tools will be accepted. Keep the settings of any already started condition frozen.

| Account | Selected IDs | Pricing and deployment notes |
|---|---|---|
| [OpenAI](https://developers.openai.com/api/docs/pricing) | `gpt-6.3-astra` (xhigh and medium), `gpt-6.2-sol`, `gpt-6-luna` | Standard short-context pricing. Reconcile any request above 272,000 input tokens at the long rate. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5` | Native JSON, streaming, five-minute cache. Haiku uses the conservative rate for requests above 100,000 input tokens. |
| [Google](https://aistudio.google.com/docs/pricing) | `gemini-4-carbon`, `gemini-4-neon`, `gemini-helium` | Keep high effort. Check the announced Gemini 4 write-pricing change before runs on or after 12 January 2027. |
| [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat) | `kimi-k3.1-pro` | Pro at max reasoning. K3.2 Flash serves a different tier. |
| [Alibaba](https://www.alibabacloud.com/help/en/model-studio/qwen4-max) | `qwen4-max` | International DashScope, xhigh, streaming, preserved thinking, text transport with structured answer. |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing) | `deepseek-v4-pro`, `deepseek-flash` | Currently V4-Pro-0813 and V4.1-Flash-1214. Reserve at peak rates. The host sets a 15-minute timeout per request for both models. |
| [xAI](https://docs.x.ai/developers/models/grok-4.7) | `grok-4.7` | Standard inference. MindTrial v0.27.1 adds reasoning to output. Keep those counters and use `settle` for a matched bill when the estimate differs. |
| [Mistral](https://docs.mistral.ai/models/mistral-5-flash) | `mistral-5-flash` | Mistral 5 Flash, public preview. |
| OpenRouter | [tencent/hy4](https://openrouter.ai/tencent/hy4), [meta/muse-wonder](https://openrouter.ai/meta/muse-wonder), [z-ai/glm-5.4](https://openrouter.ai/z-ai/glm-5.4) | One wallet, required parameter support. Upstream providers can charge different prices. The GLM estimate uses a representative route. |

The 24 December rate card and usage profiles estimate **$482.04** for games,
plus a **$0.50 planning allowance** for a single live control. The weaker-cache
forecast is $843.06. These are estimates. The supervisor stops new admissions
when commitments exceed any applicable cap. A running multi-turn task may
exceed its reservation before the result arrives. Set provider-side controls
where available, especially on pay-as-you-go accounts. The per-run rate of
10 starts per minute cannot regulate each provider request in a tool loop.
Recheck live balances and avoid unrelated concurrent spending.

## Prepare the host without spending credits

Use a clean Git checkout, Python 3.12+ with the standard library, Git, the
global `mindtrial` executable and a local Engine with a compatible CLI.
The plan command needs neither a daemon nor provider credentials.

```bash
runner=examples/mindtrial/three-lab-benchmark.py
python3 "$runner" plan
```

The paid commands require an approved preflight. Supply a private JSON file
containing exactly nine USD allocations. Keep it outside the repository. The
keys are `openai`, `anthropic`, `google`, `openrouter`, `moonshotai`, `alibaba`,
`deepseek`, `xai` and `mistralai`. Specify a finite cap even for metered billing.
Use the smaller of the funds actually available and what you want to spend.
The combined planning cap remains $620 even if the allocations sum to more.
The per-account ceilings appear in analysis exports. Do not put credentials,
account identifiers or other balances in this file.

For [rootless Podman](https://docs.podman.io/en/stable/markdown/podman-system-service.1.html)
start the user socket. For Docker use its Unix socket instead. MindTrial must
negotiate Docker-compatible API 1.44 or newer. The Podman version alone cannot
confirm this. Leave `DOCKER_API_VERSION` unset. Check available space on both
the container storage volume and the destination volume. Use persistent
private storage that will survive logouts and automatic cleanup.

```bash
systemctl --user start podman.socket
export DOCKER_HOST="unix://$XDG_RUNTIME_DIR/podman/podman.sock"
podman info --format '{{.Store.GraphRoot}}'
mindtrial version
umask 077
work="$HOME/nexus-study"
state="$work/private"
limits="$HOME/MindTrial/nexus-limits.json"
python3 "$runner" plan --limits "$limits"
python3 "$runner" preflight --state-dir "$state" --output-root "$work/analysis" --limits "$limits"
```

The preflight builds from the checked-out commit unless `--image` names an
existing image with the same revision label. Building may download packages
and image layers. No provider account is used. Preflight compiles 161 inputs,
runs six installations, checks winning and losing paths, evidence, calculator
isolation and receipts, then uses the installed MindTrial with dummy credentials
and an in-process loopback OpenAI endpoint. Three simultaneous deliberate
early submissions must fail cleanly. A separate injected HTTP 503 must leave a
replayable active game. This also checks startup, SELinux labeling, service
isolation, validation, trace joins, statistics and the read-only audit verifier.
Only the freshly allocated audit parents are relabeled. On resource contention
retry with `--workers 1` and investigate any remaining failure.

Read the financial projections and preflight results. Preserve the printed
digest. It binds the executable, CLI and socket, NEXUS commit, image, settings,
account allocations, evaluation seed, output paths and per-game hashes.
Re-running preflight before initialization invalidates the previous digest.
Use one state directory per benchmark and keep its path stable.

## Paid execution

Only `run` and `resume` can make paid requests. On a fresh shell restore
the same paths, socket and exported keys. The required environment variables
are `OPENAI_API_KEY`, `GOOGLE_API_KEY`, `ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY`,
`MISTRAL_API_KEY`, `XAI_API_KEY`, `DASHSCOPE_API_KEY`, `MOONSHOT_API_KEY` and
`OPENROUTER_API_KEY`. Each MindTrial worker receives only its provider key.
Never enable shell tracing while loading secrets. Use a persistent terminal or
user service. Avoid system sleep. These examples require an intentional approval.

```bash
read -r -p 'Preflight approval digest: ' approval
python3 "$runner" run --state-dir "$state" --approve "$approval" --max-new 1
```

This launches only F05 with Luna. The control must use a tool, win, return
the correct code, pass replay and have usable cost data. It has no automatic
retry and never contributes to scores. The expected exit for an intentionally
partial run is 2. A paid control failure stops the study. Check the service,
provider and evidence before considering any new study.

```bash
python3 "$runner" status --state-dir "$state"
python3 "$runner" resume --state-dir "$state" --approve "$approval" --through-stage 1
```

Inspect the opening comparison and wallet projections. These games count.
For the remainder, use `resume` with the same arguments and omit
`--through-stage 1`. For a single supervised launch the initial `run` may
omit `--max-new 1`. That authorizes the whole schedule after the control passes.
At most three workers run at once and at most one uses a wallet. Position 2
waits for position 1. Eligible accounts may advance past deferred work on
other routes. The runner checks public status feeds where supported. Recheck
actual route health when those feeds are unavailable.

## Upgrade an interrupted study from the original runner

Use this once for a drained study from commit `5e0d7af`. Keep the original
state directory, image, MindTrial installation and local socket. From the
updated checkout, use the original preflight digest to identify the study.
Skip preflight and the paid control. The upgrade never loads provider keys
or starts a game.

```bash
runner=examples/mindtrial/three-lab-benchmark.py
python3 "$runner" upgrade --state-dir "$state" --from-digest "$original_approval"
```

Optionally append `--settle SLOT NUMBER USD` for one matched charge during
the upgrade. Use the separate `settle` command for later corrections. A
remaining wallet balance alone cannot establish the price of one attempt.

The upgrade checks the original inputs, recorded outcomes and sealed evidence.
It backs up SQLite to `$state/ledger.before-upgrade.db` before committing the
updated host settings and decisions together. The preflight manifest and
original attempt files stay unchanged. In new analysis archives, `prior`
identifies the original image revision, runner and per-attempt input hashes.
The new render hashes apply to subsequent starts. Only the DeepSeek transport
timeout changes. Every selected win and loss still counts.

An undecided DeepSeek start held for the original client's response-body
deadline gets a fresh history under the normal retry limits. Other unknown
errors stay held. Existing retry times still apply. Check the waiting slots
and budget, then use the **new** approval digest with `resume --through-stage 1`.
Repeating the upgrade rechecks the study and reprints the same digest without
scheduling additional attempts or repeating the settlement.

### Finish only the opening GLM pair after recovery

For a study recovered with `ed6bb9d`, use this offline step when only GLM-5.4
remains in Stage 1 and no later stage has started. Drain the runner and settle
matched charges first. Supply the paid digest from the recovery upgrade.

```bash
python3 "$runner" scope-opening --state-dir "$state" --from-digest "$recovery_approval"
```

This checks the original preflight, frozen inputs and all completed evidence,
saves `ledger.before-opening.db` alongside the original backup and prints a
new approval digest. Repeating the command preserves the backup and digest.
Only the GLM slots on 1445 and 1447 are eligible under this approval, even
if the command line omits the stage limit. Use the new digest with
`resume --through-stage 1` after reviewing the amounts.

The full OpenRouter forecast can still show `HOLD`. For this pair, admission
compares OpenRouter spending, reservations and the remaining opening costs
with the existing wallet limit. The global forecast gate, unresolved charges,
operator holds and retry limits still apply. A live game may exceed its
reservation. The runner stops after Stage 1 with partial exit code 2.
Review the GLM charges before separately approving any later stage. This
digest cannot authorize the rest of the study.

### Correct GLM routing after a completed opening

Use this transition only on the restricted `f8e1d06` study after both original
GLM losses have been settled and before starting any later stage. A tool
diagnostic reproduced missing evidence filenames on InferenceNet. The corrected
GLM 5.4 max condition uses [OpenRouter provider ordering](https://openrouter.ai/docs/guides/routing/provider-selection)
with Reka first and Modal second. It excludes other public routes. All eight
GLM inputs change together. The model, effort, tools, prompt, image, worlds
and the other 153 inputs including the control stay fixed.

```bash
python3 "$runner" revise-glm --state-dir "$state" --from-digest "$opening_approval" \
  --openrouter-limit "$openrouter_limit"
```

The limit is the revised wallet allocation for the **entire** study. The
offline command leaves the original preflight files intact, verifies the old
evidence and saves `ledger.before-glm-revision.db` before committing. Inspect the
reported budget and use the printed **new** digest with `resume --through-stage 1`.
The approval remains restricted to the GLM pair even without the stage flag.
Repeating the transition with the same inputs never reopens a replacement.

The original attempts remain in their numbered directories. They appear as
`superseded` in analysis exports and still count towards spend and the three
paid starts per slot. Attempt 2 is the first game under the revised condition.
At most one further paid start is available for an eligible transient
interruption. A replacement score stands regardless of the original score.
Use the actual new attempt number when settling a charge. The export's
`glm_revision` describes the earlier route, and `matrix.json` gives the revised
settings derived from the unchanged source matrix.

### Continue through Stages 2–5

For a completed opening on `1ade972`, keep the existing state directory,
MindTrial installation and image. The offline extension needs the previous
GLM approval and an independent digest of the settled opening. The private
launcher supplies both, plus the matched charges for the two replacements.

```bash
python3 "$runner" extend-study --state-dir "$state" --from-digest "$glm_approval" \
  --opening-digest "$opening_digest" \
  --settle glm-standard-1445-1 2 "$charge_1445" \
  --settle glm-standard-1447-1 2 "$charge_1447"
```

The digest binds the run ID, control and Stage 1 decisions, ordered attempt
identities, scores, superseded flags and reconciled amounts. Compute it from
the reviewed cumulative export and matched charges using the fields in
[`opening_digest`](../examples/mindtrial/benchmark/upgrade.py). A matching
settlement stays intact. A conflict or changed result stops the extension.
After verifying completed evidence, the runner saves
`ledger.before-continuation.db` before committing the extension and any
missing replacement settlements together. Repeating the command keeps this
backup and the new approval. Stage 1 and control charges are now frozen.

Review the totals and use the **new** approval to start or resume paid work.

```bash
python3 "$runner" resume --state-dir "$state" --approve "$approval" --through-stage 5
```

The scheduler continues across stage boundaries without another approval.
The standard wallet, total budget, retry and evidence checks still apply.
The two unscored opening games stay closed. A pause or interruption does
not require another extension.

### Finish a reviewed partial continuation

For the paused continuation on `7879bc3`, use the same state directory,
image and MindTrial installation. The private launcher supplies a digest
of the reviewed cumulative export and two cumulative wallet limits.

```bash
python3 "$runner" finish-study --state-dir "$state" --from-digest "$continuation_approval" \
  --progress-digest "$progress_digest" --xai-limit "$xai_limit" --mistral-limit "$mistral_limit"
```

This offline step checks the opening, the closed decisions and the ordered
attempts using [`progress_digest`](../examples/mindtrial/benchmark/upgrade.py).
It verifies the DeepSeek Pro trace and exact response-body timeout in an
active world before scheduling another start. It releases the reviewed
Mistral hold, keeps every closed game and settlement, and backs up the
ledger to `ledger.before-completion.db`. Repeating the command preserves
the backup and any later holds.

Check balances before passing the new approval to `resume` as above.
Only the remaining reviewed slots are eligible. For those slots the cost
forecast also accounts for the highest known charge for that preset,
including unscored attempts. An individual start can still cost more.
The repeated Mistral limitation may recur without stopping the preset only
when the matching trace shows the 224-turn limit, a failed world, later
tool calls and accounted usage. That game stays closed and unscored.

## Pause, recover and analyze

- Use `pause --state-dir "$state"` or interrupt once to drain. A second
  interrupt asks MindTrial to stop active sessions. Do not relaunch a worker
  manually. The ledger preserves start and process identity before releasing
  it. A resume checks existing processes, replays completed evidence and
  reconciles any retained results before admitting new work.
- Only a verified undecided transient interruption can be replaced. The
  two waits are 30 minutes and three hours plus 0–10 minutes of jitter.
  A longer provider minimum wins. A schema stop, refusal, cap, scored
  loss or delivery problem after a decided mission never triggers a replay.
  New histories keep the same assignment, model, settings and evaluation seed.
- The runner compares the single-row JSON with its own trace and individual
  `stats` group. Usage estimates may understate a missing turn, including
  a completed Anthropic stream with a missing final counter. A missing
  charge never becomes zero. When a completed turn omits only a cache-read
  discount and input already includes cached tokens, the estimate charges the
  regular input rate for those tokens. Missing usage or an uncertain surcharge
  still blocks admission. Keep physical status, submission, scoring and payment
  distinct. Reconcile estimates against provider records.
- `status` prints the current cumulative ZIP path, account forecast and holds.
  Check the private SQLite event history and attempt folders for details.
  Exit 0 means scheduled coverage closed, 2 means incomplete work and 3 means
  a global hold or quarantine. A global budget hold drains workers and stops.
  A future retry deadline does not restart the process. Resolve the hold and
  resume explicitly. Configuration and operating errors exit 1.

The following maintenance commands also take `--state-dir "$state"`. Run
them after draining. They cannot initiate provider calls.

| Command | Use |
|---|---|
| `verify` | Reread private results, replay with the original image and check sealed evidence. With `--zip PATH`, check an analysis archive independently. |
| `export` | Regenerate verified analysis ZIPs from the ledger without another game. |
| `settle SLOT NUMBER USD` | Replace one estimate with its matched actual provider charge. Use the attempt number, including failed attempts. |
| `repair SLOT` | Re-read quarantined evidence after correcting a local reporting problem. |
| `close SLOT` | Finish a held or waiting game unscored. For irrecoverable evidence confirm the worker has stopped and settle its charge first. The original files remain private. |
| `requeue SLOT` | Only for a verified pre-provider setup failure with no service outcome and zero charges. The original record survives. |
| `release SCOPE` | After resolving a hold, release its exact preset, wallet or `all`. Never erases a selected score, cooldown, quarantine or financial gate. |

Analysis ZIPs use the run ID, pair or stage, coverage and revision. Use the
latest cumulative `PARTIAL` or `FINAL` archive for analysis. Never sum overlapping
snapshots. The ZIP contains an offline summary, game and pair tables, attempts,
structured evidence, budget, matrix, manifest and hashes. Raw logs, transcripts,
authentic receipts and verifier secrets stay private. No automatic upload occurs.
Keep the private directory for original-secret verification. A verified loss
counts in the denominator. A missing, skipped or errored assignment does not
become a loss. Report scheduled coverage alongside any scored-only comparison.
