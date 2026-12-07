# Learning a ring law in the lab and using it in the core

**Decision.** Advance the speed-dependent storage design to a small controlled pilot. Four labelled rings share two energy stores. The player must discover which rings share a store and how the fraction of current retained changes with entry speed. Two production jobs use settings beyond the lab range. The directly generated population has **133 decision structures in 62,705,664 worlds**. Every public setup admits a guaranteed solution and demands a strategy capable of using both available lab speeds. A structure-balanced catalogue keeps one setup per structure and all 63 installations, giving **133 / 8,379**. The simpler linked-ring design remains a better comparison for adaptive planning.

These are exact finite-census results under the stated equipment and law families. A model's success rate, its internal representation of the law and its ability to use the NEXUS interface remain empirical questions. [Machine-readable counts and public catalogue recipes](ring-memory-census.json) · [Offline enumerator](../../scripts/qualify_ring_memory.py)

## What went wrong with the original work order

The original core fixes the first launch at zero. The player selects an integer delay from 1 to 160 and must deliver two particles at two exact times. We enumerated both the ring that returns stored energy and the ring that deposits it in an inaccessible store. Every particle crossed the two rings in actual arrival order, with the earlier launch taking precedence at a tie.

| Launch speeds | Track lengths | Distinct target pairs reachable under either law | Target pairs reachable under both |
|---|---|---:|---:|
| 1, 1 | 58, 152 | 295 | 25 |
| 5, 5 | 58, 152 | 187 | 133 |
| 5, 7 | 58, 152 | 320 | **0** |
| 5, 7 | 3, 4 or 11, 17 | 320 per track | **0 on either track** |

The original 310/320 job works with delays 10 and 145 under locked and active storage. Its scaled 62/64 job works with delays 2 and 29. Every common exact target has the same one-probe decision structure. At the proposed 5/7 speeds even allowing rational targets yields no common job on the three tracks. Publishing a target generated from the installed law would reveal which law can win. This is a joint consequence of the fixed first launch, integer delay, exact target and finite sweep.

**The smallest repair keeps the original delay dial and permits bunching.** Have each detector accept arrivals in its specified one-tick window. At 5/7 speeds the three tracks now have **159, 158 and 144** targets winnable under both laws (461 total, 922 worlds). Thirty of these cards have detector openings one to ten ticks apart. Every one of the 461 cards has disjoint winning dial sets across the two laws, so a primed experiment suffices and all 922 worlds share one decision structure. On the 58/152 track, gates at ticks **62 and 63** require a release delay of **19 ticks for locked storage or 35 for active storage**. This gives a short, genuinely bunching tutorial. The broader comparisons below use separated launches to isolate the transfer of stored energy from competing arrival orders.

## A work order that can be issued before the installation is drawn

The revised card names two routes. Each particle traverses two distinct rings selected from A–D. The positive particle takes the first route and the negative takes the second. The detector opens for the positive particle on ticks [400,401) and for the negative on [1200,1201). The player sets both integer launch times. Launches lie in 0–400 and 401–1200 respectively. Each job starts with empty stores. Two-job cards require all four launch values together, before any core feedback. The second job begins with fresh stores and obeys the same installed law. The timing windows specify the service the facility needs. The lab readings and flight arithmetic are exact.

There are 12 ordered two-ring routes per particle and 144 route cards. Each geometry gives the distance between rings and the distance from the second ring to the detector. Both routes use the printed distances. Launch speeds are 5 and 5 in the scaling control and 5 and 7 in the transfer arm. The initial census uses three geometries, (3,4), (11,17) and (58,152). At fixed positive leg speeds the flight time is the sum of distance divided by speed on each leg. The unique release time for a gate opening at tick T is T minus the floor of the flight time. Backward travel, a stalled particle or a release outside the slots disqualifies the entire public card if it occurs under any candidate law.

**One lab experiment** is a reset cassette holding up to two particles. Each can be sent through one chosen port once. Exact exit speeds are visible. The first passage can prime the apparatus for the second. Using two different ports requires a low-power connection between the two lab heads. The lab catches each marker after its first crossing. No measured exit speed can be reinjected freely. The full rack offers launch speeds 1, 2 and 3. The restricted rack offers a public pair drawn from those three. We charge a whole experiment for the cassette and report counts on that basis. A long arbitrary pulse train with every intermediate reading would be a different instrument.

## Laws and public evidence

All runs fix unit inertia and radius. For an active store with signed current J, a crossing maps velocity and current to

$$v'=cv-qsJ,\qquad J'=qsv+cJ,\qquad c^2+s^2=1.$$

