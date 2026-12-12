# Three labs and a live core firing

Two charged markers travel down a fixed track to meet two orbiting packets. The player chooses the positive and negative emission ticks. A positive capture immediately changes the packets' speed. The negative marker can meet its packet on the first or any subsequent passage. The source can hold the second marker for up to 32 ticks after the first emission. The inlet has a fixed length of 1.5 distance units. The original [passage qualification](three-lab-passage-qualification.md) selected 111 setups. Briefing 4 adds 16 setups with multi-charge positive packets.

## Play a short job

From the repository root, run the following command for a single-coil job with the installed equations on file. Four actions suffice once you have the times. You can use the three labs first if you want to try the equipment.

```sh
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab
```

For a one-coil job with hidden laws, use the following command. The two samples share public geometry and have different installations. Their public job is held out of the scored panel.

```sh
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-hidden
```

For a one-coil job with two charges already in the positive packet, use the following command. The labs are open, the job is visible, and the response laws are hidden.

```sh
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-multicharge
```

Start with `evidence facility.txt`. The two packets orbit the same center in the same direction, half a turn apart. The front of the positive inlet starts at the track end and returns there one starting period later. The job card gives the measured starting period and the full source-to-inlet distance (`track_length`). The timing sheet gives the starting conditions and defines the inlet edges. The human samples use briefing 5. The recorded evaluation matrices pin their original briefings.

Use `help ring-lab`, `help orbit-lab`, `help capture-lab` or `help firing-clock` for the ordered parameters of one device. An exact calculator is available with `calc`. Experiment readings stay in the logbook after transfer. The terminal identifies when the labs close and when the firing clock becomes available.

## Multi-charge jobs and capture-bench qualification

From briefing 4 onward, `configure capture-lab numerator denominator packet_speed distance packet_count` stores the bench settings. The first two give the marker speed as a fraction. The last value sets the number of charges in the packet before capture (1 through 3). The logbook records all five with the elapsed time. In the live core, neither packet has captured a marker at tick zero, every coil starts fresh, and the packets start in a steady orbit. Capture preserves the orbit diameter. The timing sheet specifies the pickup boundaries and how the core changes speed. The player derives the passage times.

The offline search tried 720 track and orbit setups for each of two starting positive counts. It compared legal whole-tick schedules under the installed law and a rival law that divides the capture speed increment by the **pre-capture** positive count. Both laws use the same initial period, coil response, travel times and steady speed for the updated orbit. To qualify, both laws must admit a solution and their winning schedules must be disjoint on **all 16 installations**. Both possible work orders must also require three lab readings in the worst case and allow at most two of eight compatible installations to win on a single blind guess.

| Positive charges at the start | Setups checked | Passed the disjoint-schedule test | Passed all criteria |
|---|---:|---:|---:|
| 2 | 720 | 65 | 14 |
| 3 | 720 | 9 | 2 |

The 16 selected setups give **256 installations and 32 distinct public work orders**. Both initial counts exceed one, so the two installed orbit laws predict different starting periods. When the work order opens, its period distinguishes the two within the tested law family. Each public work order leaves eight installations possible. A sealed job reveals neither the counts nor the period before transfer.

The orbit lab accepts up to three positive charges. Starting the core with two brings the positive packet to three at capture, a count the player can test in the orbit lab. Starting with three brings it to four, so those two setups also require applying the orbit response beyond the bench's count range. A performance difference between the two groups could reflect either demand.

| Metric on the additions | Exact result |
|---|---:|
| Distinct decision structures / installations (S/W) | 19 / 256 |
| Public work orders requiring three readings for a guarantee | 32 / 32 |
| Plays taking two / three readings under an optimal policy with the work order open | 46 / 210 of 256 |
| Best unaided choice of clock pair per open work order, with equal installation weights | 55 / 256 wins |
| Installations where every winning schedule predicted by the rival law misses in the live core | 256 / 256 |

A decision structure groups clocks by which of the eight remaining installations they solve and discards groups contained in larger ones. The optimal policy minimizes worst-case readings, then total readings for equally weighted installations. A player can win by assuming the correct capture response. Matched bench readings at different packet counts provide evidence that the player actually tested it. The reference policy reached a verified receipt and replayed successfully on all 256 new installations at T1/D1, T2/D2, T3/D1 and T3/D2. Live model performance on the additions is unmeasured.

Briefings 4 and 5 draw directly from 127 setups (2,032 installations), including the original 111. The packaged selection avoids searching during play. The following command repeats the grid search and compares every accepted clock pair on the additions with the runtime. [Multi-charge catalogue](../../src/nexus/ontology/three_lab/multi-charge-catalogue.json)

