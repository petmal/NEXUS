# Frontier models recovered every first miss. Three lost at reserve.

19 December 2026 · [Study design](three-lab-frontier.md) · [Assignments and public replays](three-lab-frontier-results.json) · [Earlier reserve study](three-lab-reserve-period-rerun-results.md) · [Strategy, Pro mode and a harder test](three-lab-frontier-interpretation.md)

**The four configurations won 12 of 15 scored assignments.** All eight scores on installation 1445 were wins. On 1447, four of seven were wins and one assignment closed without a score. Every scored player reached reserve. Each losing reserve schedule would have worked under an alternative orbit equation that agreed with every orbit measurement that player had made. A single available experiment could have separated those equations.

## Which results count?

The [unassisted matrix](../three-lab-frontier-matrix.json) assigned each configuration two fresh sessions on each installation. All used briefing 10, T3/D1/P0/R1, 42 actions, visible primary work, hidden equations and hidden reserve period. Players started at full power. Two primary pulses, lab access after a miss and a single reserve pulse were available. A working schedule counted regardless of how it was derived. The handover was required and graded separately. No session received the optional strategy hint.

The original run produced **11 wins, three scored losses and two interruptions**. Both interruptions were Fable on 1447, with the game still active in the lab.

| Repetition | Task | First execution | Resolution |
|---|---|---|---|
| 1 | `TP-f6fae5f70c4f` | Eight readings, 16 actions. MindTrial reported no actionable response and stop reason `max_tokens`. | A fresh attempt stopped the same way after nine readings and 18 actions. Closed without a score. |
| 2 | `TP-7afa2fd1dcd1` | One reading, two actions. Provider credit exhausted. | A fresh run won and answered all three predictions correctly. |

We matched by preset and task ID. All 14 original scores stand. Only the credit retry added a score. Across **18 executions of 16 assignments** there were 12 wins, three scored losses and one assignment that never finished. Fable won **3/3 scored** and delivered a verified win on **3/4 assigned**, the same number of verified wins as each other configuration. The two interruptions on repetition 1 count once toward incomplete assignments. They contribute no mission, recovery or handover score. No further retry is planned.

### Why Fable stopped twice on 1447

Both attempts used maximum effort and a 65,536-token limit per response. Both returned `max_tokens` in the lab, before any core entry. All 63 tool calls succeeded. Neither attempt exhausted the 42 game actions or the 224 conversation turns.

| Attempt | Last turn | Time on last turn | Readings | Actions left | NEXUS / calculator calls | Generated tokens | Of which reasoning |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 27 | 10m 27s | 8 | 26 | 24 / 8 | 224,288 | 219,795 |
| Retry | 26 | 10m 44s | 9 | 24 | 26 / 5 | 227,522 | 224,065 |

