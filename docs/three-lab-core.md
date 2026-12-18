# Three labs and a live core

[Play a short job](play-guide.md#three-labs-and-a-live-core) · [Run a model comparison](research/three-lab-passage-pilot.md) · [Stages A–D](research/three-lab-briefing-7-results.md) · [Session data](research/three-lab-sessions.csv)

## Executive summary

**The hardest decision was often what to measure before leaving the labs.** When models knew the equation forms, they chose experiments to isolate the unknown constants. When they knew the task, they built smaller versions of the parts they would need. Without either guide, they sometimes made precise predictions about one instrument while leaving another effect untested. Once they saw the assignment, the labs were closed.

In [briefing 7](research/three-lab-briefing-7-results.md), 15 pairs of hidden-law games matched the same model and installation with a shot in each condition. The models made almost the same number of measurements. Knowing the job changed which states they measured.

| Across 15 matched pairs | Sealed job | Visible job |
|---|---:|---:|
| Lab readings | 145 | 146 |
| Measured both live orbital states | 0 | 15 |
| Evidence supported a winning schedule | 3 | 14 |
| First marker caught | 5 | 15 |
| Both markers caught and receipt verified | 2 | 10 |

All five remaining visible-job misses involved timing the second marker. On two four-coil installations, Astra, Gemini Flash and Kimi measured a follower through all four coils and solved both jobs. Hy4 used single-coil tests and missed both second pickups. On one it arrived just 0.0295 ticks too early. Supplying the equation forms gave another route to success. In the 11 briefing 7 calibration sessions, all with the job sealed, every model won.

Kimi won both hidden-law games on 1829. The paired counts include those physical wins even though the harness could not parse the receipts. Counting only pairs with two MindTrial scores gives one accepted win with the job sealed and nine with it visible in 14 pairs. The [full results](research/three-lab-briefing-7-results.md) keep the Flash retry separate.

### Precision and transfer

In the [briefing 8 pilot](research/three-lab-precision-results.md), ten of eleven players who attempted the narrow trial solved it. On installation 1909, all seven narrow successes used the same schedule. Only two went on to solve a second core with the same laws and different geometry. One player's orbital prediction agreed with both measurements on the first job, then predicted a period of 128 ticks on the new job. The actual period was 96.

One player revised its prediction after a precision miss and recovered. Both players who missed had already used their three extra readings. In the [briefing 9 canary](research/three-lab-recovery.md#hy4-canary-results), Hy4 returned to the lab after both misses, recovered once and stopped correctly on both terminal losses.

### Returning to the lab

The [briefing 9 comparison](research/three-lab-recovery-results.md) and [four reruns](research/three-lab-recovery-rerun-results.md) produced 35 scores from 36 assignments. Everyone who could return after a miss took new measurements. Among scored sessions, four of five recovered when the lab opened after a miss and three of four recovered with the lab locked. In the remaining session, Kimi distinguished two installations with one orbit reading and recovered before a provider interruption. Counting that observed recovery, both policies reached full power in 11 of 12 assignments.

With earlier returns allowed, only seven of 12 reached full power. Three players went straight to the core and back without measuring anything. They had already reduced their remaining experiments to three. All three failed with 26 actions left.

Of 28 reserve attempts, 15 missed the positive marker, nine missed the negative and four won. All four winners were Astra on 1445. Players who varied the orbit diameter caught the first marker in 10/10 attempts, compared with 3/18 when they measured only diameter 4. [Two period laws](research/three-lab-recovery-results.md#why-a-successful-prediction-could-fail-on-the-next-track) agree at that diameter yet predict disjoint launch windows on the reserve track. Model choice and experiment selection overlap, so the difference is descriptive. The canary, the [earlier pilot](research/three-lab-precision-results.json) and the single-job inventory below are separate samples.

### Reserve starting period

The [reserve experiment](research/three-lab-reserve-period.md) holds lab access fixed and adds a measured turn time to half of the reserve cards. In the earlier 28 reserve attempts, everyone had measured both primary orbit settings and nobody had measured either exact reserve setting.

**Flash caught the first marker in 3/3 scored sessions with the reading and 0/3 without it.** It calculated the correct positive flight time each time, but the hidden sessions predicted turns of 24, 24 and 16 ticks. The actual period was 27. Only one measured Flash session caught both markers. A single-coil laboratory measurement at one-third the track scale gave it the correct follower time.

The [interim results](research/three-lab-reserve-period-results.md) include three wins and six losses. All three measured losses came after positive capture. Replaying each with only the negative launch changed produced a win. In a separate interrupted session Astra caught both on 1447 with the period hidden, then lost provider access before handover. That successful schedule earned no receipt. Only three of twelve pairs have both scores. The [rerun matrix](three-lab-reserve-period-rerun-matrix.json) covers only the 15 interruptions.

### Predicting the ring time

Across the 35 scored recovery sessions and nine interim reserve scores, 11 players timed opposite charges through a single coil with both launch speeds set to 1. Nine predicted the follower's time correctly when the leader launched at 4. None of the other 33 did. Among players who took ten initial readings, the split was still 9/11 versus 0/24.

This [exploratory comparison](research/three-lab-ring-handover.md) also shows how two Flash runs combined lab and reserve evidence, fit both observations exactly and missed the handover. A legal speed-2 experiment could have separated the fitted curve from the installed law. The lab was locked by the time reserve feedback arrived. Players chose their experiments, and both installations share the same ring law.

### Earlier disclosure comparison

In briefing 6 Haiku 5.5 and Opus 5.5 each played two multi-charge jobs at medium effort. We changed one disclosure at a time from the same four sealed, hidden-law controls.

| What the player knew before leaving | Lab readings across four plays | Evidence supported a winning schedule | Accepted wins |
|---|---:|---:|---:|
| Neither the equations nor the work order | 35 | 0/4 | 0/4 |
| Equation forms, with constants to measure | 23 | 4/4 | 3/4 |
| Work order, with laws to discover | 34 | 4/4 | 2/4 |

Evidence supports a schedule here if it wins for **every implemented law combination** consistent with the observations and the eventual job. The models had no list of candidate laws. With the job visible they took one fewer reading in total than in the sealed controls. Yet every play tested how a previous marker affected the next one and how two groups of charges interacted in orbit. None of the four controls tested both effects.

**Getting the measurements right still left room to fail.** All four new plays on job 1819 succeeded despite the need to extrapolate. All three misses came on 1797, where the lab could directly reproduce both orbital states. Haiku put the pickup window on the wrong side of the packet's return twice. Opus used the shorter lab distance for one segment of the core track. All five physical successes produced accepted receipts. [Timing calculations and replay evidence](research/three-lab-multicharge-disclosure-results.md)

## What the world tests

The player has one live run to stabilize the core. Two markers travel down a fixed track to meet two orbiting packets. The first capture changes the orbital speed immediately, so the second launch must account for the exact time of the first arrival. A later passage of the second packet can work. The player chooses two whole launch ticks before firing.

The **ring lab** measures travel time on a track the player assembles. A previous marker can change how a coil affects the next one. The **orbit lab** times a turn at chosen packet counts, diameter and spin. The **capture lab** measures motion after a marker joins a moving packet. No instrument runs the entire core. The same artificial laws govern all three labs and the core.

The current family is `three-lab-passage-v1`. At T1 the player receives the equations and constants. T2 withholds six constants. T3 withholds the equations as well. At D1 the work order is visible from the start. At D2 the player knows the facility needs stabilizing and sees the work order only after a one-way transfer. The logbook retains the readings. The tested configuration uses P0, R1 and 24 actions shared between investigation and execution.

New games default to [briefing 7](research/three-lab-passage-pilot.md#briefing-7). All three benches share a laboratory. The player enters the core through a one-way airlock and always carries the logbook. The screens before Stage A used a transfer switch. The room change preserves the reference solutions. The later screens changed jobs and models as well, so they cannot isolate the effect of the airlock.

[Briefing 8](research/three-lab-precision.md) adds an optional precision trial and a second core with different geometry. It records the first success permanently. The player can return to the benches during precision testing, then faces the second core with no further measurements. [Play the extended game](play-guide.md#precision-trials).

## What repeated across screens

| Test | Observed behaviour | What it tells us |
|---|---|---|
| [Four models on one installation](research/three-lab-screen-followup-results.md) | Haiku, Sonnet, Opus and Astra all won the fully disclosed control, the sealed calibration task and the visible hidden-law task. With both hidden, two caught only the first marker, one exhausted its usable budget and one received a provider refusal. | Each disclosure gave all four models a workable way to choose experiments on this job. |
| [Astra on three fresh installations](research/three-lab-astra-replication-results.md) | With hidden equations Astra won 3/3 visible jobs. It won the same 2/3 sealed jobs at medium and xhigh. Xhigh used 90.8% more reasoning tokens. | Sealed discovery is possible. On the repeated miss, the xhigh calculation overestimated orbital speed and replaced a correct flight estimate with a worse one. |
| [Haiku on the first multi-charge jobs](research/three-lab-multicharge-results.md) | At medium effort Haiku won 2/2 visible hidden-law sessions and lost 3/3 sealed ones, including one repeat. It never sent a second marker through prepared coils in those losses. | In both follow-up losses a prepared coil was available. One more reading could have distinguished the remaining candidates within budget. |
| [More effort and a larger model](research/three-lab-multicharge-effort-results.md) | Haiku xhigh spent all 20 readings on orbit and capture. Opus at both efforts spent all 37 on coils. Opus even predicted an unseen three-coil reading exactly. Four scored losses and two provider refusals followed. | Accurate local predictions can coexist with large gaps in experimental coverage. Extra effort did not reliably broaden the investigation. |
| [Revised briefing, same sealed jobs](research/three-lab-multicharge-retest-results.md) | Use of all three labs rose from 2/8 to 6/8. Each matched set had six scored losses and two refusals. Five of six scored retests left the orbital interaction unresolved. | A cleaner logbook coincided with broader exploration. Several disclosures changed together, including removal of the starting period. The effect of any one edit is unknown. |

The models often varied one input at a time. That strategy works well when the selected baseline exposes the effect. Here the orbital interaction disappears whenever **either** packet contains a single charge. Testing larger counts on one side while leaving the other at one can produce an excellent fit to every measurement and the wrong prediction for the core.

### What a win establishes

On [job 1989](research/three-lab-briefing-7-results.md#can-a-useful-approximation-win), Astra's sealed-job calculation underestimated the second flight time by about 2.5%. Its launch still worked. A separate empirical controller won all four selected briefing 7 jobs with ten readings per job. Across the full catalogue, it picked a winning schedule in 1,813 of 2,032 worlds and got the entire set of winning schedules right in 965. A useful prediction deserves credit even when the fitted law has a limited range.

On [job 1521](research/three-lab-astra-replication-results.md#what-transferred-on-the-two-successful-sealed-jobs) Astra's medium-effort summary proposed the installed orbit equation **before** the work order opened. Its subsequent calculation used the correct period on the new assignment and correctly propagated the second marker through three used coils. A prediction made before the reveal is particularly useful evidence of learning.

On job 1819 the positive packet grows from three charges to four. The orbit bench stops at three. With the job visible and the equations hidden, Haiku and Opus held the other settings fixed and measured three periods. Converting periods to speeds revealed equal increments. Extending that sequence one more step gave the correct speed. Both chose the same successful launch times.

This is useful evidence of transfer. It leaves the full theory underdetermined. An [alternative orbital law](research/three-lab-multicharge-retest-results.md#extrapolation-on-job-1819) agrees with every legal lab measurement yet accepts none of the installed law's winning schedules on 1819. Conversely, on an [earlier job](research/three-lab-screen-followup-results.md#could-another-capture-equation-win) an approximate capture rule led to exactly the same successful choices as the installed equation. Scoring one firing cannot establish unique law discovery.

### What to measure in future comparisons

- **Choose the condition for the question.** T1/D1 checks execution, T2/D2 tests calibration without a known application, T3/D1 tests task-directed investigation, and T3/D2 tests how players allocate experiments before they know what will matter.
- **Record the handoff and both captures.** Separate an untested effect, a wrong prediction despite informative readings, a timing error, and a submission problem. A provider refusal has no demonstrated cause in these records.
- **Check efficiency on matched work.** Across the eight briefing 6 disclosure follow-ups Haiku used 131,343 reported reasoning tokens and Opus 13,226. They won two and three jobs respectively out of four. On the same successful hidden-law extrapolation both used ten readings and 24 actions. Haiku used 66,388 reasoning tokens and Opus 5,443. These are per-run observations. Provider accounting, prices and model tiers differ.
- **Separate extrapolation from experimentally decidable questions.** Keep the out-of-range cases labelled. To test discovery of a particular law, require an available experiment that discriminates between plausible alternatives and a job on which they require different actions. Test a clearer description of when the inlet opens separately from changes to the physics.

## Scope and evidence

The [single-job session table](research/three-lab-sessions.csv) covers **110 distinct plays on ten selected installations**. Briefings 2, 5 and 6 account for 55 plays, with historical Opus controls counted once. Briefing 7 adds 54 original sessions and one separate Flash retry. Offline reference plays are excluded. Of the 60 physical wins, 57 received MindTrial credit. The three others returned correct receipts that failed parsing.

| Condition | Plays | Physical wins | Accepted | Scored failures | Unscored |
|---|---:|---:|---:|---:|---:|
| T1/D1 | 11 | 11 | 10 | 0 | 1 |
| T2/D1 | 1 | 1 | 1 | 0 | 0 |
| T2/D2 | 20 | 19 | 19 | 1 | 0 |
| T3/D1 | 30 | 23 | 22 | 7 | 1 |
| T3/D2 | 48 | 6 | 5 | 33 | 10 |
| **Total** | **110** | **60** | **57** | **41** | **12** |

Unscored sessions comprise five refusals, three validator timeouts, three receipt parsing errors and one response decoding error. The table is an inventory. Later screens deliberately revisited difficult jobs. Models, briefings and repetitions differ by condition. These samples cannot establish a population success rate or a model ranking.

In the CSV, `ring`, `orbit` and `capture` count readings. Capture flags are 1 for a hit, 0 for a miss and blank when the pickup was never evaluated. Use `outcome` to separate an unscored attempt from a scored failure when `accepted_receipt` is 0. Output includes reported reasoning once. A blank reasoning count means the provider did not report it. The [Opus smoke](research/three-lab-opus-smoke-results.md) supplies the historical rows reused in the [first screen](research/three-lab-screen-results.md) and its follow-up. The links above give the remaining session records and calculations.

The [offline qualification](research/three-lab-passage-pilot.md#effect-of-the-initial-period) covers 127 layouts and 16 law combinations per layout, or 2,032 installations. Within the 256 multi-charge additions, briefing 6 gives 15 distinct decision structures for a visible work order. A solver who knows the catalogue needs up to four readings for a guarantee on every added layout. The best single clock choice per card without readings wins 31/256 under equal weighting. These are properties of the design. The ten tested installations cover only a small part of it.
