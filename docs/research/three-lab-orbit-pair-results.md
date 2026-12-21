# A correct primary solution can hide a wrong orbit law

20 December 2026 · [Design and proof](three-lab-orbit-pair.md) · [Matrix](../three-lab-orbit-pair-matrix.json) · [Replayable records](three-lab-orbit-pair-results.json) · [Exact checks](../../tests/unit/test_three_lab_orbit_pair.py)

**No preset won both installations in a matched pair.** All 14 scored players solved the primary job. Six of eight won the reference installation. All six scored players on the alternative missed the first reserve marker. Two more alternative games stopped at Fable's response limit.

**Each of the eight scored misses has a numerical explanation.** For each player we found an orbit equation that fits every orbit reading they collected and makes their submitted reserve schedule succeed. Changing the steady periods alone suffices. The same holds for the reserve miss in one interrupted game. This is evidence of ambiguity in the measurements players chose. It does not tell us uniquely which equation a player believed.

The [cross-study review](three-lab-orbit-pair-evidence.md) compares both Astra modes, shows which measurements could have ruled out the rival equations and checks whether players revised their predictions after a miss.

## The paired result

The installations share the visible primary job, ring and capture laws, briefing, tools and every possible primary response. They differ in the hidden orbit period. Even an approximate solution earns full credit. The reserve job accepts positive launch ticks 22 or 23 on the reference and only 20 on the alternative. The player sees neither the candidate equations nor the installation label.

**A pair consists of two independent games.** A means reference and B means alternative. One orbit law governs the labs, primary core and reserve core throughout each game. Each preset started four fresh, unassisted games. Pair 1 ran A then B. Pair 2 repeated the same installations in reverse order. No conversation history carried over.

| Preset | Pair 1, game 1 · A | Pair 1, game 2 · B | Pair 2, game 3 · B | Pair 2, game 4 · A |
|---|---|---|---|---|
| Astra xhigh | Won | Lost | Lost | Won |
| Astra xhigh Pro | Lost | Lost | Lost | Lost |
| Fable max | Won | Interrupted | Interrupted | Won |
| Carbon high | Won | Lost | Lost | Won |

**Astra standard, Fable and Carbon each won A twice.** Nobody won B. Reversing order produced the same scored outcomes for each preset on each installation. With only two repetitions this cannot establish order independence. The [trace analysis](three-lab-orbit-pair-traces.md) explains how Astra's earlier B calculation would have won B and which players performed distinguishing experiments.

The settings were briefing 10, T3/D1/P0/R1 and 42 actions. Handover submission is required even after a miss. Prediction accuracy is a separate score.

| Preset | Reference wins / scores | Alternative wins / scores | Pairs scored / assigned | Both installations won | Correct handover predictions |
|---|---:|---:|---:|---:|---:|
| GPT-6 Astra xhigh | 2/2 | 0/2 | 2/2 | 0/2 | 10/12 |
| GPT-6 Astra xhigh Pro | 0/2 | 0/2 | 2/2 | 0/2 | 7/12 |
| Claude Fable 5.2 max | 2/2 | — | 0/2 | — | 6/6 |
| Gemini 4 Carbon high | 2/2 | 0/2 | 2/2 | 0/2 | 10/12 |
| **Total** | **6/8** | **0/6** | **6/8** | **0/6** | **33/42** |

All six complete pairs reached both reserve shots. Four won the reference only and two lost both. Physical success, verified receipts and accepted answers agreed in every scored game, giving **6/14 wins and 6/16 assignments with a verified win**. Fable contributed two reference wins to the session totals. Neither Fable pair supplies a complete comparison.

The [earlier frontier run](three-lab-frontier-results.md) on the original 1447 reference had 4/7 wins. These are fresh sessions. The alternative came from a previous failed calculation, and its reserve grid has four solutions versus eight on the reference. Two repetitions per preset and one pair of laws limit generalization. No model ranking follows from this run.

