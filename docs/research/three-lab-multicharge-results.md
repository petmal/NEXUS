# How advance knowledge changed Haiku’s experiments

**12 December 2026 · Three-lab core · Briefing 5 · Haiku 5.5 medium**

With the equations hidden, Haiku won both jobs when it could see the work order in the labs. It lost all three sealed sessions on those same two installations. **The clearest difference was which experiments it ran before leaving the labs.** In each open session it tested both a second marker through used coils and the interaction between the two packet counts. It did neither in any sealed hidden-law session.

These are seven independent sessions on two selected installations. The second sealed run of 1797 is a repeat. The results describe this sample and cannot establish population pass rates.

## What happened

The [pilot](../three-lab-multicharge-matrix.json) and [follow-up](../three-lab-multicharge-followup-matrix.json) used the same physics, exact calculator and 24-action allowance. T1 supplies equations and constants, T2 supplies equations, and T3 hides both. D1 reveals the work order in the labs. D2 reveals it only after the player leaves the labs permanently. Readings below are in ring, orbit and capture order. Launch ticks share one clock.

| Seed | Condition | Batch | Readings | Actions | Outcome | Output tokens | Of which reasoning |
|---|---|---|---:|---:|---|---:|---:|
| 1797 | T1/D1 | Pilot | 2 / 0 / 1 | 10 | Won at (43, 45) | 18,819 | 16,710 |
| 1797 | T3/D1 | Pilot | 6 / 1 / 3 | 24 | Won at (44, 46) | 37,138 | 34,000 |
| 1797 | T3/D2 | Pilot | 0 / 5 / 4 | 22 | First arrival late at (45, 62) | 22,770 | 19,812 |
| 1797 | T3/D2 | Follow-up | 3 / 4 / 2 | 22 | First arrival early at (42, 59) | 28,026 | 24,767 |
| 1819 | T2/D2 | Pilot | 2 / 2 / 1 | 14 | Won at (2, 15) | 24,283 | 21,523 |
| 1819 | T3/D1 | Follow-up | 6 / 2 / 2 | 24 | Won at (2, 15) | 130,964 | 126,932 |
| 1819 | T3/D2 | Follow-up | 1 / 5 / 2 | 17 | Stopped before setting the clock | 21,494 | 18,921 |

All four wins produced accepted receipts. Neither miss on 1797 reached the second pickup. On 1819 the provider ended the turn normally with seven actions left. There were no provider errors or refusals. The follow-up yielded one win in three sessions.

## What the sealed runs left unresolved

Of 26 readings in the sealed T3 sessions, 14 measured orbits, eight measured capture and four measured fresh coils. Varying one input at a time helped isolate the effects of diameter and spin. But every orbit measurement held at least one packet count at one. That makes the interaction term proportional to $(p-1)(n-1)$ vanish. A fresh coil likewise starts with zero current. Only a follower, a marker sent through a track prepared by an earlier marker, can reveal how much current remains. The open T3 runs used five followers between them. With equations supplied on 1819, Haiku tested both effects in just five readings despite the sealed job.

In **each follow-up loss**, four of the 16 implemented law combinations fit the lab readings. The starting period on the job card then distinguished the two orbit laws. The remaining two possibilities differed in coil retention and shared **no winning clock pair**.

| Seed | Winning ticks under the installed law | Winning ticks under the other compatible law |
|---|---|---|
| 1797 | (43, 45), (43, 64), (44, 46), (44, 64) | (43, 46), (44, 47), (44, 65) |
| 1819 | (2, 15), (2, 20) | (2, 9), (2, 30) |

Both follow-up losses left a prepared single coil in the lab. On each track, **all 18 legal followers** distinguished the two remaining laws across both signs, three speeds and three detector distances. The player had six actions left before transfer on 1797 and eight on 1819. Four would cover transfer, clock configuration, firing and finish.

In offline replays, retaining the original readings and adding one negative speed-1 follower cost two actions. With a reference clock, 1797 finished in 24 actions and 1819 in 22. A joint orbit trial at counts (2, 2) also fit on 1819. Adding that trial alone left the retention ambiguity intact. This establishes that decisive evidence was affordable within the catalogue. A T3 player never sees the list of laws and could still struggle to interpret the extra reading.

The original sealed pilot on 1797 had also left two spare actions, but had never prepared a coil. None of the 288 legal fresh setups alone could give a guaranteed schedule. Replacing one capture trial with a fresh shot and using the spare actions for its follower made a reference win possible on action 24. The ordering of experiments mattered as much as the spare budget.

