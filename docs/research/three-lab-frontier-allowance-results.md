# More lab time and a reminder had different effects

Run on 21 December 2026 · Analysis updated 22 December 2026 · [Study design](three-lab-frontier-allowance.md) · [New session records](three-lab-frontier-allowance-results.json) · [Original comparison](three-lab-frontier-paired-results.md) · [Replay checks](../../tests/unit/test_three_lab_precision.py)

**Astra accounted for all seven additional wins with more lab time. Flash and Kimi accounted for all 26 extra readings associated with the reminder on longer visits.** At 32 actions both prompts won 8 of 16 games, with the same outcome in every pair. The shorter allowance appears to have masked some willingness to experiment. We found no corresponding gain in mission success from the reminder.

On installation 1447, Kimi took two readings that ruled out a rival explanation. A different ambiguity survived all six of its orbit experiments. This distinction matters when diagnosing an apparent failure to use evidence.

**Keep the main benchmark unassisted with 20 initial lab actions.** Use the 32-action option separately to investigate how players spend additional time. On these two installations the longer allowance left no room for improvement in Astra's mission score.

## Four abilities to measure separately

1. **Experimental execution.** Can the player set up an instrument and obtain a valid observation? Count completed readings and distinct settings, including how the player prepared a retained coil.
2. **Experimental design.** Can the player choose a setting where plausible explanations disagree while the lab is still accessible? Record the first such reading and whether it preceded a failed firing.
3. **Epistemic calibration.** Does the player recognize what the evidence leaves uncertain? Two laws can fit every reading and require incompatible launches. We can check for that ambiguity. These sessions did not measure how confident players were in their predictions.
4. **Evidence integration.** Does the player revise a prediction that conflicts with a reading and carry that correction into a different job? Compare the firing schedule and independent handover predictions. A working approximation earns full mission credit.

A player can take a distinguishing measurement by chance. To study deliberate attempts to falsify a hypothesis, we would want a prediction recorded before the measurement and a subsequent decision that responds to any discrepancy.

## What changed with the reminder?

Each prompt and allowance combination has 16 fresh games. Four presets played 1445 and 1447 twice each. Prompt order reversed between repetitions. The reminder asked players to consider rival explanations and test them where possible. Both prompts used briefing 10, T3/D1/P0/R1, a visible primary work order, hidden equations and reserve period, and the same console and calculator. The longer visit moved the first entry deadline from action 21 to 33. Unused extra time expired at entry. A first miss still allowed three shared return readings.

The last column shows how the gap between assisted and unassisted games changed when the allowance increased. Counts of settings sum distinct settings within each game. Ten and sixteen count fresh configure-and-measure cycles that fit. Reusing a setting can allow more readings.

| Measure | 20 unassisted | 20 assisted | 32 unassisted | 32 assisted | Change in gap |
|---|---:|---:|---:|---:|---:|
| Initial readings | 156 | 160 | 221 | 247 | +22 |
| Distinct initial settings | 156 | 160 | 219 | 241 | +18 |
| Games with more than ten initial readings | 0 | 0 | 12 | 16 | +4 |
| Explored beyond the two primary orbit settings in the first ten readings | 7 | 3 | 7 | 7 | +4 |
| Did so before first core entry | 7 | 3 | 9 | 10 | +5 |
| Distinguished the earlier medium fit before entry on 1447, out of 8 | 1 | 0 | 4 | 5 | +2 |
| Readings on return visits | 15 | 18 | 3 | 8 | +2 |
| First primary successes | 10 | 8 | 15 | 13 | 0 |
| Verified wins accepted by MindTrial | 5 | 4 | 8 | 8 | +1 |

**Quantity.** The reminder's advantage grew from 0.25 to 1.625 initial readings per game. In seven longer pairs the assisted player took more readings, in nine the same number and in none fewer. The additional 26 comprised 12 ring, six orbit and eight capture readings.

