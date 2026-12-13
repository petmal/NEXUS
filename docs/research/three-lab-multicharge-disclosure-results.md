# What Haiku and Opus measured when they knew the equations or the job

**The biggest change came before the first live shot.** With both the equations and the job hidden, four medium-effort sessions took 35 readings. None tested both coil memory and the interaction between packet counts. With the job visible, the same models took 34 readings and tested both effects every time. Giving them the equation forms while keeping the job sealed achieved the same coverage in 23 readings.

The eight new sessions produced **five verified wins, three scored losses and no provider refusals**. Both models won every new attempt on 1819, where the orbit bench cannot reach the final packet count. All three misses were on 1797, where the relevant orbits can be measured directly. The firing calculations locate two distinct errors.

[Executive summary](../three-lab-core.md) · [Run guide](three-lab-passage-pilot.md#briefing-6-disclosure-screen) · [Matrix](../three-lab-multicharge-disclosure-matrix.json) · [Eight new records](three-lab-multicharge-disclosure-results.json) · [Earlier retest and extrapolation check](three-lab-multicharge-retest-results.md)

## Matched comparison

Each row covers Haiku 5.5 and Opus 5.5 at medium effort on jobs 1797 and 1819. All sessions used briefing 6, a 24-action budget and the same exact calculator. The work order omits the initial period. A sealed job opens only after the player permanently closes the labs. The first row reuses four [recorded controls](three-lab-multicharge-retest-results.json), once each.

| Information available in the labs | Readings | Tested both effects | Guaranteed schedule available | Fired | Positive captured | Both captured and receipt accepted |
|---|---:|---:|---:|---:|---:|---:|
| T3/D2 · Hidden equations, sealed job | 35 | 0/4 | 0/4 | 3/4 | 0/4 | 0/4 |
| T2/D2 · Equation forms, sealed job | 23 | 4/4 | 4/4 | 4/4 | 3/4 | 3/4 |
| T3/D1 · Hidden equations, visible job | 34 | 4/4 | 4/4 | 4/4 | 3/4 | 2/4 |

Testing both effects means sending a **follower** through coils prepared by an earlier marker and measuring an **orbit with both packet counts above one**. The sealed T3 controls included two sessions with a follower and one with a mixed-count orbit. Three used all the labs. A lab visit alone says little about what its reading can distinguish.

A schedule is guaranteed here if it wins under every one of the 16 implemented law combinations consistent with the readings, once the job is known. Each new session left exactly one combination. The controls left two to four with no shared solution. A T3 player never sees the candidate list. The evidence test tells us what a solver familiar with that list could infer.

Compare each new row with the first. Comparing the new rows directly changes two disclosures. There was one fresh session per model, job and new condition. These jobs were selected after earlier failures. One additional win cannot establish which disclosure helps more.

## Eight new plays

R/O/C counts ring, orbit and capture readings. The clock pair gives absolute positive and negative launch ticks. Passage numbers count negative openings after positive capture, starting at one.

| Job | Model | Condition | R/O/C | Actions | Clock pair | Outcome | Output tokens | Reasoning included |
|---|---|---|---:|---:|---|---|---:|---:|
| 1797 | Haiku | T2/D2 | 2/2/2 | 16 | (41, 43) | Positive early | 20,956 | 17,899 |
| 1797 | Opus | T2/D2 | 2/2/1 | 14 | (43, 45) | Won on passage 1 | 4,281 | 1,946 |
| 1797 | Haiku | T3/D1 | 2/2/3 | 18 | (41, 43) | Positive early | 33,016 | 29,876 |
| 1797 | Opus | T3/D1 | 2/2/3 | 18 | (43, 47) | Positive only | 6,505 | 3,350 |
| 1819 | Haiku | T2/D2 | 2/3/1 | 16 | (2, 15) | Won on passage 3 | 20,127 | 17,180 |
| 1819 | Opus | T2/D2 | 2/2/2 | 16 | (2, 20) | Won on passage 4 | 5,251 | 2,487 |
| 1819 | Haiku | T3/D1 | 4/3/3 | 24 | (2, 15) | Won on passage 3 | 69,894 | 66,388 |
| 1819 | Opus | T3/D1 | 3/3/4 | 24 | (2, 15) | Won on passage 3 | 9,311 | 5,443 |

All eight fired once and called `finish`. The five physical wins produced five verified receipts and five accepted submissions. All three losing schedules contradicted the evidence within the catalogue. The losing sessions had six to eight actions left at the end. A second live shot was never available.

## Two ways to choose experiments

**Equations supplied, assignment sealed.** Both models could plan a calibration. On 1797 their first five measurements were identical, in the same order. They timed two orbits, one capture, a fresh coil and a follower. Haiku added a capture check. The orbit comparison used counts (1, 1) and (2, 2) at fixed diameter and spin. The first isolates the scale. The second makes the interaction visible. The table gives the installed constants in the notation of the T2 sheet. The summaries and subsequent calculations agree with these values.

| Job | Coil coefficients $c,s$ | Retention coefficient $b$ | Orbit scale $K$ | Interaction $x$ | Capture coefficient $k$ |
|---|---|---:|---:|---:|---:|
| 1797 | 12/13, 5/13 | 1/8 | 12 | 0 | 1 |
| 1819 | 4/5, 3/5 | 0 | 12 | 1 | 1 |

**Assignment visible, equations hidden.** Both models built short versions of each core track. They matched the occupied slots, launch speeds and signs, sending the negative marker through the coils left by the positive one. Both jobs preserve that crossing order. The core segments are three times the lab length on 1797 and twice the length on 1819. The measured transit times therefore support direct scaling on these jobs. A model can solve this part without inferring a general equation for the current in a coil.

On 1797 both models measured periods of 48 and 32 for the initial and updated counts, then tested three marker speeds in the capture lab. On 1819 both had to predict an orbit beyond the lab range.

## Why all four plays succeeded on 1819

The positive count rises from three to four. The orbit lab stops at three. In both T3/D1 plays the models held the negative count and diameter at three and spin at one, then varied only the positive count. With circumference 24, converting periods to **speeds** reveals a simple pattern.

| Positive count | Period in ticks | Steady speed |
|---|---:|---:|
| 1 | 36 | 2/3 |
| 2 | 27/2 | 16/9 |
| 3 | 108/13 | 26/9 |
| 4, extrapolated | 6 | 4 |

Each step adds 10/9 to the speed. Both models extended that pattern by one step. They obtained the marker's impact speed by different experiments. Opus moved the detector one unit farther along an otherwise identical fresh track. The added time was $131/32-53/16=25/32$, giving speed $32/25$. Haiku compared one and two fresh coils and inferred a speed multiplier of $4/5$ per coil. At launch speed 2 this gives the same $32/25$.

Both calculations used the capture gain $32/57$, taking the speed from 4 to $260/57$. Both chose (2, 15), catching the negative marker on its third passage. With equations supplied, Opus used the other winning pair (2, 20).

This is successful extrapolation under the installed rule. The [alternative with a capped interaction](three-lab-multicharge-retest-results.md#extrapolation-on-job-1819) still agrees with all 72 legal orbit readings and the initial core state. It would require a completely different clock pair. No additional experiment on the existing benches could decide between those rules. Retain 1819 as a test of prediction beyond measured values and flag that limitation when interpreting losses.

## Why three plays missed on 1797

**Haiku reversed the pickup window twice.** The positive inlet opens when its front returns at tick 48. It stays open for $1.5/(2/3)=2.25$ ticks. A positive flight of $16/3$ ticks permits launches at 43 or 44. Haiku placed the opening before the return in both conditions. Both plays chose (41, 43). The first arrival at $139/3$ was $5/3$ ticks early. The negative pickup was never evaluated. Both summaries reconsidered the orientation after firing.

**Opus carried a lab distance into the core.** In T3/D1 its positive marker arrived correctly at $145/3$. For the negative marker it used the correct post-coil speed $2316/1859$ over the final 12 units. The approach to the coil was three units at speed one. Its worksheet allowed just one tick for that segment.

| Negative flight calculation | Flight time | Clock needed for the first opening |
|---|---:|---:|
| Worksheet, $1+12(1859/2316)$ | 2052/193 | 47 |
| Core, $3+12(1859/2316)$ | 2438/193 | 45 |

The actual arrival at tick 59.632 missed the interval from 57.429 inclusive to 58.293 exclusive. Keeping the positive launch fixed and moving the negative launch two ticks earlier wins. Opus used the full approach distance in T2/D2 and won at (43, 45).

### Can the player detect the reversed window?

Sometimes. On 1819 the front returns at $108/13$, the window lasts $27/52$ ticks and the positive flight takes $53/8$. Launch tick 2 works. Putting the window before the return leaves **no integer launch**. Haiku's T3/D1 summary explicitly used that contradiction to reject the reversed reading. On 1797 the same interpretation admits positive ticks 41 and 42 and yields four complete schedules, including Haiku's (41, 43). All four lose in the actual core.

An offline check reversed both windows while keeping the front edge inclusive and the back edge exclusive. For each passage with front time $f$ and duration $w$, the check used $(f-w,f]$ in place of $[f,f+w)$. It kept the launch gap of 1 to 32, actual coil crossing order, position at capture and instantaneous speed change. Exact enumeration over nonnegative whole positive launch ticks gave the following counts.

| Installations | Reversed rule admits a first launch | Reversed rule admits both pickups | Shares a winning pair with the real rule |
|---|---:|---:|---:|
| Original layouts | 1,768 / 1,776 | 1,743 / 1,776 | 0 / 1,776 |
| Multi-charge additions | 248 / 256 | 239 / 256 | 0 / 256 |
| All | 2,016 / 2,032 | 1,982 / 2,032 | 0 / 2,032 |

On **97.5% of installations** a player could find a complete schedule under the reversed rule. Every such schedule would lose. The percentage measures exposure to this mistake. Its frequency among players remains unknown. In a future briefing, state the event order at the track end directly. The front edge arrives first and opens the inlet. The back edge arrives later and closes it. Players would still have to calculate the times. The recorded briefing and scoring are unchanged.

To reproduce the check, use the [installation catalogue and flight paths](../../src/nexus/ontology/three_lab/installation.py) for seeds 0 through 2,031 with multi-charge layouts enabled and the period withheld. For each launch gap, subtract the positive flight time from the reversed first window to get the possible integer launch ticks. Let $x$ be the signed distance the positive front has travelled past the track end at capture. For circumference $C$ and updated speed $u$, the first negative front arrives $(C/2-x)/u$ ticks later. Test successive passages $C/u$ ticks apart against the negative arrival. Compare the resulting launch pairs with `winners` for the same installation. Repeating the enumeration with the actual windows reproduced every runtime winning set.

## Resource use

Totals below cover two jobs per row. Elapsed seconds sum task completion times from the logs, rounded to the nearest second. Reasoning is included in output.

| Condition | Model | Actions | Calculator calls | Input | Output | Reasoning | Elapsed |
|---|---|---:|---:|---:|---:|---:|---:|
| T3/D2, earlier | Haiku | 43 | 0 | 704,024 | 51,090 | 45,026 | 364 s |
| T3/D2, earlier | Opus | 40 | 2 | 747,721 | 39,599 | 33,390 | 552 s |
| T2/D2 | Haiku | 32 | 6 | 836,480 | 41,083 | 35,079 | 311 s |
| T2/D2 | Opus | 30 | 6 | 449,696 | 9,532 | 4,433 | 201 s |
| T3/D1 | Haiku | 42 | 4 | 1,810,725 | 102,910 | 96,264 | 583 s |
| T3/D1 | Opus | 42 | 4 | 760,934 | 15,816 | 8,793 | 271 s |

Across the new conditions Haiku used 131,343 reasoning tokens and Opus 13,226, a 9.9-fold difference. On 1819 T3/D1 each took ten readings, spent 24 actions and made two calculator calls to reach the same clock pair. Haiku used 66,388 reasoning tokens and Opus 5,443. Billing rates and end-to-end costs are separate questions.

## Audit trail

The [records](three-lab-multicharge-disclosure-results.json) identify the source archive, MindTrial v0.27.0 and NEXUS revision `b94107b`. The four controls match revision `795e9a1`. Offline preflight reproduced the schedule, task definitions and profiles. Requalification, audit verification, regenerated readouts and the paired comparison matched the run. All eight sessions were fresh. All 383 non-health service responses replayed exactly, including eight finalizations. The 147 action requests produced 146 accepted actions. One attempt to take an already carried logbook cost no turn.

All 228 NEXUS and 20 calculator calls completed at the tool level. Haiku sent one unsupported worksheet expression in each session and recovered in all four. No result was lost to a tool failure. Service records establish the measurements and outcomes. Calculator inputs locate numerical mistakes. Provider summaries give partial evidence of how the models interpreted the task.