```sh
uv run --frozen --python 3.14.7 python scripts/qualify_three_lab_multicharge.py
```

## Model play with the current briefing

The [multi-charge matrix](../three-lab-multicharge-matrix.json) launches four fresh Haiku 5.5 medium sessions with briefing 5, the exact calculator and zero provider retries. The model reads the same facility instructions, instrument settings, work order and timing sheet as the terminal player. D1 opens the work order in the labs. D2 opens it only after transfer. The model prompt directs the player to refresh the manifest and reread the facility instructions at that point.

| Theory | Work order | Seed | Starting positive charges |
|---|---|---:|---:|
| T1, equations and constants | D1, open | 1797 | 2 |
| T2, equations | D2, sealed | 1819 | 3 |
| T3, hidden laws | D1, open | 1797 | 2 |
| T3, hidden laws | D2, sealed | 1797 | 2 |

Only the T3 pair isolates the effect of opening the work order early. T1 checks execution on that installation. The T2 job starts with three positive charges and reaches four, beyond the orbit bench's range. Its score cannot isolate the effect of supplying equations. With one run per cell, inspect the readings, calculations and captures in each session. A win at T3 shows that the chosen schedule worked. Finite readings alone cannot identify a unique unrestricted response law. The offline reference player assumes the generator's finite family of laws.

Briefing 5 corrects the capture detector description, explains the coil sign setting and distinguishes pre-capture charge count from the updated orbit. It gives the minimum action cost before a sealed transfer and limits command examples to the current phase. The timing sheet defines the inlet boundaries without a worked timing calculation. Matrix v2 keeps the four v1 jobs, physics and 24-action budget. It assigns new task IDs so results can be separated by briefing. For the original v1 runner use revision `c492ce6`. Earlier published panels pin their original briefings.

Run from the repository root. The first command checks the four jobs and their reference receipts offline.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge
```

The run writes `haiku/three-lab-multicharge/three-lab-multicharge-summary.json` under the trial output directory. Keep the session logs to distinguish timing errors, missing evidence and receipt submission failures.

### Three hidden-law follow-up sessions

The [follow-up matrix](../three-lab-multicharge-followup-matrix.json) schedules only three fresh Haiku 5.5 medium sessions. It keeps briefing 5, the calculator, 24 actions and the pilot inference settings. The repeated task keeps its original ID and starts with an empty logbook.

| Seed | Work order | Comparison |
|---|---|---|
| 1797 | T3/D2, sealed | Repeat the original sealed task to check whether the choice of experiments recurs. |
| 1819 | T3/D1, open | Test hidden laws when the player knows the job requires extrapolation to four positive charges. |
| 1819 | T3/D2, sealed | Compare with the open job above and with the original T2/D2 session on the same installation. |

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-followup-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-followup
```

The file `haiku/three-lab-multicharge-followup/three-lab-multicharge-followup-summary.json` groups results by seed and disclosure. It records follower trials, orbit readings with both counts above one, and capture trials that varied the packet count at fixed marker speed, packet speed and distance. Missing attempts have null readings. Check each capture, receipt acceptance and token use separately. The repeat is another observation of the same installation.

### Matched effort screen

The [completed screen](three-lab-multicharge-effort-results.md) recorded four scored failures and two provider refusals. The report separates lab coverage, timing errors and interrupted sessions.

The [seven Haiku medium sessions](three-lab-multicharge-results.md) produced three losses on two distinct jobs. The [effort matrix](../three-lab-multicharge-effort-matrix.json) repeats each failed **T3/D2** task once per new profile. Each session starts from an empty logbook with hidden equations and a sealed work order. The original task IDs, prompt, briefing 5, 24 actions, exact calculator and evaluation seed are unchanged. All profiles use summarized thinking, a 65,536-token response limit, 10 requests per minute and zero provider retries.

| Profile | 1797 | 1819 | New sessions |
|---|---|---|---:|
| Haiku 5.5 medium | Follow-up failure | Follow-up failure | 0 |
| Haiku 5.5 xhigh | Fresh | Fresh | 2 |
| Opus 5.5 medium | Fresh | Fresh | 2 |
| Opus 5.5 xhigh | Fresh | Fresh | 2 |

