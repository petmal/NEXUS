# Can a precise detector teach a player to repair a two-beam core?

**Decision.** The transport lab provides a genuine experiment about loss, and some repairs really require both beams to change. This first deterministic design still has a two-experiment recipe that identifies every installation before the player sees a job. Hold the paid pilot. The existing [ring-core pilot](https://github.com/petmal/NEXUS/pull/37) tests a stronger requirement for adaptive calibration.

## What the detector measures

The detector records the exact tick and multiplicity of every arrival inside a chosen time window. A reading of one particle per second means one actually arrived per second. Emitting at 10 per second for 10 seconds launches 100. Receiving one per second for 10 seconds accounts for 10. Sustaining that rate for 100 seconds accounts for all 100. The time series and the total over the full possible flight window are both evidence.

In this candidate, identical surviving particles with the same launch setting all incur the same flight time. Slowing shifts their arrival times together. It cannot stretch a steady homogeneous 10 Hz train into a steady lossless 1 Hz train. A clipped window can miss the late tail. The slowest marker takes six ticks per tile, so a complete observation ends after the last emission plus that bound. An independent test serializes 100 particles on a longer instrument-check track. With the field on, ten really arrive, spaced one second apart. With the field off, all 100 arrive. No events are missed by the instrument.

## The candidate that was enumerated

The rules are artificial and deterministic. Each beam has one entrance ring with dial 1, 2 or 3, its initial speed. A tile takes six ticks divided by current speed. One of two material grades slows by one speed step after every second or every third completed tile, down to speed one. The other grade keeps its speed. The material grade represents sensitivity to slowing. This version gives every particle one unit of material for the collision gauges.

The source prepares a pulse of $N$ individual markers with endurance tags 1 through $N$. A marker disappears when the accumulated exposure reaches its tag. An exposure of three therefore removes the three lowest tags. Background exposure and the additional field-on exposure independently follow one of three rules (zero, one unit per two completed tiles, or one unit per six completed travel ticks). Each contribution is rounded down separately. That gives **36 installations** from two grades, two drag intervals, three background rules and three field rules. These particular functions and ranges are analyst assumptions. A player could be told the controls, tag convention, common component behavior and finite flight bound while discovering how material, distance, elapsed time and field affect readings.

The lab supplies both grades, all ring dials, both field states and track lengths one through six. A complete 16-marker test gives flight time and surviving count. At these lengths at least one marker always arrives. Emission cadence and a shorter gate can be simulated from this result and the known tag order. Full-window readings therefore include all the information available from these controls. The live tracks have lengths two through five, fixed grades, one shielded side and one exposed side. Pulses are bunched at the core. The preset difference in release times is −3, 0 or +3 ticks. Each pulse initially contains 12 markers. Repair permits 8–12 markers and all three dial positions on each side, for **225** control combinations. Disabling the field, shutting off a beam and moving the launch clocks are outside this job.

Success requires a nonempty collision on the same tick, zero material residue and zero drift. The signed gauges compare arriving counts and arriving count multiplied by exit speed. Thus a win requires equal counts and equal exit speeds. The public as-found log gives the signed time difference for missed collisions, or the two signed gauge differences for coincident arrivals. It also distinguishes a missing pulse. These instruments supply no speculative diagnosis.

## Worlds, decision structures and difficulty

Stage 1 asks for time and surviving count on a 12-marker pulse. The target grade, dial, length and field are known. The lab withholds the target length in every configuration. Stage 2 asks for any successful one-shot repair after reading the as-found log. There can be several correct settings.

**W** is the number of physical worlds in the named population. In Stage 2 a world is an oriented geometry, initial dial pair and installation. We always name the shielded side first, so mirroring the whole apparatus is counted once. Counting both left/right drawings doubles Stage 2 W without adding any decision structures. **S** counts distinct trees of informative experiments, retaining field-on/off labels, branching and the number of installations at a ready leaf. It merges equivalent experiments and disregards names of settings and numerical labels on outcomes. Search stops as soon as some repair works for every remaining installation. Depth minimizes worst-case tests, then mean tests, then long endings. The realized rate weights physical worlds uniformly within each population.

| Population | S/W | Structures at depth 0 / 1 / 2 | Worlds whose public problem needs a two-test guarantee | Worlds actually taking two tests |
|---|---:|---:|---:|---:|
| Predict transport at a held-out length | 24/1,728 | 0 / 22 / 2 | 8.3% | 1.6% |
| Repair on a geometry solvable under every installation | 19/4,116 | 7 / 2 / 10 | 80.3% | 42.2% |
| Repair when explicitly promised a feasible job | 50/14,782 | 10 / 3 / 37 | 88.0% | 46.3% |
| Same promise, with public geometry that makes the slowest beams miss each other | 39/10,258 | 8 / 2 / 29 | 90.9% | 48.5% |

**No public problem in these populations requires a third test.** Of 62,208 raw oriented Stage 2 worlds, 842 are stable as found, 46,584 have no physical repair, and 14,782 start faulty and can be repaired. Only 14 of 192 geometries guarantee physical repair under all 36 installations. The strict row admits those geometries and excludes stable starts. The promised rows also admit individually solvable installations from other geometries. The planner explicitly receives this promise, which rules out some candidate laws. All 14 universally repairable geometries have equal track lengths and simultaneous launches. None has geometry that forces the two minimum-speed pulses to arrive apart.

## Shortcuts

Rates below are exact for the two main repair populations. A blind choice maximizes the number correct among installations still compatible with the public information. A supported choice succeeds on all of them. The control restrictions labelled oracle grant the player the true law to bound what that restriction permits.

| Information or strategy | Universally repairable geometry | Feasible job promised |
|---|---:|---:|
| Best repair using the public job and fault log alone | 59.2% | 52.0% |
| Same evidence, guaranteed repair already known | 18.4% | 11.4% |
| Fault log and every field-off reading, best choice | 61.2% | 58.7% |
| Same evidence, guaranteed repair | 19.0% | 11.7% |
| Copy one side's initial settings to the other, oracle choice of side | 25.1% | 10.9% |
| Allow any identical settings on both sides, oracle | 34.4% | 17.4% |
| Keep one beam exactly as found, oracle | 74.9% | 50.5% |
| Set both speeds to one and calibrate pulse sizes | **94.8%** | 29.1% |
| Choose a speed pair from the job and log, then grant perfect pulse-size adjustment | **100%** | **95.4%** |

The slow-speed shortcut has a constructive implementation. Measure one 16-marker pulse on each actual track at dial one. Both exit speeds are known to be one. The two readings give arrival times and losses, from which the player can select any legal pulse sizes that equalize the surviving amounts. This succeeds on **3,900/4,116** strict worlds. In the noncoincident slow-speed subset it succeeds on zero, and both beams must change on **59.0%** of jobs. Even there, the speed pair can be preselected from the log with perfect charge calibration on **93.3%**.

## A fault that genuinely requires a field experiment

Both tracks are two tiles long. The shielded side carries grade 0 at dial 1, the exposed side carries grade 1 at dial 2, and both start with 12 markers. The shielded pulse arrives six ticks later. Consider two installations with identical slowing and zero background loss. The field dose depends on distance in one installation and elapsed time in the other. **Every field-off experiment and the initial fault agree.** One installation admits four repairs, the other three, with no common repair. Every repair in either case changes both beams.

Run a 16-marker pulse on a one-tile exposed track at dial one. Both readings arrive at tick six. The distance law delivers 16 markers and the elapsed-time law delivers 15. If these are the two remaining alternatives, that one observation settles the repair. For example, at dial one on both sides, a shielded pulse of eight needs an exposed pulse of nine under distance loss or ten under elapsed-time loss. This is a witness about two rival explanations. The same initial fault can admit other explanations before calibration.

## Why the design still plateaus

Of the 72 literal lab setups, one alone produces at most 15 distinguishable readings across the 36 installations. Exactly two unordered pairs distinguish all 36. Both use the four-tile fixture at dial three and test both grades with opposite field states. For example, testing grade 0 with the field off and grade 1 with it on works for every job. At that setting the unaffected grade takes eight ticks. The sensitive grade takes nine or ten, revealing both the grade and its drag interval. Throughout that range the three exposure rules remove zero, two or one markers respectively. The shielded count therefore identifies the background contribution, and the exposed count identifies the extra contribution after subtracting the background. Their joint readings uniquely identify the installed finite-family law. A decoder with the operator's candidate family can use that same fixed sequence even with the job and initial fault sealed until handoff. A model seeing only the player briefing could still take more experiments or interpret the readings incorrectly.

We also removed the four-tile lab fixture and reran the search. All 36 installations remain distinguishable. With the job visible, the depth distributions in all three repair populations stay identical and every depth-two root still admits a job-specific fixed pair. With the job and log sealed, three experiments are now necessary and sufficient for guaranteed transfer on either main population. A single predetermined set of three suffices. This change increases the amount of calibration required and supplies no worst-case advantage for choosing a later test from an earlier result.

**Next design to qualify.** Retain the exact counter and introduce a mixed pulse of two distinguishable marker grades with different transit times. Test pure grades in the lab, then require a repair on their mixture. A slow component can then produce a genuinely extended arrival train, and a lossy component can change its composition. Look for pairs of installations that agree on the same first experiment but need *different* follow-ups for guaranteed repair. Recheck the fixed-panel and minimum-speed shortcuts before authorizing a model run. The reported rates describe mechanical qualification. Model performance is still unmeasured.

From the checkout, run `python3 scripts/qualify_two_beam.py` to print the census. The tests independently step the track and check all 225 repairs on all 192 geometries under all 36 laws, plus the serialized detector example and a lower-bound witness.

[Enumerator](../../scripts/qualify_two_beam.py) · [Frozen counts and witnesses](two-beam-census.json) · [Independent checks](../../tests/unit/test_two_beam_qualification.py)