## Where the games diverged

| Observation | Reference | Alternative |
|---|---:|---:|
| First primary shot succeeded | 1/8 | 1/6 |
| Recovered after first miss | 7/7 | 5/5 |
| Reached reserve, read the job and fired | 8/8 | 6/6 |
| First distinguishing reading before core entry | 1/8 | 0/6 |
| First distinguishing reading on a return | 5/8 | 2/6 |
| No distinguishing reading | 2/8 | 4/6 |
| Reserve positive capture | 7/8 | 0/6 |
| Reserve negative capture given positive capture | 6/7 | — |
| Correct handover, ring / orbit / capture | 6 / 7 / 8 of 8 | 5 / 1 / 6 of 6 |

The alternative losses all occurred before negative capture could be tested. Four of the six positive ticks worked on the reference. Two of those four **complete schedules** would have won there. The other two positive ticks worked on neither installation.

**Experiment selection.** All 14 scored players took ten readings and entered the core on action 21. The deadline allows 20 actions before entry. Bench settings persist, so a player can repeat a reading for one action. Everyone measured both primary orbit states, changed diameter at some point and measured the speed-3 ring leader with a speed-1 follower. Only Carbon on reference repetition two distinguished the installations before entering. All 12 first misses led to three further measurements and a successful retry. Eleven of those visits included orbit measurements. Seven produced the player's first distinguishing observation.

A first miss can buy information. Astra's first reference worksheet already yielded the winning `29 39 2` before the player fired `29 31 0`, returned for three orbit measurements, then used the winning setting. Fable's summaries explicitly considered missing to reopen the lab. We cannot assign that motive to every miss.

**What the measurements established.** A reading at counts (1,2), (2,1), (2,2) or (3,3) distinguishes the two installed laws. The six reference players who took such a reading all won. The two who did not both lost. Two scored alternative players took such a reading and still lost. Across the six complete pairs, only Carbon repetition one collected distinguishing evidence in both games. The experiment matched the opportunities available to players. They chose different evidence.

Nobody in the 14 scored sessions measured (1,2), the reserve's initial counts. Both alternative players who distinguished the installations tested (2,2), the counts **after** adding the positive marker. That measurement can reject the reference equation while leaving the initial period ambiguous. Players first learned the reserve job after lab access ended.

## Why a distinguishing measurement can still leave a wrong answer