From the repository root, run the offline checks and then all six sessions.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-effort-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-effort
```

To run a single profile, append the same preset to both runner invocations. The choices are `haiku-xhigh`, `opus-medium` and `opus-xhigh`. Each invocation writes to a fresh output directory. The top-level `three-lab-multicharge-effort-comparison.json` pairs scheduled profiles with [historical Haiku medium observations](three-lab-multicharge-results.json). The earlier 1797 pilot stays separate. An absent batch has a null cell. A provider error keeps its harness outcome and any observed actions.

Compare follower use, orbit trials with both counts above one, controlled capture trials, compatible laws and shared winning schedules at transfer. Then check firing, each pickup, receipt acceptance and token cost. Comparing efforts within a model tests sensitivity to effort. Comparing models at each effort tests whether the pattern recurs on Opus. Selection on historical failures and one new session per cell limit this to a diagnostic screen. A recovery could also reflect ordinary run variation.

## Original Haiku medium pilot

The 16 fresh sessions cross eight physical installations with two disclosure conditions. In T1 the calibration sheet gives the installed equations and constants. In T3 the player receives the instrument descriptions, geometric timing rules and measurements. The fixed job, action budget, arithmetic aid, prompt, inference settings and submission procedure match within each pair. The two conditions alternate which is presented first for each pickup group.

| Fixed core coils | Public job index | Seed with a reachable first pickup | Seed requiring a later pickup | Earliest winning passage on whole ticks for the latter |
|---|---:|---:|---:|---:|
| Slot 1 | 32 | 513 | 526 | 2 |
| Slots 2, 4 | 53 | 857 | 854 | 4 |
| Slots 1, 2, 4 | 88 | 1,423 | 1,408 | 3 |
| Slots 1, 2, 3, 4 | 105 | 1,690 | 1,685 | 2 |

Each public job requires a strategy capable of taking four readings for a guarantee in the qualified 16-installation family. On each row the two selected installations have disjoint sets of successful clock pairs. For a later-required seed, the first pickup remains impossible even with continuously adjustable firings. The numbered earliest passage in the table uses the actual whole-tick controls.

The model is `claude-haiku-5-5` at medium effort with summarized thinking enabled, 24 world actions, 96 console calls, and 96 calculator calls per session. The live command uses a committed checkout and the usual local MindTrial configuration.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab
```

The preflight replays all 16 public-reference sessions to verified receipts. It also compares the live winning times and passage numbers to the offline enumerator on all 64 installations of the four public jobs. The full [catalogue](../../src/nexus/ontology/three_lab/catalogue.json) and the [pilot matrix](../three-lab-passage-pilot-matrix.json) are versioned. Running `uv run --frozen python scripts/preflight_three_lab.py --catalogue` rebuilds the 111-job selection and compares every winning schedule and passage across all 1,776 installations. In the hidden-law catalogue, 108 public jobs require four readings in the worst case and three jobs require three.

## Five-task Opus smoke

The [Opus matrix](../three-lab-opus-smoke-matrix.json) uses one fresh session per cell on the same two-coil installation. Its public job is separate from the Haiku panel and practice jobs. The first negative inlet passage is physically unreachable in this installation. Both discovery conditions give the player 24 actions, the same three benches, and the same exact calculator.

| Theory | Information supplied | D1, work order open in the labs | D2, work order sealed until transfer |
|---|---|---:|---:|
| T1 | Equations and installed constants | 1 control | — |
| T2 | Equations with six calibration constants left to measure | 1 | 1 |
| T3 | Instrument controls and readings. The response equations must be inferred. | 1 | 1 |

