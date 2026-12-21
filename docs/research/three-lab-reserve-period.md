# Does knowing the reserve period help players catch the first marker?

[Experiment matrix](../three-lab-reserve-period-matrix.json) · [Combined recovery results](three-lab-recovery-rerun-results.md) · [Earlier experiments](../three-lab-core.md) · [Play without spoilers](../play-guide.md#restore-power-to-nexus)

**Design frozen for 24 fresh sessions.** The numbers below describe the earlier recovery screen and its reruns. The new comparison tests whether players can put a measured period to use on an unfamiliar track. A successful schedule earns full credit whether it came from a useful approximation or an exact law.

The [completed comparison](three-lab-reserve-period-rerun-results.md) combines the [first nine scores](three-lab-reserve-period-results.md) with the [15 reruns](three-lab-reserve-period-results.md#rerun-only-interrupted-assignments). The commands at the end of this design run the entire original panel.

## Why measure one turn?

In the [original screen](three-lab-recovery-results.md) and [four reruns](three-lab-recovery-rerun-results.md), all 28 players who fired at reserve had measured both orbital states needed for the primary job. None had measured either exact reserve state. The lab allowed all four measurements, but players only knew the primary layout when choosing experiments.

For the 18 players who tested only diameter 4, multiplying the installed period by `4 / diameter` preserves every measured period and primary result. That change gives a linear dependence on diameter in place of a quadratic one. It makes a different prediction when the diameter changes.

| Orbit setting (positive count, negative count, diameter, spin) | Installed period | Alternative period |
|---|---:|---:|
| Primary start (1, 3, 4, 2) | 32 ticks | 32 ticks |
| Legal lab test changing only diameter (1, 3, 3, 2) | 18 ticks | 24 ticks |
| Reserve start (1, 2, 3, 2) | 27 ticks | 36 ticks |

On reserve the positive marker travels for 16/3 ticks. With starting period T the inlet accepts arrivals from T inclusive to 17T/16 exclusive. Subtracting the flight time gives whole-tick launches **22 or 23** for the installed period, **31 or 32** for the alternative. Of 15 positive misses, six launched at 11, two at 13, four at 19 and three at 31. The example demonstrates an ambiguity. Only three misses even fit that particular alternative with the correct flight time.

| Earlier reserve attempts | Varied diameter, positive hits | Only diameter 4, positive hits | Both markers |
|---|---:|---:|---:|
| GPT-6 Astra | 8/8 | 3/3 | 4/11 |
| Gemini 3.8 Flash | 2/2 | 0/9 | 0/11 |
| Kimi K3.1 Pro | No attempts | 0/6 | 0/6 |
| **All** | **10/10** | **3/18** | **4/28** |

Players chose their own tests. Astra accounts for eight of the ten varied-diameter cases and succeeded on the first marker either way. Flash supplies the only within-model contrast with differing outcomes. Kimi never varied diameter on a scored reserve attempt. The experiment changes what the console reports while leaving the choice of lab tests to each player.

## What changes at the console?

Each session starts in the laboratory with the full-power job visible and the equations hidden. Full power connects the console to the reserve core. A rotation monitor on the reserve line can report the duration of a steady turn before capture.

| Condition | Reserve `job.json` while the job is live |
|---|---|
| `hidden` | Current job card with track, packet counts, diameter and spin. |
| `measured` | Same card with one additional field, `"starting_period_ticks": "27"` on both installations. |

The reading comes from the installed orbit at the new job's starting counts. It first appears when full power succeeds and disappears from the card after the reserve pulse. The initial briefing, primary job, feedback, logs and prompts give no advance hint of the condition. Players can still refer to earlier responses. Both installations have the same starting period, so the reading cannot distinguish them. Their speeds diverge after capture. The console supplies neither that speed nor the flight times or a schedule.

## Fixed design

- Use [the same three provider profiles](three-lab-recovery.md#matched-comparison) as the recovery screen. Astra uses medium effort, Flash high thinking and Kimi max effort with streamed text and structured output disabled. Keep the existing limits of 224 turns, 128 NEXUS calls and 96 calculator calls.
- Cross two installations (1445 and 1447), two conditions and two repetitions for each model. This makes eight fresh sessions per model and twelve matched comparisons overall. Alternate installations. On 1445 schedule hidden first in repetition one and measured first in repetition two. On 1447 do the reverse. Match by model, installation and repetition. Each condition gets its own opaque task ID and service.
- Keep briefing 9, T3/D1/P0/R1, direct entry to full power, 42 actions from the start and entry by action 21. Allow two full-power pulses and up to three additional readings only after the first miss (`after_miss`). The negative inlet is 3/8 of a distance unit wide and the negative launch grid is 1/8 tick. Reserve allows one pulse with the lab sealed. Handover still requires three predictions even after a failed job.
- [Offline preflight](../../scripts/preflight_three_lab.py) checks initial public records, the live reserve card, provider settings, assignment order, solvability, replay and receipts. [Independent enumeration](../../scripts/qualify_three_lab_precision.py) gives three winning primary schedules per installation and seven and eight reserve schedules respectively. The two installations share no winning schedule on either job.

## How to interpret the next run

1. **First marker.** Report positive captures per scored reserve pulse by model, installation and condition. Show assigned, scored, full-power successes, reserve cards retrieved and pulses separately. For pairs with both pulses, count both hits, measured only, hidden only and neither. Report incomplete pairs. Differences before the reserve card opens reflect run variation or a design problem.
2. **Second marker.** Report both captures per reserve pulse and negative captures among positive hits. A positive miss leaves the negative capture untested. Different players may reach the second marker in each condition. Compare the actual launches and misses before attributing a change to the calculation after capture.
3. **Mission and handover.** Report accepted receipts and handover accuracy independently. Use the final audited service for each scored assignment. Retain earlier attempts, provider interruptions and observed partial progress separately. Compare orbit settings and retrieval of the new job card as diagnostics. The audit counts a successful retrieval of `job.json` after full power while the reserve job is active. The window ends at the reserve pulse or mission closure, whichever comes first. A served card cannot establish that the model used its contents.
4. **Decision.** More first hits, especially for Flash or Kimi, would support starting-period prediction as a constraint. If those hits rarely convert to wins, inspect the negative flight time, inlet position at capture and updated speed. If first hits barely change, check card retrieval, the period actually used, positive travel time and rounding. Astra has little room to improve on its earlier 11/11. If too few pairs reach reserve, repeat matched sessions before changing the mechanics.

These are two installations and at most four pairs per model. Keep hidden-period play as the test of independent prediction. A measured-period win shows what a player can do with that extra observation. Neither outcome establishes a unique equation.

## Run from a committed checkout

The offline check prepares all model tasks without provider calls.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-reserve-period-preflight
```

After [MindTrial setup](../evaluation-guide.md#use-mindtrial), run the full comparison with the following command. The launcher repeats preflight in the image.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-reserve-period
```

Append `astra`, `flash` or `kimi` to select one model. Keep the printed output folder private. Each model's `three-lab-reserve-period/` folder contains `readout.json` and `three-lab-reserve-period-summary.json`. The latter includes `by_arm`, `paired_reserve_positive` and the individual service attempts in `cells`. The [human play guide](../play-guide.md#restore-power-to-nexus) covers both conditions.