Here the sign q includes the particle charge and the winding orientation. A neutral is a pass-through. Active stores persist between particles. A locked winding gives cold attenuation cv and deposits the remaining energy into an inaccessible reserve. In the original ring (c,s) is (4/5,3/5). A gentler ring uses (12/13,5/13). The latter keeps every tested unrestricted-routing card traversable in the two-bank transfer census. The stronger ring admits 360 of 432 cards. Slowing a marker too much can remove precisely the layouts most useful for testing transfer.

In the wiring study each port can use either sign of one common bank, one of two banks, or one of three. The distinct signed relationships between ports define 8, 36 and 48 installations respectively. Equivalent bank names and global bank-sign conventions count once. The local controls either apply one facility-wide active/locked decision or allow each of four independent rings to be locked separately. An opposite-charge low-speed pair measures whether two ports share stored current and with what sign. Once those relationships are known, the linear update composes at any speed. **Every wiring-only arm can be solved while keeping all lab launch speeds at 1.**

In the speed-dependent design the four ports form two unmarked pairs, with three possible pairings. Every winding uses the same orientation. After each crossing a fraction of the newly induced current stays accessible:

$$\rho(v)=\frac{8}{8+a+bv},\qquad a\in\{0,\ldots,6\},\quad b\in\{0,1,2\}.$$

Here v is the positive **incoming speed at that ring**, including the changed speed on the second leg. The reserve receives the energy difference between the full and retained currents. This keeps kinetic plus active plus reserve energy constant. Combining three pairings with 21 curves gives 63 equally likely installations. The ranges and their frequencies belong to the offline operator.

For a fair pilot the instrument specification should establish reciprocal sharing in pairs, the local energy exchange, and that the loss ratio (one divided by the retained fraction, minus one) changes linearly with entry speed across the rated range. The pairing, slope and intercept remain undisclosed. A cold shot gives c. A positive shot at speed u followed by a negative shot at speed w through the same port exits on the second shot at $cw+(1-c^2)u\rho(u)$. Two distinct priming speeds establish the line even for non-catalogue coefficients in the same family. Two cross-port tests suffice to determine the pairing by elimination. This supplies a four-experiment public procedure independently of any finite-catalogue shortcut. Merely promising identical rules in both rooms would leave the form of extrapolation underdetermined.

### One worked catalogue job

One card sends the positive particle through A then B and the negative through A then C. Its second service sends the positive through A then B and the negative through B then D on a track five times as long. The lab offers speeds 1 and 3. Suppose A shares with C, B shares with D, and the installation has $a=2,b=1$. An opposite-charge follow-up at speed 1 on the same port reads $1916/1859$ after priming at 1 and $2628/2197$ after priming at 3. These imply retained fractions $8/11$ and $8/13$. A priming shot on A leaves B's follow-up cold and changes C's. Applying the inferred law in the core at launch speeds 5 and 7 gives flight times of approximately 24.122 and 16.870 ticks on the first job, and 120.611 and 84.711 ticks on the second. The two launch programs are **(376,1184)** and **(280,1116)**. The measurements teach a local property. The production decision combines it across multiple rings and converts it into timing.

## Counting challenge and shortcuts

**W** is the number of qualified public rack and job combinations multiplied by the number of equally weighted hidden installations. Public choices and the law are independent. The data also retain the full draw count, physical rejections and ambiguous racks. **S** counts distinct trees of all informative lab choices. A leaf is reached when every compatible installation agrees on the whole submitted schedule. Equivalent tests are merged, numeric readings and port labels are erased, and child multiplicity and terminal belief size are retained. This measures decision-tree variety. It does not count every distinct arithmetic trace. A second count using only minimax choices and erasing terminal belief size is included.

The minimax depth is the least number of experiments sufficient on the hardest branch of a public setup. Realized depth uses a recursively minimax policy with ties resolved by mean length and then by fewer long branches. The shortest certificate is the least evidence that could establish the particular world's solution if the player happened to choose the right tests. The capped success rates give a catalogue-aware player the best adaptive experiments allowed by the cap and an optimal final guess. A correct guess can coexist with ambiguous evidence.

| Design | S / W | Public setups requiring ≥3 / ≥4 experiments | Blind win | Best two experiments plus guess | Oracle scaled replay |
|---|---:|---:|---:|---:|---:|
| Two local laws, same-route 5/7 control, tick windows | 1 / 72 | 0% / 0% | 50.0% | 100% | 66.7% |
| Two shared banks, gentler ring, one job | 9 / 15,552 | 61.1% / 16.7% | 38.9% | 89.8% | 56.8% |
| Same banks, two distinct jobs drawn from all lengths | 116 / 3,351,456 | 93.4% / 66.2% | 18.1% | 67.3% | 32.6% |
| Same draw with at least one long track | 40 / 1,863,648 | 95.4% / 70.6% | 10.5% | 59.9% | **0%** |
| Speed-dependent storage, two long (58,152) jobs | 9 / 648,648 | 100% / 93.0% | 12.9% | 73.7% | **0%** |
| Variable-length paired jobs, three lab speeds | 68 / 20,901,888 | 100% / 97.6% | 8.5% | 64.8% | **0%** |
| Same jobs, any two lab speeds | **133 / 62,705,664** | **100% / 97.8%** | **8.5%** | **63.3%** | **0%** |

