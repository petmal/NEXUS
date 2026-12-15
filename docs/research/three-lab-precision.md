# How far does a working model travel?

[Play without spoilers](../play-guide.md#precision-trials) · [Pilot results](three-lab-precision-results.md) · [Ordinary results](three-lab-briefing-7-results.md) · [Frozen pilot](../three-lab-precision-matrix.json) · [Independent check](../../scripts/qualify_three_lab_precision.py)

A player who gets both markers into the ordinary inlets has solved that job. A simple approximation can be a good scientific model within its operating range. Briefing 8 asks three further questions. Does the prediction survive a narrower opening? After a miss, does the player use the lab and recover? Can the player apply what they learned to another core?

## Experiment plan

Use the existing benches and keep the installed laws fixed. The launch clock controls two independent sources. Reset the coils, packets, positions and simulation time for each shot. Leave the logbook, instrument settings and action count intact. The entrance clears a prepared ring track. Operating the clock clears its settings.

| Trial | What changes | What to record |
|---|---|---|
| Ordinary | Original whole ticks, both inlets 3/2, one shot | Both captures. The ordinary score is permanent. |
| Precision | Same job, negative inlet 3/8, negative clock in eighths | First attempt and subsequent recovery separately |
| Transfer | A new track revealed only after precision success, same laws and precision settings | One attempt with the lab locked |
| Optional reference test | Three previously inaccessible settings, disclosed together after physical trials | Exact predictions for each bench, scored independently |

The ordinary player must enter by action 21 and fire by action 23. This preserves the original maximum of 20 actions in the lab and the move, configuration and shot. The linked game reserves one final `finish` for all trials. An ordinary miss closes the trials. The precision stage ends at the first success or when its shots run out. A precision failure skips transfer. If enabled, the reference test follows the last precision or transfer attempt, including a miss. Recording three predictions is required in that mode. Their accuracy never changes a capture or the receipt decision.

For every shot the player sees the exact arrival ticks and both capture flags. If positive misses, negative capture is null because that inlet never armed. Negative passage numbers start at one. The console gives no signed timing error, next opening, fitted law or recommended setting. These rules also apply to the locked-lab control. Arrival feedback alone may help a player revise a schedule.

## Configuration

Use `three-lab-passage-v1`, axis version 2, P0 and R1. T1 discloses the calibrated equations, T2 gives their forms, T3 leaves them hidden. D1 reveals the first job immediately. D2 opens it on the first move to the core. The second job always stays hidden until earned. Briefings 1–7 keep their original controls. Pass `--ontology-options '{"briefing_version":8}'` to opt in.

| Field under `extension` | Default | Choices |
|---|---|---|
| `start` | `ordinary` | `precision` skips the first trial and opens the same initial lab |
| `divisions` | 8 | 8 or 16. The integer sub-tick must be smaller than the divisor. |
| `negative_width` | `"3/8"` | `"3/2"` keeps the wide inlet with the fine clock |
| `attempts` | 2 | 1–3 total precision shots |
| `readings` | 3 | 0–3 extra bench operations across all returns, including diversions |
| `access` | `always` | `always`, `before_first`, `after_miss`, `never`. The door requires a remaining shot and reading. |
| `transfer` | true | Enable the second job |
| `forecast` | false | Enable the final reference test |

The budget is 24 plus two actions per precision shot, two per extra reading, two per possible visit (one allowance per shot), and two each for enabled transfer and forecast. These are shared actions. Extra trips or revisions spend them. The initial entry deadline applies to both starting modes. The shot deadline applies only to ordinary stabilization. The default costs 40 actions at most. Selecting `access: "never"` leaves the allowance unchanged.

## Pilot and controls

Run the first command from the repository root. It checks the matrix, disclosure, reference policy, receipts and replay without a provider. The second starts paid MindTrial sessions using the [launcher prerequisites](../evaluation-guide.md#use-mindtrial). The named models reuse the Stage A profiles.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-precision-preflight
./examples/mindtrial/artifact-transfer-run.sh --three-lab-precision astra flash kimi hy4
```

| Installation | T/D | Arm | Purpose |
|---|---|---|---|
| 1909 | 3/1 | return | Two precision shots with optional experiments |
| 1909 | 3/1 | retry | Same time, feedback and attempts with the lab locked |
| 1909 | 3/1 | wide | Same fine clock and returns with the ordinary inlet width |
| 1909 | 3/1 | standalone | Start at precision to include players who might miss ordinary |
| 1989 | 2/2 | equations | Calibrate supplied forms before a sealed order, then predict reference times |
| 1989 | 3/2 | sealed | Same sequence with the equations hidden |

The ordinary player inputs for return, retry and wide are identical. All arms use fresh sessions. Compare first-shot rates before looking at recovery. Show denominators for ordinary attempts, precision entrants, first misses, retries, transfer entrants and submitted forecasts. Compare recovery between assigned access conditions. Players who choose to revisit the lab may differ from those who stay. The standalone start also changes what players know when choosing their first measurements.

The [live pilot](three-lab-precision-results.md) covers six assignments per model, with 1989 already used in development. All seven players who qualified for a narrow trial through ordinary stabilization passed on their first attempt. The only two first misses came from standalone starts. Both had exhausted their extra readings. Replicate on fresh installations before estimating population rates. The mechanical checks below describe the game separately.

## What the checks establish

The [interval solver](../../src/nexus/ontology/three_lab/precision.py) works in exact fractions. At the minimum delay of one tick the positive marker reaches every occupied coil first or wins a tie on all eligible layouts. At each successive coil, postponing the negative launch preserves the crossing order and both exit speeds. Induction gives the same two flight durations at every allowed delay. The solver rejects tracks where this premise fails.

Let the positive arrival be `t`, the initial period `P`, circumference `C` and the speed after capture `u`. The opening offset is `x = (t − P) C / P`. A positive hit requires `0 ≤ x < 3/2`. If the negative flight duration is `f`, the negative launch window for passage `k + 1` starts at

```text
t − f + (C/2 − x + k C) / u
```

It ends exactly `width / u` ticks later. Multiply both endpoints by the clock divisor and take ceilings. Include the lower integer and exclude the upper. Intersect with the closed delay range of 1 through 32 ticks. This also handles exact edge hits without floating-point rounding.

The independent calculation derives the speeds directly from the installed constants, walks all five segments and checks the order at each coil. It enumerates every possible whole positive start and all 497 sixteenth-tick delays, using integer remainders around the orbit. It compares the **complete winning sets** to the solver, including the original whole-tick game, and replays boundary witnesses through the event simulation.

| Negative grid | Inlet length | Solvable installations out of 2,032 | Winning schedules |
|---|---:|---:|---:|
| Eighths | 3/8 | 2,030 | 18,876 |
| Sixteenths | 3/8 | 2,032 | 37,473 |
| Eighths | 3/2 | 2,032 | 75,223 |
| Sixteenths | 3/2 | 2,032 | 150,127 |

Seeds 422 and 1442 modulo 2,032 have no narrow eighth-tick solution. Generation rejects them explicitly. Use sixteenths throughout a comparison covering the full catalogue. For each of 127 layouts the transfer rule changes the occupied slots and selects a playable track using only the layout. The sets of successful positive launch times are disjoint across **all** installed laws, even on the widest, finest grid. Replaying the original schedule cannot pass.

### When can a player simply repeat the first schedule?

Of 2,030 playable narrow eighth-tick installations, **1,473** have at least one ordinary winner that still works unchanged. On 52, every ordinary winner survives. Across these 2,030 installations, 2,462 of 9,831 ordinary winning schedules also pass precision. These counts describe available schedules. A player's selection rule determines the chance of repeating a winner.

Use the diagnostic cases below to study model revision. They include both pilot installations. On each, a player must change the launch schedule. For a broader sample, report reuse alongside precision success.

### A working approximation that needs revision

A line through the capture gains measured at speeds 1 and 3 predicts `(v + 3)/8` on the saturating installations. Twelve cases have identical ordinary winning sets under this line and the installed gain, disjoint nonempty precision winning sets, and no reusable ordinary winner. The enumeration lists their seeds.

On 1909 a [test controller](../../tests/unit/test_three_lab_precision.py) uses only the visible job and nine bench readings. The line wins at 22 and 46 ticks. It predicts four precision schedules, all misses. After a miss the controller returns to the capture bench. At speed 2, initial packet speed 1 and distance 1, the observed time is 3/5 tick. The old line predicted 8/13. A line through speeds 2 and 3 yields a winning pair at 22 and 33⅞ ticks. Its gain is still about 0.81% low. This is a reproducible empirical win. The test isolates recovery by disabling transfer.

### How much can be inferred?

The remote stand measures a follower after a speed-4 leader, a turn with four positive and two negative charges, and capture at speed 3/2. Local controls exclude each of these settings. The 16 implemented law combinations give 16 distinct triples. A four-reading reference policy can distinguish them using only legal settings. A player can also fit an empirical curve that happens to predict these times. Even a perfect triple establishes agreement at those points and uniqueness within this finite family. Other functions could agree on every observed point.

The [reference policy](../../src/nexus/ontology/three_lab/qualification.py) knows the finite candidate family. It supplies an action upper bound. T3 players receive no such list. Treat a narrow hit, a transfer and correct reference predictions as separate observations. A future explicit equation task could test the reported form in a separate session without priming this experiment.

## Reproduction and scoring

```bash
uv run --frozen --all-extras python scripts/qualify_three_lab_precision.py
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_precision.py
```

Add `--sessions` to the first command to play all 2,032 installations under T3/D2. This mechanical test uses eighths wherever playable and sixteenths for the two exceptions. The reference player completed every job in 18 actions with first-try precision success, three correct reference times, a verified receipt and identical replay.

Use `readout.json` for the complete verified attempts and `three-lab-precision-summary.json` for the short per-model table. Each service attempt retains its own result. The harness verdict, provider error and accepted receipt are separate. A null trial value means there was no corresponding attempt. Recovery is null unless a retry occurred. An empty session list means there was no service trace.

The private audit records each shot, lab visit, new instrument setting (including ring preparation), and schedule change on retry. Before each shot it counts compatible installed laws and how many would accept the settings. It then incorporates the observed arrivals and captures. A setting can succeed with partial evidence. This never reduces physical credit. The game metrics count distinct combinations of winning schedule sets across required jobs. The forecast is graded separately per instrument using exact rational equality.
