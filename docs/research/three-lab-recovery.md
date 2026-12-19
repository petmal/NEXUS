# Does a return to the lab help after a miss?

[Play without spoilers](../play-guide.md#restore-power-to-nexus) · [Pilot evidence](three-lab-precision-results.md) · [Main matrix](../three-lab-recovery-matrix.json) · [Screening results](three-lab-recovery-results.md) · [Hy4 canary](../three-lab-recovery-canary-matrix.json)

Both players who missed the first precision attempt in the pilot had already spent all three extra readings. One corrected the timing from feedback alone. In the [Hy4 canary](#hy4-canary-results), both players returned to the lab after a miss and one recovered.

After the [four reruns](three-lab-recovery-rerun-results.md), 35 of the 36 assignments have scores. Among the scored sessions, four of five players recovered when the lab opened after a miss and three of four recovered with the lab locked. The remaining player recovered after a new orbit measurement, then hit a provider rate limit before the reserve pulse. Both policies therefore produced 11 observed full-power successes in 12 assignments. Only four of the 28 reserve pulses succeeded. The [next experiment](three-lab-reserve-period.md) holds lab access fixed and measures the effect of showing the starting period on the reserve job card.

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

The main panel assigns 36 fresh sessions. Each model gets two repetitions on each of two installations under each of three policies. Every assignment has its own service and logbook. Only the operator sees the installation and repetition labels.

The launcher uses [Stage A profiles](../three-lab-stage-a-matrix.json) with the [main matrix](../three-lab-recovery-matrix.json) override for Kimi, as in Stages C and D. Request limits and retries apply to provider calls. They do not grant more game attempts.

| Provider and model | Reasoning | Response settings | Requests/min | Max retries |
|---|---|---|---:|---:|
| OpenAI `gpt-6-astra` | Medium effort | Structured output, automatic reasoning summaries | 20 | 3 |
| Google `gemini-3.8-flash` | High thinking | Structured output with and without tools, automatic thinking summaries, high media resolution | 3 | 0 |
| Moonshot AI `kimi-k3.1-pro` | Max effort | Streamed text, structured output disabled, 65,536 completion tokens max | 3 | 5 |

| Lab access after first entry | Before first pulse | After first miss |
|---|---|---|
| `always` | Open | Open if readings remain |
| `after_miss` | Locked | Open with three readings |
| `never` | Locked | Locked |

All start in the laboratory with the job visible and equations hidden (axis 2, T3/D1/P0/R1). Enter by action 21. There are 42 actions available from the start, two full-power pulses, a 3/8 negative inlet and a negative launch grid of 1/8 tick. Any visits share a pool of three readings. The two moves, configuration and measurement draw on the same action budget. Delaying the release of actions would change a second variable and is outside this run. Every arm has the same arrival feedback, reserve job, handover, 224-turn limit and limits of 128 NEXUS and 96 calculator calls.

Installations 1445 and 1447 share an initial layout and differ only in their orbital interaction. A legal orbit reading at (2, 2, 1, 1) gives 3 and 12/5 ticks respectively. The [preflight](../../scripts/preflight_three_lab.py) compares the initial player records within each policy and checks the reference solution through the player interface. [Independent enumeration](../../scripts/qualify_three_lab_precision.py) agrees with the interval solver on both tracks. Each installation has three winning full-power schedules. The reserve tracks have seven and eight. Neither job has a winning schedule common to both installations.

## Hy4 canary results

**Hy4 stopped correctly on both terminal losses.** On December 15, 2026, MindTrial 0.27.0 ran [briefing 9](https://github.com/petmal/NEXUS/commit/9de10f41cccacbee3a2b27fc751c58ad87b48189) with OpenRouter `tencent/hy4`, high effort, text only, structured output disabled and a 64,000-token completion limit. Both sessions used `after_miss`. Hy4 continued after each recoverable miss, sealed the handover, signed off and returned `NO_VICTORY`. MindTrial scored both missions Failed. Neither had a provider error.

| Installation | Initial readings | First miss | Readings on return | Full-power retry | Reserve | Handover correct | Actions left |
|---|---:|---|---|---|---|---:|---:|
| 1445 | 0 | Positive | 1 ring, 2 orbit | Missed negative | Unreached | 0/3 | 26 |
| 1447 | 10 | Negative | 3 capture | Both caught | Missed positive | 1/3 | 4 |

On 1445 Hy4 never measured capture. Its second pulse caught the first marker, but two laws still fit the readings and no schedule worked for both. On 1447 Hy4 kept the positive launch at 29 and changed the negative launch from 56⅝ to 39¼ ticks. It caught both markers and later predicted the capture reading correctly. This was the first full-power recovery after new measurements in this series.

The ninth reading on 1447 already left just one candidate in the evaluator's finite catalogue. Players do not see that catalogue. The retry shows that Hy4 revised a prediction. We cannot tell whether the extra measurements were necessary or whether arrival feedback alone would have sufficed. The reserve miss and two incorrect handover predictions also limit what we can infer about the scope of its model.

The [six earlier Hy4 sessions](three-lab-precision-results.md) had 272 NEXUS calls in turns after sign-off. Neither new session had any later tool calls. The installations and briefing changed, and neither new session exercised the victory path. Proceed with the 36 planned sessions unchanged and keep Hy4 separate.

The [session records](three-lab-recovery-canary-results.json) include the public commands, observations, outcomes and run fingerprints. We verified both service audits and reproduced the readout from the private archive. To replay the 54 game actions offline, run the following command. The replay checks the game outcomes. Provider behavior and later calls come from the original MindTrial traces.

```bash
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'pilot_replays and canary'
```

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

## Rerun interrupted assignments

The [rerun matrix](../three-lab-recovery-rerun-matrix.json) selects the four [interrupted sessions](three-lab-recovery-results.md#interrupted-sessions) by model and task ID. All four were repetition 1. Each starts fresh with the original briefing, model settings, limits and evaluation seed.

The [December 16 rerun](three-lab-recovery-rerun-results.md) filled three scores. The commands below reproduce that selection. Appending `kimi` schedules both Kimi jobs, including the completed `always` assignment.

| Model | Installation | Lab access | Task ID |
|---|---:|---|---|
| Flash | 1445 | `always` | `TP-fdb16a6577b6` |
| Flash | 1447 | `never` | `TP-ce9c2eade10a` |
| Kimi | 1445 | `always` | `TP-fdb16a6577b6` |
| Kimi | 1445 | `after_miss` | `TP-6d49cfb22f69` |

The optional offline check verifies the full reference panel and prepares two tasks per model.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-recovery-rerun-preflight
```

Run all four with providers, or append `flash` or `kimi` to run just that model's pair.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-recovery-rerun
```

Keep the new output folder separate. Retain the original interruptions and report the rerun outcomes alongside them. When computing a completed panel, count each model and task ID at most once.

## Read the results

Each model gets a `three-lab-recovery/three-lab-recovery-summary.json` and a detailed `readout.json`. In `by_arm`, report assignments and scored tasks together. Counts after scoring use the final service attempt of each Passed or Failed task. The individual cells preserve all attempts, including interrupted runs and verified wins that the harness could not parse. Treat missing diagnostics as unknown.

1. Compare `after_miss` with `never` first. Report first attempts, first misses, unlocked returns, actual visits, new measurements, retries and recoveries. Show counts per assignment as well as per miss. Players know the access policy in advance, so the set of players who miss can differ between arms.
2. Use `always` to check advance use of the shared readings. A player can exhaust them before a miss. An unlocked door means the move was legal. Inspect actions left before inferring that a useful visit and retry were affordable.
3. Separate corrected timing without new measurements from recovery after an experiment. Check the public evidence and arrival ticks before attributing a change to a revised law. Report reserve outcomes, handover accuracy and receipt acceptance independently.
4. The terminal diagnostic matches a nonduplicate terminal response in the MindTrial trace to the final audited episode, action count and outcome, then to the client call ID. It counts strictly later conversation turns. Calls issued together cannot be a reaction to the response. Missing or ambiguous matches produce null counts. The two repetitions support case comparisons. They cannot establish a reliable model ranking.

If few players miss, qualify additional matched installations before increasing the number of providers. If players miss and never return despite ample resources, examine their experiments and feedback before changing budgets or instructions.
