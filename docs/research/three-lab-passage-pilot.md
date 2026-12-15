# Three labs and a live core firing

[Executive summary](../three-lab-core.md) · [Terminal play without a model harness](../play-guide.md#three-labs-and-a-live-core) · [Stages A–D](three-lab-briefing-7-results.md) · [Results across screens](three-lab-sessions.csv)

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

Start with `evidence facility.txt`. The two packets orbit the same center in the same direction, half a turn apart. At tick zero the front of the positive inlet is at the track end. It returns there one full turn later. The job card gives the full source-to-inlet distance (`track_length`), launch speeds, diameter, spin and initial packet counts. The timing sheet defines the starting conditions and the edges of each opening.

In the laboratory, use `help ring-lab`, `help orbit-lab` or `help capture-lab`. Use `calc` for exact arithmetic. After entering the core, use `help firing-clock`.

## Briefing 7

New episodes and the four terminal samples use this edition. The earlier matrices continue to select their recorded editions.

**The lab and core are separate rooms.** One action, `move core`, takes the player through a one-way airlock. All three benches stay in the lab. The firing clock is in the core. The player always carries the logbook. Entering keeps every reading and ends any prepared ring experiment. There is no extra action to pick up equipment or confirm the move. The 24 actions still include entry, configuration, firing and `finish`.

In D1 the player can read the work order and timing rules in either room. In D2 they become available only inside the core. Read the manifest and `facility.txt` again after moving. The timing sheet now explains which edge reaches the track end first and exactly when the opening closes.

### Offline comparison

[Reproduce the comparison](../../scripts/qualify_three_lab_rooms.py) · [Counts and schedule digest](three-lab-rooms-qualification.json)

```sh
uv run --frozen --python 3.14.7 python scripts/qualify_three_lab_rooms.py --workers 4
```

Briefings 6 and 7 use the same 127 layouts and 16 combinations of laws. All 9,835 winning schedules counted across the 2,032 installations agree with the separate pickup calculation. Of these, 1,642 catch the first negative passage and 8,193 catch a later one. These are counts of accepted launch pairs across installations. They do not measure how many installations require a late pickup.

Across the six theory and discovery combinations we compared 12,192 pairs of reference plays. Both versions gave the same experimental readings, compatible installations at handoff, firing decisions, capture results and action counts. All 24,384 reference runs produced a verified receipt and replayed successfully. Each receipt was checked against its own episode.

| Theory | D1, open work order | D2, sealed work order |
|---|---|---|
| T1 | 4 actions on all jobs | 4 actions on all jobs |
| T2 | 14 on all jobs | 14 on all jobs |
| T3 | 10 on 414 jobs and 12 on 1,618 | 12 on all jobs |

These are costs of a reference policy that knows the finite family of laws. It calibrates the supplied equations at T2. At T3 it can stop as soon as the remaining possibilities agree on a winning choice. A player exploring unknown functions may use different experiments. The comparison tests the change to navigation and disclosure. It gives no estimate of model success.

### Optional model check

The [room matrix](../three-lab-rooms-matrix.json) uses the original four multi-charge pilot cells with new task IDs and Haiku 5.5 medium. Each row starts a fresh session. The calculator, action budget and physical installations are unchanged. The tool accepts `move` with `target` set to `core` and the current manifest lists the available devices.

| Installation | Theory | Discovery | Purpose |
|---|---|---|---|
| 1797 | T1 | D1 | Check entry and live controls with the full theory |
| 1819 | T2 | D2 | Check calibration before entry |
| 1797 | T3 | D1 | Explore with the work order visible |
| 1797 | T3 | D2 | Explore before seeing the same work order |

The first command qualifies all four episodes offline. The second command starts a paid run with a configured MindTrial checkout.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-rooms-preflight
```

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-rooms-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-rooms
```

Review `three-lab-rooms-summary.json` for experiments by bench, evidence at entry and firing, both pickups and receipt acceptance. Use the action and evidence logs to distinguish invalid requests, entering early and missing a newly available record. The four sessions check the interface. An estimate of the effect on model behaviour would require repeated, matched runs.

### Stage A

The [Stage A matrix](../three-lab-stage-a-matrix.json) asks whether a model tests the interaction between the two packet counts before it knows the job. Six providers each receive the same four tasks in fresh sessions. Keep the briefing 7 instructions, P0/R1, 24 actions and exact calculator fixed. MindTrial allows 192 turns and up to 96 calls each to NEXUS and the calculator.

| Installation | Theory | Work order | Question | Reference actions |
|---|---|---|---|---:|
| 1829 | T1, equations and constants | D1, visible | Can it execute a fully specified job? | 4 |
| 1829 | T3, hidden laws | D1, visible | Can it design experiments for a known job? | 12 |
| 1829 | T3, hidden laws | D2, sealed | What does it investigate before entry? | 12 |
| 1831 | T3, hidden laws | D2, sealed | Does its firing decision change when the orbit law changes? | 12 |

The reference counts show one verified route per task. A player may find a shorter route. The sealed jobs have the same work order, starting information and apparatus. Only the hidden orbit interaction changes. The orbit bench can reproduce both sets of charge counts, before and after positive capture, at the core diameter and spin. Each installation accepts four schedules, two on the first negative passage and two on the second. Preflight checks that none also wins under any of the other 15 law combinations on this layout. An isolated success can still be a guess.

#### Provider settings

The profiles follow the selected runs in MindTrial's March 2026 task set, results revision 45. Selection favours recent runs with few execution errors and working tools. The matrix records the exact model aliases, rate limits, token limits and per-run retry settings. Astra and Gemini additionally request automatic reasoning summaries for diagnostics. Keep the two response controls distinct for Kimi and Hy4.

| Preset | Provider and model | Effort | Response and tool settings | Requests/min | Retries |
|---|---|---|---|---:|---:|
| `haiku` | Anthropic Claude Haiku 5.5 | Medium | Streaming, summarized thinking, 5-minute cache | 10 | 0 |
| `astra` | OpenAI GPT-6 Astra | Medium | Structured response | 20 | 3 |
| `flash` | Google Gemini 3.8 Flash | High | Structured response with tools | 3 | 0 |
| `kimi` | Moonshot AI Kimi K3.1 Pro | Max | Streaming, provider `response-format: text`, MindTrial structured output enabled | 3 | 5 |
| `hy4` | Tencent Hy4 via OpenRouter | High | Text-only tasks, MindTrial structured output disabled | 10 | 2 |
| `deepseek` | DeepSeek V4.1 Flash via its native API | Max | Default structured response | 15 | 0 |

Retries cover transient requests and start with a 30-second delay. They do not add scheduled sessions. The full run uses `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`, `MOONSHOT_API_KEY`, `OPENROUTER_API_KEY` and `DEEPSEEK_API_KEY`. The first command checks the panel offline. The last command incurs provider charges.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-stage-a-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-stage-a
```

To run a subset, append the same space-separated presets to both flags. For example, `kimi hy4` schedules eight sessions. Each invocation creates a new output directory.

#### Reading the results

Start with `three-lab-stage-a-comparison.json` in the trial directory. For each preset, inspect `<preset>/three-lab-stage-a/readout.json` for individual attempts, tool use and provider errors.

- Compare T1/D1 with T3/D1 to separate execution trouble from hidden-law discovery. Compare the two versions of 1829 at T3 to see whether the work order changes experiment choice.
- At handoff, `guaranteed_schedule_available` asks whether one schedule would win under every law combination still compatible with the evidence. The 16 combinations are known to the evaluator. A reading counted in `readings_without_catalogue_reduction` may still help a player infer an unknown function.
- Inspect the firing ticks, captures and accepted receipts separately. `both_sealed_receipts_accepted` is null unless both sealed sessions have scored outcomes. Keep provider errors and skipped tasks separate from losses.

Use this small screen to select follow-ups. One session per cell cannot establish a model ranking or isolate the effect of reasoning effort.

### Follow-up sessions

The [briefing 7 report](three-lab-briefing-7-results.md) covers the 24 Stage A sessions above and 30 original follow-ups. The Stage A command reproduces the initial recipe, including the Kimi response settings that led to three receipt parsing errors. Use the [recorded profiles and results](three-lab-briefing-7-results.json) to distinguish the later settings.

| Stage | Presets | Installations | Conditions | Sessions |
|---|---|---|---|---:|
| B | Astra, Hy4, Flash | 1831 | T3/D1 and T2/D2 | 6 |
| C | Astra, Hy4, Flash, Kimi | 1989, 1991 | T3/D2 and T2/D2 | 16 |
| D | Same four | 1989, 1991 | T3/D1 | 8 |

Separate launchers ran B through D at the same NEXUS revision with the same budget and tools. C and D kept Kimi's provider text format and disabled structured output at the MindTrial run level. The D archive also contains a fresh repeat of C11 with the original Flash settings. Keep that retry separate when comparing the original sessions.

## Briefing 6

The recorded retest and disclosure screen use briefing 6. In this edition the player uses `operate transfer logbook` in a single room. Both editions leave the choice of experiments to the player.

- The logbook starts with an empty list of readings. Each entry gives the instrument, settings and elapsed ticks, or a null time for a diversion. Only a follower reading includes the settings of the fresh marker that prepared the coils. The readings survive transfer.
- The work order appears in `job.json`. The packets start in steady motion and the coils are fresh. The initial period follows from the installed orbit law and the initial conditions. The card no longer supplies this measurement.
- Firing reports the arrival times and capture results. Only then does `run.json` appear for later reference. Finish while carrying the logbook.

See the [review of experiment choice](three-lab-multicharge-effort-results.md#what-could-have-steered-lab-choice) for the observations that motivated these changes.

## Multi-charge jobs and capture-bench qualification

From briefing 4 onward, `configure capture-lab numerator denominator packet_speed distance packet_count` stores the bench settings. The first two give the marker speed as a fraction. The last value sets the number of charges in the packet before capture (1 through 3). The logbook records all five with the elapsed time. In the live core, neither packet has captured a marker at tick zero, every coil starts fresh, and the packets start in a steady orbit. Capture preserves the orbit diameter. The timing sheet specifies the pickup boundaries and how the core changes speed. The player derives the passage times.

The offline search tried 720 track and orbit setups for each of two starting positive counts. It compared legal whole-tick schedules under the installed law and a rival law that divides the capture speed increment by the **pre-capture** positive count. Both laws use the same initial period, coil response, travel times and steady speed for the updated orbit. To qualify, both laws must admit a solution and their winning schedules must be disjoint on **all 16 installations**. The original selection used both work orders **with a measured period**. Each had to require three readings in the worst case. No single blind guess could solve more than two of its eight compatible installations. Briefing 6 keeps that selection fixed.

| Positive charges at the start | Setups checked | Passed the disjoint-schedule test | Passed all criteria |
|---|---:|---:|---:|
| 2 | 720 | 65 | 14 |
| 3 | 720 | 9 | 2 |

The 16 selected setups give **256 installations**. Both initial counts exceed one. In the implemented family, changing the orbit constant changes the initial period. For example, job 1819 has diameter 3, spin 1 and three charges per packet. Its period can be 12 or 108/13 ticks. Providing one value reveals which orbit response applies. On the original 111 setups one packet starts with a single charge, so the initial period is identical under both responses.

With the work order open, the player can still reproduce any starting orbit on the bench. The orbit lab accepts up to three positive charges. Starting the core with two brings the positive packet to three at capture, a count the player can test in the orbit lab. Starting with three brings it to four, so those two setups also require applying the orbit response beyond the bench's count range. A performance difference between the two groups could reflect either demand.

### Effect of the initial period

These exact counts use the **open work order** and the 16 implemented law combinations per setup. A blind choice uses only the card. For each card the policy minimizes worst-case readings, then total readings with equal weight per installation.

| Metric on the same 256 installations | Briefings 4–5, period given | Briefing 6, period withheld |
|---|---:|---:|
| Distinct cards | 32 | 16 |
| Compatible installations per card | 8 | 16 |
| Distinct decision structures / installations (S/W) | 19 / 256 | 15 / 256 |
| Worst-case readings for a guarantee | 3 on all 32 cards | 4 on all 16 cards |
| Plays using 2 / 3 / 4 readings under the optimal policy | 46 / 210 / 0 | 0 / 46 / 210 |
| Wins with the best blind clock pair per card | 55 / 256 (21.5%) | 31 / 256 (12.1%) |
| Installations where every winning schedule under the count-scaled capture law misses | 256 / 256 | 256 / 256 |

A decision structure groups clock pairs by the installations they solve and discards groups contained in larger ones. Withholding the period merges pairs of cards. This reduces the number of distinct structures while increasing the evidence needed. In all 128 pairs of installations differing only in their orbit response, the sets of winning schedules are disjoint. A guarantee therefore requires distinguishing those responses. A guess can still win.

Four readings suffice in the worst case for a player who knows the finite family. A T3 player has no list of candidate laws and may need more observations to learn a useful formula. In D2 the original 111 setups already brought the worst case to four before the job opened. The table isolates the effect on the 16 additions.

Offline reference play verified victory and replay on all 2,032 installations at each combination of T1–T3 and D1–D2 under briefing 6 (12,192 cases). The reference policy uses at most 4 actions at T1, 14 at T2 and 12 at T3. These are upper bounds. T2 explicitly calibrates the symbolic constants. The [initial multi-charge pilot](three-lab-multicharge-results.md) used briefing 5. The [retest](three-lab-multicharge-retest-results.md) and [disclosure screen](three-lab-multicharge-disclosure-results.md) used briefing 6.

Briefings 4–7 draw directly from 127 setups (2,032 installations), including the original 111. The following command repeats the grid search and compares every accepted clock pair on the additions with the runtime. [Multi-charge catalogue](../../src/nexus/ontology/three_lab/multi-charge-catalogue.json)

```sh
uv run --frozen --python 3.14.7 python scripts/qualify_three_lab_multicharge.py
```

## Briefing 6 disclosure screen

The [completed comparison](three-lab-multicharge-disclosure-results.md) records three wins in four sealed calibration plays and two in four visible hidden-law plays. All eight sets of readings identified the installed law combination within the catalogue. The four earlier sealed hidden-law controls left multiple combinations with no shared winning schedule.

This [eight-session matrix](../three-lab-multicharge-disclosure-matrix.json) compares each new condition to the same model's [recorded T3/D2 results](three-lab-multicharge-retest-results.md) on jobs 1797 and 1819. Each comparison changes one disclosure. Both models run at medium effort with the same 24 actions, prompt, exact calculator and zero provider retries. Every new attempt starts a fresh session. The work order omits the starting period throughout.

| Order | Batch | Equations | Work order | Jobs |
|---:|---|---|---|---|
| 1 | `haiku-t2-d2` | Supplied, constants unknown | Sealed | 1797, 1819 |
| 2 | `opus-t2-d2` | Supplied, constants unknown | Sealed | 1797, 1819 |
| 3 | `haiku-t3-d1` | Hidden | Visible from the start | 1797, 1819 |
| 4 | `opus-t3-d1` | Hidden | Visible from the start | 1797, 1819 |

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-disclosure-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-disclosure
```

To run a subset, append the same batch names to both commands. Preflight verifies the historical controls, disclosure timing, reference victories and recovery of the six T2 constants from five lab readings. It makes no provider calls. Each live invocation writes a new directory. Retain the whole directory privately for replay.

The top-level `three-lab-multicharge-disclosure-comparison.json` groups new observations under `jobs` by seed and batch. A scheduled batch without a readout stays null. The four recorded medium controls appear separately under `sealed_t3_jobs`. The runner never resubmits them. Count provider errors, unfinished games, incorrect firings, verified receipts and accepted answers separately.

- **T2/D2 versus T3/D2** tests whether giving the equations changes calibration and prediction while the assignment stays sealed. Check the recovered constants, evidence at transfer and arrival calculations.
- **T3/D1 versus T3/D2** tests whether seeing the task changes which experiments the model designs. Compare follower conditions, orbit trials varying both counts and capture measurements. On 1797 both relevant orbital counts are measurable. On 1819 the positive count rises to four, [beyond the orbit bench](three-lab-multicharge-retest-results.md#extrapolation-on-job-1819).

Use the historical controls for both comparisons. Comparing the new conditions directly changes two factors. With one session per cell on two previously failed jobs, interpret differences as case studies.

## Sealed briefing 6 retest

The [recorded results](three-lab-multicharge-retest-results.md) cover all eight sessions, including two provider refusals. The following instructions reproduce the earlier panel.

The [retest matrix](../three-lab-multicharge-retest-matrix.json) asks whether the two models still choose different experiments when the logbook shows only measurements. Each profile plays both jobs once, in fresh sessions. T3 supplies no equations. D2 keeps the assignment and the work order sealed until transfer.

| Profile | 1797, two initial positive charges | 1819, three initial positive charges |
|---|---|---|
| Haiku 5.5 medium | Fresh | Fresh |
| Haiku 5.5 xhigh | Fresh | Fresh |
| Opus 5.5 medium | Fresh | Fresh |
| Opus 5.5 xhigh | Fresh | Fresh |

The eight sessions use the same installations, 24 actions, exact calculator, task prompt and inference settings as the recorded screen. The three sealed evidence files are unchanged. The new task IDs distinguish briefing 6. The tool omits unavailable verbs and the manifest limits each action to the machines available in the current phase. After transfer the work order omits the period and explains that the laws extend beyond the lab controls.

```sh
./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-retest-preflight && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --three-lab-multicharge-retest
```

To run a subset, append the same profile names to both commands. Choose from `haiku-medium`, `haiku-xhigh`, `opus-medium` and `opus-xhigh`. The preflight validates the historical pairings and the two reference victories without calling a provider.

The top-level `three-lab-multicharge-retest-comparison.json` separates new `jobs` from `briefing_5_jobs` by seed and profile. The historical Haiku medium comparator comes from the [follow-up](three-lab-multicharge-results.md). The other three come from the [effort screen](three-lab-multicharge-effort-results.md), including two Opus refusals after transfer. Missing batches have null cells. Keep provider errors separate from scored failures.

1. **Before transfer**, compare readings by lab, follower use, orbit trials with both counts above one, controlled changes of packet count on the capture bench and `laws_before_reveal`. The last measure counts the implemented law combinations consistent with the readings. Briefing 5 had 127 possible setups per law before transfer. Briefing 6 reveals only the setup, so the law count stays constant across transfer.
2. **After transfer**, check for a schedule common to every remaining law, then compare firing, both captures, receipt acceptance, output and reasoning tokens. No player sees the candidate laws or the diagnostic counts.

These two jobs were selected after Haiku medium missed them. One session per cell can show whether a behavior recurs. It cannot establish a population pass rate or isolate the effect of the logbook from the revised controls. Wins also depend on solving the harder work order.

## Recorded model play with briefing 5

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
