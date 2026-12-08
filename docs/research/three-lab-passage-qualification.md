# When a core has to wait for a later pickup

Allow the second marker to meet its packet on any passage. Give the source a 32-tick lifetime between emissions and give each packet a pickup inlet 1.5 distance units long. On the same 1,080 public jobs, this rule admits 734 jobs that can be solved under every hidden installation. Requiring the first available passage admits 146. The best player who skips every lab wins about 24% under either rule.

For a Hard pilot, use the 111 jobs where a later pickup is physically necessary under at least one installation. They give 111 decision structures in 1,776 worlds. Across those worlds, 37.3% require a later pickup even with continuously adjustable launch times, and an optimal player actually takes a fourth lab reading 61.6% of the time. These are offline results for the specified law family. Model pass rates remain unmeasured.

[Exact census](three-lab-passage-census.json) · [Enumerator](../../scripts/qualify_three_lab_passages.py) · [Physics and continuous-clock solver](../../scripts/three_lab_physics.py)

## The job and the two pickup rules

The core has a fixed track. The player chooses two integer emission times. A positive marker must reach the positive packet on its first scheduled return to the inlet. The two packets travel half a revolution apart. Positive capture adds a unit of charge and immediately changes their common orbital speed. Their positions at that instant are continuous. A positive marker captured partway through its inlet's passage leaves less than half a turn before the leading edge of the negative inlet reaches the track. The negative marker must then meet that inlet. The baseline accepts only its first passage after positive capture. The alternative accepts every such passage. The source limits the time between *emissions* to 32 ticks. Once emitted, a marker can travel as long as the physics requires.

The four equally spaced slots can hold one, two, three or four independent coils. Each installed coil retains its own current. Both markers can be in flight together. They coast independently between coils and interact with each coil in actual arrival order. A tie at a coil gives the earlier emission priority. The physical aperture is a distance along the orbit, so a faster packet spends less time at the pickup. Apertures include the leading edge and exclude the trailing edge.

| Public job parameter | Values examined |
|---|---|
| Installed slots, numbered from the source | 1 · 1,3 · 2,4 · 1,2,4 · 1,2,3,4 |
| Length of each of five track segments | 1, 2, 3 |
| Positive and negative launch speeds | Positive 2 or 3. Negative 3 or 5 in the original grid, plus a slow option of 1. |
| Orbit diameter and spin setting | Diameter 2, 3 or 4. Spin 1 or 2. Circumference is eight times the diameter. |
| Initial packet sizes | One positive charge and either two or three negative charges |

### What the three labs measure

| Lab | Experiment | Hidden choice in the full family |
|---|---|---|
| Ring track | Install coils and time a fresh marker, then time a follower through the primed track. | Exchange strength and whether retention depends on entry speed |
| Orbit | Set the two packet sizes, diameter and spin, then measure a steady period. | Whether mixed packet counts add a term to the orbit law |
| Capture | Send one marker into a packet moving at a known speed on a straight track. Time its subsequent flight over a known distance. | Whether the packet takes the full impact speed or a saturating increment |

For reproducibility, let $v$ be entry speed, $q$ the unit signed charge and $J$ the current in that coil just before the crossing. The outgoing values are $v'=cv-sqJ$ and $J'=(sqv+cJ)8/(8+bv)$. The two exchange strengths $(c,s)$ are $(12/13,5/13)$ and $(4/5,3/5)$, and $b$ is 0 or 1. A fresh coil starts at zero current.

For positive and negative packet counts $p,n$, diameter $d$ and spin setting $a$, the steady period is $P=12d^2/[a(pn+x(p-1)(n-1))]$, with $x$ equal to 0 or 1. At positive capture, the new common orbital speed is $8d/P(p+1,n)+h(v_{\rm impact})$. Here $h(v)$ is either $v$ or $v/(1+v)$. The orbit coasts at that speed until negative capture completes the job. Thus choosing a launch changes both the arrival time and, through the speed actually delivered, the timing of the next pickup. Each public job is crossed with all 16 combinations of the four hidden choices.

## Coverage, variety and experimental depth