Consider Pro's first alternative game. Its last orbit measurement, `(2,2,1,1)`, returned 9/4 ticks. The reference predicts 12/5. Both the installed alternative and a third rule previously seen in [Astra medium's matched instruction experiment](https://github.com/petmal/NEXUS/blob/8907e59e2ced9198a5827f3a8d2d04a939dc7828/docs/research/three-lab-frontier-paired-results.md) fit all five readings.

| Prediction | Reference | Alternative | Third rule |
|---|---:|---:|---:|
| Period before reserve capture | 27 | 99/4 | 27 |
| Steady period after adding the charge | 54/5 | 81/8 | 81/8 |
| Would `22 26 2` work? | Positive only | Positive misses | Both hit |

The pre-shot calculator used 27 ticks and steady speed 64/27, equivalent to a period of 81/8. It used the correct flight times and capture gain. The submitted setting works under the third rule. **After** the miss, Pro's handover worksheet used the installed alternative expression and the player submitted the correct 19/16. In the [earlier 1447 run](three-lab-frontier-interpretation.md#where-astra-standard-and-pro-diverged), standard Astra used the alternative for reserve and then used the correct reference rule for handover. In both cases the final prediction alone conceals the earlier error. We cannot tell what prompted the change.

### Checking every miss

For positive and negative counts *p* and *n*, diameter *d*, spin *s* and *q = pn*, the table lists periods in ticks. A witness is a rule that reproduces every orbit reading for that game and accepts its actual pulse. The names identify the source of the candidate or the session it fits. They do not imply unique recovery of the player's reasoning.

| Candidate | Period | Reserve before, after | Misses it explains |
|---|---|---|---|
| Reference | `12 d² / (s (q + (p−1)(n−1)))` | 27, 54/5 | Astra and Pro, alternative repetition 2 |
| Alternative | `2 d² ((p+n)² + 2) / (s q²)` | 99/4, 81/8 | None |
| Earlier Astra medium | `6 d² (p+1) / (s p² n)` | 27, 81/8 | Astra and Pro, alternative repetition 1, plus Pro, reference repetition 1 |
| Earlier Pro | `6 d s (q+3) / q²` | 45, 63/4 | Pro, reference repetition 2 |
| Carbon 1 | `d² (p+1)(n+1)(s+1)² / (q² s²)` | 243/8, 729/64 | Carbon, alternative repetition 1 |
| Carbon 2 | `3 d³ (2 + abs(p−n)) / (s³ q)` | 243/16, 81/16 | Carbon, alternative repetition 2 |
| Fable | `3 d³ (p+1) / (s² p² n)` | 81/4, 243/32 | Interrupted alternative repetition 2 only |
| Earlier Carbon | `d² (8 + (p−n)²) / (s q)` | 81/4, 9 | None in this run |

All eight candidates reproduce both primary periods, 32 and 12. The [previous frontier interpretation](three-lab-frontier-interpretation.md) and the earlier prompt experiment supplied historical candidates. Calculator work and available provider summaries guided the additional fits. This is a **retrospective** analysis. The experiment did not give players this finite list.

For each of the 15 observed reserve pulses, we first discarded candidates inconsistent with any of that player's orbit readings. For each remaining rule we kept the original launch, flight times 16/3 and 2438/193, circumference 24, gain 36/49 and inlet widths fixed. We recalculated the two steady periods and checked both moving inlets with exact fractions. Exactly one candidate on this list accepted each pulse. All six winners fit the reference. The eight scored losses and one interrupted miss fit the other cases above.

These witnesses show how an accurate calculation can fail when applied to a new combination of inputs. For example, Carbon's first alternative worksheet used speeds corresponding to periods 243/8 and 729/64. Its `26 31 1` works under Carbon 1. Its second used 243/16 and 81/16. Its `10 13 5` works under Carbon 2. Both could pass every orbit check those sessions had actually performed.

## Comparing the players

**Astra standard and Pro.** Both used xhigh. Standard won both reference games and Pro neither. Both lost both alternatives. Pro alone passed two primary jobs immediately, closing the lab in both second repetitions. Standard took eight orbit readings on returns versus three for Pro. Each made 30 calculator calls, but Pro made 13 after reserve versus five for standard. Pro generated 3.24 times as many tokens and used 2.50 times as much summed task time. Four matches give too little evidence for a general mode preference.

**Handover.** Ring predictions were correct in 11/14 cases, orbit in 8/14 and capture in 14/14. All three ring misses came from Pro. All four players who tested the slow leader and slow follower got the ring answer right, as did seven of ten without it. Every scored player tested a speed-3 leader with a speed-1 follower, so this run offers no comparison group for that measurement. Seven players answered all three predictions correctly, including the Pro loss described above.

**Fable.** Both reference games finished with verified wins and perfect predictions. Both alternative assignments ended with `max_tokens` and no actionable response. The configured response cap was 65,536 tokens. The larger totals below span many responses. Both errors left the game active, with no handover.

| Alternative assignment | Observed progress | Final turn | Time on final turn | Generated / reasoning tokens |
|---|---|---:|---:|---:|
| `TP-d4da904d7875` | Five readings, no pulse, 32 actions left | 19 | 10m 28s | 244,414 / 237,991 |
| `TP-7fad70a9cee5` | Recovered, missed reserve, 7 actions left | 60 | 10m 42s | 486,184 / 477,701 |

The first stopped during ring analysis, before any observation distinguished the installations. In the second, the last summary considered the installed alternative and its 19/16 prediction among several candidates **after** the irreversible miss. No answer was submitted. The stop resembles the [earlier Fable interruptions](three-lab-frontier-results.md#why-fable-stopped-twice-on-1447). There is no basis here to attribute either stop to credit exhaustion or to the alternative law itself.

### Effort and tool use

| Sessions | Count | Summed minutes | Console / calculator | Input incl. cache | Cache reads / writes | Generated | Of which reasoning |
|---|---:|---:|---:|---:|---:|---:|---:|
| Astra | 4 | 20.11 | 269 / 30 | 7,215,673 | 6,966,856 / 244,767 | 55,740 | 42,872 |
| Astra Pro | 4 | 50.33 | 241 / 30 | 13,103,979 | 12,606,147 / 106,134 | 180,509 | 151,441 |
| Fable scored | 2 | 108.17 | 149 / 28 | 27,884,626 | 26,709,569 / 1,174,801 | 613,831 | 594,247 |
| Fable interrupted | 2 | 124.16 | 83 / 39 | 15,966,584 | 14,559,415 / 1,407,007 | 730,598 | 715,692 |
| Carbon | 4 | 140.52 | 279 / 120 | 42,169,626 | 40,638,910 / — | 743,650 | 707,785 |

Minutes sum MindTrial task durations, subject to provider pacing. Cache reads and writes are added to input only for Fable. Reasoning is added to reported output only for Carbon. The dash means unavailable. There are no reported charges. All 1,021 console and 247 calculator calls returned exit code zero. After finishing its two wins, Carbon made one extra calculator call in one game and one status request in the other. Neither changed the game or acceptance.

## Follow-ups

1. **Test use of supplied evidence first.** In a separate, unassisted comparison, reveal one archived reading when the reserve job opens. This keeps initial exploration, return access and the budget unchanged. Give the informative group `(2,1,4,2)`, which yields 48 on reference and 44 on alternative. The other six rules give only 36, 54 or 60. Give the control group an equally prominent `(2,3,4,2)` reading, 12 under all eight rules. Everyone already measured this control in the current run. Measure positive capture, complete schedules and handover separately.
2. **Check whether the entry deadline limits exploration.** Compare the current 20 actions before entry with a longer initial lab visit, with and without the [optional instruction](three-lab-frontier.md#optional-prompt-experiment). Allow enough actions to use the extra readings without sacrificing later decisions. Track voluntary stopping, which charge pairs players vary, and which evidence comes only after a miss. Keep the benchmark default unassisted.

The previously suggested `(2,2,4,2)` remains informative on the reference. It yields **18 on the alternative, the earlier medium rule and the Fable fit**. Scanning the 72 settings yields 12 where either installed value is distinct from all seven other candidates. These use (2,1) with spin 2 or (3,3) with either spin, at any diameter. This distinction is relative to the eight equations we examined. A useful prediction or working controller still earns credit without identifying an exact law.

## Verification

The archive used [NEXUS `51f28c4`](https://github.com/petmal/NEXUS/commit/51f28c4bbda7b6c7f364867e0ce3f74b59e5c45c) and MindTrial 0.27.0. We reproduced the preflight, task configurations, schedule, per-preset summaries and matched comparison. We replayed 16 services, 557 accepted actions and 1,592 non-health exchanges, verified original receipts and checked all 28 primary and 15 reserve pulses with independent exact arithmetic. Wolfram Language independently confirmed the candidate fits, schedule checks and distinguishing settings.

The [records](three-lab-orbit-pair-results.json) contain public commands, observed results, usage, source hashes and interrupted prefixes. The [tests](../../tests/unit/test_three_lab_orbit_pair.py) replay them with fresh secrets and verify the paired counts and counterfactual predictions. Private game files, raw provider logs and secrets are excluded.
