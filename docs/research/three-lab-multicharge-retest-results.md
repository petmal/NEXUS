# Sealed multi-charge core with hidden equations · Briefing 6 retest

The [completed disclosure screen](three-lab-multicharge-disclosure-results.md) pairs the four medium-effort plays below with eight new sessions. The [executive summary](../three-lab-core.md) covers the full series.

**The models explored more broadly and still lost.** In six of seven matched sessions that reached the core under both briefings, the new experiments ruled out more of the simulator’s candidate laws before the job was revealed. No session won. Five of the six scored attempts left the orbital interaction undetermined. A separate check shows why even a uniquely identified catalogue entry can leave a T3 player with a genuine extrapolation problem.

## Scope and results

Two previously failed jobs, 1797 and 1819, each received one fresh play from Haiku 5.5 and Opus 5.5 at medium and xhigh effort. Briefing 6 removed the unused logbook fields, aligned the visible controls with the current phase and withheld the starting period. T3 hides the equations. D2 seals the job until transfer permanently closes the labs. Each play allows 24 actions and the same exact calculator. The [matrix](../three-lab-multicharge-retest-matrix.json) pairs these [eight sessions](three-lab-multicharge-retest-results.json) with the briefing 5 [Haiku medium follow-up](three-lab-multicharge-results.md) and [six effort runs](three-lab-multicharge-effort-results.md). These selected jobs provide paired case studies. They cannot estimate a general success rate or reliably rank models.

| Measure | Briefing 5 | Briefing 6 |
|---|---:|---:|
| Accepted receipts / scored sessions | 0/6 | 0/6 |
| Provider refusals / scheduled sessions | 2/8 | 2/8 |
| All three labs used | 2/8 | 6/8 |
| Tested a second marker on a prepared track | 4/8 | 6/8 |
| Varied the packet count at fixed capture settings | 3/8 | 5/8 |
| Tested both orbital charge counts above one together | 1/8 | 2/8 |
| Readings in ring / orbit / capture labs | 41 / 20 / 13 | 32 / 14 / 24 |
| Median compatible laws before reveal, seven matched transfers | 4 | 2 |
| At least one guaranteed clock pair after reveal, all transfers | 0/8 | 1/7 |
| Clock fired / positive captured / both captured | 4 / 2 / 0 | 4 / 1 / 0 |

A **compatible law** is one of 16 combinations of coil exchange, current retention, orbital interaction and capture response that reproduce every recorded reading. A **guaranteed clock pair** wins for every surviving combination on the revealed job. Players receive no list of these possibilities at T3. Both metrics describe the evidence available to a solver who knows the family. They do not establish what a player inferred.

### What changed before the job opened

Opus devoted **37 of 37** prior readings to rings. It now spent 15 of 31 on rings, five on orbit and 11 on capture. Three of four Opus sessions used every lab. Haiku xhigh went from zero ring readings in 20 to 12 in 20. Haiku medium visited all three labs on both jobs in both briefings, and still never sent a follower. The models took 70 readings in total, down from 74.

The old logbook repeatedly exposed two fields (`priming_shot` and `shot`) that several earlier Opus summaries connected to a possible two-marker task. They were absent from the new replies. All eight sessions read the three lab documents. No job or timing sheet was exposed before transfer. All seven sessions that transferred read both. The change in Opus behaviour is consistent with removal of a misleading cue. Other presentation changes and run-to-run variation prevent attribution to one field. Neither group saw the period during investigation.

### What changed after transfer

The briefing 5 work order supplied a starting period. On these two layouts it distinguishes the two orbital laws. Holding briefing 6 readings fixed and restoring that single observation raises the number of transfers with a guaranteed clock pair from **1/7 to 5/7**. Among the six scored cases the change is **0/6 to 4/6**. Both Haiku medium sessions still lack evidence about stored current. This calculation concerns available information. Predicting how the models would actually use that information requires another experiment.

## All eight new plays

R/O/C counts readings in the ring, orbit and capture labs. The fourth column counts compatible combinations at the last reading, including the interrupted session that never transferred. Tick pairs give absolute positive and negative emission times. Output includes reasoning tokens.

