# What did the reserve period tell the player?

**Completed comparison · 17–18 December 2026 · Briefing 9 · T3/D1/P0/R1**

[Study design](three-lab-reserve-period.md) · [Original records](three-lab-reserve-period-results.json) · [Rerun records](three-lab-reserve-period-rerun-results.json) · [Earlier ring finding](three-lab-ring-handover.md)

**Displaying the starting period helped most at the first marker.** Players caught it on 10 of 10 reserve pulses with the reading and 3 of 11 without it. Six matched pairs caught it only with the reading. Only two of those six went on to win, Flash and Kimi on 1445. On installation 1447, all five players who saw the period caught the first marker and missed the second.

## Which sessions count?

The [first run](three-lab-reserve-period-results.md) yielded nine scores and 15 provider interruptions. We kept every score, including all six losses. The [fixed rerun](../three-lab-reserve-period-rerun-matrix.json) supplied the missing five Astra, two Flash and eight Kimi scores. Joining by model preset and task ID gives 24 distinct assignments. A physical win, a verified receipt and an accepted answer coincided in all six wins. Each player submitted three handover predictions and stopped using tools at terminal status.

| Source | Scores | Full power reached | First caught / reserve pulses | Both caught / pulses | Wins / scores | Correct predictions |
|---|---:|---:|---:|---:|---:|---:|
| Original | 9 | 9 | 6/9 | 3/9 | 3/9 | 14/27 |
| Rerun only | 15 | 12 | 7/12 | 3/12 | 3/15 | 19/45 |
| **Combined** | **24** | **21** | **13/21** | **6/21** | **6/24** | **33/72** |

Two interruptions matter to interpretation. In the original hidden 1447 repetition one, Astra caught both markers before losing access. Its scored rerun missed the first. In measured 1447 repetition two, an HTTP 500 restarted Astra after 26 actions. That service measured the slow pair and configured the correct ring answer but never submitted it. The fresh service skipped the slow pair and submitted 2488/629. Only the final scored service contributes measurements, predictions and outcomes. Neither interrupted service earned a receipt.

## First marker and mission results

Players knew the primary job when choosing experiments. The monitor first appeared **after** full power, when the reserve job opened. Sixteen players reached full power on the first pulse. Flash recovered from all four misses and Kimi from one of four. Two Kimi sessions took just three initial measurements, then used all three return readings and missed again. Those early decisions preceded any disclosure.

Each model had four assignments and four scores in each condition. Everyone who reached full power retrieved the reserve card and fired once. A miss on the positive marker leaves the negative capture untested. Handover accuracy includes all three predictions even after failure.

| Model | Period | Full power / cards / pulses | First caught / pulses | Second caught / first hits | Wins / scores | Handover |
|---|---|---:|---:|---:|---:|---:|
| GPT-6 Astra, medium | Hidden | 4 / 4 / 4 | 2/4 | 2/2 | 2/4 | 8/12 |
| GPT-6 Astra, medium | Measured | 4 / 4 / 4 | 4/4 | 2/4 | 2/4 | 7/12 |
| Gemini 3.8 Flash, high | Hidden | 4 / 4 / 4 | 1/4 | 0/1 | 0/4 | 5/12 |
| Gemini 3.8 Flash, high | Measured | 4 / 4 / 4 | 4/4 | 1/4 | 1/4 | 6/12 |
| Kimi K3.1 Pro, max | Hidden | 3 / 3 / 3 | 0/3 | — | 0/4 | 4/12 |
| Kimi K3.1 Pro, max | Measured | 2 / 2 / 2 | 2/2 | 1/2 | 1/4 | 3/12 |
| **All** | **Hidden** | **11 / 11 / 11** | **3/11** | **2/3** | **2/12** | **17/36** |
| **All** | **Measured** | **10 / 10 / 10** | **10/10** | **4/10** | **4/12** | **16/36** |

The next table matches by model, installation and repetition. Each entry shows **hidden → measured**. “Power” means full power failed. “First” and “second” name the marker that missed.

| Model | Installation | Repetition 1 | Repetition 2 |
|---|---:|---|---|
| Astra | 1445 | Won → won | Won → won |
| Astra | 1447 | First → second | First → second |
| Flash | 1445 | First → won | Second → second |
| Flash | 1447 | First → second | First → second |
| Kimi | 1445 | First → power | First → won |
| Kimi | 1447 | Power → second | First → power |

