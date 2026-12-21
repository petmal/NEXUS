# Does a reminder to test rival explanations improve play?

19–20 December 2026 · [Design and wording](three-lab-frontier.md#optional-prompt-experiment) · [Matrix](../three-lab-frontier-paired-matrix.json) · [Session records](three-lab-frontier-paired-results.json) · [Replay tests](../../tests/unit/test_three_lab_precision.py)

**We saw no gain in wins or handover accuracy.** In 14 complete pairs each condition won three missions. Where both players submitted a handover, each condition got 22 of 39 predictions right. Assisted players took ten more readings in total. Ring readings rose by ten, capture rose by three and orbit fell by three. Just six players in each condition went beyond the two orbit settings needed for the visible job.

**Keep the benchmark unassisted.** A useful next diagnostic is to supply one carefully chosen orbit reading in a separate control. On installation 1447 we found two players who made the same wrong prediction, with and without the reminder. One legal measurement would have exposed the error.

## What changed

Each preset played installations 1445 and 1447 twice under each prompt. The assisted prompt asked players to consider rival explanations and run experiments that distinguish them. Order reversed across installations and repetitions. Both conditions used fresh games with briefing 10, T3/D1/P0/R1, a visible primary job, hidden equations and a hidden reserve period. These are separate from the [earlier frontier comparison](three-lab-frontier-results.md).

Players have 42 actions and must enter the core by action 21. The first 20 actions allow ten cycles of configuring a bench and taking a reading. Reusing a setting costs just one action per reading, so players can take more than ten readings. A first full-power miss unlocks up to three more readings before the last primary attempt. Success locks the lab and reveals a reserve job with one pulse. Both captures are required at each job. Submitting the final handover is required, but its accuracy is scored separately.

## Mission results

| Preset | Unassisted wins / scored | Assisted wins / scored | Complete pairs | Wins in those pairs, unassisted / assisted |
|---|---:|---:|---:|---:|
| Gemini 3.8 Flash high | 0/4 | 0/4 | 4 | 0 / 0 |
| Kimi K3.1 Pro max, text | 0/4 | 0/4 | 4 | 0 / 0 |
| GPT-6 Astra medium | 2/4 | 1/4 | 4 | 2 / 1 |
| GPT-6 Astra xhigh | 2/3 | 3/3 | 2 | 1 / 2 |
| **Total** | **4/15** | **4/15** | **14** | **3 / 3** |

Each condition scored 15/16 assignments and delivered 4/16 wins. All eight physical wins produced valid receipts and MindTrial accepted all eight. There were 22 scored losses and two provider interruptions. Both Astra settings used standard mode.

We matched by preset, installation and repetition. Two pairs won both ways, ten lost both ways and two split. Both splits occurred on 1447. The unassisted player won the Astra medium pair in repetition two. The assisted player won the Astra xhigh pair in repetition one. In both splits the losing player exhausted both primary pulses. **In all 11 pairs where both fired at reserve, the outcome agreed** (two wins and nine losses per side).

The two unmatched scores were both wins, one per condition. Even if both missing games were completed, the difference across these 16 pairs could be at most one win in either direction. With only two observed splits and two installations, the study has little power to estimate the effect on new games.

| Stage, all scored sessions | Unassisted | Assisted |
|---|---:|---:|
| Passed primary on first pulse | 10/15 | 7/15 |
| Returned to the lab after a miss | 4/5 | 7/8 |
| Recovered on second pulse | 4/5 | 7/8 |
| Reached reserve and read the job | 14/15 | 14/15 |
| Fired once reserve was open | 14/14 | 13/14 |
| Captured positive marker per reserve pulse | 7/14 | 6/13 |
| Captured negative marker given positive capture | 4/7 | 4/6 |
| Submitted handover | 15/15 | 14/15 |
| Correct ring, orbit, capture predictions | 5, 7, 14 of 15 | 5, 6, 14 of 14 |

A positive miss leaves the negative outcome untested. Among the 13 pairs with both handovers, correct counts were 4, 6, 12 unassisted and 4, 5, 13 assisted. Seven winners and two losing players got all three right.

## Which measurements changed?

The table uses the same 14 complete prompt pairs throughout. A controlled change varies just the named input between two completed readings.

| Observation | Unassisted | Assisted |
|---|---:|---:|
| Took ten readings before entering on action 21 | 11/14 | 14/14 |
| Initial readings, then extra readings on return | 136 + 9 | 140 + 15 |
| Ring, orbit, capture readings across all visits | 59, 39, 47 | 69, 36, 50 |
| Changed orbit diameter before first entry | 5/14 | 3/14 |
| Changed diameter by final lab exit | 6/14 | 6/14 |
| Controlled change of diameter, initial / final | 2 / 2 | 0 / 0 |
| Controlled change of positive count, initial / final | 14 / 14 | 14 / 14 |
| Controlled change of negative count, initial / final | 1 / 2 | 0 / 0 |
| Measured a speed-1 leader with a speed-1 follower | 2/14 | 4/14 |
| Measured a speed-3 leader with a speed-1 follower | 7/14 | 5/14 |

Every scored player measured both primary orbit settings, `(1,3,4,2)` and `(2,3,4,2)`, before entering. The tuple gives positive count, negative count, diameter and spin. Nobody measured either exact reserve setting. The reserve card only becomes available after lab access ends.

**Flash and Kimi passed primary in all 16 games.** Fifteen stayed with only the two primary orbit settings across all visits. Of 15 reserve pulses, just one captured the positive marker. Kimi took six more readings with the hint and used the same two orbit settings in all eight games. These players often solved the visible job with evidence that left the next job ambiguous.

Across all 27 reserve pulses, players who varied diameter caught the positive marker 12/12 times. Those who held it fixed did so 1/15 times. Eleven of the twelve who varied it were Astra. In this sample changing diameter also identifies exactly the players who went beyond the two primary settings. We cannot isolate the value of diameter itself.

**The earlier ring association recurred.** Use a fresh single coil in slot 1, opposite signs and zero extra distance for the speed-1 follower. With a speed-1 leader measurement, 7/7 submitted ring predictions were right, compared with 3/22 without one. All seven were Astra players who also tried a speed-3 leader. Within Astra medium the counts were 2/2 versus 2/6, and within xhigh 5/5 versus 1/1. Keep these results separate from the [earlier 11/13 versus 1/46](three-lab-reserve-period-rerun-results.md#did-the-ring-result-hold-up). For the reserve job itself the speed-3 measurement matched the launch speeds. Given positive capture, negative capture succeeded 8/9 times with that reading and 0/4 without it. These are associations with choices players made themselves.

## A wrong orbit prediction that survived the reminder

On 1447, Astra medium repetition one measured exactly the same three orbit settings in both games. Both passed primary with `29 39 2`, captured only the positive marker at reserve with `22 26 2`, and gave the same three handover predictions.

For charge counts *p* and *n*, diameter *d* and spin *s*, compare the installed period with a simple alternative consistent with the calculator work. The assisted worksheet substituted the alternative directly. The unassisted worksheet used the equivalent reserve speed `64/27`. Other equations could also fit these observations.

| Period in ticks | Installed | Alternative |
|---|---:|---:|
| Formula | `12 d² / (s (pn + (p−1)(n−1)))` | `6 d² (p+1) / (s p² n)` |
| Three readings, in order `(1,3,4,2)`, `(2,3,4,2)`, `(1,1,2,1)` | 32, 12, 48 | 32, 12, 48 |
| Reserve before capture | 27 | 27 |
| Reserve after capture, before adding the speed gain | 54/5 | 81/8 |
| Orbit handover | 12/11 | 15/16 |
| Earlier suggested probe `(1,2,4,2)` | 48 | 48 |
| **Change only the negative count in `(2,3,4,2)` to get `(2,2,4,2)`** | **96/5** | **18** |

Both used the correct flight times (16/3 and 2438/193) and speed gain (36/49). Changing only the post-capture period makes the observed negative launch at 26¼ succeed under the alternative. With the installed period and the same whole ticks, only 26⅞ succeeds. Flash unassisted in repetition two actually measured `(2,2,4,2)` and got the orbit handover right, but launched at 26¾, one clock step too early.

The [previous Astra alternative](three-lab-frontier-interpretation.md#a-weakness-shared-by-winners-and-losers) differs from the installation at count pairs (1,2), (2,1), (2,2) or (3,3). Across seven complete prompt pairs on 1447, 1/7 unassisted and 0/7 assisted players tested a distinguishing pair before entry. By the last visit it was 2/7 each. Across all scored 1447 games, those who did so got 5/5 orbit handovers right versus 1/9 among the rest. They won 2/5 versus 1/10 missions.

**Exploratory finding.** The new alternative differs at (2,1), (2,2), (3,1), (3,2) or (3,3). Players who tested one of these got 6/6 orbit handovers right versus 0/8 without one. We identified this rule *after* seeing the results. Five of those six players used a return visit to obtain the evidence. Test this association on fresh sessions.

A useful diagnostic would supply the measured period at `(2,2,4,2)` on 1447. It is 19.2 ticks. The three earlier alternatives predict 18, 21 and 16, and the new one predicts 18. This single measurement rules out all four. For a control, supply `(2,3,4,2)` with equal prominence and the same action budget. All five rules predict 12 ticks there. Score the orbit prediction separately from execution. A correct orbit prediction can coexist with a mistimed pulse.

## Reasoning effort and use of the second attempt

Compare Astra settings within each prompt, installation and repetition. Three pairs are available per prompt.

| Matched Astra outcomes | Medium, unassisted | xhigh, unassisted | Medium, assisted | xhigh, assisted |
|---|---:|---:|---:|---:|
| Passed on first pulse | 2/3 | 1/3 | 2/3 | 0/3 |
| Returned for orbit readings | 1/3 | 2/3 | 1/3 | 3/3 |
| Won mission | 1/3 | 2/3 | 1/3 | 3/3 |
| Correct predictions | 7/9 | 8/9 | 6/9 | 9/9 |

Xhigh won five of six versus two of six for medium. In all three games won only by xhigh, medium hit the first reserve marker and missed the second. Xhigh used all three return readings after each of its five first misses, then recovered four times.

**One first miss appears strategic.** In assisted 1445 repetition two, xhigh's provider summary considered a deliberate miss. Its calculator had already returned the winning `29 30 7` before it fired `29 30 0`. It then took two ring readings and one orbit reading, used `29 30 7`, won reserve and gave three correct predictions. Immediate primary success closes the lab, so a first miss can buy information at the risk of losing on the next attempt. The other misses cannot all be assigned that motive.

## Cost of the reminder

Totals below compare the 14 complete prompt pairs only. Times sum MindTrial task durations and include provider pacing. Input includes cache tokens. Generated tokens count reasoning once, adding it to reported output only for Flash. A dash means unavailable. The archive supplies no monetary charges.

| Preset and prompt | Games | Minutes | Console / calculator | Input | Cache read / write | Reported output | Reasoning | Generated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Flash unassisted | 4 | 74.66 | 209 / 314 | 35,288,372 | 33,765,530 / — | 28,377 | 367,806 | 396,183 |
| Flash assisted | 4 | 83.18 | 207 / 311 | 36,156,017 | 34,742,109 / — | 31,108 | 381,558 | 412,666 |
| Kimi unassisted | 4 | 143.86 | 192 / 175 | 14,218,513 | — / — | 257,148 | — | 257,148 |
| Kimi assisted | 4 | 208.86 | 211 / 261 | 15,217,988 | — / — | 382,757 | — | 382,757 |
| Medium unassisted | 4 | 18.23 | 215 / 49 | 5,197,408 | 5,004,404 / 189,044 | 50,055 | 37,027 | 50,055 |
| Medium assisted | 4 | 13.04 | 219 / 32 | 4,667,127 | 4,484,434 / 178,641 | 30,963 | 20,048 | 30,963 |
| Xhigh unassisted | 2 | 7.17 | 112 / 9 | 2,118,838 | 2,023,505 / 93,401 | 20,226 | 15,098 | 20,226 |
| Xhigh assisted | 2 | 8.58 | 132 / 10 | 3,473,339 | 3,353,906 / 117,344 | 23,768 | 17,607 | 23,768 |

Assisted sessions used 769 versus 728 console calls, 614 versus 547 calculator calls, 850,154 versus 723,612 generated tokens and 313.67 versus 243.92 minutes. Kimi accounted for 125,609 of the net 126,542 extra tokens. The effect varied substantially by preset.

## Interruptions and verification

- Astra xhigh unassisted 1445 repetition two (`TP-7b7d70bf024e`) stopped after 15 actions. Assisted 1447 repetition two (`TP-8bd1c0809e10`) took none. Both ended with HTTP 429 after three fresh retries with zero actions each. The archive does not establish why the provider limited requests. Exclude both from gameplay scores.
- Kimi assisted 1447 repetition two shares the second task ID. It recovered, read the reserve job, used all 96 calculator calls and answered with 11 game actions left. The evaluator closed the active game. Count the loss and leave its reserve pulse and handover missing. The other 29 players finished with no further tool calls.
- Checked the archive against NEXUS `ee3906b6b7e06212fad85a0a1a5d55c575cbb79a` and MindTrial 0.27.0. Verified the matrix, prompts, settings and assignment order. Replayed 38 service attempts with 946 actions and 2,625 non-health exchanges. Rebuilt the summaries and comparison, verified receipts with the original secrets and independently checked 43 primary pulses, 27 reserve pulses and all submitted predictions with exact arithmetic.
- The public records retain commands, measurements, outcomes, usage and provenance. They omit private game files, credentials and provider logs. The regression tests replay the commands, check the matched counts and test the competing predictions. Calculator inputs and provider summaries support the case interpretations. They cannot establish a player's internal reasoning.
