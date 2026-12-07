# Does the missing-fragment job require a conservation law?

**Hold the Haiku pilot.** A third scanner counter and particles that respond selectively to fields produced 198 experimental decision structures. Some require four experiments and defeat a fixed four-experiment plan. Yet in every world a player can discard the first two counters of every fragment scan and still win with certainty. This matters for the proposed experiment: a win would show transfer from measurements to a new specimen, but it could not establish that the model related several measured properties. The [bond-law pilot](workshop-bond-pilot.md#completed-haiku-pilot) showed the value of checking what a correct submission actually demonstrates.

## What was counted

The scanner measures nonnegative integer quantities. A public job gives the scan of a parent known to have split under a named field, the scan of one recovered fragment, and a tray of candidate scans for the missing fragment. The player may first test four other, distinct parent specimens. An experiment chooses an unused cartridge and one of two fields. It returns both fragment scans on a split, or an inert reading. The chamber spends the sealed cartridge on either outcome. Reading scans and making the final identification are free. The task transfers to a parent absent from the calibration stock.

There are twelve stock types, four fixture directions at each of three susceptibility grades. The fixture and grade are public and can also be identified from the parent scan. For each design there are **7,920 public setups**: twelve choices of target, two choices of field, and 330 unordered choices of four of the eleven remaining stock types. Candidate trays are built from all compatible installations before an installation is selected. All candidates have the same visible first fragment and each is correct in at least one compatible installation. The candidate's identity is its measured vector. Renaming the tray positions creates no extra puzzle.

| Design assumption | Two measured properties | Three measured properties |
|---|---|---|
| On a reactive split | One field changes amber and violet totals by equal amounts, preserving their difference. The other changes them by opposite amounts, preserving their sum. The assignment to fields is hidden. | Both fields conserve one common weighted sum of amber, violet and the third counter. Its weights are `(a,b,1)` with independently chosen `a,b` in 1 through 3. |
| Changes from one parent to its two products combined | At grade `g` the change is `(k, ±k)`, where `k = 1 + g`. | The fixture has direction `(u,v)`, one of (1,0), (0,1), (1,1), (1,−1). The change is `k(u,v,−au−bv)`. The grade sets the magnitude of `k`, and the field sets its sign. |
| Field susceptibility | In the **active** design either field works on every specimen. In the **selective** design each grade responds to exactly one hidden field. | The same two activity conditions apply. |

The commission explicitly says its recorded split succeeded. This reveals the target grade's compatible field in the selective designs, leaving four assignments for the other two grades. The census conditions on that information. Thus a public setup has 2, 8, 9 or 36 equally weighted installations in the four variants. These are finite, deterministic design choices. A player could receive operational instructions with the equations withheld. The guarantees below are relative to the specified physical family. Finite scans cannot exclude all imaginable laws.

**W** counts public setups times compatible installations. **S** counts distinct rooted experiment trees after dropping names. At each history the tree retains the multiplicities of still-possible answers, both field choices grouped under each remaining cartridge, and every outcome subtree. The tree stops when the answer is certain or the cartridges run out. Cartridge, field, outcome and answer names do not distinguish shapes. This is a count of decision structures under adaptive play. It can collapse physical setups with different absolute scans or differently named fixed plans. Depth is the minimum worst-case number of cartridge exposures sufficient for a guaranteed identification.

## Variety and experimental depth

| Properties and fields | S / W | Exactly 1 experiment, structures | Exactly 2 | Exactly 3 | Exactly 4 |
|---|---:|---:|---:|---:|---:|
| Two, active | 1 / 15,840 | 1 | 0 | 0 | 0 |
| Two, selective | 8 / 63,360 | 5 | 3 | 0 | 0 |
| Three, active | 34 / 71,280 | 20 | 14 | 0 | 0 |
| Three, selective | **198 / 285,120** | 0 | 142 | 48 | 8 |

All setups are solvable. In the three-property selective design, **100% of structures require at least two tests, 28.3% at least three, and 4.0% four** for certainty in the worst case. Weighting by generated worlds instead, the corresponding proportions are 100%, 28.8% and 2.7%. These proportions describe the bench before any readings arrive.

A realized playthrough can finish sooner. Among policies meeting the minimum worst-case depth, we minimized mean experiments under a uniform installation, then broke equal-cost ties in favor of fewer deep endings. Of 285,120 worlds, 30,144 finish after one test, 221,928 after two, 31,512 after three and 1,536 after four. Thus **11.6% actually use a third cartridge and 0.54% use a fourth** under this policy. This is a distribution under optimal play, not a model-performance forecast.

## What simpler strategies achieve

The first numeric column weights setups and compatible installations uniformly. The second isolates the 804 qualifying public setups (28,944 worlds) that require three or four tests in the worst case, have no calibration specimen with the target fixture direction, and defeat both a fixed field plan and the entropy policy as guaranteed strategies. They represent **19 structures**, 15 of depth three and four of depth four. Under the same optimal stopping criterion, 39.6% of these worlds actually use a third cartridge and 2.0% use a fourth. This subset was selected in the offline analysis and is unsuitable for estimating the performance on naturally drawn worlds.

| Strategy, three properties and selective fields | All worlds | Selected worlds |
|---|---:|---:|
| Best constant candidate for each public setup | 33.3% correct | 33.3% |
| Closest calibration direction, with every reactive scan supplied | 72.1% correct | 30.2% |
| Best fixed choice of four cartridge/field combinations | 94.9% correct | 82.3% |
| Most informative next scan about the installation | 96.6% correct | 82.4% |
| One-step choice favoring a useful independent direction | 95.3% correct | 83.3% |
| Optimal adaptive choice using just the final counter of each fragment and reaction/inert status | **100% correct** | **100%** |

The fixed strategy uses the best field assignment per setup and the most frequent compatible answer after all readings. The information strategy maximizes immediate Shannon entropy and is given the best possible ties and final guesses. The one-step geometry strategy instead chooses the highest expected immediate gain toward identifying the needed direction. Closest-direction copying gets the normalized responses from every compatible calibration, takes the median among equally close fixture directions (Manhattan distance), and chooses the nearest candidate response, breaking ties by prior frequency and numeric value. It is one specified heuristic. Exact copying from the same direction is available with full calibration information in 61.8% of all worlds and none of the selected ones.

**Why the single-counter shortcut works.** For a particular cartridge and field, the changes in the first two counters in the three-property design are fixed across all reactive installations. Only the last counter varies. For the commission, even the candidate fragments differ only in that last counter. For example, with the lowest grade, direction (1,0), and field A, the three missing-fragment candidates are (7,8,33), (7,8,34) and (7,8,35). The script checked that observing only the final counter total gives exactly the same partition of installations as both full fragment scans on every available experiment. This preserves the entire adaptive decision tree. The player still needs the public setup and may need experiments.

There is also a menu-free mathematical solution. In two dimensions, one reactive change gives the slope. In three dimensions, a reactive test in the target direction suffices; otherwise two nonparallel reactive directions determine the required linear combination by interpolation. A planner choosing cartridges from reaction/inert information alone attained the full solver's minimum worst-case depth **on all 7,920 setups in each design**. Its route calculation needs a stable linear relation but does not enumerate the nine weight choices. The third and fourth exposures add difficulty chiefly through susceptibility and the need to preserve access to informative directions. They add no third independent conservation constraint.

## Decision for the workshop

Keep the field-selective stock as a component for later planning experiments. The 19 selected structures could support a small calibration-planning comparison. They do not resolve the central question of whether Haiku can discover and transfer a relation among several measured properties. Increasing the number of test runs on these structures cannot remove the shortcut.

For the next offline prototype, vary the **relative changes of multiple counters** on the same fixture, and give the tray candidates that can agree on any one counter but require different answers under rival interactions. As a concrete design witness, total changes (1,0,−2) and (0,1,−2) agree on the third counter. For weights (2,1,1) only the first conserves the weighted sum, and for (1,2,1) only the second does. Such alternatives must occur on the same public setup. A single crafted example cannot establish catalogue coverage.

For admission, require a guaranteed full-scan policy, then recompute it with each individual counter alone. Look for compatible installations that give identical reduced observations along the available experiments yet demand different fragments. Also test a fixed reaction table and a single assumed linear law against competing interaction families on held-out jobs. Report the fraction of structures passing these gates before selecting any Haiku matrix.

## Reproduce

From the checkout, run the standard-library census. The frozen JSON contains integer numerators, both depth distributions, optimal stopping counts, and an example admitting a depth-three guarantee.

```bash
python3 scripts/qualify_workshop_splitting.py
```

[Enumerator](../../scripts/qualify_workshop_splitting.py) · [Frozen census](workshop-splitting-census.json) · [Independent checks using full fragment scans](../../tests/unit/test_workshop_splitting.py)