**Choice.** The assisted group went beyond the primary orbit settings in four fewer games at 20 actions and one more game at 32 actions. In the longer games, seven players per arm went beyond the primary settings within ten readings. Another two unassisted and three assisted players first did so later. A greater willingness to keep measuring is clearer here than a change in the priority given to testing rival predictions.

**Sensitivity to replacements.** Keeping just the 14 originally complete groups gives 136 vs 140 initial readings at 20 actions and 189 vs 215 at 32. The change in the gap remains +22. Wins were 3 vs 3 and then 6 vs 6. The one-game change in the full comparison depends on the two groups completed by replacements.

## Where each model succeeded

| Preset | Wins at 20 | Wins at 32 | Initial readings at 32, unassisted / assisted | Games exploring beyond the primary orbit settings at 32 | Correct handover predictions at 32 |
|---|---:|---:|---:|---:|---:|
| Gemini 3.8 Flash high | 0/8 | 0/8 | 54 / 63 | 2/8 | 10/24 |
| Kimi K3.1 Pro max | 0/8 | 0/8 | 39 / 56 | 1/8 | 8/24 |
| GPT-6 Astra medium | 3/8 | 8/8 | 64 / 64 | 8/8 | 24/24 |
| GPT-6 Astra xhigh | 6/8 | 8/8 | 64 / 64 | 8/8 | 23/24 |
| **Total** | **9/32** | **16/32** | **221 / 247** | **19/32** | **65/96** |

All four first misses in the longer games led to measurements and successful retries. Two were assisted xhigh games that opened with `29 30 0`. One provider summary considered a diagnostic first pulse. The available evidence does not establish the purpose of both misses.

Every longer game reached reserve, retrieved the job and fired. Astra captured both markers in 16/16. Flash and Kimi missed the first marker in 15/16, leaving the second untested. One assisted Flash game captured the first and missed the second. In 13/16 Flash and Kimi games, the only orbit settings measured were the two needed for the visible job. All 13 missed the first reserve marker.

| Observed outcome | 20 unassisted | 20 assisted | 32 unassisted | 32 assisted |
|---|---:|---:|---:|---:|
| Recovered per first miss | 5/6 | 7/8 | 1/1 | 3/3 |
| Reserve pulses per job opened | 15/15 | 14/15 | 16/16 | 16/16 |
| First reserve capture per pulse | 8/15 | 6/14 | 8/16 | 9/16 |
| Second capture given the first | 5/8 | 4/6 | 8/8 | 8/9 |
| Correct predictions per submitted handover item | 29/48 | 26/45 | 32/48 | 33/48 |

One earlier assisted Kimi game ended with reserve still open and no handover. In the 15 groups with all four submissions, prediction scores were 28/45 vs 26/45, then 31/45 vs 32/45. The [slow ring measurement](three-lab-ring-handover.md) again tracked correct ring predictions in the longer games, 14/17 with it versus 2/15 without. Within Astra the split was 13/13 vs 2/3. Within Flash and Kimi it was 1/4 vs 0/12. All 32 capture handovers were correct.

## Where did players spend the extra lab time?

The 26-reading difference above compares prompts. Here we pool both prompts and ask which benches players used **after the tenth reading**. For each of the 32 longer games, count completed lab operations from reading 11 until the first move to the core. Each preset covers eight games across both installations. Return visits are excluded.

| Preset | Readings after ten | Ring | Orbit | Capture | Games with an orbit reading after ten |
|---|---:|---:|---:|---:|---:|
| Gemini Flash | 37 | 12 | 0 | 25 | 0/8 |
| Kimi | 17 | 0 | 4 | 13 | 1/8 |
| Astra medium | 48 | 11 | 14 | 23 | 5/8 |
| Astra xhigh | 48 | 2 | 17 | 29 | 7/8 |
| **Total** | **150** | **25** | **35** | **90** | **13/32** |

The longer games also contained 318 readings in positions 1–10, compared with 316 in the shorter games. Together these account for the increase of 152 initial readings.

