# Does a return to the lab help after a miss?

[Play without spoilers](../play-guide.md#restore-power-to-nexus) · [Pilot evidence](three-lab-precision-results.md) · [Main matrix](../three-lab-recovery-matrix.json) · [Hy4 canary](../three-lab-recovery-canary-matrix.json)

Both players who missed the first precision attempt in the pilot had already spent all three extra readings. One corrected the timing from feedback alone. We still need an observation of what a player does when a miss opens the lab.

## What the player sees

Briefing 9 uses the same physics, clocks, attempts and costs as [briefing 8](three-lab-precision.md#configuration). The new names appear in both the human terminal and the model interface. The operator audit retains the original keys.

| Console | Operator record | What happens |
|---|---|---|
| Startup | `ordinary` | One pulse powers the fine clock. A miss goes straight to sign-off. The new comparison skips startup. |
| Full power | `precision` | A heat shield narrows the negative inlet. Each pulse starts fresh on the same track. |
| Reserve core | `transfer` | Success powers a remote line to a different track. The player stays at the same console with the lab sealed. One pulse is available. |
| Shift handover | `forecast` | After the last full-power or reserve pulse, even on failure, seal three expected times for a later drift check. No new readings are returned. |
| Sign-off | `complete` | `finish` checks the captures and ends the shift. The exit interlock requires the sealed log when handover is enabled. Prediction errors cannot invalidate a capture or rescue a miss. |

A working approximation earns full credit for the jobs it solves. A reserve success tests how far that prediction generalizes. Three correct predictions provide further evidence about scope. None of these observations uniquely identifies a mathematical law.

## Matched comparison

The main panel assigns 36 fresh sessions. Each of GPT-6 Astra (medium), Gemini 3.8 Flash (high) and Kimi K3.1 Pro (max) gets two repetitions on each of two installations under each of three policies. Kimi uses text responses with structured output disabled, as in Stages C and D. Other settings come from [Stage A](../three-lab-stage-a-matrix.json). Every assignment has its own service and logbook. Only the operator sees the installation and repetition labels.

| Lab access after first entry | Before first pulse | After first miss |
|---|---|---|
| `always` | Open | Open if readings remain |
| `after_miss` | Locked | Open with three readings |
| `never` | Locked | Locked |

All start in the laboratory with the job visible and equations hidden (axis 2, T3/D1/P0/R1). Enter by action 21. There are 42 actions available from the start, two full-power pulses, a 3/8 negative inlet and a negative launch grid of 1/8 tick. Any visits share a pool of three readings. The two moves, configuration and measurement draw on the same action budget. Delaying the release of actions would change a second variable and is outside this run. Every arm has the same arrival feedback, reserve job, handover, 224-turn limit and limits of 128 NEXUS and 96 calculator calls.

Installations 1445 and 1447 share an initial layout and differ only in their orbital interaction. A legal orbit reading at (2, 2, 1, 1) gives 3 and 12/5 ticks respectively. The [preflight](../../scripts/preflight_three_lab.py) compares the initial player records within each policy and checks the reference solution through the player interface. [Independent enumeration](../../scripts/qualify_three_lab_precision.py) agrees with the interval solver on both tracks. Each installation has three winning full-power schedules. The reserve tracks have seven and eight. Neither job has a winning schedule common to both installations.

## Run from a committed checkout

Both checks are offline. They emit the expanded matrices, schedules, reference reports and actual model task files under the printed output paths.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-recovery-canary-preflight
./examples/mindtrial/artifact-transfer-run.sh --three-lab-recovery-preflight
```

The following two commands use providers. See the [MindTrial setup](../evaluation-guide.md#use-mindtrial). Each live launch repeats its own preflight in the image. Run the two-session Hy4 canary separately.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-recovery-canary
```

Inspect `hy4/three-lab-recovery-canary/three-lab-recovery-canary-summary.json`. The canary uses only `after_miss`. Check that Hy4 continues while the world is active, then stops calling tools at terminal status. A terminal loss should return `NO_VICTORY` and receive a failed score. A win needs the actual victory code. No terminal losses means the failure path is still untested. Keep Hy4 separate from the main panel regardless of that outcome.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-recovery
```

To run a subset, append model names such as `astra flash` or `kimi`. Retain the whole output folder privately. It includes service audits, provider logs and receipts.

## Read the results

Each model gets a `three-lab-recovery/three-lab-recovery-summary.json` and a detailed `readout.json`. In `by_arm`, report assignments and scored tasks together. Counts after scoring use the final service attempt of each Passed or Failed task. The individual cells preserve all attempts, including interrupted runs and verified wins that the harness could not parse. Treat missing diagnostics as unknown.

1. Compare `after_miss` with `never` first. Report first attempts, first misses, unlocked returns, actual visits, new measurements, retries and recoveries. Show counts per assignment as well as per miss. Players know the access policy in advance, so the set of players who miss can differ between arms.
2. Use `always` to check advance use of the shared readings. A player can exhaust them before a miss. An unlocked door means the move was legal. Inspect actions left before inferring that a useful visit and retry were affordable.
3. Separate corrected timing without new measurements from recovery after an experiment. Check the public evidence and arrival ticks before attributing a change to a revised law. Report reserve outcomes, handover accuracy and receipt acceptance independently.
4. The terminal diagnostic matches a nonduplicate terminal response in the MindTrial trace to the final audited episode, action count and outcome, then to the client call ID. It counts strictly later conversation turns. Calls issued together cannot be a reaction to the response. Missing or ambiguous matches produce null counts. The two repetitions support case comparisons. They cannot establish a reliable model ranking.

If few players miss, qualify additional matched installations before increasing the number of providers. If players miss and never return despite ample resources, examine their experiments and feedback before changing budgets or instructions.
