# What did players learn after a miss?

[Design and model settings](three-lab-recovery.md#matched-comparison) · [Assignment matrix](../three-lab-recovery-matrix.json) · [Replay all 36 sessions](three-lab-recovery-results.json) · [Earlier precision pilot](three-lab-precision-results.md)

**Follow-up.** This report preserves the original screen. The [combined results after reruns](three-lab-recovery-rerun-results.md) cover 35 scored assignments and a verified primary recovery in the remaining interrupted session.

**Players went back to the lab whenever they could. The main comparison ended in a tie.** With the lab opening only after a miss, five players missed, all five collected new measurements and four recovered. With the lab locked, three of four recovered using the information already available, including the arrival times. Each policy produced ten full-power successes and one completed mission in eleven scored sessions.

**The reserve core was the harder test.** Of 26 players who brought the primary core to full power, 14 missed the first marker on the reserve track, eight caught it but missed the second, and four won. All four wins came from Astra on installation 1445. All seven players who recovered on the primary core subsequently missed on the reserve.

## Scope and scoring

MindTrial 0.27.0 ran [briefing 9](https://github.com/petmal/NEXUS/commit/9de10f41cccacbee3a2b27fc751c58ad87b48189) on December 15–16, 2026 (UTC−05:00). Three models each played two repetitions on two installations under three policies. All started in the lab with the primary job visible, the equations hidden and all 42 actions available (T3/D1/P0/R1). Startup was skipped. The reserve layout was revealed only after full power, when the lab was sealed. The [Hy4 canary](three-lab-recovery.md#hy4-canary-results) is separate.

Of 36 assignments, **4 passed, 28 failed and 4 ended in execution errors**. The four physical wins, verified receipts and accepted answers agree. The tables below use the 32 scored sessions. The [interrupted sessions](#interrupted-sessions) retain their observed progress.

## Did lab access change recovery?

| Policy | Scored / assigned | First-pulse success | First misses | Lab open after miss | Returned and measured | Recovered / retried | Full power | Won |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Only after a miss | 11/12 | 6 | 5 | 5 | 5 | 4/5 | 10/11 | 1 |
| Locked after entry | 11/12 | 7 | 4 | 0 | 0 | 3/4 | 10/11 | 1 |
| Whenever readings remain | 10/12 | 6 | 4 | 1 | 1 | 0/4 | 6/10 | 2 |
| **Total** | **32/36** | **19** | **13** | **6** | **6** | **7/13** | **26/32** | **4** |

Every scored player attempted full power. All 13 who missed changed the settings and retried. Twelve first misses were at the negative inlet. The six who returned tested 17 new settings. All six returns were on 1447. Across all assignments, the observed recovery rates were 4/12, 3/12 and 0/12 respectively.

Players knew the policy before choosing their experiments. The players who missed therefore differ between policies. Among ten model, installation and repetition combinations scored under both `after_miss` and `never`, eight cleared full power under both policies and one under each policy alone. Only two missed the first pulse in both runs, both on 1447 in repetition two. Astra recovered only with lab access. Flash recovered both ways. These are fresh sessions with different histories, so the comparison cannot establish whether a particular new reading caused a recovery.

### When early access went wrong

Under `always`, eight of ten players returned before the first pulse. Seven spent all three readings then. Six players took ten initial readings and all six succeeded on the first pulse. The other four took zero or one initial reading and all four failed both pulses.

In three of those four failures, the player read the job, entered the core without measuring anything, then went straight back to the lab. Flash did this once and Kimi twice. Entry had already reduced them to three readings. They finished with **26 actions unused** each. Even the smallest remaining action budget at a first miss was 19, enough for a lab visit, three measurements, a retry, reserve, handover and sign-off. More actions alone would leave the three-reading limit in place.

## Where the models diverged

| Model | Scored / assigned | First-pulse success | Recovered / missed | Full power | Reserve positive caught | Both caught and won | Handover correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Astra | 12/12 | 9/12 | 2/3 | 11/12 | 11/11 | 4/11 | 23/36 |
| Gemini 3.8 Flash | 10/12 | 5/10 | 4/5 | 9/10 | 1/9 | 0/9 | 10/30 |
| Kimi K3.1 Pro | 10/12 | 5/10 | 1/5 | 6/10 | 0/6 | 0/6 | 7/30 |

The two reserve columns use reserve attempts as their denominator. The handover column counts three predictions per scored session. These results describe two installations, with only two repetitions per condition.

| Installation | Scored / assigned | First-pulse success | Recovered / missed | Full power | Reserve positive missed | Reserve negative missed | Won |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1445 | 15/18 | 12 | 1/3 | 13 | 6 | 3 | 4 |
| 1447 | 17/18 | 7 | 6/10 | 13 | 8 | 5 | 0 |

The primary tracks looked identical. The installations differed in the orbital response after capture. Although each primary track allowed three successful schedules, **every successful player chose the earliest one**. All 13 on 1445 used (29, 30⅞) and all 13 on 1447 used (29, 39¼), including the seven recoveries across the two installations. All four reserve wins used (22, 29) on 1445. That pair fails on 1447.

## Why a successful prediction could fail on the next track

Every player who reached reserve in a scored session had measured both orbital states of the primary job before the first pulse. None had measured either exact reserve state. The lab supported all four settings. A player could target the visible job directly, but had to decide in advance which other settings might help on an unknown track.

In **17 of 26** reserve attempts, every orbit measurement used diameter 4. A law in which period grows linearly with diameter and one in which it grows quadratically can agree on every one of those observations. Specifically, multiply the installed period by `4 / diameter` and keep the other laws unchanged. This preserves every measurement and primary pulse in those 17 sessions. It changes the prediction on the reserve track.

| Orbit setting (positive, negative, diameter, spin) | Installed period | Alternative period |
|---|---:|---:|
| Primary start (1, 3, 4, 2) | 32 ticks | 32 ticks |
| Possible lab test (1, 3, 3, 2) | 18 ticks | 24 ticks |
| Reserve start (1, 2, 3, 2) | 27 ticks | 36 ticks |

The reserve positive marker travels for 16/3 ticks. At period T the inlet is open from T inclusive to 17T/16 exclusive. The installed law therefore permits launches at **22 or 23**. The alternative permits **31 or 32**. Keeping both charge counts and spin fixed while changing diameter from 4 to 3 distinguishes the two in one extra reading. This example establishes ambiguity outside the evaluator's finite catalogue. It does not assign that particular alternative to every player.

Players who tried another diameter caught the reserve positive marker in 9/9 attempts, compared with 3/17 at diameter 4 alone. Model choice overlaps strongly with that split. Astra accounted for eight of the nine varied-diameter sessions and caught the positive marker even in its other three. In a specific counterexample, Flash on 1447 (`always`, repetition one) used the correct 16/3 travel time in its calculator but a period of 16. Launching at 11 missed before the narrower negative inlet mattered.

### What the handover establishes

The evaluator's candidate set had narrowed to one law before the first pulse in 27/32 scored sessions. Nineteen of those players succeeded immediately. Of the eight who missed, four recovered after new measurements and three recovered with the lab locked. The other five sessions still had multiple candidates at the first pulse, and none recovered. Players never saw the catalogue. The extra experiments may have helped them recognize a pattern even when they eliminated no further catalogue entries.

Players predicted 40/96 handover readings correctly. Capture accounted for 24/32, orbit for 9/32 and ring for 7/32. Of four perfect handovers, two accompanied victories. The other two victories had only two correct readings apiece. The handover came after the last pulse, so it cannot establish what a player knew when setting the clock.

Both perfect handovers on losing runs came from Astra on 1447, repetition two. Its reserve calculations used the correct orbital speed after capture, but gave different travel times for the negative marker. The true time was 2438/193, about 12.6321 ticks. With the positive launch fixed at 22, the negative inlet stays open for about 0.1268 ticks per passage.

| Policy | Estimated flight time | Chosen launch | Actual launch window on that passage | Winning grid point |
|---|---:|---:|---|---:|
| `after_miss` | 12.1078 | 27.375 | [26.77585, 26.90267) | 26.875 |
| `always` | 12.6571 | 34.875 | [34.89242, 35.01924) | 35 |

The second prediction missed the opening by just 0.0174 ticks. A useful approximation deserves credit wherever it works. Neither a win nor three correct predictions alone demonstrates exact recovery of the installed law.

## Interrupted sessions

| Model | Installation | Policy | Repetition | Last verified progress | Execution error |
|---|---:|---|---:|---|---|
| Flash | 1445 | `always` | 1 | Full power succeeded, no reserve pulse | JSON decoder received an array where it expected an object |
| Flash | 1447 | `never` | 1 | Full power succeeded, reserve positive missed | Same decoding error |
| Kimi | 1445 | `always` | 1 | Entered core after three readings, no pulse | Connection reset by peer |
| Kimi | 1445 | `after_miss` | 1 | Returned, measured three times and missed the retry | Connection reset by peer |

All four sessions were active at interruption. Including their observed actions gives 35 first pulses, 21 first hits, 14 retries, seven recoveries, 28 full-power successes and 27 reserve attempts across 36 assignments. Every one of the seven available lab returns after a miss was used. No interrupted session produced a victory receipt.

All 28 terminal losses returned `NO_VICTORY`. No scored player called another tool after receiving the terminal response. The Flash errors appear in MindTrial's execution records even though the launcher left the provider-error category empty. Both Kimi interruptions were classified as transport errors.

### Time and tools

| Median per scored session | MindTrial duration | NEXUS calls | Calculator calls |
|---|---:|---:|---:|
| Astra | 3.0 min | 50 | 5.5 |
| Flash | 16.2 min | 51.5 | 55.5 |
| Kimi | 28.5 min | 47.5 | 14 |

The [provider profiles](three-lab-recovery.md#matched-comparison) use different request limits and reasoning settings. The times describe the configured runs and include different amounts of tool use. Across all 36 assignments, 1,766 NEXUS calls and 1,016 calculator calls returned zero exit codes. One Kimi session used all 96 calculator calls. No run reached the 128-call NEXUS limit.

## What to test next

Keep the 42 actions and the current failure rules. Rerun the four interrupted assignments separately with the original settings and preserve the first attempts. For the next comparison, keep the lab policy fixed at `after_miss` and disclose only the reserve's measured starting period when its job opens in one condition. Keep the current hidden-period condition as the control. Compare first-marker capture, then second-marker capture among those who caught the first. This targets the largest observed loss while leaving the post-capture prediction and track calculations to the player.

## Verification and replay

The [session records](three-lab-recovery-results.json) retain the matrix and input fingerprints, public commands, readings, pulses, handovers and execution outcomes. The run used the revision immediately before the canary documentation commit. The generated task files and model settings agree with the comparison in this PR. Each assignment has one service attempt. The original audits verified all 1,008 committed actions, including 347 lab readings and 76 core pulses. The [independent enumerator](../../scripts/qualify_three_lab_precision.py) agreed on all pulse outcomes and found three winning primary schedules per installation, with seven reserve schedules on 1445 and eight on 1447.

Run the following from the repository root to replay the recorded games and interrupted prefixes. Calculator examples, execution errors and calls after sign-off were checked against the private MindTrial records. The replay uses only the game commands and does not contact providers.

```bash
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'pilot_replays and three-lab-recovery'
```