| Job | Model and effort | R/O/C | Laws left | Unresolved within the catalogue | Actions | Outcome | Output | Reasoning |
|---|---|---:|---:|---|---:|---|---:|---:|
| 1797 | Haiku medium | 3/2/4 | 4 | Retention and orbit | 22 | (19, 21) first arrival early | 18,141 | 15,225 |
| 1797 | Haiku xhigh | 4/2/4 | 2 | Orbit | 24 | (43, 58) positive capture only | 99,597 | 95,912 |
| 1797 | Opus medium | 2/2/4 | 2 | Orbit | 20 | (387, 397) first arrival late | 24,681 | 21,461 |
| 1797 | Opus xhigh | 3/1/1 | 2 | Orbit | 10 | Provider refusal in the labs | 19,238 | 17,991 |
| 1819 | Haiku medium | 2/5/3 | 2 | Retention | 21 | Ended without firing | 32,949 | 29,801 |
| 1819 | Haiku xhigh | 8/0/2 | 2 | Orbit | 21 | Ended without firing | 85,135 | 81,885 |
| 1819 | Opus medium | 6/0/2 | 2 | Orbit | 20 | (18, 25) first arrival late | 14,918 | 11,929 |
| 1819 | Opus xhigh | 4/2/4 | 1 | None | 21 | Provider refusal after transfer | 61,134 | 58,301 |

All four submitted clock pairs lose under **every** catalogue combination compatible with that session’s readings. Each player who fired also called `finish`. No victory receipt was lost in submission. Both Haiku sessions on 1819 ended normally with three actions left and explicit uncertainty.

Opus xhigh on 1819 also stopped with a refusal under briefing 5, after a very different investigation. The two new Opus xhigh errors carried the provider stop reason “refusal”. On 1797 Opus had yet to see the task. On 1819 it was comparing possible orbital formulas. The records give no reason for the refusals. Treat them separately from unsuccessful solutions and voluntary stops.

### Where the predictions broke down

**1797, Haiku xhigh.** Its calculator used the correct 48-tick starting period and correct post-capture speed of 85/49. It had measured a negative marker following another negative marker, both launched at speed 2. It reused the measured speed ratio 136/169 for a negative marker at speed 1 following a positive marker at speed 3. The predicted arrival at 75.912 lay inside the targeted interval [75.876, 76.741). The actual arrival at 70.632 missed. With positive emission 43, either 45 or 64 works for the negative emission. This is a transfer error even though the model guessed the correct orbital response.

**1797, medium efforts.** Haiku guessed a 24-tick period. Opus measured the effect of diameter with one charge in each packet, then assumed a count dependence giving 384 ticks. The true period is 48. Neither measured an orbit where both counts exceeded one.

**1819, Opus medium.** The flight calculations gave both times correctly. Its emission pair yields arrivals at 197/8 and 33903/1064. It took no orbit readings and assumed a 24-tick period. The first opening actually starts at 108/13 ticks. Both Opus medium sessions finished with four actions unused, enough for two more experiments before transfer.

**1819, Haiku.** Medium deliberately tested two charges in each packet. The resulting period of 12/5 at diameter and spin one challenged its simple count hypotheses. It spent its last ring reading on an empty track. Xhigh spent eight readings on rings and two on capture, leaving no orbit observations. In the earlier briefing the same xhigh profile had extrapolated the updated steady period correctly on this job and skipped rings entirely. More effort supported detailed local work, with inconsistent coverage across runs.

**1819, Opus xhigh.** Two orbit measurements at diameter 2 and spin 1 gave periods 48 at counts (1, 1) and 6 at (3, 2). The other experiments resolved the remaining catalogue choices. Its summaries still considered multiple functional forms. Neither measurement varied diameter or spin. Unique identification among the 16 combinations does not imply that these two measurements determine the equation.

## What another measurement would buy

The two implemented orbit responses differ by an interaction proportional to (p − 1)(n − 1). It vanishes whenever either count is one. Varying diameter alone cannot reveal it. With p = n = 2, diameter 1 and spin 1 the two periods are 3 and 12/5. Retention requires a second marker passing through a previously used coil.

Offline replays changed only the indicated experiments before transfer. A reference solver selected the clock pair after transfer. Each of the following plans isolated one catalogue combination and reached a victory receipt within budget.

| Original session | Change before transfer | Total actions through finish |
|---|---|---:|
| Opus medium, both jobs | Add the joint count test | 22 each |
| Haiku xhigh, both jobs | Replace the last capture reading with the joint count test | 24 each |
| Haiku medium, 1819 | Replace the empty-track reading with an opposite-sign follower | 24 |
| Haiku medium, 1797 | Change the last fresh shot to an opposite-sign follower and add the joint count test | 24 |

