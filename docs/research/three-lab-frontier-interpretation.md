# What did stronger players do differently?

19 December 2026 · [Frontier results](three-lab-frontier-results.md) · [Earlier reserve study](three-lab-reserve-period-rerun-results.md) · [Checks](../../tests/unit/test_three_lab_precision.py)

**The largest gain came when the job changed.** Stronger players more often tested how the apparatus behaved away from the primary settings, used the opportunity to collect evidence after a miss, and made accurate predictions on new inputs. A weakness remained even in some wins. Two orbit laws that require incompatible reserve schedules agree with every orbit reading collected by both Astra modes on installation 1447.

## Where the gain appeared

Both groups played 1445 and 1447 with a visible primary job, hidden equations and reserve period, the same tools and 42 actions. The earlier group used briefing 9 with Astra medium, Gemini 3.8 Flash high and Kimi K3.1 Pro max. The frontier group used briefing 10 with both Astra xhigh modes, Fable 5.2 max and Gemini 4 Carbon high. Neither received the strategy hint.

| Observation | Earlier, 12 scores | Frontier, 15 scores |
|---|---:|---:|
| Initial lab readings per session | 9.83 | 10 |
| Varied orbit diameter before first entry | 3/12 | 12/15 |
| Varied diameter by final lab exit | 3/12 | 15/15 |
| Measured the reserve's one-coil follower setup at bench scale | 4/12 | 13/15 |
| Succeeded on the first primary pulse | 9/12 | 5/15 |
| Took an orbit reading after a first miss | 0/3 | 10/10 |
| Reached reserve | 11/12 | 15/15 |
| Caught the first reserve marker, per pulse | 3/11 | 12/15 |
| Caught the second, given a first hit | 2/3 | 12/12 |
| Won the mission | 2/12 | 12/15 |
| Correct ring, orbit and capture predictions | 3, 3, 11 of 12 each | 14, 13, 15 of 15 each |

**Choice of evidence.** Even among the ten earlier players who took ten readings before core entry, only three varied orbit diameter. Eight of twelve took only the two primary orbit settings across all visits. All eight lost. Of the eleven who reached reserve, the three who tried another diameter caught the first marker and the other eight missed it. All three hits were on 1445. The split describes the runs and cannot isolate a causal effect of diameter. Median calculator use actually fell from 33 to 15 calls per scored session. Calls differ in complexity.