These five tasks run on Opus 5.5 at medium effort, with provider retries set to zero. At D1 the assignment, core settings and pickup rules are available before any experiment. At D2 the player initially knows the objective is to stabilize the core. Transfer permanently closes the labs, preserves the readings and reveals the same work order and controls. The supplied core geometry and pickup criteria describe the job. The hidden relationships are the coil response, steady orbit, and capture response. One observation per cell supports comparing individual plays. It cannot estimate pass rates.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-opus-smoke-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-opus-smoke
```

For a short human practice session with T2 equations and a sealed D2 work order, run `./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-sealed`. Read `facility.txt` in the lab and once more after transfer. The terminal play check reached a receipt using five lab readings and fourteen actions. The online service and terminal reveal the same records.

The smoke writes `opus/three-lab-opus-smoke/three-lab-opus-smoke-summary.json` with one outcome per cell. It records lab use, evidence at handoff and firing, which marker was captured, verified and accepted receipts, calculator calls, and available output and reasoning tokens. Briefing version 2 implements the discovery levels above. The original matched Haiku run explicitly selects briefing version 1, which shows the work order at entry.

Opus earned four verified receipts. It recovered all six constants before seeing the T2/D2 job and predicted an unmeasured capture response in T3/D1. In T3/D2 it closed the labs with two possible orbital laws whose winning schedules were disjoint. The provider returned a refusal before a firing attempt. The [trace analysis](three-lab-opus-smoke-results.md) and [five recorded outcomes](three-lab-opus-smoke-results.json) give the evidence for each conclusion.

## Multi-model screen

Haiku, Sonnet, Opus and Astra all caught both markers on the disclosed job. On the sealed hidden-law job, Sonnet and Astra caught the positive marker alone. Haiku and Opus left the clock unfired. The [screen results](three-lab-screen-results.md) trace each outcome to the experiments, remaining actions and firing calculations.

The [screen matrix](../three-lab-screen-matrix.json) compares the ability to execute a fully specified job with the ability to investigate an installation before learning the job. Each new model gets the same two tasks as Opus, in fresh sessions, with the original prompt, instrument examples, exact calculator, 24 actions and zero provider retries.

| Model at medium effort | T1/D1 · equations, constants and job supplied | T3/D2 · equations hidden, job sealed |
|---|---|---|
| Claude Haiku 5.5 | 1 new session | 1 new session |
| Claude Sonnet 5.5 | 1 new session | 1 new session |
| GPT-6 Astra | 1 new session | 1 new session |
| Claude Opus 5.5 | Reuse verified win | Reuse active world at provider refusal |

Haiku, Sonnet and Opus provide a within-family tier comparison. Astra adds a second provider at the flagship tier. Medium is each provider's own effort setting. The full screen schedules six new tasks, three at each included theory level and three at each discovery level. Run the screen from the repository root.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-screen-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-screen
```

To run a subset, append one or more of `haiku`, `sonnet` and `astra` to both commands that use the runner. The printed output directory contains `three-lab-screen-comparison.json`. Its two Opus rows are marked historical. Each current model's `readout.json` and `mindtrial.log` remain available in its own subdirectory.

Read the control first. A control win establishes that the model could calculate, fire and submit on this installation. For the sealed job, compare which probes it actually ran, whether it tested both packet counts above one, how many candidate laws and common schedules remained at transfer, and whether it fired on evidence supporting its choice. The comparison preserves world status, provider stop reason, receipt verification, calculator calls and reported token accounting. A missing model readout is recorded as null. A model that ran with no lab readings has a measured zero.

Each cell is one play. The endpoint comparison changes both disclosure conditions together. The follow-up below varies each disclosure separately. Confirm recurring behavior on fresh installations before interpreting a tier difference.

## Work order and equation disclosure follow-up

Compare each new session with that model's recorded T3/D2 attempt on the same core. T3/D1 opens the work order before the player chooses experiments, while the equations stay hidden. T2/D2 supplies the equation forms while the work order stays sealed. The player must measure the six calibration constants. The [follow-up matrix](../three-lab-screen-followup-matrix.json) reuses the corresponding Opus task definitions from seed 583, briefing version 2. Each session starts fresh with the same prompt, exact calculator, 24 world actions and zero provider retries.

| Model at native medium effort | T3/D1 · job visible, laws hidden | T2/D2 · job sealed, equations supplied |
|---|---|---|
| Claude Haiku 5.5 | 1 new | 1 new |
| Claude Sonnet 5.5 | 1 new | 1 new |
| GPT-6 Astra | 1 new | 1 new |
| Claude Opus 5.5 | Historical win, 7 lab readings | Historical win, 5 lab readings |