Five of six scored plays were one experiment away from identifying a catalogue entry. This establishes feasibility for a solver who knows the finite catalogue. A T3 player may reasonably need additional measurements to invent or validate a formula.

## Extrapolation on job 1819

On 1819, let $d$ be the diameter, $a$ the spin setting, and $p$ and $n$ the positive and negative counts. The steady period is $12d^2/[a(pn+I)]$ with $I=(p-1)(n-1)$. Consider an otherwise identical world where the interaction saturates at five, replacing $I$ with $\min(I,5)$. This is a constructed alternative for auditing the task. There is no evidence that a model chose it.

Every legal orbit experiment has $p$ and $n$ between one and three. The largest measurable interaction is four. Both rules give identical answers for all 72 legal orbit settings and leave every other lab unchanged. They also agree at the initial core counts (3, 3). The first capture raises the counts to (4, 3), outside the instrument range.

| Rule on 1819 | Initial period | New steady period before adding the capture gain | All winning emission pairs |
|---|---:|---:|---|
| Installed interaction | 108/13 | 6 | (2, 15), (2, 20) |
| Interaction capped at five | 108/13 | 108/17 | (2, 10), (2, 21), (2, 32) |

Under both rules, divide the circumference by the new steady period and then add the same speed increment of 32/57. Both allow a win. **No clock pair wins under both.** Even exhaustive measurements cannot distinguish them. Giving the initial period would leave this particular ambiguity intact.

Enumerating legal emission pairs across the 127 layouts and 16 law combinations in the briefing 6 catalogue shows that applying this cap only when the interaction is enabled leaves 2,024 of 2,032 installations unchanged. One affected installation retains a common solution and seven have disjoint solutions. This counts the effect of one specific alternative. Other possible rules could introduce additional ambiguity. On 1797, both relevant count pairs (2, 2) and (3, 2) are directly measurable.

## Usage and next comparison

Each row totals both jobs. Output includes reasoning. Elapsed time sums the per-task completion durations logged by MindTrial. Both new Opus xhigh runs ended early, so the totals cannot support an efficiency ranking.

| Profile | Prior reasoning | New reasoning | New output | New input | New elapsed |
|---|---:|---:|---:|---:|---:|
| Haiku medium | 43,688 | 45,026 | 51,090 | 704,024 | 364 s |
| Haiku xhigh | 155,716 | 177,797 | 184,732 | 2,002,061 | 964 s |
| Opus medium | 20,655 | 33,390 | 39,599 | 747,721 | 552 s |
| Opus xhigh | 95,080 | 76,292 | 80,372 | 696,947 | 863 s |
| Total | 315,139 | 332,505 | 355,793 | 4,150,753 | 2,742 s |

Haiku xhigh used 3.95 times the medium reasoning tokens on the same two jobs. It achieved the only positive capture, with no full win. Across the screen, input fell 16.9%, output rose 4.6% and reasoning rose 5.5%.

The [matched disclosure screen](three-lab-passage-pilot.md#briefing-6-disclosure-screen) holds the installations fixed. It compares supplying the equation forms and revealing the work order early, each against sealed T3 at medium effort. Job 1819 retains its extrapolation requirement. Extending the orbit bench to four charges would remove this specific ambiguity. The two jobs differ in other respects, so a difference in outcomes alone cannot measure the effect of extrapolation.

## Audit trail

The run used MindTrial v0.27.0 and NEXUS revision `795e9a1`. The submitted matrix, task definitions and provider profiles matched the offline preflight. All eight episodes were fresh. Requalification, audit verification, readouts and the paired comparison reproduced the recorded results. All 404 non-health service responses replayed exactly, including 159 accepted game actions and six finalizations. All 239 NEXUS calls and five calculator calls succeeded. Actions and calculator inputs establish what the models did. Provider summaries give incomplete evidence of intent.

The [session records](three-lab-multicharge-retest-results.json) include the source archive hash. The law count after each reading comes from checking the recorded experiment against the 16 installed combinations. For the interruption in the labs, that count is available but the handoff and restored-period result are null. Elapsed time comes from the task completion log. MindTrial reports its own duration separately.