**Planning beyond the first pulse.** Earlier, Flash corrected a miss without returning, and two Kimi sessions used one return reading each on capture. In the frontier group every first miss led to all three return readings and a successful second shot. Fable on both 1445 runs and Carbon on 1447 repetition two described planning a miss to regain access before firing. The [first-pulse analysis](three-lab-frontier-results.md#where-the-missions-diverged) distinguishes those cases from ordinary misses. A successful first shot locked the lab for the rest of the mission. This makes first-shot accuracy a poor measure of the entire strategy.

**Using what was learned.** The exact one-coil reading with leader speed 3 and follower speed 1 lets a player scale the flight time to the reserve track. Handover asks about a leader at speed 4. Fourteen frontier players got it right, including eleven of twelve without the previously predictive slow-pair reading. This is evidence of useful generalization beyond a single lookup. On the same two installations, Astra medium got 8/12 handover answers correct, standard xhigh 12/12 and Pro xhigh 10/12. The large gains across groups came on ring and orbit. Capture was already strong.

**What still failed.** All three frontier losses used the correct positive flight time of 16/3 ticks, then predicted the wrong time for the inlet to return. Extrapolating the orbit remained a problem even when the player could carry the ring calculation to a new track.

These observations cannot identify a memory, training or attention mechanism. The models, effort and briefing changed together. Briefing 10 clarified the return allowance and the ring handover. The ring wording appeared only after the mission, so it cannot explain an earlier lab choice. Fable's [two response limits](three-lab-frontier-results.md#why-fable-stopped-twice-on-1447) left one assignment unscored. Verified wins per assignment were 12/16. The candidate ring rule in one interrupted attempt was accurate despite the failure to finish.

## Where Astra standard and Pro diverged

Both used `gpt-6-astra` at xhigh. The only change to the model settings was the execution mode. OpenAI's [reasoning guide](https://developers.openai.com/api/docs/guides/reasoning#reasoning-mode) describes Pro as applying additional model work to a response. Both modes had access to the same equipment and the same action budget.

| Installation, repeat | Standard | Pro | What separated them |
|---|---|---|---|
| 1445, 1 | Won, 3/3 handover | Won, 2/3 | Identical firing schedules. Pro missed the ring prediction. |
| 1445, 2 | Recovered, won, 3/3 | Won immediately on primary, won reserve, 3/3 | Pro saved a visit. Both finished correctly. |
| 1447, 1 | Recovered, won, 3/3 | Passed primary first try, lost at reserve, 2/3 | Standard returned for two orbit readings and used 27 ticks. Pro used 45 and also missed the orbit handover. |
| 1447, 2 | Recovered, lost at reserve, 3/3 | Recovered, won, 3/3 | Both used the same two primary shots. Standard used 24¾ ticks at reserve and Pro used 27. |

**Pro did better on the first pulse, tied on missions and did worse on handover and efficiency.** It hit 3/4 first pulses versus 1/4. Each delivered three verified wins. Pro took 55.3 versus 21.1 minutes of summed MindTrial task time and generated 200,075 versus 59,830 tokens. Four pairs with one mission win unique to each mode cannot establish an underlying disadvantage.

| Calculator calls across four sessions | Standard | Pro |
|---|---:|---:|
| Through first pulse | 14 | 13 |
| Between first and second primary pulses | 8 | 2 |
| From full power through reserve pulse | 10 | 4 |
| After reserve, before submitting handover | 6 | 33 |
| Total | 38 | 52 |

The additional calculator calls were concentrated **after the mission outcome was fixed**. This timing does not locate the extra reasoning tokens. Pro spent 17 of those 33 calls on 1445 repetition one and 12 on repetition two. It saw the same four ring settings in both, in a different order. The first worksheet sequence ended with a rule that gives the correct speed-3 time, 2438/579, but predicts 2462/603 at speed 4. The second checked a speed-dependent saturation term against the three-coil time and predicted the correct 674/167. The first session had relevant evidence available. The unresolved step was finding a rule that used it successfully.

On 1447 repetition one, Pro succeeded early and lost its opportunity to measure again. That tradeoff could have mattered. It cannot explain the reversal in repetition two. There the modes took the same first eight measurements, both missed and returned, and both recovered with the same schedule. Standard took two more orbit readings and Pro one. Standard's reserve worksheet used an alternative rule, then its handover worksheet after the miss used the installed expression and gave 12/11. Continuing the reserve rule would have given 19/16. The change is observable. Whether the miss triggered it is unknown.

## A weakness shared by winners and losers

Take the alternative period calculation from standard Astra's second 1447 run. For positive and negative charge counts *p* and *n*, diameter *d*, spin *s* and *q = pn*, compare the two periods in ticks.

| Rule | Period |
|---|---|
| Installed on 1447 | `12 d² / (s (q + (p−1)(n−1)))` |
| Alternative | `2 d² ((p+n)² + 2) / (s q²)` |

Both periods scale with *d²/s*. Varying diameter or spin cannot separate them at a charge pair where they already agree. **All 16 orbit measurements across the four Astra sessions on 1447 used just the five charge pairs where the rules coincide.** Those pairs were (1,1), (1,3), (3,1), (2,3) and (3,2). They include both primary states. This explains how the same ambiguity can survive even successful recovery. It does not imply that all four players considered this formula.

The other four pairs, (1,2), (2,1), (2,2) and (3,3), distinguish the two rules at every legal diameter and spin. Fable's winning 1447 session tested three of them. Carbon's winning session tested (2,2) on its return. Its losing session tried none. A single change from (1,3) to (1,2) at diameter 4 and spin 2 gives **48 versus 44 ticks**. That experiment also separates the installed rule from the two other [example fits](three-lab-frontier-results.md#why-three-internally-consistent-schedules-missed). These alternatives were identified after seeing the losses.

### A harder test of scientific discovery

Build a separate matched pair of installations using these two orbit laws. Keep the initial public records, primary job, equipment, tolerances and costs identical. Give players fresh sessions with each law hidden. The table shows a counterfactual calculation. The proposed installation has yet to be built and qualified.

| Reserve result with the same flights and capture gain | Installed | Alternative |
|---|---:|---:|
| Period before capture | 27 | 24¾ |
| Steady period after capture | 10.8 | 10.125 |
| Valid positive launch ticks | 22, 23 | 20 |
| Complete winning schedules on the current grid | 8 | 4 |

There is **no shared winning schedule**. A player who keeps testing only the familiar charge pairs gets identical orbit evidence in both worlds. A single discriminating test is affordable. Keep credit for any working schedule, including an approximation. Separately record whether the player obtained distinguishing evidence before lock, whether it translated into the correct launch, and whether the player succeeded across both worlds. A single win can still be a guess.

As a diagnostic, give fresh matched controls the same discriminating measurement. Improvement would support an experiment-selection bottleneck. Persistent misses would point toward interpretation or execution. Keep the main benchmark unassisted. This separation between obtaining evidence and using it is also studied in [Causal Discovery Bench](https://arxiv.org/abs/2611.09934), a different experimental setting. The comparison here is exploratory. Future tests should use fresh installations and fix rival predictions before collecting results.

## Audit trail

The comparison uses the [original reserve records](three-lab-reserve-period-results.json) and [completed reruns](three-lab-reserve-period-rerun-results.json), filtered to scored hidden-period assignments, and the [frontier records](three-lab-frontier-results.json), once per preset and task ID. It excludes the separate instruction experiment. We checked all 27 scored histories against the original readouts. A measurement counts on operation, with initial readings ending at the first move into the core. Diameter variation means at least two diameters across completed orbit tests. Only three frontier players varied diameter while holding both counts and spin fixed. Other changes can also be informative.

Calculator phases use the ordered MindTrial tool calls and firing-clock operations. Worksheet expressions and provider summaries support case interpretations. They do not establish internal deliberations. Raw logs remain private. The [regression tests](../../tests/unit/test_three_lab_precision.py) replay the public commands, check all 72 legal orbit settings against the two formulas and enumerate the eighth-tick launch grid with exact fractions. The reserve calculation holds the flight times at 16/3 and 2438/193, circumference at 24 and capture gain at 36/49.
