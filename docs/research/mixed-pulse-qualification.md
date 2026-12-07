# What makes a two-beam core require adaptive experiments?

**Pilot decision.** Use a five-slot clock, three types of ring winding and two production frames. Let the player see the complete service timestamps and the production job before entering the lab. Across all 101,250 physical worlds in this design, 99.7% need a strategy that can use at least four experiments to guarantee the repair. Every public problem rewards choosing later experiments from earlier readings. The guarantee holds with six experiments everywhere. This qualifies a model pilot. All results here are offline.

## What the player would do

A facility has two accelerator tracks facing a common capture gate. Each source releases a marker of grade A and a marker of grade B. The player must program both sources so like grades arrive together at particular times in two consecutive frames. The installed rings determine when the markers arrive. A saved service shot gives evidence about the installation. In the adjoining lab, the player can test individual windings from the same installation. Returning to the control room commits the player to a single production shot.

A **frame** is one clock cycle with numbered arrival slots starting at zero. A pair entering a ring in one frame leaves during the following frame. A **winding** is a named ring component. Copies with the same name have the same response. A **mounting key** is a visible displacement of the B timing reference at that plate. The lab fixture accepts one winding and one pair per preparation. The player can choose any two input slots and reads both exact output slots. A pure marker travels to the same slot in the next frame. The mixed-pair interaction supplies the information.

The production job asks for grade A from both directions at slot 0 in both frames, and grade B from both directions at slot 1 in the first frame and slot 2 in the second. Each source has a separately programmable A and B launch slot for each frame. Both beams are required. The last service shot used one frame with reference launch slots (0,0) and opposite launch slots (0,1) or (1,1). The target timings, winding order and mounting keys are public. The lab has a single-ring socket. The production tracks bring several rings into use together.