The structure counts below weight each distinct experimental tree once. The last column weights installations and public draws according to the specified generator.

| Design | S | Structures requiring ≥2 | ≥3 | ≥4 | ≥5 | Worlds actually using ≥4 |
|---|---:|---:|---:|---:|---:|---:|
| Same-route original | 1 | 0 | 0 | 0 | 0 | 0% |
| Two shared banks, one job | 9 | 8 | 6 | 3 | 2 | 4.6% |
| Two shared banks, two varied jobs | 116 | 115 | 109 | 89 | 22 | 20.4% |
| Same draw with at least one long job | 40 | 39 | 35 | 27 | 11 | 24.1% |
| Speed-dependent corridors, three lab speeds | 68 | 68 | 68 | 64 | 0 | 15.5% |
| Speed-dependent corridors, two lab speeds | 133 | 133 | 133 | 123 | 0 | 18.1% |
| Same 133 structures, balanced catalogue | 133 | 133 | 133 | 123 | 0 | 8.9% |

For historical context, the separately affine load-and-drive workshop had two structures among 2,916 fully equipped worlds. Four fixed readings sufficed and three experiments plus a guess won 95.1%. The new natural two-speed population also has a four-reading bound, with many more decision structures. These experiments use different laws, controls and scoring tasks. [Prior load-and-drive census](https://github.com/petmal/NEXUS/blob/f7ebc0914e0829f213e1a8afcdf7535a8ed27943/docs/research/ring-load-drive-qualification.md)

Scaled replay is deliberately stronger than the real bench. It receives the actual full core layout with its hidden law at any of the nine low-speed pairs and exact travel times. It rescales time to match the first launch speed and converts that prediction into the gate settings. The oracle may choose whichever low-speed pair happens to work for each actual world and each job. Actual single-head lab data offer less direct access. In the homogeneous 5/5 controls, exact proportional replay succeeds everywhere. At 5/7 there is no proportional speed pair, yet approximate replay still frequently hits a short track's tick windows. Requiring one long job eliminates every such coincidence in the tested populations. This bound covers this replay strategy. Exact inference, optimal guessing, or using other lawful calculations can still win.

## Which changes bought difficulty

- **Give the two particles different routes.** A same-route linked card has one decision structure and one experiment guarantees victory. Allowing different routes through the same four ports makes interactions between distinct ring pairs matter. On medium-length gentle tracks, changing from one to two jobs raises four-or-more-test public setups from 16.7% to 66.1% and reduces best two-test success from 90.7% to 67.3%.
- **Choose timing resolution against the size of the effect.** In the 63-installation paired design, the medium (11,17) track lets an optimal blind player win 86.4%. At (58,152) blind success drops to 12.9%. At four times those distances it falls to 5.8%. All three populations admit all 10,296 public job pairs. A single-speed sweep can guarantee every medium pair. Every long or four-times-long pair requires a strategy that can change priming speed. Conversely, widening the linear design's gate and release grid from one to eight ticks gives 264 of 432 single-job cards a guaranteed blind solution.
- **Vary the equipment without hiding critical evidence.** The proposed generator draws one track multiplier from 1–4 and another from 5–8. Distances are (29m,76m). Each service draws both routes independently. Restricting the lab to any *two* speeds preserves full identifiability and increases S from 68 to 133. Removing one cross-port test from the varied two-job wiring design increases S from 116 to 143 but admits only 166,380 of 558,576 public draws (29.8%). The eligible draws also become easier under a two-experiment cap.
- **Adding another storage bank helps only a few branches.** At one job per gentle layout a third bank raises the maximum from five to six experiments, while S stays at nine and best two-test success moves from 89.8% to 88.8%.
- **Match the architecture to the experimental question.** For two shared banks, two varied jobs make adaptive tests strictly cheaper in the worst case than any fixed panel on 48.0% of public setups. For the recommended speed-dependent corridors with two lab speeds this occurs on 3,456 / 995,328 (0.35%). The latter tests transfer of an empirical speed law particularly well. A fixed four-test procedure can usually be planned from the start.
- **Distinguish preparation from visible-job diagnosis.** With the job withheld until the lab closes, preparing for every possible medium-track wiring job identifies all 36 two-bank installations. Five adaptive experiments guarantee this, compared with six fixed tests. Preparing for every possible speed-dependent corridor identifies all 63 installations with four fixed experiments on any two-speed rack. Withholding the job raises the required depth to four even on the minority of visible jobs that can be guaranteed in three. A probability of predicting every future schedule simultaneously is a stronger requirement than winning one randomly revealed job.

## Interpreting the recommended population

The two-speed rack admits every one of its 995,328 public setups. Of the 133 structures, **all 133 require at least three experiments** and **123 require four** for a guarantee. On the natural distribution the fourth reading is actually taken in **18.1% of worlds**. Every individual installation has some certifying sequence of at most two experiments. A player who happens to probe the shared pair can learn the pairing and calibrate its speed response together. Those favorable tests cannot be chosen reliably in advance. Even with perfect choice of a single calibration speed and unlimited testing at that speed, the best finite-catalogue guess wins **63.0%**. In **67.9%** of worlds no single-speed evidence could certify the solution. After three optimally chosen experiments, allowing a guess raises success to **90.7%**. These are different questions from the four-test guarantee.

The compact catalogue represents every structure once and retains every hidden law for each representative. Its sampling weights differ from natural generation. It is suitable for a comparison on distinct challenges or a small held-out panel. Record its sampling mode alongside model results. Selecting only favorable hidden installations within a public setup would spoil the guarantee.

On the balanced catalogue, natural-frequency advantages change. Blind, best one-, two- and three-test success are respectively **11.9%, 36.3%, 70.0% and 95.9%**. The fourth test is actually used in 746 / 8,379 worlds (8.9%). With the true wiring supplied and a constant retention fitted at the best single speed per public setup, the shortcut wins **42.4%** on the balanced catalogue and **38.5%** on the natural two-speed distribution. The zero scaled-replay result leaves room for these other shortcuts. On the balanced catalogue a numerical control using the correct law and rounding each outgoing velocity and retained current to 2, 3 and 4 decimal places gives 7,518, 8,207 and 8,379 correct programs respectively. The engine can use exact arithmetic and still offer a human-manageable calculator.

**An explicit fairness failure.** We also admitted a rival that adds $\max(0,v-3)$ to the denominator of the retention law. It conserves energy and obeys the same rule in both rooms. Every legal laboratory measurement agrees with its base installation, yet the rival needs a different core program in **6,334 / 8,379** matched cases. Every one of the 133 catalogue setups then has at least one irreconcilable pair. If both rivals are equally likely, even unlimited lab evidence gives at most **10,424 / 16,758 (62.2%)** physical wins. The public promise about the speed response matters. A later experiment on discovering the *form* of the law could instead introduce a curved rival that differs at a third accessible calibration speed, restore that speed to the rack and repeat the identifiability checks.

## Pilot boundaries and reproduction

Use matched visible-job conditions with the law and pairing disclosed versus the same jobs with the pairing and coefficients hidden. Give both arms the same arithmetic aid, observations, instructions and time allowance. For a first Haiku-medium comparison a structure-disjoint sample can cover both three- and four-test cards. Record physical success, evidence supporting the chosen program, changes of priming speed, and errors between the measured law and the submitted launch ticks. The result can separate a failure to identify the law from an error in propagating it. Reserve a separate set of structures and track lengths for confirmation. A future sample should also check the value of a calibration rig that can read three-particle trains, since richer lab observations change the decision tree.

The census uses exact rational arithmetic and enumerates the outcome partitions of all legal diagnostic tests. Port permutations and paired-job exchange reduce repeated computations. Multiplicities restore the full labelled population. Belief search stops only on agreement about all release values. Forward-only service windows let the census solve for the unique admissible launch on each leg without simulating unused tick intervals. The literal reference uses event order directly. Regression checks use a separate current and energy ledger, calibration from public readings, and a direct capped-policy solver. [Independent checks](../../tests/unit/test_ring_memory_qualification.py)

```sh
python scripts/qualify_ring_memory.py --output /tmp/nexus-ring-memory-census.json && \
  cmp /tmp/nexus-ring-memory-census.json docs/research/ring-memory-census.json
```

Model-scale similarity and outcome-partition decision trees are precedents for the replay and search controls respectively. All reported counts come from this NEXUS census. [NASA, *Modeling Flight*](https://www.nasa.gov/wp-content/uploads/2015/01/601262main_modelingflight-ebook.pdf) · [Jia et al., optimal decision trees](https://papers.neurips.cc/paper_files/paper/2019/hash/85f007f8c50dd25f5a45fca73cad64bd-Abstract.html)