## Where the reasoning differed

**1797, open.** The shorter track let Haiku measure the relevant pair and triple both times. The orbit bench could reproduce the updated counts directly. In the capture lab, however, the model made a useful prediction before a test. Its two gain curves predicted packet speeds of 5/3 and 13/8 at marker speed 2. The observed speed of 5/3 supported the rational curve. Haiku applied it at the core impact speed of 36/13 and obtained the correct updated speed of 85/49.

**1797, sealed twice.** The first attempt assumed unchanged velocities and arrived 1/12 tick late. In the repeat, all three fresh trials used speed 1. The observed exit speed of 12/13 fits both the installed $12v/13$ and the alternative $12v/(12+v)$. At launch speed 3 those formulas give flight times of 16/3 and 6 ticks respectively. The summaries suggest Haiku preferred the whole-number flight time. Only emissions have to be whole ticks. Tick 42 arrived 2/3 tick early. Ticks 43 and 44 would have protected the first capture under both hypotheses, while the second still depended on coil memory. The server recorded a failed first capture even though Haiku’s account also described a negative miss.

**1819, supplied equations.** Haiku identified all six parameters before seeing the job. It used the calibrated equation to compute the orbit at four positive charges, one beyond the instrument limit. It found both winning schedules and selected the one with the larger margin at the negative inlet. This is strong evidence of applying an experimentally calibrated rule to a new input.

**1819, sealed with hidden equations.** Haiku considered a joint count trial but left it out. Its product rule predicted a period of 12 against the revealed 108/13. It recognized the discrepancy and stopped. It had usefully varied packet count at fixed capture settings, yet its final explanation interpreted the timing sheet as requiring a nonzero count effect. The sheet maps the core to the bench. That ambiguity deserves a later wording review. The sheet first appeared after transfer, too late to explain the lab choices.

**1819, open.** Haiku reproduced the two-coil track at half scale and doubled both transit times. For the orbit it fixed negative count, diameter and spin. From one reading and the job period it predicted a period of 27/2 for two positive charges, then confirmed it experimentally. For positive counts 1, 2 and 3 the values of $108/T$ were 3, 8 and 13. Continuing that progression to four charges, beyond the lab limit, gave the correct steady period of 6. This is direct evidence of successful extrapolation along one series.

The same win leaves some uncertainty about capture. Haiku changed marker and packet speeds together. Several gain laws fit both readings. Two admitted tick 15, while another admitted only 10 and 26 with the same positive launch. A trial at marker speed 1, packet speed 1 and count 3 would have separated four candidates. Replacing the final two ring readings with this one capture test and replaying the winning clock earned a receipt in 22 actions. A successful schedule alone cannot demonstrate recovery of the complete law.

## Cost and verification

The seven sessions used 4,053,802 input and 283,494 output tokens, including 262,665 reasoning tokens. There were 201 NEXUS calls and six calculator calls. Elapsed task times in the logs totaled about 1,671 seconds. The [session metrics](three-lab-multicharge-results.json) retain MindTrial’s separate duration field, archive hashes and source revisions. MindTrial v0.27.0 summed usage over turns. The 65,536-token limit applied per response.

Open 1819 accounted for 74% of follow-up reasoning tokens. Roughly 406 of its 638 seconds elapsed between the last reading and configuring the clock. The summaries revisit competing capture laws during that interval. It used 5.9 times the reasoning tokens of the successful T2/D2 run on the same job. Both disclosure settings changed in that comparison.

All seven traces and episodes were distinct. Independent HTTP replays matched the 180 pilot and 161 follow-up responses excluding health checks, including 133 accepted actions. The actions and server outcomes establish what happened. Provider summaries offer clues about intent and can contain mistakes.

**Update.** The [matched Haiku and Opus screen](three-lab-multicharge-effort-results.md) is complete. Both models left critical measurements out of their investigations, with opposite choices of lab.

## What to test next

The [matched effort screen](three-lab-passage-pilot.md#matched-effort-screen) asks whether the omissions recur on the two sealed T3 jobs. Compare investigation choices before scoring the clocks. A correct guess with incompatible laws still in play carries different evidence from a win backed by a decisive experiment. The [earlier sealed job](three-lab-screen-results.md) also showed both omissions with a different briefing and tighter remaining budget.

If the omissions persist, a later controlled test could supply two fresh shots versus a fresh shot and a follower on 1819. Equalize their action cost and the apparatus state at the start of interactive play. This could help separate choosing a useful experiment from interpreting its result. Keep changes to rooms, inventory and wording separate from these comparisons.
