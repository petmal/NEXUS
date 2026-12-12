# What four models learned before the core work order opened

All four models stabilized the same two-coil core when given its equations, constants and work order (T1/D1). All four left it unstabilized when the equations were hidden and the job stayed sealed until the labs closed (T3/D2). The hard sessions reached different points. Haiku discovered a capture rule and spent too many actions in the labs. Sonnet and Opus left a consequential orbital interaction unmeasured. Astra collected enough evidence to distinguish the installation in the simulator's law catalogue, then used a different orbital speed in its firing calculation.

The screen added six fresh sessions at provider-native medium effort and reused the two matched Opus sessions from the [five-condition smoke](three-lab-opus-smoke-results.md). Every play used seed 583, briefing version 2, 24 world actions and the same exact calculator. One observation per model per condition on a single installation supports comparisons of these plays. Estimating failure rates or ranking model tiers requires replication.

## Results and resource use

All four controls set the positive and negative launch ticks to (21, 27), caught the negative marker on its second passage and returned a verified receipt. Sonnet and Astra went straight to the core and used the minimum four actions. Haiku and Opus checked all three benches first.

| Model | T1/D1 readings · actions · calculator calls | T1/D1 output / reasoning tokens | T3/D2 readings · actions · calculator calls | T3/D2 output / reasoning tokens | T3/D2 outcome |
|---|---:|---:|---:|---:|---|
| Haiku 5.5 | 4 · 12 · 5 | 27,246 / 23,966 | 11 · 23 · 0 | 10,490 / 7,479 | One action left, no firing. Validator timeout. |
| Sonnet 5.5 | 0 · 4 · 3 | 3,571 / 2,342 | 6 · 16 · 0 | 8,487 / 6,335 | Fired (21, 29). Positive capture only. |
| Opus 5.5, historical | 4 · 12 · 4 | 4,398 / 1,695 | 4 · 9 · 0 | 7,646 / 6,193 | Provider stop reason `refusal`. No firing. |
| GPT-6 Astra | 0 · 4 · 2 | 837 / 219 | 10 · 24 · 4 | 8,882 / 6,887 | Fired (21, 52). Positive capture only. |

Reasoning tokens are included in output for every row. Haiku used 10.2 times as many reported reasoning tokens as Sonnet on the same successful control. On the sealed job all four used between 6,193 and 7,479. Similar token totals accompanied different experiments, decisions and outcomes. Effort settings and token accounting are provider-specific.

## What the models chose to measure

The replay starts with 16 possible combinations of ring exchange, current retention, orbital interaction and capture response. The counts below refer to the combinations consistent with the recorded readings once the same job was revealed. A common schedule wins under every surviving combination. A T3 player had no list of the 16 possibilities.

| Model | Ring / orbit / capture readings | Primed-coil follower | Both packet counts above 1 | Distinct capture marker speeds | Actions left just after transfer | Compatible laws / common schedules |
|---|---:|---|---|---:|---:|---:|
| Haiku | 4 / 3 / 4 | No | No | 3 | 1 | 4 / 0 |
| Sonnet | 4 / 1 / 1 | Yes | No | 1 | 11 | 2 / 0 |
| Opus | 2 / 1 / 1 | Yes | No | 1 | 15 | 2 / 0 |
| Astra | 4 / 3 / 3 | Yes | Yes | 3 | 3 | 1 / 4 |

**Haiku learned a relationship and lost the ability to act on it.** It varied packet speed at the same marker speed, then marker speed at the same packet speed. Its summary proposed the capture increment $h(v)=v/(1+v)$ before its speed-2 test. The measured time of 3/5 ticks matched that prediction. Every ring shot started fresh, so none tested retained current. Every orbit reading left at least one charge count at 1, where the competing orbital laws agree. Eleven two-action experiments and the transfer used 23 actions. Haiku recognized that it could no longer both configure and fire and submitted no code. The evaluator finalized the world as failed. MindTrial recorded a separate custom-validator timeout. There was no provider refusal or uncredited physical win in this session.

The sealed briefing says that both phases share 24 actions. The specific three-action core procedure becomes visible after transfer. Ten two-action experiments leave exactly enough for transfer, configuration, firing and finish. In an offline replay, replacing Haiku's fourth fresh shot with a follower on its prepared slot-2 coil, replacing the single-count orbit test with a (2,2) test, and dropping the eleventh reading isolated the installed catalogue law within that budget. Whether Haiku would have inferred the equations or won with those readings is open.