A public job is **eligible** if all 16 installations have a winning pair of launch times. This prevents the mere appearance of a job from ruling out any installation. For each clock pair we record the set of installations it wins on. Removing duplicate and strictly contained sets leaves a signature for the decisions the player must distinguish. **S** counts those signatures and **W** counts eligible public-job/installation combinations. Installation identities are retained. Clock labels and redundant schedules are erased. We also count the shapes of optimal lab-reading trees, including tied choices. Jobs that differ in their winning clock sets can still induce the same experimental procedure.

| Measure | First passage only | Any passage | Hard subset, any passage |
|---|---:|---:|---:|
| Eligible public jobs | 146 / 1,080 | 734 / 1,080 | 111 / 1,080 |
| S / W on eligible jobs | 120 / 2,336 | 696 / 11,744 | 111 / 1,776 |
| Distinct optimal lab-tree shapes | 34 | 211 | 75 |
| Structures requiring at least three readings for a guarantee | 119 / 120 | 694 / 696 | 111 / 111 |
| Structures requiring four readings for a guarantee | 31 / 120 | 260 / 696 | 108 / 111 |
| Actual worlds reaching a fourth reading under optimal play | 132 / 2,336 (5.7%) | 1,814 / 11,744 (15.4%) | 1,094 / 1,776 (61.6%) |
| Best success with no experiments | 24.0% | 24.4% | 20.4% |

Before the eligibility filter, 11,056 of 17,280 individual worlds have a first-passage win and 16,278 have a win on some passage. The comparison on **identical eligible jobs** shows the tradeoff. On the 146 jobs already playable under the first rule, allowing later pickups raises blind success from 24.0% to 25.0% and halves four-reading playthroughs, from 132 to 66. The gain in demanding jobs comes from the **588 additional public setups** the recurring rule admits.

The optimal policy minimizes worst-case readings, then mean readings with equally likely installations. Ties in the depth distribution are resolved consistently. A fresh ring reading can reveal exchange strength, and retention first becomes visible on a primed shot. Orbit and capture each reveal at most their own binary choice. The same fixed panel of four readings separates all 16 possibilities on every job. Adaptive play can finish earlier whenever one clock pair already wins on every remaining installation. The depth metric measures what an optimal player who knows the finite candidate family can guarantee. Whether a model given only the instruments invents those experiments is a separate pilot outcome.

## When a later passage is physically necessary

Across the 11,744 eligible recurring worlds, **2,949 (25.1%)** have no first-passage win on any integer clock pair. We also allowed both emission times to vary continuously with any strictly positive separation up to 32. The solver partitions that interval at every change of crossing order and intersects the resulting exact arrival ranges with the moving inlet. It does not sample a finer grid or impose a maximum lap count.

| Negative launch speeds | Eligible recurring worlds | Later passage required on whole ticks | Still required with continuously adjustable clocks |
|---|---:|---:|---:|
| 3 or 5 | 7,936 | 1,613 | 0 |
| 1 | 3,808 | 1,336 | 662 |
| All three speeds | 11,744 | 2,949 | 662 |
| Selected Hard jobs | 1,776 | 1,043 | 662 |

Keeping a one-tick *minimum* separation even on continuous clocks raises 662 to 1,022. The Hard filter uses the more permissive check. It retains all 16 installations for each selected public job. Those jobs are 10.3% of the full grid and 30.8% of the slow-negative grid.

**One job can be checked by hand.** Put one coil in slot 1 on a unit-length track and launch at speeds 3 and 1. Use diameter 2, spin 1, three initial negative charges, the original exchange strength, full retention, the product orbit law and full speed transfer. The positive flight takes 1.778 ticks and the negative flight takes 3.926. Even if the negative is released immediately after the positive, it arrives at least 2.149 ticks later. The first negative inlet closes at most 1.992 ticks after positive capture. Emitting at ticks 15 and 18 yields positive capture at 16.778 and negative arrival at 21.926, inside the *next* opening from 21.647 to 21.961.

## Shortcuts and fairness

