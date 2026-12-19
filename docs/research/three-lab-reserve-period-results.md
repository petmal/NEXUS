# Does a measured period help on the reserve core?

> **Completed 18 December.** The [combined results](three-lab-reserve-period-rerun-results.md) preserve all nine original scores and add the 15 missing scores. The figures and rerun instructions below describe the first run.

[Study design](three-lab-reserve-period.md) · [Assignment records](three-lab-reserve-period-results.json) · [Rerun matrix](../three-lab-reserve-period-rerun-matrix.json) · [Executive summary](../three-lab-core.md#reserve-starting-period)

**Gemini 3.8 Flash caught the first marker in 3/3 scored sessions with a measured period and 0/3 with it hidden.** Only one of those three captures led to a win. The second marker still required predicting how fast the packets would move after capture and how long the follower would take to cross the track.

This is an interim result. On December 17, 2026, MindTrial 0.27.0 ran the [24 assignments](../three-lab-reserve-period-matrix.json) using [this revision](https://github.com/petmal/NEXUS/commit/f6d0d7d37ed77df2b1b074257b957dd8590eddb4). There were three accepted wins, six scored losses and 15 provider errors. Only three of twelve pairs have scores on both sides. Kimi took no game actions.

## Scored sessions

The comparison changes one field on the reserve job card. A rotation monitor reports a starting period of 27 ticks in the measured condition. Both conditions start directly at full power with a lab return available only after a miss. All nine scored sessions reached full power, retrieved the reserve card and attempted the reserve job. A positive miss leaves negative capture untested.

| Model | Period | Scored / assigned | Positive caught / pulses | Negative caught / positive hits | Won / scored | Handover correct |
|---|---|---:|---:|---:|---:|---:|
| GPT-6 Astra | Hidden | 1/4 | 1/1 | 1/1 | 1/1 | 3/3 |
| GPT-6 Astra | Measured | 2/4 | 2/2 | 1/2 | 1/2 | 3/6 |
| Gemini 3.8 Flash | Hidden | 3/4 | 0/3 | — | 0/3 | 3/9 |
| Gemini 3.8 Flash | Measured | 3/4 | 3/3 | 1/3 | 1/3 | 5/9 |
| Kimi K3.1 Pro | Hidden | 0/4 | — | — | — | — |
| Kimi K3.1 Pro | Measured | 0/4 | — | — | — | — |
| **All models** | **Hidden** | **4/12** | **1/4** | **1/1** | **1/4** | **6/12** |
| **All models** | **Measured** | **5/12** | **5/5** | **2/5** | **2/5** | **8/15** |

The two complete Flash pairs cover 1445 and 1447 in repetition one. In each, only the measured session caught the positive marker. Astra won both sides of the remaining complete pair on 1445. All three wins used positive launch 22 and negative launch 29. Different players reached the negative marker in each condition, so the pooled conversion rates cannot tell us whether disclosure helped with the second calculation.

Flash only tested diameter 4 in all six scored sessions. In the [earlier comparison](three-lab-recovery-rerun-results.md#why-flash-got-farther-on-1447), Flash caught 2/11 first markers and won 0/11 reserve attempts. Both first hits followed measurements at several diameters. The new comparison has its own hidden controls. Even if Flash catches the remaining hidden first marker and misses the remaining measured one, its eight assigned outcomes would still favour disclosure by 3/4 to 1/4. That bound applies only to these assignments.

### Where each pair ended

The table covers the six pairs in which someone took a game action. The other six pairs had no actions on either side.

| Model | Installation | Repetition | Hidden | Measured |
|---|---:|---:|---|---|
| Astra | 1445 | 1 | Won | Won |
| Astra | 1447 | 1 | Both caught, interrupted | Missed negative |
| Flash | 1445 | 1 | Missed positive | Won |
| Flash | 1447 | 1 | Missed positive | Missed negative |
| Flash | 1445 | 2 | Read card, interrupted | Missed negative |
| Flash | 1447 | 2 | Missed positive | No action, interrupted |

### Full power and handover

Five scored players reached full power on the first pulse. Flash recovered from all four misses, twice after new measurements and twice using the feedback alone. Before firing, several Flash summaries anticipated using the first pulse to measure travel time. On 1447 in the first measured session, Flash explicitly planned a probe followed by correction. An initial miss can be part of a successful strategy. All three measured Flash sessions and one hidden session needed a retry. This difference arose before anyone could see the monitor.

The handovers contained **14 correct predictions out of 27**. The capture prediction was correct in 9/9, orbit in 3/9 and ring in 2/9. Only the hidden Astra winner got all three right. All nine scored sessions stopped calling tools at terminal status. Flash used a median 58 calculator calls and 18.9 minutes per scored session, Astra 16 and 4.8 minutes. Two Flash sessions used all 96 calculator calls. The providers had different request limits.

## Did the instructions cause the misses?

We compared the text actually served, the provider summaries (25 Astra entries and 820 Flash entries), calculator inputs, game actions and exact arrivals. The summaries vary in coverage and some end mid-calculation. They can suggest hypotheses. The submitted schedules and audited calculations give stronger evidence about what affected a pulse.

**We found no evidence that players treated the inlets as stationary or added their widths to the track.** All 11 active sessions retrieved the same `timing.txt` before firing. That file separates the fixed, five-segment track from the moving front and back edges. The front opens the inlet at the track end. The trailing edge closes it. Width divided by packet speed gives the time available for capture.

- The reserve track measures 15 units, with one coil at distance 3. All three hidden Flash misses used the correct positive flight time of 16/3 ticks. Their calculations used starting periods of **24, 24 and 16** ticks for 1445 repetition one, 1447 repetition one and 1447 repetition two. Launches 19, 19 and 11 fit those assumed openings. All three arrived early. With the measured period, the front arrives at 27 and the back at 28.6875. Launches 22 and 23 fit. Flash chose 22 every time.
- At positive launch 22 the marker arrives at 82/3. The packets have already advanced 8/27 of a distance unit past the first return. The next negative front has 12 − 8/27 units left to travel. Astra's worksheets account for this motion. Flash also computed moving windows, including durations of the form `(3/8) / packet_speed`.
- In both measured Flash losses the negative flight calculation covered **3 units before the coil and 12 after it**. Both used the correct distances. The disagreement was about the speed after that coil. Adding 3/8 to the final segment at the installed exit speed would add about 0.301 ticks. The observed travel-time errors were −0.949 and +0.499 ticks.

In all 11 active sessions the initial measurements identified a single installation in the evaluator's catalogue. Players never saw that catalogue. Many other equations fit the same readings. For example, in the first hidden Flash run on 1447, the marker arrived at 73/3 ticks. The console reported a miss without saying whether the marker was early or late. A later summary attributed it to an inlet that had already closed. In fact it arrived 8/3 ticks before the inlet opened. This inference came after the shot and cannot explain the original choice.

### What went wrong after the first marker entered?

Each row below is a scored loss with the period supplied. The valid intervals cover the second negative passage for positive launch 22. The front counts and the closing edge is excluded. Replacing **only** the negative launch in the recorded actions produced a verified victory in each replay. These replays contribute no scores.

| Player | Installation | Repetition | Submitted | Valid negative launch window, rounded | Verified launch |
|---|---:|---:|---:|---:|---:|
| Astra | 1447 | 1 | 26.250 | [26.77585, 26.90267) | 26.875 |
| Flash | 1447 | 1 | 28.750 | [26.77585, 26.90267) | 26.875 |
| Flash | 1445 | 2 | 28.500 | [28.91180, 29.06105) | 29.000 |

**Astra on 1447** used the correct flight time of 2438/193 ticks and the correct capture gain. Its worksheet used a steady period of 81/8 (10.125) for the updated counts. The installed value was 54/5 (10.8). The interrupted hidden session used 54/5 and caught both markers.

**Flash on 1447** fitted a period equation that reproduced the three known periods of 27, 32 and 12. It predicted 12 ticks after capture instead of 10.8. Its worksheet used an opening of 40.3781 ticks instead of 39.4080. It also inferred a follower speed of 199/144 and travel time of 2325/199 (11.6834) instead of 12.6321. Together the two timing errors shifted the predicted launch about 1.92 ticks late. An earlier Flash [rerun](three-lab-recovery-rerun-results.md#why-flash-got-farther-on-1447) chose the same launch using different calculations.

**Flash on 1445** found the correct opening of 34523/831 ticks. It inferred a follower speed of 199/168, giving 2613/199 ticks of travel. Both Flash losses used a factor of 199 in the denominator of a multi-coil elapsed time as evidence for the speed after the first coil. A sum of several travel times does not uniquely identify that term.

In the winning Flash session, a matching single-coil experiment had timed the follower at 2438/579 ticks on a track with one-third the segment length. Multiplying by three gives 2438/193 exactly. This is a useful example of a measurement supporting a successful prediction without a general solution to the coil law.

### A wording issue worth fixing later

Several Flash summaries questioned whether the three extra readings also limited the initial visit. The briefing says the allowance spans all visits, while `progress.extra_readings` counts readings already used on returns. All 11 active sessions took ten initial readings and entered on action 21. We saw no premature stop.

Two other slips left the reserve distances intact. Flash on 1445 in measured repetition two briefly flagged a detector distance of six as an error after setting `extra=1`. The bench correctly uses `5 + extra`, and a later summary recognized the change. On 1447 in measured repetition one, a summary listed the endpoint among the empty slots. Its calculation still stopped at distance 15.

For a future briefing, clarify the allowance for this access policy. Keep briefing 9 fixed for the reruns.

> Before you first enter the core, lab measurements cost actions only. After a full-power miss, you may return while a pulse remains. You have three readings in total across return visits. Each bench operation on a return uses one, even if the marker is diverted.

## Provider interruptions and partial progress

The 15 errors account for 70 service attempts. Thirteen assignments ended without a game action. The two interrupted sessions that reached reserve both retrieved the card, bringing the observed total to 11 cards and 10 reserve pulses. All later automatic retries ended before a game action.

| Provider | Assignments to rerun | Observed interruption |
|---|---:|---|
| OpenAI / Astra | 5 | HTTP 429. One partial session and 19 empty services. |
| Google / Flash | 2 | The provider reported depleted prepaid credits (`payment_required`). One partial and one empty service. The automated error category was empty. |
| Moonshot / Kimi | 8 | HTTP 429 on 48 empty services over about 130 minutes. |

**Astra solved both cores on 1447 with the period hidden.** After a full-power miss it took three new readings and recovered. Its reserve launches at 22 and 26.875 caught both markers. HTTP 429 interrupted it with seven actions left. Replaying the prefix and adding a legal handover and sign-off produced a verified code in three further actions. The original service stayed active and earned no receipt. This is evidence of a successful schedule on an installation where the earlier comparison saw zero wins in 14 attempts.

The second partial session was Flash on 1445, hidden, repetition two. It recovered at full power and read the reserve card before losing provider access with 17 actions left. Its reserve outcome remains unknown.

## Rerun only interrupted assignments

Use the [15-assignment matrix](../three-lab-reserve-period-rerun-matrix.json) from a committed checkout with [MindTrial configured](../evaluation-guide.md#use-mindtrial). The preflight qualifies all eight original jobs offline. It then prepares only the interrupted model and task pairs. The live launcher uses fresh services and preserves the evaluation seed, task IDs, prompts, model settings, budgets and original order within each model.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-reserve-period-rerun-preflight
./examples/mindtrial/artifact-transfer-run.sh --three-lab-reserve-period-rerun
```

The second command runs all 15. To check provider availability first, **use this split in place of the second command**. Run the first batch and inspect its results before starting the rest. Both batches count toward the experiment.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-reserve-period-rerun --first
./examples/mindtrial/artifact-transfer-run.sh --three-lab-reserve-period-rerun --remaining
```

| Preset | First assignment | Remaining | Total |
|---|---|---:|---:|
| `astra` | 1447 hidden, repetition 1 | 4 | 5 |
| `flash` | 1445 hidden, repetition 2 | 1 | 2 |
| `kimi` | 1445 hidden, repetition 1 | 7 | 8 |

Append one or more preset names to any command to limit the providers. Each invocation writes a separate private output directory. The split is fixed. If one provider still errors, rerun its first assignment alone once available. The remaining batch always excludes the first assignment for each selected provider. Keep all outputs. Pair counts from individual batches may be incomplete.

Join the results by `preset` and `task_id`. Preserve all nine original scores, including the six losses. Use the first new `Passed` or `Failed` result for each missing score. Keep errors, partial progress and diagnostic replays separate. Recompute the paired results from the joined records before deciding on further changes to the physics.

## Verification

All 79 service audits verified. Regenerating all three readouts and summaries reproduced the archive. HTTP replay matched 912 response bodies outside health checks across 334 game actions. Independent arithmetic checked 17 primary and 10 reserve pulses. The public records preserve game commands, measurement and capture outcomes, status, summary counts and per-service action counts. Provider summaries, tool arguments, original verification secrets and raw service logs remain private.

```bash
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_precision.py tests/unit/test_artifact_transfer_runner.py -k 'period or recovery_rerun'
```