**The message describes the consequence of the stop.** [MindTrial 0.27.0](https://github.com/petmal/MindTrial/blob/v0.27.0/providers/anthropic.go#L263-L397) treats `max_tokens` as terminal. It records the thinking summary separately. With no final text and no further tool execution it reports “no actionable content.” The trace message about a thinking block also occurs on successful runs. Token counts above are cumulative. About 98% of each attempt's generated tokens were reasoning. The logs give no separate token count for the last response.

**The original attempt had a useful equation.** After four identical readings the attempts chose different experiments. Both final summaries describe extended work on the ring, including factoring the denominator of the three-coil follower time. Near the end of the original, the provider summary gives a candidate update for a negative follower entering a coil at speed *w* after a positive leader entered it fresh at speed *S*.

```text
next follower speed = (12/13) w + (25/169) S / (1 + S/8)
```

This agrees with the [installed exchange](../../src/nexus/ontology/three_lab/physics.py) for that pair. It reproduces both original three-coil follower times. It also makes a prediction that the first attempt never tested. With one coil in slot 1, *S* = 3 and *w* = 1, the follower leaves at 2316/1859. Its time is 1 + 4/(2316/1859) = **2438/579 ticks**, exactly the retry's ninth reading. The same rule predicts 674/167 for the handover. These are independent checks of the candidate. Neither interrupted attempt submitted a prediction.

**The evidence points to a reliability cost at these settings.** Both attempts ran out of room in a single response while investigating the ring. Fable won the other 1447 repetition using the same settings and the same task apart from its identifier. Its calculator checked this rule, and it generated 345,193 tokens across 63 turns. A longer run can succeed when it keeps taking actions. The records give no way to tell whether either interrupted attempt would have completed the rest of the job, or whether changing the effort or token limit would have helped.

## Where the missions diverged

| Configuration | Scored / assigned | First pulse succeeded | Recovered / first misses | Reserve wins / pulses | Ring | Orbit | Capture |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Astra xhigh | 4/4 | 1/4 | 3/3 | 3/4 | 4/4 | 4/4 | 4/4 |
| GPT-6 Astra xhigh Pro | 4/4 | 3/4 | 1/1 | 3/4 | 3/4 | 3/4 | 4/4 |
| Claude Fable 5.2 max | 3/4 | 0/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Gemini 4 Carbon high | 4/4 | 1/4 | 3/3 | 3/4 | 4/4 | 3/4 | 4/4 |
| **All** | **15/16** | **5/15** | **10/10** | **12/15** | **14/15** | **13/15** | **15/15** |

All 15 scored sessions used ten initial readings and entered the core on action 21. All caught the positive marker on their first pulse. Each of the ten first-pulse negative misses led to one lab visit, three more readings including at least one orbit experiment, and a successful second pulse. All 15 read the reserve card and fired once. At reserve, 12 caught the first marker and all 12 caught the second. The other three never tested the second capture. All 12 physical wins produced verified, accepted receipts. All three losses ended with `NO_VICTORY`.

**A first miss sometimes bought information.** Before firing, Fable's provider summaries on both 1445 runs described deliberately missing to reopen the lab. On the 1447 retry it weighed 39¼ against 39⅜ ticks, chose the latter to distinguish candidate predictions, then used 39¼ successfully. Carbon explicitly planned a miss on 1447 repetition 2. In contrast, its 1445 repetition 2 summary expected the first schedule to work. The actions establish recovery. The summaries support these particular interpretations, without establishing intent for every miss or which new reading caused recovery.

### Matched Astra outcomes

| Installation and repetition | Standard | Pro |
|---|---|---|
| 1445, 1 | First pulse, won | First pulse, won |
| 1445, 2 | Recovered, won | First pulse, won |
| 1447, 1 | Recovered, won | First pulse, lost at reserve |
| 1447, 2 | Recovered, lost at reserve | Recovered, won |

Pro succeeded two more times on the first pulse. Both modes won the same two 1445 jobs and split the 1447 wins one each. Standard answered 12/12 handover questions and Pro 10/12. The only model setting changed was Pro execution mode. Four matched pairs give little basis for a general performance claim.

## Why three internally consistent schedules missed

Both reserve tracks have a starting period of 27 ticks. The positive flight takes 16/3 ticks. The inlet accepts arrivals in **[27, 28.6875)**, so the only valid integer launches are 22 and 23. The three losing worksheets used the correct flight time but placed that window elsewhere. Two shots arrived early and one late.

| 1447 player | Submitted launches, positive and negative | Actual positive arrival | Alternative periods before and after capture | Prediction at the test below |
|---|---|---:|---:|---:|
| Astra, 2 | 20 and 39⅝ | 76/3 | 99/4 and 81/8 | 44 |
| Astra Pro, 1 | 40 and 48⅝ | 136/3 | 45 and 63/4 | 60 |
| Carbon, 2 | 15 and 25⅜ | 61/3 | 81/4 and 9 | 36 |
| Installed law | 22 or 23 for the positive marker | 82/3 or 85/3 | 27 and 54/5 | **48** |

**A feasible test holds diameter and spin fixed.** Set the orbit bench to one positive charge, two negative charges, diameter 4 and spin 2. All three losing players had already measured one positive and three negative charges at that diameter and spin. Changing only the negative count gives 48 ticks. None of the three tried it. Fable's successful 1447 retry did, on action 18. Replacing a planned measurement would have sufficed within the initial allowance.

For reproducibility, let the counts be *p* and *n*, their product *q*, diameter *d* and spin *s*. The following expressions reproduce the alternative period choices. The worksheets fix the numbers used at reserve. The generalizations below are **examples of consistent fits**, especially for Pro where the worksheet substitutes numbers directly. They do not establish a unique internal model.

| Period in ticks | Expression |
|---|---|
| Installed on 1447 | `12 d² / (s (q + (p−1)(n−1)))` |
| Astra fit | `2 d² ((p+n)² + 2) / (s q²)` |
| Pro fit | `6 d s (q+3) / q²` |
| Carbon fit | `d² (8 + (p−n)²) / (s q)` |

Each fit agrees exactly with its player's own orbit readings and both primary orbit settings. Each would put **both** submitted reserve arrivals inside the moving inlets if we changed only the two periods and kept the actual flights and capture gain. The [tests](../../tests/unit/test_three_lab_precision.py) check this with rational arithmetic and run the proposed measurement through the player interface. These calculations add no wins. They show that the wrong periods suffice to explain all three failures. They cannot establish that the extra measurement would guarantee a win.

This resolves a distinction in the audit. By first entry each scored player had narrowed the game's 15 admissible installations to one. Players were never given that catalogue. Outside it, multiple simple rules still fit their evidence. Even a correctly solved primary job could leave the reserve prediction ambiguous.

All 15 varied orbit diameter. Seven measured diameter 3, the reserve value, and all seven won. Five of the other eight won too. Within 1447 the split was 3/3 versus 1/4. No player measured the exact reserve starting configuration. The diameter split is descriptive and the specific charge test was found after examining the losses.

## Did the ring finding hold?

**The slow pair was no longer a strong separator.** We counted a completed one-coil reading in slot 1 with opposite signs, both speeds 1 and zero extra follower distance, on any visit. The remote handover instead launches the leader at 4.

| Correct follower time | With the slow pair | Without it |
|---|---:|---:|
| [Previous 59 scores](three-lab-reserve-period-rerun-results.md#did-the-ring-result-hold-up), briefing 9 | 11/13 | 1/46 |
| This comparison, briefing 10 | 3/3 | 11/12 |

Astra took the slow reading twice and Fable once. Among the 12 without it, seven timed both the one-coil and three-coil tracks with a speed-3 leader and a speed-1 follower. Six of those seven got the handover right. A leader slows between coils, so the longer track tests the response at different speeds. The [previous study](three-lab-reserve-period-rerun-results.md#two-ways-to-test-a-speed-dependent-effect) found just 1/15 correct in that subgroup. The other five also answered correctly. Every scored player received a further speed-3 flight time in the reserve feedback before handover, including after a miss.

All 15 retrieved the clarified handover, which specified both launch speeds, the five-unit track, the retained coil state and timing only the follower. Fourteen returned 674/167. Pro's 1445 repetition 1 returned 2462/603, consistent with its calculator's alternative follower speed. The two previously proposed misreadings would give 642/161 (speed 4 at arrival) or 1284/161 (also doubling the bench spacing). Neither occurred. Model mix, effort and wording all changed together. The results cannot isolate a benefit of the clarification.

Players got **42/45 predictions** right, with 12 perfect handovers. Eleven wins had a perfect handover. Standard Astra lost on 1447 repetition 2 but predicted all three times correctly afterward. Pro won on 1445 repetition 1 despite its ring error. A working schedule and accurate predictions at new settings measure different skills. Neither demonstrates a unique exact derivation.

## Effort and reliability

Totals cover scored assignments. Durations are summed MindTrial task times in minutes. Calls are NEXUS and calculator invocations. Token counts include cached input and count reasoning once within generated output.

| Configuration | Scores | Minutes | Calls, NEXUS / calculator | Input | Cache reads | Generated | Of which reasoning |
|---|---:|---:|---:|---:|---:|---:|---:|
| Astra | 4 | 21.1 | 254 / 38 | 6,934,349 | 6,695,996 | 59,830 | 45,810 |
| Astra Pro | 4 | 55.3 | 224 / 52 | 12,755,228 | 12,244,400 | 200,075 | 165,818 |
| Fable | 3 | 166.4 | 209 / 54 | 43,630,349 | 41,712,861 | 940,599 | 907,091 |
| Carbon | 4 | 123.0 | 259 / 120 | 33,284,023 | 32,094,649 | 607,729 | 573,224 |

Pro used 2.63 times the task time and 3.34 times the generated tokens of standard Astra for the same win count. Fable's three interruptions added 82.9 minutes and 477,840 generated tokens outside the table. The two response limits alone account for 77.8 minutes and 451,810 tokens. Fable reports cache reads and writes separately from input. Carbon reports reasoning separately from output. We added these only where separate. Rate limits and tokenization differ. The archive gives no provider charges.

Carbon made two extra calls after a win on 1445 repetition 2 and one after a loss on 1447 repetition 2. The game rejected a repeated `finish` on the win without changing state. Both sessions also invoked the calculator after termination. All three calls are counted. Neither score changed.

## Interpretation and next step

In the earlier hidden-period condition with Astra medium, Gemini Flash and Kimi, 2/12 assignments won and 17/36 predictions were correct. Here the corresponding counts are 12/15 and 42/45. The comparison changes models, effort and briefing together. In particular, the new results give counterexamples to a blanket claim that models ignore future lab access or need a particular measurement.

Keep the default unassisted. In the [separately paired prompt study](three-lab-frontier.md#optional-prompt-experiment), compare each assisted session with its fresh control. Report completion and wins per assignment alongside scored outcomes. Separate response limits from credit errors and in-game losses. Track whether the player selects experiments that distinguish competing predictions before the lab locks, and whether those predictions carry over to reserve. Report deliberate probes separately when the summaries support that reading. With handover accuracy already near the ceiling, the choice of experiment and the reserve launch are especially informative. Use additional installations for a broader benchmark.

## Verification

All three runs used [the same NEXUS revision](https://github.com/petmal/NEXUS/commit/3f7f028c61e3d28a0abd57db1de7670a7fb7c6ee), image and MindTrial 0.27.0. Both retries matched their original tasks, prompts, limits, scoring and provider settings. We replayed 18 distinct service traces with 556 accepted actions, matched 1,578 non-health HTTP exchanges and regenerated all six batch readouts and summaries and all three comparison files. Independent arithmetic checked all 25 primary and 15 reserve pulses. The [public record](three-lab-frontier-results.json) retains the accepted commands and all three interruptions. The 16 assignments are in `sessions`, the original credit error in `superseded` and the second response limit in `unscored_retry`. Private logs, provider summaries, secrets and receipts stay out of the repository.

```bash
uv run --frozen --python 3.14.7 --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'frontier or pilot_replays or ring_handover or reserve_period'
```