Each cell below gives the best achievable success under a uniform installation draw with the specified information. In the fixed-gap row an oracle can still align the first emission separately for each true installation. This gives a generous upper bound for that shortcut.

| Information or timing constraint | First passage only | Any passage | Hard subset |
|---|---:|---:|---:|
| Best single release gap per public job | 32.7% | 32.3% | 28.6% |
| Skip the entire ring lab | 54.8% | 50.6% | 35.4% |
| Skip the primed follower only | 96.6% | 90.3% | 58.6% |
| Skip the orbit lab | 60.5% | 56.8% | 54.6% |
| Skip the capture lab | 50.0% | 57.9% | 61.4% |

On every eligible job, omitting *any one* of the three labs leaves at least one indistinguishable pair of installations with disjoint winning schedules. On 8,087 of the 11,744 eligible recurring worlds the realized installation itself has such a rival for each omission. Some branches can still finish early. In the Hard subset four worlds need only two readings, 678 need three and 1,094 need four.

Two simple incorrect theories sometimes get lucky. Keeping the original orbital speed after capture admits a schedule that also wins under the real law in 27.1% of eligible recurring worlds. Substituting launch speed for impact speed does so in 48.9%. These figures count any overlap with the true winning set, an optimistic bound for a player applying either theory. Overtaking contributes little here. The negative crosses a coil before the positive in 224 of 7,680 original-speed track, law and gap combinations at 32 ticks. None of the 734 eligible jobs has a winning schedule that does this.

**The literal full-transfer proposal is a useful control.** Fixing the exchange at $(12/13,5/13)$ and the capture increment at $h(v)=v$, while still varying retention and orbit law, yields just **42 structures / 3,668 worlds** under recurring pickups. Blind success reaches 56.4%, and skipping the capture lab wins 100%. Allowing only the capture law to vary in addition yields 400 / 6,696 but a player who skips the ring lab still wins 90.8%. Allowing only exchange strength to vary in addition gives 373 / 6,608 and leaves the capture lab dispensable. The full 16-installation family gives each lab evidence that matters.

**Add a half-speed launch setting to the capture bench.** The alternative law $h^*(v)=\min(1,v)h(v)$ agrees with every capture measurement at the original bench speeds 1, 2 and 3. In 165 eligible recurring worlds the two laws both allow success but require disjoint schedules. Four more have an unsolvable rival. A straight capture at speed 1/2 distinguishes all four candidate curves in one reading. This removes the demonstrated ambiguity without changing the reading-depth counts for the stated 16 installations. An unrestricted class of hidden functions would still be underdetermined by finite observations.

## Choosing the source lifetime and inlet

The sensitivity check uses the original 720 public jobs with negative speeds 3 and 5. Widths are physical arc lengths. The slow-negative extension was qualified at the selected width and lifetime.

| Inlet width | Release lifetime | Eligible jobs, first / recurring | Recurring S / W | Blind success |
|---:|---:|---:|---:|---:|
| 1 | 32 | 8 / 176 | 125 / 2,816 | 19.9% |
| 1.5 | 16 | 94 / 236 | 195 / 3,776 | 25.1% |
| **1.5** | **32** | **112 / 496** | **461 / 7,936** | **25.7%** |
| 1.5 | 64 | 112 / 608 | 604 / 9,728 | 28.6% |
| 2 | 32 | 328 / 651 | 638 / 10,416 | 31.5% |

The narrower inlet excludes most public jobs. The wider inlet admits more jobs, but only 586 of its 651 eligible recurring jobs have a disjoint-winner witness for every lab omission. Width 1.5 and lifetime 32 retain that property throughout the eligible population. Use the 111-job subset for a matched hidden-law and disclosed-law pilot, with the same clocks, jobs and arithmetic aid. Keep a separate original-speed comparison if the pilot is intended to measure how models distinguish missing a clock tick from missing an entire orbital passage.

Run the census from the repository root. The optional CSV lists the public job parameters and marks each selected row with `physical_late_catalogue`.

```sh
python3 scripts/qualify_three_lab_passages.py --workers 4 --output /tmp/three-lab-census.json --cards /tmp/three-lab-jobs.csv
```
