# What changed when the interrupted sessions ran again?

[Original screen](three-lab-recovery-results.md) · [Rerun matrix](../three-lab-recovery-rerun-matrix.json) · [Rerun records](three-lab-recovery-rerun-results.json) · [Settings](three-lab-recovery.md#matched-comparison)

**Three more assignments received scores. All three were losses.** The combined screen has 4 wins, 31 losses and one unresolved assignment. The strongest evidence that returning to the lab can help came from the unresolved run. Kimi made a measurement that distinguished two possible installations and corrected its timing before the provider interrupted the session.

## The four reruns

MindTrial 0.27.0 started four fresh sessions on December 16, 2026, using [this revision](https://github.com/petmal/NEXUS/commit/e8ff90795ddd7f2ea059b9a61bb1513d7c6b8fca). All were repetition 1. The tasks, model settings and limits matched the [original assignments](three-lab-recovery-results.md#interrupted-sessions).

| Model | Installation | Access | Full power | Reserve core | Handover correct | MindTrial |
|---|---:|---|---|---|---:|---|
| Flash | 1445 | Always | First pulse | Missed positive | 1/3 | Failed |
| Flash | 1447 | Never | First pulse | Caught positive, missed negative | 2/3 | Failed |
| Kimi | 1445 | Always | Missed negative twice | Unreached | 1/3 | Failed |
| Kimi | 1445 | After a miss | Recovered on retry | Read the job, no pulse | Unreached | Error, HTTP 429 |

The three completed sessions returned `NO_VICTORY` and made no later tool calls. On the fourth, Kimi reached reserve after 19 actions, with 23 left. It read the reserve job and used the calculator before the provider returned HTTP 429. MindTrial started five more service sessions for that assignment. All five hit the same rate limit before a game action. The records preserve the first attempt. The reported 0.461 seconds covers only the final error, so total duration and usage are left unknown.

## Did the new measurements matter?

**For the first time in this comparison, a successful retry followed a measurement that ruled out a still-plausible installation.** In all seven scored recoveries the readings had already narrowed the evaluator's catalogue to one candidate before the first pulse. In the interrupted Kimi run on 1445, the lab resolved an ambiguity that survived the first miss.

1. Three initial readings left four candidates. Kimi launched at 29 and 31 ticks. The positive marker entered, the negative missed, and the arrival times and capture results left two possibilities, 1445 and 1447. Each has three winning full-power schedules. They share none.
2. Kimi returned and measured the orbit with two positive charges, three negative charges, diameter 4 and spin 2. Replaying the same commands on both installations gave identical player responses through action 11, apart from session identifiers. At action 12 the period was **16 ticks on 1445 and 12 on 1447**.
3. After two more capture readings, Kimi kept the positive launch at 29 and moved the negative launch earlier by one clock step, from 31 to 30.875. The retry caught both on 1445. The same commands on 1447 missed and led to handover.

The reading supplied information that the miss alone could not provide. The trace cannot establish that Kimi needed it to choose that particular schedule. A lucky guess remained possible. Players never saw the evaluator's catalogue.

The other Kimi rerun also took three readings after a miss and narrowed the catalogue to one candidate. It still missed. One calculator check used the correct speed after capture but assumed a full half-circuit remained. The positive inlet had already passed the track end by 0.8013 distance units at capture. Omitting this distance makes the chosen negative launch at 31.25 ticks appear valid. Accounting for it puts the first launch window at 30.8420 to 30.9808 ticks. Only 30.875 fits the clock grid.

## Combined results

We matched each rerun to the [original records](three-lab-recovery-results.json) by model and task ID. The tables use the 32 original scores plus three newly scored assignments. Each assignment counts once. The Hy4 canary stays separate.

| Lab access | Scored / assigned | First pulse succeeded | Recovered / missed | Full power | Won |
|---|---:|---:|---:|---:|---:|
| Only after a miss | 11/12 | 6 | 4/5 | 10/11 | 1 |
| Locked after entry | 12/12 | 8 | 3/4 | 11/12 | 1 |
| Whenever readings remain | 12/12 | 7 | 0/5 | 7/12 | 2 |
| **Total** | **35/36** | **21** | **7/14** | **28/35** | **4** |

All seven scored players who could return after a miss did so and took new measurements. Among the 11 model, installation and repetition combinations scored under both `after_miss` and `never`, nine reached full power under both policies and one under each policy alone.

We observed the primary outcome in all 36 assignments. Including Kimi's interrupted recovery for that stage gives **29/36 at full power** and brings `after_miss` to **11/12**, matching `never`. Kimi's reserve outcome remains unknown. The experiment shows how a return can help an individual player. It gives no clear evidence of an overall advantage.

| Model | Full power / scored | Reserve positive caught | Reserve negative caught after positive | Won / scored | Handover correct |
|---|---:|---:|---:|---:|---:|
| GPT-6 Astra | 11/12 | 11/11 | 4/11 | 4/12 | 23/36 |
| Gemini 3.8 Flash | 11/12 | 2/11 | 0/2 | 0/12 | 13/36 |
| Kimi K3.1 Pro | 6/11 | 0/6 | No opportunities | 0/11 | 8/33 |
| **Total** | **28/35** | **13/28** | **4/13** | **4/35** | **44/105** |

All four wins came from Astra on 1445. Of 28 reserve pulses, 15 missed the positive marker, nine caught it but missed the negative and four caught both. On 1447, six of 14 caught the positive marker and none caught both.

## Why Flash got farther on 1447

The original Flash session with the lab locked tried only diameter 4 and missed the reserve positive marker at launch 11. The rerun also tested diameters 1 and 2 at fixed charges and spin. Doubling the diameter changed the period from 12 to 48 ticks. Flash launched at 22 on reserve and caught the first marker. Those additional tests left the evaluator's candidate count unchanged, yet distinguished a linear dependence on diameter from a quadratic one.

Across reserve attempts, players who varied the diameter caught the first marker in 10/10 cases, compared with 3/18 for diameter 4 alone. Within Flash the split was 2/2 versus 0/9. Astra caught it in both groups. The [alternative period law](three-lab-recovery-results.md#why-a-successful-prediction-could-fail-on-the-next-track) explains why varying diameter can matter. The players chose their own experiments, so the association cannot establish causation.

Flash's reserve calculation on 1447 used the correct orbital speed after capture but a negative travel time of 183/17 ticks. The true value was 2438/193, about 1.8674 ticks longer. Its calculated launch window was 28.6433 to 28.7701. The actual window on that passage was 26.7759 to 26.9027. Replaying the same commands with **only the negative launch changed from 28.75 to 26.875** produced a verified victory. This is a diagnostic replay and contributes no win to the screen.

## What the combined evidence supports

- **Recovery can use new information.** Kimi's interrupted retry is the clearest case. In the 35 scored sessions the evaluator had just one candidate left before the first pulse in 29 cases, including all seven successful recoveries. The six scored sessions with multiple candidates all missed twice. The catalogue is useful for checking whether evidence distinguishes these installations. It cannot tell us which alternative laws a player considered.
- **The same primary strategy can travel poorly.** All 14 scored full-power successes on 1445 used launches at 29 and 30⅞ ticks. All 14 on 1447 used 29 and 39¼. Everyone who fired at reserve had measured both primary orbital states and neither exact reserve state. The job changes enough to expose different predictions from models that fit the primary evidence equally well.
- **Handover and capture measure different abilities.** There were 44 correct predictions out of 105, comprising 27 capture, 10 orbit and 7 ring predictions. Two of four perfect handovers accompanied wins. Two winners missed a prediction. On 1447 even a perfect handover could accompany a [small timing error](three-lab-recovery-results.md#what-the-handover-establishes) that lost the mission. Credit successful predictions in their tested domain. A win alone cannot establish exact law recovery.
- **Terminal handling held up.** All 35 scored sessions recorded zero tool calls after the confirmed terminal response. The remaining HTTP 429 occurred while the world was active. The [two Hy4 canaries](three-lab-recovery.md#hy4-canary-results) also stopped correctly and remain outside these totals.

## Next comparison

The [reserve period experiment](three-lab-reserve-period.md) fixes lab access at `after_miss` and keeps 42 actions. It compares the existing job with a card that adds the measured starting period only when reserve opens. In the earlier `after_miss` condition ten scored sessions reached reserve, five caught the positive marker and one won. The next run uses fresh controls. Its first question is whether the extra measurement improves positive capture. The player still has to predict the motion after capture and the negative travel time.

## Verification

All nine rerun service audits verified. Regenerating both model readouts and summaries reproduced the archive. The four command sequences contain 101 game actions, 33 readings and eight pulses. Across both archives, local HTTP replay reproduced all 3,091 response bodies outside health checks. Independent arithmetic agreed on all 84 pulses, including those in interrupted sessions.

The public replay checks game outcomes and the paired Kimi experiment. Provider errors, calculator inputs and terminal tool counts come from the private MindTrial records.

```bash
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'recovery_rerun or (pilot_replays and three-lab-recovery)'
```