Of twelve pairs, **nine fired in both conditions**. Three caught the first marker in both and six only with the reading. No pair caught it only with the period hidden or missed it in both. Three Kimi pairs lacked one pulse. Four of the six measured-only hits came from pairs completed within one batch, two from pairs spanning the runs. In the rerun alone the split was 5/5 measured and 2/7 hidden. Different sets of players reached the second marker in each condition. Comparing 4/10 with 2/3 cannot tell us whether the monitor hurt that calculation.

### What changed with the reading?

The first marker took 16/3 ticks to travel. The inlet opened at tick 27 and closed at 28.6875. Only launches 22 and 23 fit. All eight hidden misses came early, six at launch 19 and two at 11. Both hidden Astra misses used 24 ticks in their worksheets. The [earlier Flash worksheets](three-lab-reserve-period-results.md#did-the-instructions-cause-the-misses) used 24 or 16. The launch alone cannot identify the assumed period.

All 21 players who fired had measured both primary orbit settings. None had measured either exact reserve setting. With the period hidden, the three players who varied orbit diameter caught the first marker, and all eight who tested only diameter 4 missed. All three successes were on 1445. With the period supplied, even the nine who tested only diameter 4 caught it. This supports a problem predicting the starting period at a new diameter. The players chose their experiments, so the diameter comparison cannot isolate their effect.

### Why did the second marker miss?

The starting period is 27 on both installations. Once the first marker enters, the steady period becomes 13.5 on 1445 and 10.8 on 1447. The same impact adds 36/49 to packet speed. The follower takes 2438/193 ticks to travel in both worlds. The player must predict both the moving inlet and the flight.

All six wins used launches **22 and 29 on 1445**. The table accounts for all seven second misses. Intervals give legal negative launches for the second passage, rounded to five decimals. The front counts and the back is excluded.

| Installation | Positive launch | Submitted negative launches | Legal interval | Winning replacement |
|---|---:|---|---|---:|
| 1445 | 22 | Flash 28.5 measured, 28.75 hidden | [28.91180, 29.06105) | 29 |
| 1447 | 22 | Astra 26.25 twice, Flash 28.75, Kimi 27.875, all measured | [26.77585, 26.90267) | 26.875 |
| 1447 | 23 | Flash 28.5 measured | [27.47524, 27.60206) | 27.5 |

Changing just that launch produced a verified win in **all seven replays**. These checks establish that the remaining schedule error was sufficient to explain each loss. They add no scores.

The private calculator inputs help separate causes. In both measured 1447 sessions, Astra used the correct follower flight and a steady period of 10.125. Scaling the primary period change to the reserve track reproduces that number and works on 1445. Flash's new measured 1447 calculation also got the flight right, but used a steady period of 12. In the new hidden 1445 session Flash got the opening right and used 219/17 ticks for the flight, about 0.25 too long. The measured 1447 cases make the distinction particularly clear. A correct flight time can still lead to a miss if the inlet moves at a different speed from the one predicted.

## Did the ring result hold up?

**Yes, as an association.** The [prediction recorded before the rerun](https://github.com/petmal/NEXUS/blob/69b5eed3d0099f54170dc9b73ee33c88b1f01315/docs/research/three-lab-ring-handover.md#follow-up-after-the-rerun) was higher accuracy after timing a particular slow pair. In the rerun the split was **2/2 versus 1/13**. Only two new players took that measurement. The new data also give the first correct answer without it.

The test counts an executed measurement on any lab visit. A single fresh coil occupies slot 1. The leader and follower launch at speed 1 with opposite charges, in either order. The follower has zero extra distance. The measured time is 1922/401 ticks. The remote handover changes the leader's launch speed to 4 and asks for the follower's time, 674/167 ticks.

| Model | Rerun with pair | Rerun without | All 59 with pair | All 59 without |
|---|---:|---:|---:|---:|
| Astra | 1/1 | 1/4 | 9/9 | 1/11 |
| Flash | No observations | 0/2 | 1/3 | 0/17 |
| Kimi | 1/1 | 0/7 | 1/1 | 0/18 |
| **Correct ring answers** | **2/2** | **1/13** | **11/13** | **1/46** |

The original nine reserve scores gave 2/3 versus 0/6. The completed **24 reserve scores** give **4/5 versus 1/19**. Adding the [35 recovery scores](three-lab-recovery-rerun-results.md) once gives the 59 above. Equivalently, the [original 44](three-lab-ring-handover.md) gave 9/11 versus 0/33 before these 15. Restricting the comparison to ten initial readings gives 2/2 versus 1/8 in the rerun and 11/13 versus 1/32 overall.

### Two ways to test a speed-dependent effect

**Kimi got the prediction right without reaching reserve.** On 1447 (`TP-e37ba0eff02b`), Kimi timed a speed-1 follower behind leaders launched at 3 and 1 on the same coil. The times, 2438/579 and 1922/401, differ while only leader speed changes. Both measurements preceded core entry. Kimi missed full power twice and still supplied the correct ring answer. Across the 59 sessions, six players collected both of these readings directly in the lab. All six got the ring answer right. Five were Astra. The other seven who took the slow reading all reached reserve and could recover the speed-3 time from flight feedback. Five of those seven were correct.

**Astra got it right without the slow pair.** On 1445 (`TP-de3d7d2f8a41`), Astra used a speed-3 leader on one coil and then on coils in slots 1, 2 and 4. The leader slows between coils. In the second setup the follower encounters the effects of three different leader speeds. Astra's calculator inputs checked the multi-coil time before predicting at 4.

For a concrete check, let `u` be the leader's speed at a coil. The follower leaves at 12/13 of its incoming speed plus a contribution from the leader. Two candidates agree at speed 3.

| Candidate contribution | One coil at 3 | Three coils starting at 3 | One coil at 4 |
|---|---:|---:|---:|
| Linear, `200u/1859` | 2438/579 | 30112672307/7915050432 | 2488/629 |
| Installed, `200u/(169(8+u))` | 2438/579 | 665910432212513/175619927472048 | 674/167 |

The three-coil predictions differ by just **0.01271 ticks**. Exact timing distinguishes them. Of the 15 players with both of these speed-3 readings and no slow pair, only this Astra player got the handover right. This last comparison was chosen after seeing the exception. The evidence can reject a particular linear extrapolation without identifying a unique equation.

Two [earlier Flash fits](three-lab-ring-handover.md#two-exact-fits-one-available-test) show the other limit. They used the slow reading and later reserve feedback, matched both points and missed at 4. No scored answer among the 59 equals 642/161, the result of treating 4 as arrival speed under the installed law, or 1284/161, which also doubles the bench spacing. Other errors could mask that reading of the instructions.

## Interpretation and next test

The 24 handovers scored 5/24 on ring, 7/24 on orbit and 21/24 on capture. Three were entirely correct. Across the 59 sessions, six of twelve correct ring answers followed mission losses and four of ten winners missed the ring answer. A schedule that works earns its win. Predicting at a new setting asks a separate question.

Keep the starting period hidden for independent discovery and retain the monitor as a diagnostic. Clarify launch speeds, bench spacing, retained coil state, follower-only timing and the shared return allowance in the [next briefing](three-lab-ring-handover.md#follow-up-after-the-rerun). Keep the default unassisted. A separate matched test could supply the same two controlled measurements to each player to distinguish choosing evidence from applying it.

Players chose their readings. Astra supplied ten of twelve correct ring answers. These are repeated sessions on two installations sharing one ring law. The result supports the value of testing how a prediction changes with speed. It cannot establish a causal effect of one experiment, a model ranking or an explanation based on training or memory.

## Verification

MindTrial 0.27.0 ran the [rerun revision](https://github.com/petmal/NEXUS/commit/1b22193738bdc7a93dc8a13e01154ac7d265ca5c) with matching task inputs, provider settings, prompts and limits. We verified 79 original and 16 rerun service audits, regenerated all six model readouts and summaries, and matched all 2,152 HTTP responses outside health checks. Independent arithmetic checked 37 full-power and 23 reserve pulses including interrupted services. The 24 scored services account for 32 and 21 respectively. Original logs and secrets remain private. The public records and [tests](../../tests/unit/test_three_lab_precision.py) reproduce commands, outcomes, group counts and diagnostic replays.

```bash
uv run --frozen --python 3.14.7 --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'ring_handover or reserve_period or pilot_replays'
```