The instrument counts every arrival at its actual time. The standard service log records two signed comparisons at each tick, the difference in counts and the difference with A weighted one and B weighted two. Together they give the per-grade left-minus-right count. When equal-grade arrivals coincide the difference is zero. The full-timestamp control gives both per-arm arrival times directly. The experimental inspiration is the use of arrival-time distributions in measurement. All timing rules below were chosen for this game. [Measurement reference](https://pmc.ncbi.nlm.nih.gov/articles/PMC6618043/)

## The local law and the transfer task

Each winding has an active window of two or three neighboring slots on the cyclic clock. Inside that window, the input spacing moves one position forward or backward along the window, wrapping at its ends. Outside the window the spacing stays the same. On a two-position window both directions give the same response. A clock with four slots has 12 distinct winding responses. A clock with five has 15. In the main recipe each winding has its own response.

For the enumerator, let the clock have size $k$, the incoming slots be $a,b$ and the public mounting key be $h$. The incoming local spacing is $r=(b-a-h)\bmod k$. The outgoing pair $(u,v)$ is the unique pair satisfying

$$
(v-u-h)\bmod k=f(r),\qquad
(u+2v)\bmod k=(a+2b)\bmod k.
$$

The second equality defines the conserved timing quantity in the main design. The gates buffer the markers for one frame, so wraparound never puts an arrival before its emission. Both clock sizes make 3 invertible modulo $k$. Each spacing map is a permutation, so each complete track is invertible and every production job has exactly one accepted source program. This gives **100% physical feasibility by construction**, including on installations where the two arms respond identically.

The reference arm has windings 0, 1 and 2 in order and key zero at each plate. The opposite arm can use any order with a different first and last winding from the reference. There are three such orders. The opposite entrance plate can have any key. Its other keys are zero. This gives $3\times k\times2$ public setups before the service reading and $(3k)^3$ installations per setup. The all-orders control includes all six permutations. In both cases the generator can draw a public setup uniformly, then draw each winding response independently and uniformly from the distinct tables. A response can repeat across windings. All generated worlds are admitted.

## Denominators and search

**W** counts public setups times physical installations. A **public problem** is a setup and a possible service observation, including the factory reading in the service-card control. A **decision structure, S**, describes which informative experiments can still separate possibilities, their branches, and how many installations remain at a solved leaf. Identical subtrees and equivalent experiment choices are merged. Winding names, input and output numbers, and the names of accepted programs are removed. The search stops as soon as every remaining installation accepts the same program. S measures reusable decision structure under this convention.

**Required depth** minimizes the largest number of additional lab preparations over all compatible installations. **Actually used** weights installations and setups uniformly and follows a policy that minimizes worst-case depth at each node, breaking ties by the mean and then the long tail at that node. A four-test guarantee can have one- or two-test branches. **Best at two** gives the highest possible physical success rate if a player may adapt twice and then guess. Here the prior is uniform over *distinct* installations. A **fixed panel** can use the complete public job and log to pick its tests, but must pick them all before the first lab reading. These are exact searches of the specified finite family.

| Design | S/W | Structures requiring ≥3 | Structures requiring ≥4 | Worlds requiring ≥4 | Worlds actually using ≥4 | Best at two |
|---|---:|---:|---:|---:|---:|---:|
| Two windings | 77/1,152 | 48.1% | 1.3% | 2.1% | 0.3% | 90.5% |
| Three windings of the same type | 274/4,608 | 44.2% | 0.4% | 0.7% | <0.1% | 89.5% |
| Only width three | 68/12,288 | 80.9% | 16.2% | 12.2% | 3.2% | 73.7% |
| Only forward rotation | 310/12,288 | 96.5% | 49.0% | 65.1% | 17.1% | 60.4% |
| Match a reference beam, one frame | 308/41,472 | 100.0% | 88.3% | 93.5% | 43.0% | 62.4% |
| Capture both beams, one frame | 325/41,472 | 93.2% | 83.4% | 88.3% | 50.0% | 55.3% |
| Four slots, two target frames | 296/41,472 | 100.0% | 94.6% | 97.0% | 66.2% | 42.4% |
| Four slots, full timestamps | 306/41,472 | 100.0% | 94.8% | 96.2% | 58.6% | 45.9% |
| Four slots, all winding orders | 551/82,944 | 98.9% | 94.0% | 95.4% | 68.2% | 41.7% |
| Four slots, hidden conserved quantity | 365/82,944 | 100.0% | 95.9% | 97.2% | 66.6% | 42.2% |
| Four slots, one factory reading | 1,148/41,472 | 92.5% | 42.5% | 59.5% | 22.2% | 58.6% |
| Five slots, only width three | 654/30,000 | 96.3% | 39.1% | 53.1% | 10.1% | 63.4% |
| Five slots, two target frames | 715/101,250 | 100.0% | 98.9% | 99.7% | 64.6% | 38.0% |
| Five slots, one factory reading | 2,902/101,250 | 78.9% | 36.2% | 64.6% | 30.7% | 57.2% |

Unless a row changes the setting, it uses four slots, crossed orders, the known conserved quantity, the signed service gauges and two production frames. The same-type control gives every winding the same window width and direction, with independent window origins. The match-only job leaves the reference source fixed at (0,1) and accepts the opposite-arm program that matches the reference arrival. The factory card supplies one exact bench reading at winding 0 with inputs (0,0), in addition to the ordinary service record. All other controls and costs remain matched. The census contains the count at every depth, including five and six, for each denominator.

The ratio alone favors very small families. Two windings give S/W of 6.7%, yet only 1.3% of those structures require four experiments. The main five-slot design gives 0.71% and 98.9% respectively. Several hidden installations must share a public observation for experiments to have any value. The number of public problems and the cap on guessing help interpret both sides of that tradeoff.

As a stricter variety check, we discarded every experiment that increases the local worst-case depth, removed the number of installations from solved leaves, and merged the resulting shapes again. The four-slot design retained **294 of 296** structures. Five slots retained **715 of 715**, and five slots with a factory reading retained **2,729 of 2,902**. The main five-slot result therefore survives counting only the choices that can achieve the minimum guaranteed depth.

## What changed the challenge

**A real mixture interaction broke the two-test ceiling.** In the [earlier transport design](two-beam-qualification.md), two predetermined pure-grade tests distinguish all 36 installations. Its universally repairable population had 19 structures in 4,116 worlds and no three-test problem. The earlier structure count retained field labels. Superposing the resulting grade-specific arrivals leaves that two-test decoder intact. Here a pure grade produces the same lab reading in every installation. On the five-slot job the best program from the initial log alone wins 11.8%. With any two adaptive experiments and optimal guessing it wins 38.0%. With three it wins 66.9%. These percentages bound success under the stated budgets. Six-preparation model performance remains unmeasured.

**The benefit of adapting survives a perfect detector.** On four slots, full per-grade timestamps still leave 96.2% of worlds needing a four-test guarantee, and a fixed panel is longer on every public problem. On five slots the simple timestamp display yields *exactly the same* public partitions as the signed gauges. The two arms have different conserved input values, so at least one grade lands in different slots. Its two slots are then visible in the signed log. With either coefficient invertible modulo five, the other two slots follow from the conserved value on each arm. This equivalence was also checked for every possible compatible pair of arrivals.

**Some readings require different next experiments.** On four slots, take opposite order (1,2,0), key zero and opposite service launch (0,1). The service shot places A at slots 2 and 0 on the two arms, and B at 3 and 1. There are 65 compatible installations. The best adaptive guarantee is three experiments. The shortest fixed panel needs six. Start with winding 1 and lab slots (0,2).

| Lab reading (A,B) | Installations left | Only second preparation that preserves a three-test guarantee |
|---|---:|---|
| (2,3) | 16 | Winding 2, input (0,1) |
| (2,1) | 17 | Winding 2, input (0,3) |

These are two outcomes of the same opening. An independent test tries every possible second preparation, and enumerates fixed panels on the public transcript. Across the complete crossed four- and five-slot populations, **every** public problem requires more tests under the best fixed panel. On five slots the adaptive guarantees range from three to six, the fixed guarantees from four to ten. A fixed set of six is therefore insufficient on many jobs even though six adaptive tests suffice for every job.

**More nominal worlds can add little scientific content.** Hiding which of $a+2b$ or $2a+b$ is conserved doubles four-slot W. The actual four-test rate moves only from 66.2% to 66.6%. The initial gauges identify the conserved quantity on 86.1% of physical worlds. Given all three spacing tables and the service log, a player can already guarantee the program on 93.4% and guess correctly on 96.7%. Hiding this switch is a weak way to test discovery of a conservation law.

**The two-arm controls matter.** In the four- and five-slot designs the entire as-found program never works. Keeping either arm's preset production program makes success impossible on 96.1% and 95.9% of worlds respectively. Using identical programs on both arms works on at most 11.4% and 9.5%, even with the true installation. These comparisons extend the service presets into the second production frame by advancing each preset B slot by one. The capture condition enforces the presence of both sources.

**Experimental depth depends on what a preparation buys.** On four slots, allowing two preselected spacings on the same winding per bench visit gives 428 worlds requiring two visits, 38,182 requiring three and 2,862 requiring four. If a whole winding can be swept in one visit, 1,274 require two and 40,198 require three. The instrument can expose all timestamps from a preparation. The pilot would need to charge per independently prepared marker pair and record that count separately from tool calls. A bench that also accepts a complete production rail would enable end-to-end calibration, changing the transfer task.

## Pilot and interpretation

For a first Haiku medium diagnostic, use the five-slot design with full timestamps. It gives 715 decision structures across 750 distinct public problems. The four-slot design gives 296 across 336. The fifth slot increases separation from two-test guessing and raises the share of worlds with a five-test guarantee from 60.3% to 78.2%. Mean experiments actually used are almost identical at **3.78** in each. Four slots are a reasonable short playthrough and matched comparison. The factory card is an alternative for public variety. On five slots it yields 2,902 structures across 3,640 public problems, with fewer live experiments. A high ratio alone would also favor the much easier same-type design.

Use a fresh, uncatalogued panel stratified by *public* minimum depth, and report the native population weights alongside any balanced panel score. Give the job once, define frame, slot, grade and winding before using them, and keep the two target frames visible. A disclosed-family diagnostic can allow six preparations for every job. Pair the same cores with supplied winding responses to distinguish experimental failure from an incorrect program or final submission. Score loss of a guaranteed path, premature commitment, correctness supported by the collected readings, actual core success and returned receipt separately. Log probe count and reasoning/output tokens. These observations would establish model behavior on the new design.

For a science-discovery arm, publish the actuator controls and the common timing convention, withhold the response family and allow 15 preparations on five slots. Compare matched jobs with the family-aware six-preparation arm. Only the latter uses the information available to the minimax planner. A player can tabulate all $k$ relative spacings for each winding, translate the two measured output slots to a new input and mounting key, compose the tracks and invert the desired targets. This needs at most 12 or 15 preparations and works even on winding laws outside the qualified window family. The tests replay it on three such laws. Consequently a successful core repair establishes operational transfer across a new assembly. Establishing discovery of a conserved quantity would require separate held-out predictions where rival invariants give different answers. Qualify those before claiming a fundamental-law benchmark.

The pilot needs bounded integer state, a lab readout, a one-way handoff and a deterministic core-program verifier. The enumerator can stay offline. Generating a live job only needs a uniform draw and the short forward evaluator. The existing ring-core pilot can continue independently. [Ring-core pilot](https://github.com/petmal/NEXUS/pull/37)

Run `python3 scripts/qualify_mixed_pulse.py --case four-clock` for the four-slot result including the witness and batching controls. Omit `--case` to print all populations. [Enumerator](../../scripts/qualify_mixed_pulse.py) · [Frozen census](mixed-pulse-census.json) · [Independent checks](../../tests/unit/test_mixed_pulse_qualification.py)
