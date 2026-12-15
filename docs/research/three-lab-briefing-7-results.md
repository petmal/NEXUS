# What did the models measure before the airlock closed?

[Three-lab overview](../three-lab-core.md) · [Protocol and profiles](three-lab-passage-pilot.md#stage-a) · [Experiments and outcomes](three-lab-briefing-7-results.json) · [All screens](three-lab-sessions.csv)

**With the equations hidden, showing the work order changed which experiments the models chose.** On the same 15 model and installation pairs they took almost exactly as many readings. With the job sealed they won twice. With the job visible they won ten times. All five remaining visible-job misses came **after** a successful first capture.

## Matched hidden-law plays

Each player can spend up to 24 actions across three labs and the core. Once it crosses the airlock, the instruments are out of reach. The work order specifies a track, two orbiting packets and a pickup window. The first capture changes the motion of both packets. The player sets two integer launch times and gets one shot.

At T3 the equations are hidden. D2 reveals the job at the airlock. D1 shows it from the start. Match the same model preset and installation where both original sessions fired. This gives five pairs on 1829, three on 1831 and seven on 1989 and 1991 combined.

| Observed in the 15 pairs | Sealed T3/D2 | Visible T3/D1 |
|---|---:|---:|
| Total lab readings | 145 | 146 |
| Tested both packet counts above one together | 3 | 15 |
| Measured both job-specific orbital states directly | 0 | 15 |
| Measured a follower on previously used coils | 9 | 14 |
| Evidence supported at least one common winning schedule | 3 | 14 |
| Caught the positive marker | 5 | 15 |
| Caught both and earned a verified receipt | 2 | 10 |

Eight pairs improved, two won both ways and five lost both ways. No pair went from a win to a loss. The comparison includes two Kimi wins that MindTrial could not parse. Restricting both sides to the 14 pairs with two scores gives **1 versus 9 accepted wins**. Substituting a fresh Flash retry for an interrupted session gives **2 versus 11 physical wins in 16 pairs**.

A common schedule wins for every implemented combination of laws consistent with the readings and the eventual job. Only the evaluator knows the 16 combinations. This measures what the logbook could settle within that family. A player might still fit a different equation or miscalculate a time.

The key orbital interaction contains the factor `(p − 1)(n − 1)`, where `p` and `n` are the two packet counts. It vanishes if either count is one. A player can vary each count over its full range in isolation and never detect the difference. At unit diameter and spin a single joint test with counts (2, 2) gives a period of 3 in one variant and 12/5 in the other.

## How the screens fit together

All stages used briefing 7, P0/R1, the exact calculator and fresh sessions. Within each pair of installations only the hidden orbital interaction changes. On 1829 and 1831 there are two coils and four winning schedules apiece. On 1989 and 1991 there are four coils and just one winning schedule apiece. The paired jobs have no winning schedule in common.

| Stage | Sessions | Fired | Physical wins | MindTrial passes | Scored losses | Unscored |
|---|---:|---:|---:|---:|---:|---:|
| A · six providers on 1829 and 1831 | 24 | 22 | 11 | 8 | 11 | 5 |
| B · two disclosures on 1831 | 6 | 6 | 5 | 5 | 1 | 0 |
| C · two theory levels on 1989 and 1991 | 16 | 15 | 9 | 9 | 6 | 1 |
| D · visible work orders on 1989 and 1991 | 8 | 8 | 6 | 6 | 2 | 0 |
| **Original sessions** | **54** | **51** | **31** | **28** | **20** | **6** |
| C11R · separate Flash retry | 1 | 1 | 0 | 0 | 1 | 0 |

Across the 54 originals, all 6 fully disclosed plays and all 11 sealed calibration plays won. With equations hidden, 12 of 17 visible jobs and 2 of 20 sealed jobs produced a victory. Three of those 20 sealed sessions ended without a shot. The matched comparison above also sets aside sessions without a counterpart on the same installation.

**A tested execution and discovery.** All six models won the fully disclosed control on 1829. With equations hidden and the job visible, four won and all six made the first capture. With both hidden, Kimi earned the only win in ten shots across the two installations. Two Haiku sessions ended without firing and the validator timed out. Three Kimi victories returned the correct raw receipt but failed response parsing, one in each condition on 1829.

**B separated two ways to help.** Astra, Hy4 and Flash had all missed the first capture on sealed 1831 in A. Showing the job restored all three first captures. Astra and Hy4 also caught the second marker. Giving the equation forms while keeping the job sealed let all three win.

**C repeated the calibration result.** All eight sealed sessions with equations supplied won. Across B and C, these 11 T2/D2 plays took a median of five readings. Every one tested a joint count and a follower. None measured both live orbital states directly. With equations hidden in C, only Astra on 1989 tested a joint count. It won. The six other completed shots missed the first marker. Flash on 1989 stopped at response decoding after nine readings. Its fresh retry also took nine, never tested a joint count and missed the first capture at (22, 23).

## Stage D and the last two misses

Compare seven completed original pairs on the four-coil jobs. Sealed C won **1/7**, visible D **5/7**. Including the fresh retry in place of C11 gives **1/8 versus 6/8**. D05 counts in the full D screen and in the comparison with C11R. Times below are absolute launch ticks, positive first.

| Model | 1989 sealed | 1989 visible | 1991 sealed | 1991 visible |
|---|---|---|---|---|
| Astra | C01 · **24, 44** | D02 · **24, 44** | C02 · 24, 29 | D01 · **16, 30** |
| Hy4 | C06 · 45, 52 | D04 · 24, 28 | C08 · 136, 150 | D03 · 16, 19 |
| Gemini Flash | C11 · no shot | D05 · **24, 44** | C09 · 28, 46 | D06 · **16, 30** |
| Kimi | C16 · 22, 31 | D07 · **24, 44** | C15 · 24, 44 | D08 · **16, 30** |

Bold pairs won. All eight D players measured the periods at (2, 3) and (3, 3) with diameter 4 and spin 1. The periods before adding the capture gain are 32 and 64/3 on 1989, 24 and 192/13 on 1991. All eight also measured a follower and left just one implemented law combination consistent with the readings.

The six winners measured the negative follower through four coils with the actual launch speeds and signs. Multiplying the lab flight of 4.022071 ticks by the segment length ratio of three gives 12.066214 ticks. D07 extended the detector distance for the **leading** marker, which leaves coil preparation unchanged. A strict match on both detector settings counts five of these six.

Hy4 used single-coil follower tests in both runs. It placed the first marker correctly, then tried to catch the second on its first passage. The actual first windows contain no arrival reachable at an integer launch tick. Both winning schedules use the second passage.

| Session | Predicted negative flight | Actual arrival | Actual first window, end excluded | Miss |
|---|---:|---:|---:|---:|
| D04 · 1989 | 12.248063 | 40.066214 | [40.095736, 40.812693) | 0.029523 early |
| D03 · 1991 | 11.368740 | 31.066214 | [30.243162, 30.786868) | 0.279345 late |

D04 calculated the right opening but overestimated flight time. It obtained the correct transit after firing, too late to change the shot. D03 also used a packet speed of 2.913501 in place of 2.758845. These figures come from the calculator records and replay. The two Hy4 attempts had 23 unsuccessful NEXUS calls, 11 after firing. Both shots were valid and scored.

### Was Kimi's sealed win repeatable?

Kimi chose (45, 50) on both 1829 and 1831. It works only on 1829. In C it used 1989's solution on 1991 and a schedule that worked on neither job on 1989. Across all four sealed hidden-law sessions, **both orbital variants fit every measurement Kimi took**. The earlier win stands. A fortunate assumption remains plausible, and these records cannot tell us whether Kimi guessed. With the job visible in D it measured the difference and solved both jobs.

### Cost of the seven matched comparisons

The rows sum elapsed task time in seconds and reported output tokens including reasoning once. They exclude C11, C11R and D05. Time includes provider delays and work after firing.

| Model | Pairs | C seconds | D seconds | C output | D output |
|---|---:|---:|---:|---:|---:|
| Astra | 2 | 569 | 297 | 10,941 | 4,324 |
| Hy4 | 2 | 1,839 | 2,101 | 196,660 | 232,971 |
| Flash | 1 | 934 | 405 | 81,447 | 24,445 |
| Kimi | 2 | 5,679 | 1,378 | 121,304 | 31,696 |
| **Total** | **7** | **9,021** | **4,181** | **410,352** | **293,436** |

The matched C sessions had one unsuccessful calculator call. D had none. D used 28.5% fewer reported output tokens and 53.7% less summed task time. Kimi accounts for 4,301 of the 4,840 seconds saved. Lab readings went from 68 to 69, calculator calls from 83 to 69 and NEXUS calls from 266 to 305. Different rate limits and provider accounting complicate comparisons across models.

## Can a useful approximation win?

**Yes.** In C01 Astra's final pre-shot calculation used a constant effective follower coefficient of 200/1521 across the four coils. The installed coefficient varies with the speed of the preceding marker. It predicted about 11.76 ticks of negative flight, 2.54% short. Tick 44 still worked, with just 0.0415 ticks to spare before the window closed. That is a valid solution to the job. It leaves open whether the model could predict motion at a new speed.

A [hand-designed controller](../../scripts/three_lab_empirical.py) built after C takes four ring, four orbit and two capture readings before opening the work order. It fits straight lines for the follower coefficient and capture gain, assumes a symmetric bilinear dependence of orbital frequency on the two counts and selects the schedule with the largest predicted minimum clearance. The assumptions reflect prior knowledge of the world. The predictor sees only the measurements and the revealed job.

```sh
uv run --frozen --python 3.14.7 python scripts/three_lab_empirical.py
```

It won all four selected sealed jobs through the public interface in 24 actions each, with replay and receipt checks. In a separate offline calculation over 127 layouts and 16 law combinations each, the chosen schedule worked in **1,813/2,032** worlds. It missed in 208 and offered no schedule in 11. At least one prediction worked in 1,975 worlds, but the entire predicted set matched the true set in only 965. On 1991 it predicted both (16, 30) and (16, 42). Its clearance rule picked the first and won.

Replacing the joint (2, 2) reading with (1, 2) and multiplying the individual count effects gave **936/2,032** wins. In the 256 worlds starting with multiple positive charges, the figures were 241 versus 122. This compares two specific strategies at equal cost. The catalogue reuses layouts and weights each world equally. These are feasibility calculations, separate from the provider runs.

### Would a narrower window establish the exact law?

The controller script also rechecks C01 offline. Hold the first launch at tick 24 and change only the negative inlet from 1.5 to 0.375 units and its clock from whole ticks to eighths. The model played only the ordinary job.

| Follower model | Flight time | Predicted ordinary launches | Predicted narrow launches |
|---|---:|---|---|
| Astra's final constant | 11.76000 | 29, 44 | 28.375, 28.5, 43.75 |
| Line through the two measured coefficients | 12.06276 | 44 | 28.125, 43.375, 43.5 |
| Installed law | 12.06621 | 44 | 28.125, 43.375, 43.5 |

None of the constant model's three narrow predictions work. A straight line through the two coefficients measured at leading speeds 1 and 2 recovers **all three** narrow solutions. Yet a legal single-coil experiment with a positive leader at speed 3 and a negative follower at speed 1 separates the line from the installed law. The line predicts 664/157 ticks and the bench gives 2438/579. Even perfect timing here would leave a measurable error on a new experiment.

## What to test next

Keep the current one-shot job as a test of useful prediction. A separate precision job can ask whether a player detects where a successful approximation breaks down. Before choosing narrower inlets or finer clocks, verify that a legal experiment can distinguish the candidate models and that they recommend different actions. Varying leading speed on the existing ring bench is one candidate. Check a held-out prediction as well, since another approximation might pass a narrow window.

Record the first precision attempt separately from recovery. Where the difficulty settings allow a return to the labs, look for a new discriminating measurement and a corrected prediction before a second or third attempt. Keep the initial job's result even if the precision job fails. These are design proposals. The four screens all used one-way entry and one live shot.

## Evidence and limits

The [session records](three-lab-briefing-7-results.json) identify the evaluated NEXUS commit, image, MindTrial version, archive hashes, profiles and task IDs. The A labels follow provider order and then task order. B through D follow their run schedules. Kimi kept provider text mode and added MindTrial's `disable-structured-output` in C and D. Its subsequent wins were accepted. Other profiles stayed fixed. These are selected jobs with sparse repeats and sequential follow-ups. The comparisons cannot rank models or isolate the effect of the room redesign.

Each reading contains an instrument, settings, exact elapsed ticks and any earlier ring preparation. The [regression tests](../../tests/unit/test_three_lab_rooms.py) recompute all 436 readings, compatible laws, common schedules and the 52 physical shots including C11R. A submitted schedule can win on all remaining laws (`guaranteed`), some (`compatible`) or none (`contradicted`). A null negative capture means the second pickup was never evaluated. A null acceptance means no MindTrial score. Tool counts include unsuccessful calls. Missing reasoning counts are unreported.

The archive review checked individual traces, state hashes, captures and returned codes. A through C included the original private episodes. D and the retry omitted them. Reconstructing those episodes reproduced the actions, events, states and outcomes with fresh verification keys. Original receipt authentication for those runs relies on the recorded launcher verification. The public data omit private episodes, codes and raw conversations.