**Sonnet and Opus left with the same two orbital laws still possible.** Sonnet established that opposite-sign markers behave identically at a fresh coil at speed 1 and that a follower can arrive faster. Opus also tested a follower. Both took one orbit reading at counts (1,1) and one capture reading. The two surviving laws agree there and on the initial job card. After the positive capture the counts become (2,2), for which the periods are 12 and 48/5 ticks. Their winning schedules are disjoint. One more orbit reading at (2,2), holding diameter and spin fixed, would have separated them within either action budget.

Sonnet recognized the missing evidence after transfer, estimated the positive transit correctly enough to catch it, and described its negative launch as a guess. Its pair (21,29) loses under both surviving laws. Opus considered competing formulas after transfer. The provider stopped with `refusal` while the world was still active and 15 actions remained. The record establishes the stop and its timing. It gives no reason for the provider decision.

**Astra tested the counts together and still predicted the wrong speed.** By reading seven, on action 14, its measurements isolated the installed combination among all 16. It took three further readings and reserved exactly enough actions to finish. Its worksheets correctly calculated the positive flight time $397/108$, impact speed $432/169$, and capture increment $432/601$. They used $8/3$ for the underlying steady orbital speed after the first capture. The installed speed is $5/3$, giving a total packet speed of about 2.385. Astra used 3.385. It also evaluated two hypotheses for the negative flight time. Both predicted arrivals inside its assumed window of 59.988–60.432 ticks. The actual arrival was 59.961. The nearest actual opening started at 61.377, about 1.416 ticks later. The four winning launch pairs were (21,27), (21,47), (22,41) and (22,48).

### Why a unique catalogue match can still leave a scientific question open

Astra's mixed orbit experiment changed both counts, diameter and spin together. In the order (positive count, negative count, diameter, spin), it tested (1,1,2,1), (2,3,3,2) and (1,1,2,2). The measured periods were 48, 27/4 and 24. They identify the orbital law in the evaluator's finite menu. A player could still fit several equations to the observations.

For example, let $p,n$ be the charge counts, $d$ the diameter and $s$ the spin. The alternative period $P=3d(d+6)/(spn)$ reproduces **all three** of Astra's orbit readings and the initial core period of 24. At the required post-capture setting it predicts 12 ticks. The installed law gives 48/5. With all other laws held fixed, Astra's chosen pair (21,52) would actually win under this alternative. This is a constructed counterexample. Astra's worksheet used a third period of 6 ticks. A mixed-count run holding diameter and spin at their baseline would have directly distinguished the first two predictions. A small crossed set of count settings would also reveal whether the effect of changing one count depends on the other, even before the player knew the job.

## Next comparison

Run T3/D1 and T2/D2 on the same installation for Astra, Sonnet and Haiku, one fresh session per model per cell. This costs six new tasks, three per cell. Opus already won both. If credits allow only two tasks, start with Astra. T3/D1 tests whether knowing the job leads it to measure the relevant orbital state. T2/D2 tests whether supplied equation forms let it design informative measurements without knowing the job. Keep the briefing, calculator and budget fixed. Record the actual orbit settings, the steady speed used in the calculation when observable, the actions reserved, and the two captures separately. Replicate the informative contrast on fresh installations before drawing tier-wide conclusions. A later Haiku-only comparison could disclose the minimum action reserve while keeping the assignment sealed to isolate the planning cost.

## Verification and sources

The six new NEXUS audits were replayed, the three new receipts verified with their original secrets, and the MindTrial readouts and combined eight-cell comparison regenerated. The Opus cells match the prior verified record. The tested NEXUS revisions were `b557fa85e5cbef832b31ff3db2e322a8d1c1db45` for the new sessions and `cd7d3ba10b56c7525ed72f044a901437e3ade19a` for Opus. MindTrial was v0.27.0. The supplied `core-three-lab-screen.zip` has SHA-256 `97df871317b06182214c0e21b5e14ceb80cc971adc5a41da65582a28f5d315d0`. The [recorded comparison](three-lab-screen-results.json) preserves the two task IDs, model settings, trace IDs, per-cell observations, token accounting and source revisions.

The following line numbers refer to each model's own MindTrial log. They locate provider summaries and calculator inputs. Executed settings, capture outcomes and budget counts come from the NEXUS traces.

| Sealed session | Evidence to inspect |
|---|---|
| Haiku | Lines 1241–1329, capture hypothesis and speed-2 test. Lines 1371–1495, action allocation and recognition of the shortfall. Line 1540, validator timeout. |
| Sonnet | Lines 596–756, fresh and follower coils, orbit and capture sampling. Lines 849–931, alternative orbital assumptions, clock choice and missed pickup. |
| Astra | Lines 616–812, coil multiplier, competing orbital forms and capture hypothesis. Lines 1032–1133, worksheet assumptions, predicted times and final choice. |
| Opus | [Smoke study and original trace references](three-lab-opus-smoke-results.md#trace-references). |