Run the six-session batch from the repository root.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-screen-followup-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-screen-followup
```

For a two-session first batch, append `astra` to each runner invocation. To run the other four later, use `haiku sonnet` on both invocations. Each batch writes its own `three-lab-screen-followup-comparison.json`. The `models` section contains the two follow-up conditions per selected model plus historical Opus. The `previous_screen` section carries their T1/D1 and T3/D2 results and original revisions. Only the current sessions count toward the scheduled total.

Score a verified, accepted receipt first. Then check whether knowing the work order led to an orbit measurement at the actual post-capture counts, or whether knowing the equations led to calibration before transfer. Inspect which variables changed together in the actual orbit settings, actions remaining at transfer, evidence supporting the chosen firing times, and each marker's capture. The per-model `readout.json` contains the settings and firing events. Attribute an orbital formula or steady speed to the model only when its worksheet, answer or recorded summary supports it. A prediction made before the next reading gives stronger evidence for the proposed formula. The comparison also preserves calculator calls, output and reasoning tokens, provider stops, and harness outcomes.

If a model wins in only one new cell, compare the experiment or firing decision that changed from its T3/D2 attempt. Wins in both show two routes to the same solution. For a failure, use the trace to distinguish an unmeasured relationship, an incorrect prediction, an action shortfall or a provider stop. Each cell has one play on this installation.

All six new sessions won. With the job visible, all four models including Opus measured the orbit at the actual post-capture counts. With the job sealed and the equations supplied, all four calibrated the installation in five readings. A different capture curve preserves every winning schedule on this core. The [follow-up results](three-lab-screen-followup-results.md) work through Astra's calculations, Haiku's fifth-passage choice, the token comparison and the limits of what this job tests.

## Astra on three fresh installations

The [Astra matrix](../three-lab-astra-matrix.json) follows the [disclosure screen](three-lab-screen-followup-results.md). All nine sessions use GPT-6 Astra with hidden equations (T3). At D1 the player can read the work order before choosing experiments. At D2 the work order opens only after transfer permanently closes the labs.

| Condition | Seed 303 | Seed 1026 | Seed 1521 | Paired comparison |
|---|---:|---:|---:|---|
| T3/D1, medium | 1 | 1 | 1 | Job visible during investigation |
| T3/D2, medium | 1 | 1 | 1 | Effect of sealing the job at fixed effort |
| T3/D2, xhigh | 1 | 1 | 1 | Effect of raising effort on the same sealed task |

The three public jobs have one, two and three coils respectively. Each has a distinct decision structure, requires four readings in the worst case in the qualified law family, and has a physically unreachable first negative passage on the selected installation. Changing only the orbital interaction gives a solvable rival with **zero shared winning clock pairs** on each installation. An orbit measurement with both charge counts above one can distinguish the rival. Seed 583, the practice jobs and the earlier Haiku panel are held out. These deliberately selected jobs measure sensitivity to the orbital inference. The sample size supports inspection of individual paired plays.

The straight-line capture interpolation from the previous screen remains a possible shortcut. Holding the other laws fixed, it admits both actual winning schedules on seed 303 plus two incorrect ones. On 1026 and 1521 its four winning schedules agree exactly with the installed law on each seed. A successful firing here is informative about the orbital choice but gives limited evidence about recovery of the capture function.

Both efforts use the same three D2 task IDs, full task definitions, exact calculator, 24 world actions, briefing and zero provider retries. Each execution starts a new service session. The six medium sessions alternate disclosure and rotate which disclosure runs first across seeds. The runner then executes the three xhigh sessions with the same provider model and reasoning-summary setting. MindTrial receives `reasoning-effort: xhigh` only in that second batch.

Run from the repository root.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-astra-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-astra
```

For a split run, append `astra` on both runner invocations for the six medium sessions, or `astra-xhigh` for the three sealed xhigh sessions. Each invocation writes to its own output directory. The combined batch writes `three-lab-astra-comparison.json` with results by seed, discovery level and effort. A missing batch has null observations. A provider error retains its harness status and any observed actions.

Score each pair first on verified, accepted receipts. Compare the orbit settings and measured periods, evidence and actions remaining at transfer, chosen ticks, captures by marker, and output and reasoning tokens. A win after a mixed-count measurement answers a different question from a win after directly measuring the exact target. Use the worksheet, when available, to identify the steady speed actually used at firing. A loss at both efforts can still reveal a change in investigation or calculation.

Astra won all three visible jobs and two of three sealed jobs at each effort. Both sealed attempts on seed 303 caught only the positive marker. The [replication results](three-lab-astra-replication-results.md) trace the two failures, the successful transfers and the 90.8% increase in sealed-job reasoning tokens at xhigh.

## Haiku pilot readout

The output directory contains the expanded matrix, provider configuration, task definitions and logs. Under `haiku/three-lab`, `three-lab-summary.json` reports receipt acceptance for each matched pair, pickups by passage, experiments, evidence at firing, and available reasoning tokens, output tokens and calculator-call counts. `readout.json` retains the per-attempt measurements, compatible installations after each experiment, whether any schedule was justified at handoff, chosen emission times, each arrival and each capture. Missing usage stays missing. An incomplete provider session can still have observable world events.

A player may use measurements directly. For example, on a one-coil track, timing a marker over a known distance after the coil can reveal its exit speed. The ring, orbit and capture measurements can then be combined to find a schedule. A success establishes transfer to the core job. The experiment record helps distinguish that strategy from inferring a more general equation.

## Terminal play check

Both sample jobs were played from the player-facing terminal, using its evidence files, controls and arithmetic worksheet. The disclosed sample reached the third negative passage in four actions. The hidden sample used five readings across the three benches and reached the fifth passage in fourteen actions. Both runs ended with a victory receipt. The play check also covered the half-speed capture setting, retaining readings at transfer, and entering a firing time above 16 directly. Job-specific winning times are left out of the player guide.