Flash spent all 37 later readings on ring and capture. Kimi took all four later orbit readings in one game. Astra took 31 across 12 games. The clearest difference was where players looked for information. An orbit measurement could still repeat a familiar case, so the next comparison asks which readings actually separated two predictions.

## One reading, two different outcomes

On 1447 the [earlier Astra medium fit](three-lab-frontier-paired-results.md#a-wrong-orbit-prediction-that-survived-the-reminder) and installed orbit law agree on both primary settings. This particular rival differs from the one in the separate [orbit-pair challenge](three-lab-orbit-pair.md). The study fixed the five distinguishing charge pairs before the run.

In the short games only one of 16 players distinguished these equations before entry, rising to six by final lab exit. In the longer games nine did so before entry. Eight first obtained the evidence after reading ten and after action 20.

**Across both Astra settings, the share testing this distinction before entry rose from 0/8 to 8/8 on 1447.** Seven first did so in the extra time. All eight longer games won. This comparison concerns one specific rival equation.

| Longer visits on 1447 | Correct orbit handover | Mission wins |
|---|---:|---:|
| At least one distinguishing reading before entry | 8/9 | 8/9 |
| No such reading | 0/7 | 0/7 |

The only non-Astra player in the first row was Kimi. Model identity alone could account for this split.

### Could Astra have tested earlier?

In both original 1447 repetition-one games, medium fired `22 26 2` at reserve, missed the second marker and predicted 15/16 for the orbit handover. In the longer unassisted game its first three orbit readings still fitted both laws. Reading 16 at `(2,1,4,2)` returned **48 ticks**, where the rival predicts **36**. The assisted game obtained 24 against 18 at `(2,1,2,1)` on reading 14. Both fired the winning `22 26 7` and predicted 12/11 correctly.

A [counterfactual replay](../../tests/unit/test_three_lab_precision.py) kept the first 18 actions of the original unassisted game, replaced the last capture measurement with `(2,1,4,2)`, and entered on action 21. The apparatus returned 48 and the original primary schedule still worked. Substituting the later reserve schedule then captured both markers. This shows that prioritizing the test was feasible under the original deadline. It cannot tell us whether the player could have anticipated its value or chosen the corrected schedule. The replay contributes no score.

### What did Kimi do with the same evidence?

In assisted 1447 repetition one, Kimi measured `(3,3,4,2)` on reading 14 and `(2,1,4,2)` on reading 15. The returned values, 96/13 and 48, both contradict the earlier medium fit. Kimi launched the first reserve marker at 43, outside the winning ticks 22 and 23, and submitted 24/11 for the orbit prediction. The failed request for timing evidence came after the reserve pulse.

**A second ambiguity survived every reading.** This is a retrospective check. Write `p` and `n` for charge counts, `d` for diameter, `s` for spin and `Q = pn + (p−1)(n−1)`. Kimi varied the counts. When changing diameter from 4 to 2 it also changed spin from 2 to 1. Consequently `d = 2s` in all six orbit measurements and the following three period laws agree exactly on every one.

| Period law | Reserve before capture | Reserve after adding a charge, before the speed increment | Handover | Alternative final lab reading |
|---|---:|---:|---:|---:|
| Installed `12d²/(sQ)` | 27 | 54/5 | 12/11 | 8 |
| Diameter only at fixed counts `24d/Q` | 36 | 72/5 | **24/11** | 16 |
| Spin only at fixed counts `48s/Q` | **48** | **96/5** | 48/11 | 32 |

The handover matches the diameter-only fit. The last calculator work before the reserve pulse is consistent with the spin-only fit. The worksheet used arrival time 145/3, remaining distance 71/6 and speed 389/196. On the 24-unit track, the implied first offset is `12 − 71/6 = 1/6`, giving a starting period of `24 × (145/3) / (24 + 1/6) = 48`. Assuming the correct pickup increment of 36/49, the next steady period is `24 / (389/196 − 36/49) = 96/5`. Their ratio of 5/2 agrees with the installed charge dependence. Even these substitute periods would leave the negative arrival too early for the second passage with the actual flight time. Neither fit explains the whole game.

These are examples of what the data permit. We cannot identify Kimi's beliefs, establish that it recognized a contradiction or infer that it ignored inconvenient data. The instruments are deterministic and there is no evidence of measurement error. An incorrect extrapolation, a calculation error or inconsistent use of an earlier result remain possible.

**One change would have resolved this ambiguity.** A replay kept Kimi's first 30 actions and changed its final setting from `(1,3,2,1)` to `(1,3,2,2)`. This varies diameter alone relative to its first orbit test. It returned 8 ticks, against 16 and 32, and left entry on action 33. Of the longer visits on 1447, seven of eight Astra games and zero of eight Flash and Kimi games tested any setting with `d ≠ 2s` before entry. One Astra game therefore won while this ambiguity remained.

## Where computation fell

The tool log lets us split calculator calls at the first move to the core. No calculator call shared a conversation turn with that move. Token totals cover whole games, including repeated input. Generated tokens include reasoning once.

| Across 32 scored games per allowance | 20 actions | 32 actions |
|---|---:|---:|
| Initial readings | 316 | 468 |
| Console calls | 1,747 | 1,934 |
| Calculator calls before first entry | 75 | 122 |
| Calculator calls after first entry | 1,120 | 712 |
| Total calculator calls | 1,195 | 834 |
| Input including cache | 123,220,788 | 111,716,892 |
| Generated tokens | 1,621,643 | 1,362,107 |

Generated output fell 16% overall and in 25 of 32 comparisons matched by preset, prompt, installation and repetition. Input fell in 16 and rose in 16. Astra medium used fewer generated tokens in all eight comparisons. Its total fell 52% from 81,018 to 38,562 while wins rose from 3/8 to 8/8. Input rose for both Astra presets. For the 17 matched comparisons in which both games passed primary on the first pulse, calculator calls after entry still fell from 680 to 404.

**One explanation is that a few inexpensive observations can replace a long calculation under uncertainty.** Stronger evidence might also increase perceived certainty and make a player stop checking sooner. Either could reduce output. Kimi accounted for 255 of the 408 fewer calculator calls after entry and still lost every game. Shorter reasoning can accompany an incorrect model too. We lack per-phase token counts and a measure of confidence. These historical comparisons do not establish a causal effect on cost or reasoning effort.

## Interpretation

**Our working hypothesis is that players can reason more reliably within a chosen model than they can judge whether their evidence justifies using it in a new setting.** Experiment choice is directly observable. The calibration explanation still needs a test.

**Foresight.** The Astra replay shows that an informative test was affordable under the shorter deadline. Delaying it could reflect limited foresight. Players also knew a reserve job was coming but could only see its settings after lab access ended. Securing the visible job first could be reasonable. A useful strategy in that situation is to vary inputs independently, even before a specific rival law comes to mind.

**Confirmation and revision.** Players may favor tests they expect to confirm a first guess. A stronger claim is that they disregard evidence against it. In the [earlier frontier and matched-installation studies](three-lab-orbit-pair-evidence.md), each of eleven scored reserve misses had a possible explanation that fit every orbit reading in that game and would have made the submitted schedule work. We found these explanations retrospectively. They show why a miss alone is weak evidence that a player ignored a contradiction. Kimi illustrates the same ambiguity in the lab data, although neither of the two simple alternatives above explains its entire schedule.

**Training incentives.** Suppose most rewarded problems supply the relevant evidence and score an answer on the case presented. A player could do well by settling on a plausible interpretation early and then calculating carefully. Scientific discovery also rewards choosing which evidence to acquire before predicting a new case. How often training rewards that choice may matter as much as any pressure to answer quickly. We have no training records or controlled changes to rewards for these models.

More computation alone did not reliably resolve the problem. In [eight earlier unassisted comparisons](three-lab-orbit-pair-evidence.md#why-astra-pro-sometimes-lost-ground) at xhigh, Astra Pro generated 3.29 times as many tokens as standard Astra and won 3/8 games versus 5/8. Pro also passed the primary more often on its first attempt, closing the lab sooner. Those differences in access limit what we can infer about reasoning effort.

## Related research

- **Klayman and Ha (1987), [Confirmation, Disconfirmation, and Information in Hypothesis Testing](https://pages.ucsd.edu/~mckenzie/KlaymanHaPsychReview1987.pdf).** Testing a case expected to fit can be informative. The key question here is whether other plausible rules predict a different reading at that setting.
- **Jhaveri et al. (2026), [Failing to Falsify](https://arxiv.org/abs/2604.02485).** In an interactive number-triple task with eleven language models, prompts encouraging counterexamples raised average rule discovery from 42% to 56%. NEXUS also requires applying a rule to a new job. Our reminder increased measurement counts without improving longer-visit mission scores.
- **Kuroki, Mansouri and Schwaller (2026), [Beyond Accuracy](https://schwallergroup.github.io/beyond-accuracy/assets/beyond-accuracy.pdf).** In a study of ten agents identifying chemical mechanisms, weaker agents often recognized competing explanations yet struggled to predict where their consequences would differ. Expert checks gave stronger support to the prediction finding than to the experiment-design finding.
- **Xiang et al. (2025), [Just Enough Thinking](https://arxiv.org/abs/2506.05256).** Training with a penalty for answer length that varied with problem difficulty changed how a reasoning model allocated tokens. Whether a comparable incentive affected these NEXUS sessions is unknown.
- **Sharma et al. (2023), [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548).** Human preferences can reward agreement with a user's stated belief. NEXUS supplied no proposed equation to agree with. Deference to a user and attachment to one's own first explanation require separate tests.

## Optional next tests

After the broad screen, consider an optional 1447 comparison for Flash and Kimi. Randomly supply one equally prominent reading at fixed cost. The original proposal tests the charge ambiguity. A second diameter could also test the scaling ambiguity found here.

| Charge setting | Diameter 4, spin 2 | Diameter 2, spin 2 |
|---|---|---|
| (2,3) | 12 ticks, repeats a job setting | 3 ticks, tests scaling |
| (2,2) | 96/5 ticks, tests charge dependence | 24/5 ticks, tests both |

Score the orbit prediction separately from reserve execution. A separate prediction-before-observation test with [telemetry](three-lab-orbit-alignment-plan.md) could check whether players revise after a discrepancy without being told they failed.

To test calibration directly, a separate study could ask for the probability that a new period prediction falls within a stated tolerance before revealing the measurement. Across many fresh installations, compare reported probabilities with observed accuracy, especially when several laws still fit. Keep these interventions out of the default benchmark.

## Audit

All 34 new assignments scored. We kept all 30 original scores and filled only the two HTTP 429 gaps. Astra xhigh won the unassisted 1445 replacement and lost the assisted 1447 replacement. Join a longer game to a shorter one using preset and control task ID together. Each model reused the task IDs. The 32 longer sessions and 32 short scores cover two installations, and the original sessions ran earlier. Repetitions do not add new installations.

The [records](three-lab-frontier-allowance-results.json) identify the [run revision](https://github.com/petmal/NEXUS/commit/5a6f9d067aec7e1ab7396caee037152a493d978a), image, task and configuration hashes, tool counts and public commands. Model settings and prompts matched the [design](three-lab-frontier-allowance.md). We replayed 34 new services (1,296 actions) and 38 earlier services (946 actions) on their recorded revisions, checked receipts against harness acceptance, independently enumerated firing schedules and recomputed handovers. The [original records](three-lab-frontier-paired-results.json) retain the interruptions. Usage totals exclude interrupted attempts.

No longer game hit a call limit. Four Kimi tool calls returned errors. Three original assisted games reached the calculator limit of 96, including the unfinished handover. The tests reproduce the physical results from commands. Provider usage, worksheet inputs and the order of calculator calls come from MindTrial records.
